"""Non-interactive Maya GUI bootstrap and bounded readiness diagnostics."""

from __future__ import annotations

import argparse
import csv
import json
import keyword
import math
import os
import re
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import TYPE_CHECKING, Any, Dict, Iterator, List, Optional, Union

if TYPE_CHECKING:
    from dcc_mcp_core.server import UiControlRuntimeOptions

PathLike = Union[str, Path]

ENV_GUI_BOOTSTRAP_LOG = "DCC_MCP_MAYA_BOOTSTRAP_LOG"
PLUGIN_NAME = "dcc_mcp_maya_plugin"
_MAYA_GUI_LOCK_PATH = Path(tempfile.gettempdir()) / "dcc-mcp-maya-gui-launch.lock"

_MAYA_GUI_BOOTSTRAP_PYTHON = (
    "import maya.cmds as cmds; "
    "cmds.evalDeferred(lambda: __import__('dcc_mcp_maya.gui_bootstrap', "
    "fromlist=['bootstrap_in_maya']).bootstrap_in_maya(), lowestPriority=True)"
)


def build_maya_launch_args(maya_executable: PathLike, *, bootstrap_module: Optional[str] = None) -> List[str]:
    """Build a deferred call to the operator-selected module's fixed entry point."""
    python_command = _MAYA_GUI_BOOTSTRAP_PYTHON
    if bootstrap_module is not None:
        if not isinstance(bootstrap_module, str) or not re.fullmatch(
            r"[A-Za-z_][A-Za-z_0-9]*(?:\.[A-Za-z_][A-Za-z_0-9]*)*", bootstrap_module
        ):
            raise ValueError("bootstrap_module must be a dotted Python module identifier")
        if any(keyword.iskeyword(part) for part in bootstrap_module.split(".")):
            raise ValueError("bootstrap_module must be a dotted Python module identifier")
        python_command = (
            "import maya.cmds as cmds; "
            "cmds.evalDeferred(lambda: __import__('{}', "
            "fromlist=['bootstrap_in_maya']).bootstrap_in_maya(), lowestPriority=True)"
        ).format(bootstrap_module)
    mel_command = 'python("{}")'.format(python_command.replace("\\", "\\\\").replace('"', '\\"'))
    return [os.fspath(maya_executable), "-command", mel_command]


def _registry_directory(registry_base: Optional[PathLike] = None) -> Path:
    from dcc_mcp_core.install_lifecycle import default_registry_dir

    return Path(registry_base if registry_base is not None else default_registry_dir()).resolve()


@contextmanager
def _maya_launch_guard() -> Iterator[Optional[str]]:
    """Hold a per-user claim from process inventory through spawning."""
    from dcc_mcp_maya._native_mcp_registry import _lock_byte, _unlock_byte  # noqa: PLC0415

    try:
        stream = _MAYA_GUI_LOCK_PATH.open("a+b")
    except OSError:
        yield "launch_lock_unavailable"
        return
    with stream:
        stream.seek(0)
        if not _lock_byte(stream, timeout_secs=0.0):
            yield "launch_in_progress"
            return
        try:
            yield None
        finally:
            stream.seek(0)
            _unlock_byte(stream)


def _local_maya_pids(executable: Path) -> tuple[int, ...]:
    """Read local GUI process identities even before Core registration."""
    names = {"maya", "maya.bin", "maya.exe", executable.name.casefold()}
    if os.name == "nt":
        tasklist = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32" / "tasklist.exe"
        result = subprocess.run(
            [os.fspath(tasklist), "/FO", "CSV", "/NH"],
            capture_output=True,
            text=True,
            errors="replace",
            timeout=5,
            check=True,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
        return tuple(
            int(row[1])
            for row in csv.reader(result.stdout.splitlines())
            if len(row) > 1 and row[0].casefold() in names and row[1].isdigit()
        )

    result = subprocess.run(
        ["ps", "-A", "-o", "pid=", "-o", "comm="],
        capture_output=True,
        text=True,
        errors="replace",
        timeout=5,
        check=True,
    )
    return tuple(
        int(parts[0])
        for parts in (line.split(None, 1) for line in result.stdout.splitlines())
        if len(parts) == 2 and parts[0].isdigit() and Path(parts[1]).name.casefold() in names
    )


def _blocked_launch(reason: str, log_path: PathLike) -> Dict[str, Any]:
    return {
        "ready": False,
        "reused": False,
        "reuse_action": "blocked",
        "reuse_reason": reason,
        "bootstrap_log": os.fspath(log_path),
        "next_action": "wait_for_registration_or_select_instance",
    }


def _reusable_instance_result(
    registry_dir: PathLike, log_path: PathLike, executable: Path, *, replace_scene: bool = False
) -> Optional[Dict[str, Any]]:
    """Decide whether an existing routable Maya can continue a task.

    Returns a routing hint only; the scene operation itself is executed by
    the caller through the selected instance. ``None`` means no reusable
    instance was observed and a new host may be launched. A candidate that is
    present but not routable, or ambiguous, returns a blocked result so this
    launcher never spawns a duplicate host or claims a scene action it did not
    perform.
    """
    from dcc_mcp_maya._identity import normalize_instance_id  # noqa: PLC0415

    services_path = Path(registry_dir) / "services.json"
    try:
        payload = json.loads(services_path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        payload = []
    except (ValueError, OSError):
        return _blocked_launch("registry_inventory_unavailable", log_path)
    try:
        from dcc_mcp_core._runtime.instance_reuse import (  # noqa: PLC0415
            ATTACH,
            BLOCKED,
            LAUNCH,
            NEW_SCENE,
            ObservedInstance,
            ObservedProcess,
            decide_instance_reuse,
        )
    except ImportError:
        try:
            pending = _local_maya_pids(executable)
        except (OSError, subprocess.SubprocessError):
            return _blocked_launch("process_inventory_unavailable", log_path)
        if pending:
            return _blocked_launch("pending_instance_registration", log_path)
        for row in _iter_registry_entries(payload):
            metadata = row.get("metadata")
            if row.get("dcc_type") == "maya" or (isinstance(metadata, dict) and metadata.get("dcc_type") == "maya"):
                return _blocked_launch("core_reuse_api_unavailable", log_path)
        return None

    observations = []
    routes: Dict[str, str] = {}
    for entry in _iter_registry_entries(payload):
        metadata = entry.get("metadata") or {}
        if not isinstance(metadata, dict):
            continue
        dcc_type = entry.get("dcc_type") or metadata.get("dcc_type")
        if dcc_type != "maya":
            continue
        instance_id = normalize_instance_id(entry.get("instance_id") or entry.get("id"))
        pid = entry.get("host_pid") or metadata.get("host_pid") or entry.get("pid")
        pid_value = 0
        if isinstance(pid, int) or (isinstance(pid, str) and pid.isdigit()):
            pid_value = int(pid)
        port = entry.get("port")
        port_value = port if isinstance(port, int) and port > 0 else 0
        mcp_url = metadata.get("mcp_url") or (
            "http://{}:{}/mcp".format(entry.get("host") or "127.0.0.1", port_value) if port_value else ""
        )
        # A row without an endpoint, or one still booting, cannot be routed to.
        # Treat it as a known-but-unroutable instance, never as a launch signal
        # and never as a successful reuse.
        # Only an explicit "ready" dispatch status is routable; a missing or
        # empty status must never be assumed ready.
        routable = (
            bool(instance_id and mcp_url) and str(metadata.get("dispatch_status") or "").strip().lower() == "ready"
        )
        observations.append(
            ObservedInstance(
                instance_id=str(instance_id) if instance_id else "",
                dcc_type="maya",
                pid=pid_value,
                routable=routable,
                scene_dirty=str(metadata.get("scene_dirty", "")).lower() in {"1", "true", "yes"},
            )
        )
        if routable:
            routes[str(instance_id)] = str(mcp_url)
    decision = decide_instance_reuse(observations, "maya", replace_scene=replace_scene)
    if decision.action == LAUNCH:
        try:
            local_processes = tuple(ObservedProcess("maya", pid) for pid in _local_maya_pids(executable))
        except (OSError, subprocess.SubprocessError):
            return _blocked_launch("process_inventory_unavailable", log_path)
        decision = decide_instance_reuse(
            observations, "maya", replace_scene=replace_scene, local_processes=local_processes
        )
    if decision.action == LAUNCH:
        return None
    if decision.action == BLOCKED or decision.action not in (ATTACH, NEW_SCENE):
        return _blocked_launch(decision.reason, log_path)
    if decision.action == NEW_SCENE and not replace_scene:
        return _blocked_launch("scene_replacement_not_requested", log_path)
    return {
        "ready": decision.action == ATTACH,
        "reused": True,
        "reuse_action": decision.action,
        "instance_id": decision.instance_id,
        "maya_pid": decision.pid,
        "mcp_url": routes.get(decision.instance_id or ""),
        "bootstrap_log": os.fspath(log_path),
    }


def _call_tool(
    mcp_url: str, tool_name: str, timeout_secs: float = 30.0, *, arguments: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """Invoke one MCP tool on an existing instance via its existing endpoint.

    This uses the standard JSON-RPC ``tools/call`` wire method already used by
    the CLI and the sidecar readiness probes; it introduces no new protocol.
    """
    url = str(mcp_url or "").strip()
    if not url:
        return {"ok": False, "error": "no mcp_url for selected instance"}
    payload = {
        "jsonrpc": "2.0",
        "id": "gui-bootstrap-" + uuid.uuid4().hex,
        "method": "tools/call",
        "params": {"name": tool_name, "arguments": arguments or {}},
    }
    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            # MCP Streamable HTTP endpoints may reply with SSE frames.
            "Accept": "application/json, text/event-stream",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=max(0.1, float(timeout_secs))) as response:
            body = response.read().decode("utf-8", errors="replace")
    except (urllib.error.URLError, OSError, ValueError) as exc:
        return {"ok": False, "error": "{}: {}".format(type(exc).__name__, exc)}
    parsed = _parse_mcp_response(body)
    if not isinstance(parsed, dict):
        return {"ok": False, "error": "invalid JSON-RPC response"}
    if parsed.get("error") is not None:
        return {"ok": False, "error": "JSON-RPC error: {}".format(parsed["error"])}
    if parsed.get("id") != payload["id"]:
        return {"ok": False, "error": "JSON-RPC response id mismatch"}
    result = parsed.get("result")
    # A valid tools/call result is an object; anything else (including a
    # text-only failure payload) is not proof the operation succeeded.
    if not isinstance(result, dict):
        return {"ok": False, "error": "malformed tools/call result"}
    if result.get("isError") is True or result.get("success") is False:
        detail = result.get("message") or result.get("error") or result.get("content")
        return {"ok": False, "error": "tool failed: {}".format(detail)}
    return {"ok": True, "result": result}


def _tool_payload(response: Dict[str, Any]) -> Dict[str, Any]:
    """Read the structured MCP result or its JSON text equivalent."""
    result = response.get("result")
    if not isinstance(result, dict):
        return {}
    structured = result.get("structuredContent")
    if isinstance(structured, dict):
        return structured
    content = result.get("content")
    if isinstance(content, list):
        for block in content:
            if isinstance(block, dict) and block.get("type") == "text":
                try:
                    value = json.loads(block.get("text", ""))
                except (ValueError, TypeError):
                    continue
                if isinstance(value, dict):
                    return value
    return result


def _new_scene_on_instance(url: str, timeout_secs: float) -> Dict[str, Any]:
    """Load the scene skill, submit once and wait for this exact Core job."""
    deadline = time.monotonic() + timeout_secs

    def invoke(name: str, **arguments: Any) -> Dict[str, Any]:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            return {"ok": False, "error": "scene operation timed out"}
        return _call_tool(url, name, remaining, arguments=arguments)

    loaded = invoke("load_skill", skill_name="maya-scene")
    if not loaded.get("ok"):
        return loaded
    if _tool_payload(loaded).get("loaded") is not True:
        return {"ok": False, "error": "maya-scene load not confirmed"}
    submitted = invoke("maya_scene__new_scene", force=False, safe_dirty_check=True)
    if not submitted.get("ok"):
        return submitted
    payload = _tool_payload(submitted)
    job_id = payload.get("core_job_id")
    if not isinstance(job_id, str) or not job_id:
        if payload.get("success") is True:
            return submitted
        return {"ok": False, "error": "scene replacement not confirmed"}

    while True:
        poll = invoke("jobs_get_status", job_id=job_id, include_result=True)
        if not poll.get("ok"):
            return {**poll, "core_job_id": job_id}
        state = _tool_payload(poll)
        if state.get("core_job_id") != job_id or state.get("tool") != "maya_scene__new_scene":
            return {"ok": False, "error": "scene job identity mismatch", "core_job_id": job_id}
        status = state.get("status")
        if status not in ("queued", "running", "pending"):
            result = state.get("result")
            ok = status == "completed" and isinstance(result, dict) and result.get("success") is True
            return {"ok": ok, "core_job_id": job_id, "status": status, "result": result}
        time.sleep(min(0.1, max(0.0, deadline - time.monotonic())))


def _parse_mcp_response(body: str) -> Any:
    """Parse a JSON-RPC body, including the ``data:`` frames of an SSE reply."""
    text = str(body or "").strip()
    if not text:
        return None
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    frames = []
    for line in text.splitlines():
        line = line.strip()
        if line.startswith("data:"):
            data = line[len("data:") :].strip()
            if not data:
                continue
            try:
                frames.append(json.loads(data))
            except json.JSONDecodeError:
                continue
    return frames[-1] if frames else None


def launch_maya_gui(
    *,
    maya_executable: PathLike,
    timeout_secs: float = 120.0,
    registry_base: Optional[PathLike] = None,
    log_path: Optional[PathLike] = None,
    bootstrap_module: Optional[str] = None,
    replace_scene: bool = False,
) -> Dict[str, Any]:
    """Reuse an existing GUI without changing its scene unless explicitly requested."""
    if type(replace_scene) is not bool:
        raise ValueError("replace_scene must be a boolean")
    launch_args = build_maya_launch_args(maya_executable, bootstrap_module=bootstrap_module)
    timeout = float(timeout_secs)
    if not math.isfinite(timeout):
        raise ValueError("timeout_secs must be finite")
    executable = Path(maya_executable).resolve()
    if not executable.is_file():
        raise FileNotFoundError("Maya executable not found: {}".format(executable))

    resolved_log_path = (
        Path(log_path).resolve()
        if log_path is not None
        else Path(tempfile.gettempdir()) / "dcc-mcp-maya" / "gui-bootstrap-{}.jsonl".format(uuid.uuid4().hex)
    )
    resolved_registry_base = _registry_directory(registry_base)
    env = os.environ.copy()
    env[ENV_GUI_BOOTSTRAP_LOG] = os.fspath(resolved_log_path)
    env["DCC_MCP_REGISTRY_DIR"] = os.fspath(resolved_registry_base)
    launch_args[0] = os.fspath(executable)
    # A trusted bootstrap module explicitly opts into a fresh host.
    if bootstrap_module is not None:
        process = subprocess.Popen(launch_args, env=env)
    else:
        with _maya_launch_guard() as blocked:
            if blocked:
                return _blocked_launch(blocked, resolved_log_path)
            reusable = _reusable_instance_result(
                resolved_registry_base, resolved_log_path, executable, replace_scene=replace_scene
            )
            if reusable is None:
                process = subprocess.Popen(launch_args, env=env)
        if reusable is not None:
            if reusable.get("reuse_action") == "new_scene":
                call = _new_scene_on_instance(reusable.get("mcp_url") or "", timeout)
                reusable["scene_result"] = call
                reusable["ready"] = bool(call.get("ok"))
            return reusable
    result = probe_gui_readiness(
        log_path=resolved_log_path,
        registry_dir=resolved_registry_base,
        maya_pid=process.pid,
        timeout_secs=timeout,
    )
    result["maya_pid"] = process.pid
    result["bootstrap_log"] = os.fspath(resolved_log_path)
    return result


def record_bootstrap_stage(log_path: PathLike, stage: str, status: str, **details: Any) -> Dict[str, Any]:
    """Append one JSONL stage without touching Maya or the registry."""
    event = {
        "schema_version": 1,
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "pid": os.getpid(),
        "stage": str(stage),
        "status": str(status),
    }
    event.update(details)
    path = Path(log_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(event, ensure_ascii=False, sort_keys=True) + "\n")
    return event


def bootstrap_in_maya(*, ui_control: Optional[UiControlRuntimeOptions] = None) -> None:
    """Resolve and load the packaged plug-in without changing its Auto Load state."""
    log_path = os.environ[ENV_GUI_BOOTSTRAP_LOG]
    prior_events = _read_bootstrap_stages(log_path)
    record_bootstrap_stage(log_path, "plugin_invoked", "started")
    record_bootstrap_stage(log_path, "plugin_resolution", "started", plugin_name=PLUGIN_NAME)

    plugin_filename = PLUGIN_NAME + ".py"
    plugin_path = next(
        (
            candidate.resolve()
            for directory in os.environ.get("MAYA_PLUG_IN_PATH", "").split(os.pathsep)
            if directory
            for candidate in [Path(directory) / plugin_filename]
            if candidate.is_file()
        ),
        None,
    )
    if plugin_path is None:
        record_bootstrap_stage(
            log_path,
            "plugin_resolution",
            "failed",
            plugin_name=PLUGIN_NAME,
            error_type="FileNotFoundError",
        )
        raise RuntimeError("The packaged dcc-mcp Maya plug-in was not found")
    record_bootstrap_stage(
        log_path,
        "plugin_resolution",
        "succeeded",
        plugin_name=PLUGIN_NAME,
        plugin_path=os.fspath(plugin_path),
    )

    from maya import cmds

    record_bootstrap_stage(log_path, "plugin_load", "started", plugin_name=PLUGIN_NAME)
    try:
        already_loaded = bool(cmds.pluginInfo(PLUGIN_NAME, query=True, loaded=True))
        if ui_control is not None:
            from dcc_mcp_maya.server import BootstrapConfigurationError, configure_bootstrap

            if already_loaded:
                raise BootstrapConfigurationError("Trusted UI Control options require an unloaded plugin")
            configure_bootstrap(ui_control=ui_control)
            record_bootstrap_stage(log_path, "ui_control_configuration", "succeeded")
        if not already_loaded:
            cmds.loadPlugin(os.fspath(plugin_path), quiet=True)
    except Exception as exc:
        record_bootstrap_stage(
            log_path,
            "plugin_load",
            "failed",
            plugin_name=PLUGIN_NAME,
            error_type=type(exc).__name__,
        )
        raise
    record_bootstrap_stage(
        log_path,
        "plugin_load",
        "succeeded",
        plugin_name=PLUGIN_NAME,
        already_loaded=already_loaded,
    )
    if already_loaded:
        prior_failure = next((event for event in reversed(prior_events) if event.get("status") == "failed"), None)
        if prior_failure is not None:
            failure_details = {
                key: value
                for key, value in prior_failure.items()
                if key not in {"schema_version", "timestamp_utc", "pid", "stage", "status"}
            }
            record_bootstrap_stage(log_path, prior_failure["stage"], "failed", **failure_details)
        else:
            record_bootstrap_stage(log_path, "bootstrap_complete", "succeeded", already_loaded=True)


def _read_bootstrap_stages(log_path: PathLike) -> List[Dict[str, Any]]:
    path = Path(log_path)
    if not path.is_file():
        return []
    events = []
    for line in path.read_text(encoding="utf-8").splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(event, dict) and event.get("stage") and event.get("status"):
            events.append(event)
    return events


def _public_stage(event: Dict[str, Any]) -> Dict[str, Any]:
    return {key: value for key, value in event.items() if key not in {"schema_version", "timestamp_utc", "pid"}}


def _iter_registry_entries(payload: Any) -> Iterator[Dict[str, Any]]:
    if isinstance(payload, list):
        for entry in payload:
            if isinstance(entry, dict):
                yield entry
        return
    if not isinstance(payload, dict):
        return
    services = payload.get("services", payload)
    values = services.values() if isinstance(services, dict) else services
    if not isinstance(values, (list, tuple)) and not hasattr(values, "__iter__"):
        return
    for entry in values:
        if isinstance(entry, dict):
            yield entry


def _matching_maya_entry(registry_dir: PathLike, maya_pid: int) -> Optional[Dict[str, Any]]:
    services_path = Path(registry_dir) / "services.json"
    if not services_path.is_file():
        return None
    try:
        payload = json.loads(services_path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return None
    for entry in _iter_registry_entries(payload):
        metadata = entry.get("metadata") or {}
        if not isinstance(metadata, dict):
            continue
        dcc_type = entry.get("dcc_type") or metadata.get("dcc_type")
        host_pid = entry.get("host_pid") or metadata.get("host_pid")
        owner_pid = entry.get("pid")
        if dcc_type == "maya" and (owner_pid == int(maya_pid) or host_pid == int(maya_pid)):
            return entry
    return None


def _public_instance(entry: Dict[str, Any]) -> Dict[str, Any]:
    metadata = entry.get("metadata") or {}
    return {
        "instance_id": entry.get("instance_id") or entry.get("id"),
        "dcc_type": entry.get("dcc_type") or metadata.get("dcc_type"),
        "pid": entry.get("pid"),
        "host_pid": entry.get("host_pid") or metadata.get("host_pid"),
        "mcp_url": metadata.get("mcp_url") or entry.get("mcp_url"),
    }


def probe_gui_readiness(
    *,
    log_path: PathLike,
    registry_dir: PathLike,
    maya_pid: int,
    timeout_secs: float,
    poll_interval_secs: float = 0.1,
) -> Dict[str, Any]:
    """Return a bounded diagnosis for one non-interactive GUI launch."""
    timeout = float(timeout_secs)
    interval = float(poll_interval_secs)
    if not math.isfinite(timeout):
        raise ValueError("timeout_secs must be finite")
    if not math.isfinite(interval):
        raise ValueError("poll_interval_secs must be finite")
    deadline = time.monotonic() + max(0.0, timeout)
    interval = max(0.001, interval)
    while True:
        result, terminal = _probe_gui_readiness_once(
            log_path=log_path,
            registry_dir=registry_dir,
            maya_pid=maya_pid,
        )
        if terminal or time.monotonic() >= deadline:
            return result
        time.sleep(min(interval, max(0.0, deadline - time.monotonic())))


def _probe_gui_readiness_once(
    *,
    log_path: PathLike,
    registry_dir: PathLike,
    maya_pid: int,
) -> tuple:
    stages = _read_bootstrap_stages(log_path)
    if not stages:
        return (
            {
                "ready": False,
                "failure_reason": "plugin_not_invoked",
                "last_stage": None,
                "next_action": {
                    "action": "retry_gui_launch",
                    "command": "python -m dcc_mcp_maya.gui_bootstrap launch",
                },
            },
            False,
        )
    last_stage = stages[-1]
    if last_stage["status"] == "failed" and last_stage["stage"] in {
        "plugin_resolution",
        "plugin_load",
        "adapter_import",
    }:
        return (
            {
                "ready": False,
                "failure_reason": "plugin_load_failed",
                "last_stage": _public_stage(last_stage),
                "next_action": {
                    "action": "inspect_bootstrap_log",
                    "stage": last_stage["stage"],
                },
            },
            True,
        )
    if last_stage["status"] == "failed" and last_stage["stage"] == "sidecar_spawn":
        return (
            {
                "ready": False,
                "failure_reason": "sidecar_failed",
                "last_stage": _public_stage(last_stage),
                "next_action": {
                    "action": "inspect_sidecar_logs",
                    "stage": "sidecar_spawn",
                },
            },
            True,
        )
    if last_stage["stage"] == "registry_registration":
        return (
            {
                "ready": False,
                "failure_reason": "registry_registration_failed",
                "last_stage": _public_stage(last_stage),
                "next_action": {
                    "action": "inspect_registry",
                    "dcc_type": "maya",
                    "maya_pid": int(maya_pid),
                },
            },
            last_stage["status"] == "failed",
        )
    instance_entry = _matching_maya_entry(registry_dir, maya_pid)
    if (
        instance_entry is not None
        and last_stage["stage"] == "bootstrap_complete"
        and last_stage["status"] == "succeeded"
    ):
        instance = _public_instance(instance_entry)
        return (
            {
                "ready": True,
                "failure_reason": None,
                "last_stage": _public_stage(last_stage),
                "instance": instance,
                "next_action": {
                    "action": "use_registered_instance",
                    "instance_id": instance["instance_id"],
                },
            },
            True,
        )
    if last_stage["stage"] == "bootstrap_complete" and last_stage["status"] == "succeeded":
        return (
            {
                "ready": False,
                "failure_reason": "registry_registration_failed",
                "last_stage": _public_stage(last_stage),
                "next_action": {
                    "action": "inspect_registry",
                    "dcc_type": "maya",
                    "maya_pid": int(maya_pid),
                },
            },
            False,
        )
    reason = "sidecar_failed" if last_stage["stage"] == "sidecar_spawn" else "plugin_load_failed"
    action = "inspect_sidecar_logs" if reason == "sidecar_failed" else "inspect_bootstrap_log"
    return (
        {
            "ready": False,
            "failure_reason": reason,
            "last_stage": _public_stage(last_stage),
            "next_action": {"action": action, "stage": last_stage["stage"]},
        },
        False,
    )


def _argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Launch or probe the fixed Maya GUI bootstrap")
    subparsers = parser.add_subparsers(dest="command", required=True)

    launch_parser = subparsers.add_parser("launch", help="launch Maya GUI and wait for registration")
    launch_parser.add_argument("--maya-executable", required=True)
    launch_parser.add_argument("--timeout", type=float, default=120.0)
    launch_parser.add_argument("--registry-dir", dest="registry_base")
    launch_parser.add_argument("--log-path")
    launch_parser.add_argument(
        "--new-scene", action="store_true", help="Explicitly request a new scene when reusing a clean Maya instance"
    )
    launch_parser.add_argument("--bootstrap-module", help="operator-owned Python module with bootstrap_in_maya()")

    probe_parser = subparsers.add_parser("probe", help="probe an already launched diagnostic bootstrap")
    probe_parser.add_argument("--maya-pid", type=int, required=True)
    probe_parser.add_argument("--log-path", required=True)
    probe_parser.add_argument("--timeout", type=float, default=120.0)
    probe_parser.add_argument("--registry-dir", dest="registry_base")
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    """Run the machine-readable bootstrap diagnostic CLI."""
    args = _argument_parser().parse_args(argv)
    try:
        if args.command == "launch":
            result = launch_maya_gui(
                maya_executable=args.maya_executable,
                timeout_secs=args.timeout,
                registry_base=args.registry_base,
                log_path=args.log_path,
                bootstrap_module=args.bootstrap_module,
                replace_scene=args.new_scene,
            )
        else:
            result = probe_gui_readiness(
                log_path=args.log_path,
                registry_dir=_registry_directory(args.registry_base),
                maya_pid=args.maya_pid,
                timeout_secs=args.timeout,
            )
            result["maya_pid"] = args.maya_pid
            result["bootstrap_log"] = os.fspath(Path(args.log_path).resolve())
    except (OSError, ValueError) as exc:
        payload = {
            "schema_version": 1,
            "ready": False,
            "failure_reason": "launch_failed",
            "error_type": type(exc).__name__,
            "next_action": {"action": "check_launch_arguments"},
        }
        print(json.dumps(payload, sort_keys=True))
        return 40

    payload = {"schema_version": 1}
    payload.update(result)
    print(json.dumps(payload, sort_keys=True))
    return 0 if result.get("ready", False) else 10


if __name__ == "__main__":  # pragma: no cover - exercised through ``main``
    sys.exit(main())

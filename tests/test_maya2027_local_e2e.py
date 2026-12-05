"""Opt-in E2E against a local Maya 2027 ``mayapy`` (native MCP era).

CI has no Maya 2026/2027 image, so this suite only runs when an operator
points ``DCC_MCP_MAYA_2027_MAYAPY`` at a real Maya 2027 ``mayapy``.  Each
test launches its **own** ``mayapy`` subprocess (owned by exact PID, always
reaped in ``finally``) with an isolated ``MAYA_APP_DIR`` and registry so it
never touches a user's running Maya, preferences, or gateway.

Run::

    DCC_MCP_MAYA_2027_MAYAPY=/path/to/Maya2027/bin/mayapy \
        pytest tests/test_maya2027_local_e2e.py -m e2e
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import textwrap
from pathlib import Path

import pytest

pytestmark = pytest.mark.e2e

ENV_MAYAPY = "DCC_MCP_MAYA_2027_MAYAPY"
_REPO_SRC = Path(__file__).resolve().parents[1] / "src"
_MARKER = "@@RESULT@@"


def _mayapy() -> str:
    path = os.environ.get(ENV_MAYAPY, "").strip()
    if not path:
        pytest.skip("{0} is not set; local Maya 2027 E2E skipped".format(ENV_MAYAPY))
    if not Path(path).is_file():
        pytest.skip("{0} does not point at a file".format(ENV_MAYAPY))
    return path


def _site_packages() -> str:
    """Site-packages that provide ``dcc_mcp_core`` for the child interpreter."""
    import dcc_mcp_core  # noqa: PLC0415

    return str(Path(dcc_mcp_core.__file__).resolve().parents[1])


def _run_in_mayapy(body: str, result_expr: str = "payload", timeout: float = 240.0) -> dict:
    """Run *body* in an isolated mayapy and return ``result_expr`` as JSON."""
    mayapy = _mayapy()
    code = textwrap.dedent(body).strip() + "\nprint({0!r} + json.dumps({1}))\n".format(_MARKER, result_expr)
    with tempfile.TemporaryDirectory(prefix="dcc-mcp-maya2027-") as scratch:
        scratch_path = Path(scratch)
        for name in ("app", "modules", "registry"):
            (scratch_path / name).mkdir()
        script = scratch_path / "probe.py"
        script.write_text(
            "import json, sys\n"
            "import maya.standalone as _standalone\n"
            "_standalone.initialize(name='python')\n"
            "try:\n" + textwrap.indent(code, "    ") + "\n"
            "finally:\n"
            "    _standalone.uninitialize()\n",
            encoding="utf-8",
        )
        env = dict(os.environ)
        env.update(
            {
                "MAYA_APP_DIR": str(scratch_path / "app"),
                "MAYA_MODULE_PATH": str(scratch_path / "modules"),
                "MAYA_SKIP_USER_SETUP": "1",
                "PYTHONPATH": os.pathsep.join([str(_REPO_SRC), _site_packages()]),
                "DCC_MCP_REGISTRY_DIR": str(scratch_path / "registry"),
                "DCC_MCP_GATEWAY_PORT": "0",
                "DCC_MCP_MAYA_SIDECAR": "0",
                "DCC_MCP_DISABLE_JOB_PERSISTENCE": "1",
                "DCC_MCP_DISABLE_FILE_LOGGING": "1",
                "DCC_MCP_MAYA_NATIVE_MCP_REPORT": "1",
            }
        )
        for name in ("ADSK_MAYA_MCP_LEVEL_BRIDGE", "ADSK_MAYA_MCP_LEVEL_ASSISTANT"):
            env.pop(name, None)
        proc = subprocess.Popen(  # noqa: S603 - trusted local interpreter
            [mayapy, str(script)],
            env=env,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
        )
        try:
            output, _ = proc.communicate(timeout=timeout)
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait()
    text = output.decode("utf-8", errors="replace")
    if proc.returncode != 0:
        raise AssertionError("mayapy exited with {0}:\n{1}".format(proc.returncode, text[-4000:]))
    for line in reversed(text.splitlines()):
        if line.startswith(_MARKER):
            return json.loads(line[len(_MARKER) :])
    raise AssertionError("mayapy produced no result:\n{0}".format(text[-4000:]))


def test_maya_2027_reports_version_and_native_commands():
    result = _run_in_mayapy(
        """
        import maya.cmds as cmds, maya.mel as mel
        payload = {
            "version": cmds.about(version=True),
            "commands": {c: bool(mel.eval("exists " + c)) for c in ("mcpBridge", "initializeMCP", "adpAssistant")},
        }
        """
    )
    assert result["version"].startswith("2027")
    assert result["commands"] == {"mcpBridge": True, "initializeMCP": True, "adpAssistant": True}


def test_native_probe_is_read_only_in_mayapy():
    result = _run_in_mayapy(
        """
        import maya.cmds as cmds
        from dcc_mcp_maya import _native_bridge
        before = cmds.mcpBridge(query=True)
        state = _native_bridge.probe_native_mcp_bridge()
        payload = {
            "before": before,
            "after": cmds.mcpBridge(query=True),
            "enabled_var_exists": bool(cmds.optionVar(exists="mcpBridgeEnabled")),
            "metadata": state.metadata(),
            "supported": state.supported,
        }
        """
    )
    assert result["supported"] is True
    assert result["before"] == result["after"] == 0
    assert result["enabled_var_exists"] is False
    metadata = result["metadata"]
    assert metadata["native_mcp_bridge"] == "stopped"
    assert "native_mcp_bridge_url" not in metadata
    assert metadata["native_mcp_assistant"] in ("enabled", "disabled")
    assert all(key.startswith("native_mcp_") for key in metadata)


def test_bridge_cannot_open_in_mayapy():
    """Documented limitation: the native bridge needs an interactive GUI."""
    result = _run_in_mayapy(
        """
        import maya.cmds as cmds
        try:
            cmds.mcpBridge(open=True)
            error = None
        except RuntimeError as exc:
            error = str(exc)
        payload = {"error": error, "port": cmds.mcpBridge(query=True)}
        """
    )
    assert result["port"] == 0
    assert result["error"] and "mcpBridge" in result["error"]


def test_adapter_server_publishes_version_and_native_contract():
    result = _run_in_mayapy(
        """
        import dcc_mcp_maya
        from dcc_mcp_maya.dispatcher import MayaStandaloneDispatcher
        dcc_mcp_maya.start_server(port=0, gateway_port=0, host_dispatcher=MayaStandaloneDispatcher())
        server = dcc_mcp_maya.server._server_instance
        snapshot = server._snapshot_provider_impl.collect()
        payload = {
            "dcc_version": server._config.dcc_version,
            "instance_metadata": dict(server._config.instance_metadata or {}),
            "snapshot_native": {k: v for k, v in snapshot.items() if k.startswith("native_mcp_")},
        }
        dcc_mcp_maya.stop_server()
        """
    )
    assert result["dcc_version"].startswith("2027")
    assert result["instance_metadata"]["native_mcp_bridge"] == "stopped"
    assert result["snapshot_native"]["native_mcp_bridge"] == "stopped"
    assert result["snapshot_native"]["native_mcp_assistant"] in ("enabled", "disabled")


def test_thread_model_is_safe_under_concurrent_calls():
    """Main-affinity work stays on the UI thread and never starves callers.

    Mirrors a Maya GUI session: one owner thread pumps the dispatcher while
    worker threads submit work, exactly like the idle-event scriptJob.
    """
    result = _run_in_mayapy(
        """
        import os, threading, time
        import maya.cmds as cmds
        import dcc_mcp_maya
        from dcc_mcp_maya import _executor, _native_bridge
        from dcc_mcp_maya.dispatcher import MayaUiDispatcher

        MAIN = threading.main_thread().ident
        dispatcher = MayaUiDispatcher()
        server = dcc_mcp_maya.MayaMcpServer(port=0, gateway_port=0, enable_gateway_failover=False,
                                            host_dispatcher=dispatcher)
        server.register_builtin_actions(minimal=True)
        server.start()
        script_path = os.path.join(os.path.dirname(dcc_mcp_maya.__file__),
                                   "skills", "maya-scene", "scripts", "get_session_info.py")

        def pump(workers, timeout=120):
            deadline = time.time() + timeout
            while any(w.is_alive() for w in workers):
                dispatcher.drain_queue(8)
                if time.time() > deadline:
                    raise TimeoutError("workers stalled")
                time.sleep(0.0005)

        seen = []
        original = _executor._run_main_affinity_skill_script
        def checked(path, params):
            seen.append(threading.current_thread().ident)
            return original(path, params)
        _executor._run_main_affinity_skill_script = checked
        try:
            outcomes = []
            workers = []
            for _ in range(6):
                worker = threading.Thread(
                    target=lambda: outcomes.append(
                        _executor.execute_in_process(server, script_path, {}, "e2e_session")),
                    daemon=True)
                workers.append(worker)
                worker.start()
                pump([worker], 60)
        finally:
            _executor._run_main_affinity_skill_script = original

        # A long main-affinity job must not stop affinity=any work.
        started = threading.Event()
        release = threading.Event()
        finished = threading.Event()
        def slow_job():
            started.set()
            release.wait(30)
            finished.set()
            return {"success": True}
        job = threading.Thread(
            target=lambda: dispatcher.submit_callable(request_id="slow", task=slow_job,
                                                      affinity="main", timeout_ms=60000),
            daemon=True)
        any_thread = {}
        events = []
        def any_job():
            any_thread["id"] = threading.current_thread().ident
            any_thread["slow_active"] = started.is_set() and not release.is_set()
            # The decisive signal: did the UI thread still own slow_job?
            any_thread["ran_while_slow_unfinished"] = not finished.is_set()
            events.append("any_done")
            return {"success": True}
        holder = {}
        def submit_any():
            started.wait(30)
            holder["r"] = dispatcher.submit_callable(request_id="any", task=any_job,
                                                      affinity="any", timeout_ms=20000)
        # Start the any-affinity caller *before* the main thread blocks inside
        # slow_job, so the measured completion happens while main is busy.
        caller = threading.Thread(target=submit_any, daemon=True)
        caller.start()
        job.start()
        # One drain runs slow_job on the main thread and blocks *inside* it
        # until the any-affinity caller (already waiting on `started`) has
        # finished and released it. This mirrors a busy Maya UI thread.
        def release_after_any():
            caller.join(20)
            release.set()
        releaser = threading.Thread(target=release_after_any, daemon=True)
        releaser.start()
        started_at = time.time()
        while not finished.is_set():
            dispatcher.drain_queue(8)
            time.sleep(0.0005)
            if time.time() - started_at > 30:
                break
        any_latency = time.time() - started_at
        any_done_before_release = "any_done" in events
        any_while_busy = any_thread.get("slow_active") is True
        ran_while_slow_unfinished = any_thread.get("ran_while_slow_unfinished") is True
        release.set(); pump([job, releaser], 30)

        # Concurrent main-affinity fan-in: every call must land on the UI thread.
        storm_seen = []
        def checked_storm(path, params):
            storm_seen.append(threading.current_thread().ident)
            return original(path, params)
        _executor._run_main_affinity_skill_script = checked_storm
        storm_results = []
        try:
            workers = [threading.Thread(
                target=lambda i=i: storm_results.append(
                    _executor.execute_in_process(server, script_path, {}, "storm_%d" % i)),
                daemon=True) for i in range(12)]
            for w in workers:
                w.start()
            pump(workers, 180)
        finally:
            _executor._run_main_affinity_skill_script = original

        probe_start = time.perf_counter()
        state = _native_bridge.probe_native_mcp_bridge()
        probe_ms = (time.perf_counter() - probe_start) * 1000
        payload = {
            "all_on_main": all(t == MAIN for t in seen) and len(seen) == 6,
            "all_success": all(o.get("success") for o in outcomes),
            "any_ran_off_main": any_thread.get("id") not in (None, MAIN),
            "any_completed_while_main_busy": bool(holder.get("r", {}).get("success")),
            "any_completed_while_slow_job_active": any_while_busy,
            "any_completed_before_release": any_done_before_release,
            "any_ran_while_slow_unfinished": ran_while_slow_unfinished,
            "any_latency_s": round(any_latency, 3),
            "storm_all_on_main": all(t == MAIN for t in storm_seen) and len(storm_seen) == 12,
            "storm_all_success": all(r.get("success") for r in storm_results),
            "probe_ms": round(probe_ms, 2),
            "probe_bridge": state.bridge,
        }
        server.stop()
        """
    )
    assert result["all_on_main"] is True, result
    assert result["all_success"] is True, result
    assert result["any_ran_off_main"] is True, result
    assert result["any_completed_while_main_busy"] is True, result
    assert result["any_completed_while_slow_job_active"] is True, result
    assert result["any_completed_before_release"] is True, result
    assert result["any_ran_while_slow_unfinished"] is True, result
    assert result["any_latency_s"] < 1.0, result
    assert result["storm_all_on_main"] is True, result
    assert result["storm_all_success"] is True, result
    assert result["probe_bridge"] == "stopped", result
    assert result["probe_ms"] < 50.0, result


if __name__ == "__main__":  # pragma: no cover
    sys.exit(pytest.main([__file__, "-m", "e2e", "-v"]))

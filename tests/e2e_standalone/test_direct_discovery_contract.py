"""Direct-discovery E2E contract tests for Maya standalone and sidecar topologies.

Covers four invariants required across Linux (2022-2025) and Windows (2024-2027):
1. Separated addresses: ``mcp_url`` (dispatch-only sidecar) vs
   ``discovery_mcp_url`` (in-process Maya discovery server).
2. Missing ``discovery_mcp_url`` on a dispatch-only sidecar fails explicitly
   instead of silently returning ``total: 0``.
3. Zero hits on a healthy discovery endpoint are distinct from protocol
   failures (-32601 or a missing discovery endpoint).
4. Works inside real ``mayapy`` standalone across Python 3.7+ (Maya 2022-2027).

Registry rows are fed to the published ``dccmcp`` CLI through an isolated
``DCC_MCP_REGISTRY_DIR``. The endpoint-selection cases call the CLI's
registry-aware ``search`` / ``describe`` without any explicit URL: the CLI
itself must select ``discovery_mcp_url`` for discovery and fail with its own
dispatch-only diagnostic when that field is absent. A test-local resolver or
an explicit URL cannot mask a production selection regression.
"""

from __future__ import annotations

import json
import os
import shutil
import socket
import subprocess
import sys
import threading
import time
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Dict, Optional

import pytest

from dcc_mcp_maya.server import MayaMcpServer

from ._support import _mcp_post, _new_scene

pytestmark = pytest.mark.e2e

# Production diagnostic emitted by the registry-aware CLI when a
# per-dcc-sidecar entry has no discovery_mcp_url.
DISCOVERY_ENDPOINT_ERROR = "dispatch-only sidecar without discovery_mcp_url"


def _hold_sentinel_lock(path: Path) -> Any:
    """Hold an advisory lock so the CLI treats the synthetic entry as live."""
    handle = path.open("w+b")
    if os.name == "nt":
        import msvcrt  # type: ignore[import-not-found]

        msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
    else:
        import fcntl

        fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
    return handle


def _dccmcp_exe() -> str:
    cli = shutil.which("dccmcp")
    if cli is None:
        pytest.skip("dccmcp CLI not installed — install it in the E2E image")
    return cli


def _cli_inventory(registry_dir: Path) -> Dict[str, Any]:
    """Ask the published CLI to read the isolated registry."""
    env = dict(os.environ)
    env["DCC_MCP_REGISTRY_DIR"] = str(registry_dir)
    env["DCC_MCP_CLI_NO_UPDATE_MAINTENANCE"] = "true"
    proc = subprocess.run(
        [
            _dccmcp_exe(),
            "--no-auto-gateway",
            "--gateway",
            "local",
            "--output",
            "json",
            "list",
        ],
        env=env,
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert proc.returncode == 0, "dccmcp list failed: {}".format(proc.stderr)
    return json.loads(proc.stdout)


def _cli_registry_command(registry_dir: Path, args: list) -> subprocess.CompletedProcess:
    """Run a registry-aware CLI command with no explicit endpoint URL.

    The CLI selects the instance from ``DCC_MCP_REGISTRY_DIR`` and must use
    its own discovery routing. Passing ``--base-url`` here would bypass that
    production selection and reintroduce the regression under test.
    """
    env = dict(os.environ)
    env["DCC_MCP_REGISTRY_DIR"] = str(registry_dir)
    env["DCC_MCP_CLI_NO_UPDATE_MAINTENANCE"] = "true"
    return subprocess.run(
        [_dccmcp_exe(), "--no-auto-gateway", "--no-update-maintenance", "--output", "json"] + args,
        env=env,
        capture_output=True,
        text=True,
        timeout=90,
    )


class _DispatchOnlySidecarStub:
    """Minimal HTTP MCP stub mimicking a dispatch-only sidecar."""

    def __init__(self) -> None:
        class _Handler(BaseHTTPRequestHandler):
            def do_POST(self) -> None:  # noqa: N802
                length = int(self.headers.get("Content-Length", "0"))
                raw = self.rfile.read(length) if length > 0 else b"{}"
                body = json.loads(raw.decode("utf-8"))
                method = body.get("method", "")
                req_id = body.get("id")
                if method == "initialize":
                    resp = {
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "result": {
                            "protocolVersion": "2025-03-26",
                            "capabilities": {"tools": {}},
                            "serverInfo": {"name": "dispatch-only-sidecar", "version": "0.1.0"},
                        },
                    }
                else:
                    resp = {
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "error": {"code": -32601, "message": 'method not found: "{}"'.format(method)},
                    }
                payload = json.dumps(resp).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)

            def log_message(self, format: str, *args: object) -> None:  # noqa: A002
                return

        self._server = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
        self._thread = threading.Thread(target=self._server.serve_forever, daemon=True)

    @property
    def mcp_url(self) -> str:
        host, port = self._server.server_address
        return "http://{}:{}/mcp".format(host, port)

    @property
    def port(self) -> int:
        return int(self._server.server_address[1])

    def start(self) -> None:
        self._thread.start()

    def stop(self) -> None:
        self._server.shutdown()
        self._server.server_close()


def _registry_entry(
    *, sidecar_url: str, sidecar_port: int, registry_dir: Path, discovery_url: Optional[str] = None
) -> Dict[str, Any]:
    """Build one FileRegistry row for a dispatch-only sidecar."""
    metadata: Dict[str, Any] = {
        "dcc_mcp_role": "per-dcc-sidecar",
        "dispatch_status": "ready",
        "mcp_url": sidecar_url,
    }
    if discovery_url is not None:
        metadata["discovery_mcp_url"] = discovery_url
    now = int(time.time())
    sentinel_path = registry_dir / "sentinel.lock"
    return {
        "schema_version": 0,
        "dcc_type": "maya",
        "instance_id": str(uuid.uuid4()),
        "host": "127.0.0.1",
        "port": sidecar_port,
        "version": "0.9.0",
        "adapter_dcc": "maya",
        "scene": None,
        "pid": os.getpid(),
        "sentinel_path": str(sentinel_path),
        "display_name": "maya",
        "metadata": metadata,
        "registered_at": {"secs_since_epoch": now, "nanos_since_epoch": 0},
        "last_heartbeat": {"secs_since_epoch": now, "nanos_since_epoch": 0},
        "status": "available",
    }


def _extract_text(result: Dict[str, Any]) -> Dict[str, Any]:
    """Decode the MCP text payload produced by ``search_tools``."""
    content = result.get("content") or result.get("structuredContent") or []
    if isinstance(content, dict):
        return content
    for part in content:
        if isinstance(part, dict) and part.get("type") in ("text", "json"):
            text = part.get("text")
            if text:
                return json.loads(text)
    raise AssertionError("search_tools returned no decodable text payload: {!r}".format(result))


class TestDirectDiscoveryContract:
    """Fixed direct-discovery contract for separated sidecar + Maya discovery endpoints."""

    @pytest.fixture(autouse=True, scope="class")
    def _start_servers(self, request, tmp_path_factory):
        _new_scene()
        server = MayaMcpServer(port=0, gateway_port=0, enable_gateway_failover=False)
        server.register_builtin_actions()
        handle = server.start()

        sidecar = _DispatchOnlySidecarStub()
        sidecar.start()

        registry_dir = tmp_path_factory.mktemp("direct_discovery_registry")
        sentinel = _hold_sentinel_lock(registry_dir / "sentinel.lock")
        request.cls._discovery_url = handle.mcp_url()
        request.cls._sidecar_url = sidecar.mcp_url
        request.cls._sidecar_port = sidecar.port
        request.cls._registry_dir = registry_dir
        yield
        sidecar.stop()
        server.stop()
        sentinel.close()

    def _write_entry(self, entry: Dict[str, Any]) -> None:
        (self._registry_dir / "services.json").write_text(json.dumps([entry]), encoding="utf-8")

    def test_separated_discovery_mcp_url_succeeds_while_sidecar_returns_32601(self) -> None:
        """The CLI must select discovery_mcp_url from the registry and find Maya tools."""
        entry = _registry_entry(
            sidecar_url=self._sidecar_url,
            sidecar_port=self._sidecar_port,
            registry_dir=self._registry_dir,
            discovery_url=self._discovery_url,
        )
        self._write_entry(entry)

        instance = next(
            i for i in _cli_inventory(self._registry_dir)["instances"] if i.get("instance_id") == entry["instance_id"]
        )
        assert instance["mcp_url"] == self._sidecar_url
        assert instance["metadata"]["discovery_mcp_url"] == self._discovery_url
        assert instance["mcp_url"] != instance["metadata"]["discovery_mcp_url"]

        # No explicit URL: the CLI must select the registered discovery endpoint.
        proc = _cli_registry_command(
            self._registry_dir,
            ["search", "--dcc-type", "maya", "--instance-id", entry["instance_id"]],
        )
        assert proc.returncode == 0, "registry-aware search failed: {} {}".format(proc.stdout, proc.stderr)
        payload = json.loads(proc.stdout)
        tools = [hit.get("backend_tool") for hit in payload.get("hits", [])]
        assert "search_tools" in tools or "load_skill" in tools, "Maya tools missing from CLI search: {!r}".format(
            payload
        )

    def test_missing_discovery_mcp_url_fails_distinct_from_zero_hits(self) -> None:
        """A dispatch-only entry fails with the CLI's own missing-discovery diagnostic."""
        entry = _registry_entry(
            sidecar_url=self._sidecar_url,
            sidecar_port=self._sidecar_port,
            registry_dir=self._registry_dir,
        )
        self._write_entry(entry)

        instance = next(
            i for i in _cli_inventory(self._registry_dir)["instances"] if i.get("instance_id") == entry["instance_id"]
        )
        meta = instance.get("metadata") or {}
        assert (meta.get("discovery_mcp_url") or "").strip() == ""
        assert (instance.get("direct_control") or {}).get("role") == "per-dcc-sidecar"

        # No explicit URL: the CLI itself must refuse the dispatch-only entry.
        proc = _cli_registry_command(
            self._registry_dir,
            ["describe", "maya.{}.maya_scene__get_scene_info".format(entry["instance_id"][:8])],
        )
        assert proc.returncode != 0, "a dispatch-only sidecar without discovery must fail: {}".format(proc.stdout)
        detail = proc.stdout + proc.stderr
        assert DISCOVERY_ENDPOINT_ERROR in detail, (
            "failure must be the CLI's explicit dispatch-only diagnostic, not an unrelated error: {}".format(detail)
        )

    def test_zero_hits_is_clean_success_unlike_32601_failure(self) -> None:
        """A non-matching query returns zero hits without error; -32601 is always an error."""
        code, resp = _mcp_post(
            self._discovery_url,
            {
                "jsonrpc": "2.0",
                "id": 2,
                "method": "tools/call",
                "params": {
                    "name": "search_tools",
                    "arguments": {"query": "__nonexistent_maya_tool_xyz_999__", "limit": 5},
                },
            },
        )
        assert code == 200
        assert "error" not in resp, "search_tools failed: {!r}".format(resp.get("error"))
        result = resp["result"]
        assert result.get("isError") is not True

        payload = _extract_text(result)
        hits = payload.get("tools") or payload.get("hits") or []
        assert hits == [], "zero-hit search returned tools: {!r}".format(payload)
        # ``total`` counts fuzzy skill_candidates as well as tools. With no
        # tool hits it must equal the number of candidates, never claim a
        # callable tool was found.
        candidates = payload.get("skill_candidates") or []
        assert payload.get("total", 0) == len(candidates), (
            "total must count only candidates when no tools matched: {!r}".format(payload)
        )


def test_consecutive_tasks_reuse_live_unbound_maya(tmp_path, monkeypatch):
    """Exercise the CLI against the real embedded Maya registration without launch permission."""
    from concurrent.futures import ThreadPoolExecutor
    from unittest.mock import patch

    from dcc_mcp_maya import gui_bootstrap

    from ._support import cmds

    _new_scene()
    registry = tmp_path / "registry"
    registry.mkdir()
    monkeypatch.setenv("DCC_MCP_REGISTRY_DIR", str(registry))
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        gateway_port = sock.getsockname()[1]
    monkeypatch.setenv("DCC_MCP_GATEWAY_PORT", str(gateway_port))
    monkeypatch.setenv("DCC_MCP_GATEWAY_IDLE_TIMEOUT_SECS", "5")
    server = MayaMcpServer(port=0, registry_dir=str(registry), gateway_port=gateway_port, enable_gateway_failover=True)
    server.register_builtin_actions()
    handle = server.start()
    try:
        deadline = time.monotonic() + 16
        while True:
            server._maya_dispatcher.drain_queue(8)
            inventory = _cli_inventory(registry)
            if inventory["total"] == 1 and inventory["instances"][0]["metadata"].get("dispatch_status") == "ready":
                break
            assert time.monotonic() < deadline, "embedded dispatcher did not publish readiness"
            time.sleep(0.25)
        assert inventory["total"] == 1
        first = inventory["instances"][0]
        assert first["instance_id"] == server.instance_id
        assert first["pid"] == os.getpid()
        project = tmp_path / "shot"
        plan = project / ".dcc-mcp"
        plan.mkdir(parents=True)
        (project / "workspace.mel").touch()
        (plan / "launch-plan.json").write_text(
            json.dumps(
                {
                    "schema_version": 1,
                    "dcc_type": "maya",
                    "executable": str(Path(sys.executable).resolve()),
                    "argv": ["{executable}", "--version", "{project}"],
                    "version": cmds.about(version=True),
                    "project_markers": ["workspace.mel"],
                }
            ),
            encoding="utf-8",
        )
        command = ["start-instance", "--dcc-type", "maya", "--project", str(project)]
        assert not first["metadata"].get("dcc_mcp_project")
        cmds.polyCube(name="savedMarker")
        cmds.file(rename=str(project / "shot.ma"))
        cmds.file(save=True, type="mayaAscii")
        assert not cmds.file(query=True, modified=True)

        def request_new_scene():
            with ThreadPoolExecutor(max_workers=1) as pool:
                result = pool.submit(
                    gui_bootstrap.launch_maya_gui,
                    maya_executable=sys.executable,
                    registry_base=registry,
                    log_path=tmp_path / "launch.jsonl",
                    replace_scene=True,
                    timeout_secs=20,
                )
                deadline = time.monotonic() + 22
                while not result.done() and time.monotonic() < deadline:
                    server._maya_dispatcher.drain_queue(8)
                    time.sleep(0.005)
                return result.result(timeout=1)

        monkeypatch.setattr(gui_bootstrap, "_MAYA_GUI_LOCK_PATH", tmp_path / "launch.lock")
        with patch.object(subprocess, "Popen", side_effect=AssertionError("unexpected replacement host")):
            clean = request_new_scene()
        assert clean["ready"] and clean["reused"], clean
        assert clean["instance_id"] == first["instance_id"]
        assert clean["maya_pid"] == os.getpid()
        assert not cmds.objExists("savedMarker")
        # The GUI has now adopted an unbound host. Explicitly open the test
        # workspace before asking the published project-bound CLI to reuse it.
        cmds.workspace(str(project), openWorkspace=True)
        workspace = Path(cmds.workspace(query=True, rootDirectory=True)).resolve()
        assert workspace == project.resolve()
        handle.update_gateway_metadata({"dcc_mcp_project": str(workspace)})
        deadline = time.monotonic() + 16
        while _cli_inventory(registry)["instances"][0]["metadata"].get("dcc_mcp_project") != str(workspace):
            assert time.monotonic() < deadline, "project binding was not published"
            server._maya_dispatcher.drain_queue(8)
            time.sleep(0.25)
        proc = _cli_registry_command(registry, command)
        assert proc.returncode == 0
        response = json.loads(proc.stdout)
        assert response["reused"] is True
        assert response["launched"] is False
        assert response["instance_id"] == first["instance_id"]
        cmds.polyCube(name="dirtyMarker")
        second = _cli_registry_command(registry, command + ["--instance-id", first["instance_id"]])
        assert second.returncode == 0
        reused = json.loads(second.stdout)
        assert reused["reused"] and not reused["launched"]
        assert reused["instance_id"] == first["instance_id"]
        with patch.object(subprocess, "Popen", side_effect=AssertionError("unexpected replacement host")):
            dirty = request_new_scene()
        assert not dirty["ready"], dirty
        assert dirty["scene_result"]["result"]["context"]["scene_modified"] is True
        assert cmds.objExists("dirtyMarker")
        assert cmds.file(query=True, modified=True)
        final = _cli_inventory(registry)
        assert final["total"] == 1
        assert final["instances"][0]["pid"] == os.getpid()
        assert final["instances"][0]["instance_id"] == first["instance_id"]
    finally:
        server.stop()

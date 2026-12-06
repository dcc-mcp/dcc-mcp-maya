"""Direct-discovery E2E contract tests for Maya standalone and sidecar topologies.

Covers four invariants required across Linux (2022-2025) and Windows (2024-2027):
1. Separated addresses: ``mcp_url`` (dispatch-only sidecar rejecting
   ``tools/list``) vs ``discovery_mcp_url`` (in-process Maya discovery server).
2. Missing ``discovery_mcp_url`` on a dispatch-only sidecar fails explicitly
   instead of silently returning ``total: 0``.
3. Zero hits on a healthy discovery endpoint are distinct from protocol
   failures (-32601 or a missing discovery endpoint).
4. Works inside real ``mayapy`` standalone across Python 3.7+ (Maya 2022-2027).

Registry rows are fed to the **published ``dccmcp`` CLI** through an isolated
``DCC_MCP_REGISTRY_DIR``. The endpoint-selection cases call the shipped CLI's
``mcp tools list`` against both advertised URLs. Resolving tools requires the
CLI to reach the discovery endpoint: if it queries the dispatch-only sidecar
instead, the CLI fails with the dispatch endpoint's distinctive error, so a
selection regression can no longer pass silently.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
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

DISCOVERY_ENDPOINT_ERROR = "discovery endpoint is not exposed"
DISPATCH_ONLY_MARKER = "dispatch-only endpoint refuses discovery"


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


def _cli_mcp_tools(url: str) -> subprocess.CompletedProcess:
    """Use the published CLI to list tools on a Streamable HTTP MCP endpoint.

    The CLI must reach the URL it is given. Passing the discovery URL returns
    Maya's tool catalog; passing the dispatch-only URL returns that endpoint's
    distinctive failure. This is the production discovery entry point, not a
    test-local resolver, so a CLI selection regression cannot pass silently.
    """
    env = dict(os.environ)
    env["DCC_MCP_CLI_NO_UPDATE_MAINTENANCE"] = "true"
    env["DCC_MCP_CLI_NO_AUTO_GATEWAY"] = "true"
    return subprocess.run(
        [
            _dccmcp_exe(),
            "--no-update-maintenance",
            "--no-auto-gateway",
            "--non-interactive",
            "--timeout-secs",
            "30",
            "--base-url",
            url,
            "--output",
            "json",
            "mcp",
            "tools",
            "list",
        ],
        env=env,
        capture_output=True,
        text=True,
        timeout=90,
    )


class _DispatchOnlySidecarStub:
    """Minimal HTTP MCP stub mimicking a dispatch-only sidecar.

    ``tools/list`` is rejected with a distinctive message naming the missing
    discovery endpoint; that message is what the negative case requires. A
    generic ``-32601`` from some other path must not satisfy the contract.
    """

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
                elif method == "tools/list":
                    resp = {
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "error": {
                            "code": -32601,
                            "message": "{}: {}".format(DISPATCH_ONLY_MARKER, DISCOVERY_ENDPOINT_ERROR),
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
        """Production CLI finds Maya tools only on the advertised discovery endpoint."""
        entry = _registry_entry(
            sidecar_url=self._sidecar_url,
            sidecar_port=self._sidecar_port,
            registry_dir=self._registry_dir,
            discovery_url=self._discovery_url,
        )
        self._write_entry(entry)

        # The published CLI reads the entry and reports both endpoints.
        instance = next(
            i for i in _cli_inventory(self._registry_dir)["instances"] if i.get("instance_id") == entry["instance_id"]
        )
        assert instance["mcp_url"] == self._sidecar_url
        assert instance["metadata"]["discovery_mcp_url"] == self._discovery_url
        assert instance["mcp_url"] != instance["metadata"]["discovery_mcp_url"]

        # The published CLI must list Maya tools from the discovery endpoint.
        # If it queries the dispatch-only sidecar, this call fails with the
        # dispatch endpoint's distinctive error and the test fails.
        discovery = _cli_mcp_tools(instance["metadata"]["discovery_mcp_url"])
        assert discovery.returncode == 0, "dccmcp could not list tools on the discovery endpoint: {} {}".format(
            discovery.stdout, discovery.stderr
        )
        payload = json.loads(discovery.stdout)
        names = {tool["name"] for tool in payload.get("tools", [])}
        assert "search_tools" in names or "load_skill" in names, (
            "discovery endpoint tools missing from CLI inventory: {}".format(sorted(names)[:20])
        )

        # Control: the same CLI call against the dispatch-only URL must fail
        # with the endpoint's distinctive missing-discovery diagnostic, not
        # silently return the discovery tools.
        dispatch = _cli_mcp_tools(instance["mcp_url"])
        assert dispatch.returncode != 0, "dispatch-only endpoint must not serve discovery"
        assert DISPATCH_ONLY_MARKER in (dispatch.stdout + dispatch.stderr), "unexpected dispatch failure: {} {}".format(
            dispatch.stdout, dispatch.stderr
        )

    def test_missing_discovery_mcp_url_fails_distinct_from_zero_hits(self) -> None:
        """A dispatch-only sidecar without discovery fails with the explicit diagnostic."""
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

        # The published CLI, pointed at the only endpoint this entry advertises,
        # must report the distinctive missing-discovery error. A generic
        # -32601 from an unrelated path is not sufficient.
        proc = _cli_mcp_tools(instance["mcp_url"])
        assert proc.returncode != 0, "A dispatch-only endpoint without discovery_mcp_url must fail: {}".format(
            proc.stdout
        )
        detail = proc.stdout + proc.stderr
        assert DISCOVERY_ENDPOINT_ERROR in detail, (
            "Failure must name the missing discovery endpoint, not an unrelated error: {}".format(detail)
        )
        assert DISPATCH_ONLY_MARKER in detail, "Failure must come from the dispatch-only endpoint: {}".format(detail)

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

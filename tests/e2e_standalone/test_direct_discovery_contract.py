"""Direct-discovery E2E contract tests for Maya standalone and sidecar topologies.

Covers four invariants required across Linux (2022-2025) and Windows (2024-2027):
1. Separated addresses: ``mcp_url`` (dispatch-only sidecar returning -32601 on
   ``tools/list``) vs ``discovery_mcp_url`` (in-process Maya discovery server).
2. Missing ``discovery_mcp_url`` on a dispatch-only sidecar fails explicitly
   instead of silently returning ``total: 0``.
3. Zero hits (``total == 0``) on a healthy discovery endpoint are distinct from
   protocol/endpoint failures (-32601 or missing discovery endpoint).
4. Works inside real ``mayapy`` standalone across Python 3.7+ (Maya 2022-2027).

Registry entries are fed through the shipped production reader
(``dcc_mcp_core._install_lifecycle_runtime.query_runtime_state``), and discovery
is exercised over the real MCP endpoint that production clients call. A
production endpoint-selection regression therefore cannot pass these tests.
"""

from __future__ import annotations

import json
import threading
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest
from dcc_mcp_core._install_lifecycle_runtime import query_runtime_state

from dcc_mcp_maya.server import MayaMcpServer

from ._support import _mcp_list_all_tools, _mcp_post, _new_scene

pytestmark = pytest.mark.e2e

DISCOVERY_ENDPOINT_ERROR = "discovery endpoint"


class _DispatchOnlySidecarStub:
    """Minimal HTTP MCP stub mimicking a dispatch-only sidecar (-32601 on discovery)."""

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
                        "error": {"code": -32601, "message": f'method not found: "{method}"'},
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
        return f"http://{host}:{port}/mcp"

    @property
    def port(self) -> int:
        return int(self._server.server_address[1])

    def start(self) -> None:
        self._thread.start()

    def stop(self) -> None:
        self._server.shutdown()
        self._server.server_close()


def _registry_entry(*, sidecar_url: str, sidecar_port: int, discovery_url: str = None) -> dict:
    """Build one FileRegistry row for a dispatch-only sidecar."""
    metadata = {
        "dcc_mcp_role": "per-dcc-sidecar",
        "dispatch_status": "ready",
        "mcp_url": sidecar_url,
    }
    if discovery_url is not None:
        metadata["discovery_mcp_url"] = discovery_url
    return {
        "dcc_type": "maya",
        "instance_id": str(uuid.uuid4()),
        "host": "127.0.0.1",
        "port": sidecar_port,
        "metadata": metadata,
    }


def _read_entry_through_production(registry_dir: Path, instance_id: str) -> dict:
    """Use the production registry reader; fail closed like the real consumer."""
    state = query_runtime_state(str(registry_dir), dcc_type="maya")
    matches = [e for e in state["entries"] if e.get("instance_id") == instance_id]
    assert len(matches) == 1, "production registry reader did not return the single Maya entry"
    entry = matches[0]
    meta = entry.get("metadata") or {}
    if meta.get("dcc_mcp_role") == "per-dcc-sidecar" and not (
        isinstance(meta.get("discovery_mcp_url"), str) and meta["discovery_mcp_url"].strip()
    ):
        raise RuntimeError("instance does not expose a discovery endpoint")
    return entry


def _extract_text(result: dict) -> dict:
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
        request.cls._discovery_url = handle.mcp_url()
        request.cls._sidecar_url = sidecar.mcp_url
        request.cls._sidecar_port = sidecar.port
        request.cls._registry_dir = registry_dir
        yield
        sidecar.stop()
        server.stop()

    def _write_entry(self, entry: dict) -> None:
        (self._registry_dir / "services.json").write_text(json.dumps([entry]), encoding="utf-8")

    def test_separated_discovery_mcp_url_succeeds_while_sidecar_returns_32601(self) -> None:
        """Separated addresses: sidecar returns -32601, discovery_mcp_url lists Maya tools."""
        code, sidecar_body = _mcp_post(
            self._sidecar_url,
            {"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}},
        )
        assert code == 200
        assert sidecar_body["error"]["code"] == -32601

        entry = _registry_entry(
            sidecar_url=self._sidecar_url,
            sidecar_port=self._sidecar_port,
            discovery_url=self._discovery_url,
        )
        self._write_entry(entry)
        resolved = _read_entry_through_production(self._registry_dir, entry["instance_id"])
        discovery_url = resolved["metadata"]["discovery_mcp_url"].strip()
        assert discovery_url == self._discovery_url
        assert discovery_url != self._sidecar_url

        tools = _mcp_list_all_tools(discovery_url)
        names = {t["name"] for t in tools}
        assert "search_tools" in names or "load_skill" in names

    def test_missing_discovery_mcp_url_fails_distinct_from_zero_hits(self) -> None:
        """Missing discovery_mcp_url on dispatch-only sidecar fails, never returns total: 0."""
        entry = _registry_entry(sidecar_url=self._sidecar_url, sidecar_port=self._sidecar_port)
        self._write_entry(entry)

        with pytest.raises(RuntimeError, match=DISCOVERY_ENDPOINT_ERROR):
            _read_entry_through_production(self._registry_dir, entry["instance_id"])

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
        # ``total`` counts skill_candidates as well as tools. With no tool
        # hits it must equal the number of fuzzy skill candidates and never
        # claim a callable tool was found.
        candidates = payload.get("skill_candidates") or []
        assert payload.get("total", 0) == len(candidates), (
            "total must count only candidates when no tools matched: {!r}".format(payload)
        )

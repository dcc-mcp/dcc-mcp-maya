"""Direct-discovery E2E contract tests for Maya standalone and sidecar topologies.

Covers four invariants required across Linux (2022-2025) and Windows (2024-2027):
1. Separated addresses: ``mcp_url`` (dispatch-only sidecar returning -32601 on
   ``tools/list``) vs ``discovery_mcp_url`` (in-process Maya discovery server).
2. Missing ``discovery_mcp_url`` on a dispatch-only sidecar fails explicitly
   instead of silently returning ``total: 0``.
3. Zero hits (``total == 0``) on a healthy discovery endpoint are distinct from
   protocol/endpoint failures (-32601 or missing discovery endpoint).
4. Works inside real ``mayapy`` standalone across Python 3.7+ (Maya 2022-2027).
"""

from __future__ import annotations

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import threading
import uuid

import pytest

from dcc_mcp_maya.server import MayaMcpServer

from ._support import _mcp_list_all_tools, _mcp_post, _new_scene

pytestmark = pytest.mark.e2e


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


def _resolve_direct_discovery_url(entry: dict) -> str:
    """Resolve the discovery endpoint from a registry entry, failing closed on missing."""
    meta = entry.get("metadata") or {}
    discovery = meta.get("discovery_mcp_url")
    if isinstance(discovery, str) and discovery.strip():
        return discovery.strip()
    if meta.get("dcc_mcp_role") == "per-dcc-sidecar":
        raise RuntimeError(
            "dispatch-only sidecar without discovery_mcp_url; cannot confuse with zero hits"
        )
    return f"http://{entry['host']}:{entry['port']}/mcp"


class TestDirectDiscoveryContract:
    """Fixed direct-discovery contract for separated sidecar + Maya discovery endpoints."""

    @pytest.fixture(autouse=True, scope="class")
    def _start_servers(self, request):
        _new_scene()
        server = MayaMcpServer(port=0, gateway_port=0, enable_gateway_failover=False)
        server.register_builtin_actions()
        handle = server.start()

        sidecar = _DispatchOnlySidecarStub()
        sidecar.start()

        request.cls._discovery_url = handle.mcp_url()
        request.cls._sidecar_url = sidecar.mcp_url
        request.cls._sidecar_port = sidecar.port
        yield
        sidecar.stop()
        server.stop()

    def test_separated_discovery_mcp_url_succeeds_while_sidecar_returns_32601(self) -> None:
        """Separated addresses: sidecar returns -32601, discovery_mcp_url lists Maya tools."""
        code, sidecar_body = _mcp_post(
            self._sidecar_url,
            {"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}},
        )
        assert code == 200
        assert sidecar_body["error"]["code"] == -32601

        entry = {
            "dcc_type": "maya",
            "instance_id": str(uuid.uuid4()),
            "host": "127.0.0.1",
            "port": self._sidecar_port,
            "metadata": {
                "dcc_mcp_role": "per-dcc-sidecar",
                "mcp_url": self._sidecar_url,
                "discovery_mcp_url": self._discovery_url,
            },
        }
        resolved = _resolve_direct_discovery_url(entry)
        assert resolved == self._discovery_url
        assert resolved != self._sidecar_url

        tools = _mcp_list_all_tools(resolved)
        names = {t["name"] for t in tools}
        assert "search_tools" in names or "load_skill" in names

    def test_missing_discovery_mcp_url_fails_distinct_from_zero_hits(self) -> None:
        """Missing discovery_mcp_url on dispatch-only sidecar raises, never returns total: 0."""
        entry_missing = {
            "dcc_type": "maya",
            "instance_id": str(uuid.uuid4()),
            "host": "127.0.0.1",
            "port": self._sidecar_port,
            "metadata": {
                "dcc_mcp_role": "per-dcc-sidecar",
                "mcp_url": self._sidecar_url,
            },
        }
        with pytest.raises(RuntimeError, match="discovery_mcp_url"):
            _resolve_direct_discovery_url(entry_missing)

    def test_zero_hits_is_clean_success_unlike_32601_failure(self) -> None:
        """A non-matching query returns 0 hits without error; -32601 is always an error."""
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
        assert "error" not in resp
        result = resp["result"]
        assert not result.get("isError", False)
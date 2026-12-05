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


if __name__ == "__main__":  # pragma: no cover
    sys.exit(pytest.main([__file__, "-m", "e2e", "-v"]))

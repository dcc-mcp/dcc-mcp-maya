"""Unit tests for sidecar subprocess supervision."""

from __future__ import annotations

import sys
from pathlib import Path
from uuid import UUID

import pytest

from dcc_mcp_maya.sidecar import _supervisor
from dcc_mcp_maya.sidecar._supervisor import start_sidecar


class _FakeProc:
    pid = 2468

    def poll(self):
        return None


def _flag_value(cmd, flag):
    index = cmd.index(flag)
    return cmd[index + 1]


@pytest.fixture(autouse=True)
def _fake_core_sidecar_command(monkeypatch):
    def fake_build_sidecar_command(**kwargs):
        registry_dir = Path(kwargs.get("registry_dir") or Path.cwd() / ".test-registry").resolve()
        instance_id = kwargs.get("instance_id")
        normalized_instance_id = None
        if instance_id:
            try:
                normalized_instance_id = str(UUID(str(instance_id)))
            except ValueError:
                normalized_instance_id = None
        gateway_port = str(kwargs.get("gateway_port") if kwargs.get("gateway_port") is not None else 9765)
        command = [
            str(kwargs["server_bin"]),
            "sidecar",
            "--dcc",
            kwargs["dcc_type"],
            "--host-rpc",
            kwargs["host_rpc"],
            "--watch-pid",
            str(kwargs["watch_pid"]),
            "--registry-dir",
            str(registry_dir),
            "--gateway-port",
            gateway_port,
        ]
        for flag, key in (
            ("--instance-id", "instance_id"),
            ("--display-name", "display_name"),
            ("--adapter-version", "adapter_version"),
            ("--app-version", "app_version"),
            ("--discovery-mcp-url", "discovery_mcp_url"),
            ("--gateway-name", "gateway_name"),
            ("--gateway-remote-host", "gateway_remote_host"),
            ("--metadata-file", "metadata_file"),
        ):
            value = normalized_instance_id if key == "instance_id" else kwargs.get(key)
            if value:
                command.extend([flag, str(value)])
        if kwargs.get("gateway_remote_port") is not None:
            command.extend(["--gateway-remote-port", str(kwargs["gateway_remote_port"])])
        command.extend(str(arg) for arg in kwargs.get("extra_args") or [])
        return {
            "success": True,
            "role": "per-dcc-sidecar",
            "registry_dir": str(registry_dir),
            "command": command,
            "environment": {
                "set": {
                    "DCC_MCP_REGISTRY_DIR": str(registry_dir),
                    "DCC_MCP_GATEWAY_PORT": gateway_port,
                }
            },
            "readiness_selector": {
                "dcc_type": kwargs["dcc_type"],
                "instance_id": normalized_instance_id,
                "host_rpc": kwargs["host_rpc"],
            },
            "recommended_next_action": "wait for readiness",
        }

    import dcc_mcp_core.install_lifecycle as lifecycle

    monkeypatch.setattr(lifecycle, "build_sidecar_command", fake_build_sidecar_command)


def test_start_sidecar_forwards_identity_flags(monkeypatch):
    captured = {}

    def fake_popen(cmd, **kwargs):
        captured["cmd"] = list(cmd)
        captured["kwargs"] = dict(kwargs)
        return _FakeProc()

    monkeypatch.setattr("subprocess.Popen", fake_popen)
    monkeypatch.setenv("DCC_MCP_GATEWAY_PORT", "9765")

    handle = start_sidecar(
        maya_pid=1234,
        binary_override=Path("dcc-mcp-server"),
        qt_port_override=45555,
        instance_id="aaaaaaaa-bbbb-4ccc-8ddd-eeeeeeeeeeee",
        display_name="Maya 2025 pid 1234",
        adapter_version="0.0.0-test",
        discovery_mcp_url="http://127.0.0.1:8765/mcp",
        gateway_name="dcc-mcp-gateway@workstation-01",
        start_qt_server_fn=lambda port: {
            "host": "127.0.0.1",
            "port": port,
            "qt_binding": "fake-test-stub",
        },
    )

    if sys.platform == "win32":
        assert captured["kwargs"]["creationflags"] == 0x08000000
    assert handle.host_rpc_uri == "qtserver://127.0.0.1:45555"
    assert captured["cmd"] == handle.command
    assert captured["cmd"][:2] == ["dcc-mcp-server", "sidecar"]
    assert _flag_value(captured["cmd"], "--dcc") == "maya"
    assert _flag_value(captured["cmd"], "--host-rpc") == "qtserver://127.0.0.1:45555"
    assert _flag_value(captured["cmd"], "--watch-pid") == "1234"
    assert _flag_value(captured["cmd"], "--instance-id") == "aaaaaaaa-bbbb-4ccc-8ddd-eeeeeeeeeeee"
    assert _flag_value(captured["cmd"], "--display-name") == "Maya 2025 pid 1234"
    assert _flag_value(captured["cmd"], "--adapter-version") == "0.0.0-test"
    assert _flag_value(captured["cmd"], "--discovery-mcp-url") == "http://127.0.0.1:8765/mcp"
    assert _flag_value(captured["cmd"], "--gateway-name") == "dcc-mcp-gateway@workstation-01"
    assert _flag_value(captured["cmd"], "--gateway-port") == "9765"
    assert _flag_value(captured["cmd"], "--gateway-remote-host") == "0.0.0.0"
    assert _flag_value(captured["cmd"], "--gateway-remote-port") == "0"
    assert _flag_value(captured["cmd"], "--registry-dir")
    assert captured["kwargs"]["env"]["DCC_MCP_REGISTRY_DIR"] == _flag_value(captured["cmd"], "--registry-dir")
    assert captured["kwargs"]["env"]["DCC_MCP_GATEWAY_PORT"] == "9765"
    assert captured["kwargs"]["env"]["DCC_MCP_GATEWAY_REMOTE_HOST"] == "0.0.0.0"
    assert captured["kwargs"]["env"]["DCC_MCP_GATEWAY_REMOTE_PORT"] == "0"
    assert handle.launch_contract["role"] == "per-dcc-sidecar"
    assert handle.launch_contract["recommended_next_action"]


def test_start_sidecar_exports_host_app_version(monkeypatch):
    """The sidecar registry row is versionless unless the host version is passed.

    Core 0.22.2 writes ``version: null`` for sidecar rows; the ``--app-version``
    flag landed later.  The adapter exports ``DCC_MCP_APP_VERSION`` (and, on
    cores that support it, the flag) so a gateway can show ``maya@2027``
    instead of ``maya@unknown``.
    """
    captured = {}

    def fake_popen(cmd, **kwargs):
        captured["cmd"] = list(cmd)
        captured["kwargs"] = dict(kwargs)
        return _FakeProc()

    monkeypatch.setattr("subprocess.Popen", fake_popen)
    monkeypatch.setenv("DCC_MCP_GATEWAY_PORT", "0")

    start_sidecar(
        maya_pid=1234,
        binary_override=Path("dcc-mcp-server"),
        qt_port_override=45556,
        app_version="2027",
        start_qt_server_fn=lambda port: {
            "host": "127.0.0.1",
            "port": port,
            "qt_binding": "fake-test-stub",
        },
    )

    assert captured["kwargs"]["env"]["DCC_MCP_APP_VERSION"] == "2027"
    assert _flag_value(captured["cmd"], "--app-version") == "2027"


def test_start_sidecar_tolerates_core_without_app_version(monkeypatch):
    """An old core raises TypeError for ``app_version``; the spawn must survive."""
    captured = {}

    def fake_popen(cmd, **kwargs):
        captured["cmd"] = list(cmd)
        captured["kwargs"] = dict(kwargs)
        return _FakeProc()

    from dcc_mcp_core.install_lifecycle import build_sidecar_command as real_build

    def old_core_build(**kwargs):
        if "app_version" in kwargs:
            raise TypeError("build_sidecar_command() got an unexpected keyword argument 'app_version'")
        return real_build(**kwargs)

    monkeypatch.setattr("dcc_mcp_core.install_lifecycle.build_sidecar_command", old_core_build)
    monkeypatch.setattr("subprocess.Popen", fake_popen)
    monkeypatch.setenv("DCC_MCP_GATEWAY_PORT", "0")

    start_sidecar(
        maya_pid=1234,
        binary_override=Path("dcc-mcp-server"),
        qt_port_override=45557,
        app_version="2027",
        start_qt_server_fn=lambda port: {
            "host": "127.0.0.1",
            "port": port,
            "qt_binding": "fake-test-stub",
        },
    )

    assert captured["kwargs"]["env"]["DCC_MCP_APP_VERSION"] == "2027"
    assert "--app-version" not in captured["cmd"]


def test_build_sidecar_command_compat_drops_every_unsupported_kwarg():
    calls = []

    def oldest_core_build(**kwargs):
        calls.append(sorted(kwargs))
        for name in ("app_version", "discovery_mcp_url"):
            if name in kwargs:
                raise TypeError("build_sidecar_command() got an unexpected keyword argument '{}'".format(name))
        return {"success": True}

    result = _supervisor._build_sidecar_command_compat(
        oldest_core_build,
        {"maya_pid": 1, "app_version": "2027", "discovery_mcp_url": "http://127.0.0.1:1/mcp"},
    )

    assert result == {"success": True}
    assert calls[-1] == ["maya_pid"]
    assert len(calls) == 3


def test_build_sidecar_command_compat_reraises_unrelated_type_error():
    def broken_build(**kwargs):
        raise TypeError("unsupported operand type(s)")

    with pytest.raises(TypeError, match="operand"):
        _supervisor._build_sidecar_command_compat(broken_build, {"app_version": "2027"})


def _spawn_with_metadata_file(monkeypatch, tmp_path, *, supported, build=None):
    captured = {}

    def fake_popen(cmd, **kwargs):
        captured["cmd"] = list(cmd)
        return _FakeProc()

    monkeypatch.setattr(_supervisor, "sidecar_supports_metadata_file", lambda binary: supported)
    if build is not None:
        monkeypatch.setattr("dcc_mcp_core.install_lifecycle.build_sidecar_command", build)
    monkeypatch.setattr("subprocess.Popen", fake_popen)
    monkeypatch.setenv("DCC_MCP_GATEWAY_PORT", "0")
    metadata_file = tmp_path / "maya-1234.json"
    handle = start_sidecar(
        maya_pid=1234,
        binary_override=Path("dcc-mcp-server"),
        qt_port_override=45558,
        metadata_file=metadata_file,
        start_qt_server_fn=lambda port: {"host": "127.0.0.1", "port": port, "qt_binding": "fake-test-stub"},
    )
    return handle, captured["cmd"], metadata_file


def test_start_sidecar_passes_metadata_file_when_supported(monkeypatch, tmp_path):
    handle, cmd, metadata_file = _spawn_with_metadata_file(monkeypatch, tmp_path, supported=True)

    assert _flag_value(cmd, "--metadata-file") == str(metadata_file)
    assert handle.metadata_file == metadata_file


def test_start_sidecar_skips_metadata_file_on_old_binary(monkeypatch, tmp_path):
    handle, cmd, _ = _spawn_with_metadata_file(monkeypatch, tmp_path, supported=False)

    assert "--metadata-file" not in cmd
    assert handle.metadata_file is None


def test_start_sidecar_skips_metadata_file_on_old_core_python(monkeypatch, tmp_path):
    from dcc_mcp_core.install_lifecycle import build_sidecar_command as fake_build

    def old_core_build(**kwargs):
        if "metadata_file" in kwargs:
            raise TypeError("build_sidecar_command() got an unexpected keyword argument 'metadata_file'")
        return fake_build(**kwargs)

    handle, cmd, _ = _spawn_with_metadata_file(monkeypatch, tmp_path, supported=True, build=old_core_build)

    assert "--metadata-file" not in cmd
    assert handle.metadata_file is None


def test_caller_metadata_file_in_extra_args_is_left_alone(monkeypatch, tmp_path):
    captured = {}

    def fake_popen(cmd, **kwargs):
        captured["cmd"] = list(cmd)
        return _FakeProc()

    monkeypatch.setattr("subprocess.Popen", fake_popen)
    monkeypatch.setenv("DCC_MCP_GATEWAY_PORT", "0")
    custom = str(tmp_path / "custom.json")

    handle = start_sidecar(
        maya_pid=1234,
        binary_override=Path("dcc-mcp-server"),
        qt_port_override=45559,
        extra_args=["--metadata-file", custom],
        start_qt_server_fn=lambda port: {"host": "127.0.0.1", "port": port, "qt_binding": "fake-test-stub"},
    )

    assert _flag_value(captured["cmd"], "--metadata-file") == custom
    assert handle.metadata_file is None


def test_unspecified_identity_is_unique_for_each_launch(monkeypatch):
    monkeypatch.setattr("subprocess.Popen", lambda *args, **kwargs: _FakeProc())
    kwargs = {
        "binary_override": Path("dcc-mcp-server"),
        "qt_port_override": 45555,
        "start_qt_server_fn": lambda port: {"host": "127.0.0.1", "port": port, "qt_binding": "test"},
    }
    handles = [start_sidecar(**kwargs), start_sidecar(**kwargs)]
    ids = [_flag_value(handle.command, "--instance-id") for handle in handles]
    assert ids[0] != ids[1]
    assert all(UUID(value).version == 4 for value in ids)
    assert [h.launch_contract["readiness_selector"]["instance_id"] for h in handles] == ids


@pytest.mark.parametrize("unsupported_kwarg", [False, True])
def test_missing_launch_flag_refuses_unbound_process(monkeypatch, unsupported_kwarg):
    import dcc_mcp_core.install_lifecycle as lifecycle

    stopped = []

    def drops_flag(**kwargs):
        if unsupported_kwarg:
            raise TypeError("build_sidecar_command() got an unexpected keyword argument 'instance_id'")
        return {
            "success": True,
            "command": ["server", "sidecar"],
            "readiness_selector": {"instance_id": kwargs["instance_id"]},
        }

    monkeypatch.setattr(lifecycle, "build_sidecar_command", drops_flag)
    monkeypatch.setattr("subprocess.Popen", lambda *_args, **_kwargs: pytest.fail("must not spawn"))
    with pytest.raises(_supervisor.SidecarSpawnError, match="--instance-id|instance_id"):
        start_sidecar(
            binary_override=Path("dcc-mcp-server"),
            qt_port_override=45555,
            start_qt_server_fn=lambda port: {"host": "127.0.0.1", "port": port, "qt_binding": "test"},
            stop_qt_server_fn=lambda: stopped.append(True),
        )
    assert stopped == [True]


def test_start_sidecar_omits_invalid_instance_id(monkeypatch):
    captured = {}

    def fake_popen(cmd, **kwargs):
        captured["cmd"] = list(cmd)
        captured["kwargs"] = dict(kwargs)
        return _FakeProc()

    monkeypatch.setattr("subprocess.Popen", fake_popen)

    handle = start_sidecar(
        maya_pid=1234,
        binary_override=Path("dcc-mcp-server"),
        qt_port_override=45555,
        instance_id="unknown",
        start_qt_server_fn=lambda port: {
            "host": "127.0.0.1",
            "port": port,
            "qt_binding": "fake-test-stub",
        },
    )

    assert "--instance-id" not in captured["cmd"]
    assert handle.launch_contract["readiness_selector"]["instance_id"] is None


def test_start_sidecar_falls_back_when_core_helper_lacks_discovery_mcp_url(monkeypatch):
    import dcc_mcp_core.install_lifecycle as lifecycle

    captured = {"calls": []}

    def fake_build_sidecar_command(**kwargs):
        captured["calls"].append(dict(kwargs))
        if "discovery_mcp_url" in kwargs:
            raise TypeError("build_sidecar_command() got an unexpected keyword argument 'discovery_mcp_url'")
        registry_dir = Path.cwd() / ".test-registry"
        command = [
            str(kwargs["server_bin"]),
            "sidecar",
            "--dcc",
            kwargs["dcc_type"],
            "--host-rpc",
            kwargs["host_rpc"],
            "--watch-pid",
            str(kwargs["watch_pid"]),
            "--registry-dir",
            str(registry_dir),
            "--gateway-port",
            str(kwargs["gateway_port"]),
        ]
        command.extend(["--instance-id", kwargs["instance_id"]])
        return {
            "success": True,
            "role": "per-dcc-sidecar",
            "registry_dir": str(registry_dir),
            "command": command,
            "environment": {"set": {"DCC_MCP_REGISTRY_DIR": str(registry_dir)}},
            "readiness_selector": {
                "dcc_type": kwargs["dcc_type"],
                "instance_id": kwargs["instance_id"],
                "host_rpc": kwargs["host_rpc"],
            },
            "recommended_next_action": "wait for readiness",
        }

    def fake_popen(cmd, **kwargs):
        captured["cmd"] = list(cmd)
        captured["kwargs"] = dict(kwargs)
        return _FakeProc()

    monkeypatch.setattr(lifecycle, "build_sidecar_command", fake_build_sidecar_command)
    monkeypatch.setattr("subprocess.Popen", fake_popen)

    handle = start_sidecar(
        maya_pid=1234,
        binary_override=Path("dcc-mcp-server"),
        qt_port_override=45555,
        discovery_mcp_url="http://127.0.0.1:8765/mcp",
        start_qt_server_fn=lambda port: {
            "host": "127.0.0.1",
            "port": port,
            "qt_binding": "fake-test-stub",
        },
    )

    assert len(captured["calls"]) == 2
    assert "discovery_mcp_url" in captured["calls"][0]
    assert "discovery_mcp_url" not in captured["calls"][1]
    assert "--discovery-mcp-url" not in captured["cmd"]
    assert handle.launch_contract["role"] == "per-dcc-sidecar"


def test_start_sidecar_captures_stdio_to_registry_logs(monkeypatch, tmp_path):
    captured = {}
    # This test pins the fallback when no log-dir override is present; the
    # shared conftest isolation sets one for the session, so clear it locally.
    monkeypatch.delenv("DCC_MCP_LOG_DIR", raising=False)

    def fake_popen(cmd, **kwargs):
        captured["cmd"] = list(cmd)
        captured["kwargs"] = dict(kwargs)
        return _FakeProc()

    monkeypatch.setattr("subprocess.Popen", fake_popen)
    registry_dir = tmp_path / "registry"

    handle = start_sidecar(
        maya_pid=1234,
        binary_override=Path("dcc-mcp-server"),
        qt_port_override=45555,
        registry_dir=registry_dir,
        start_qt_server_fn=lambda port: {
            "host": "127.0.0.1",
            "port": port,
            "qt_binding": "fake-test-stub",
        },
    )

    stdout_path = Path(captured["kwargs"]["stdout"].name)
    stderr_path = Path(captured["kwargs"]["stderr"].name)
    assert stdout_path.parent == registry_dir / "logs"
    assert stderr_path.parent == registry_dir / "logs"
    assert stdout_path.name.startswith("dcc-mcp-sidecar-1234-")
    assert stderr_path.name.startswith("dcc-mcp-sidecar-1234-")
    assert handle.stdout_path == stdout_path
    assert handle.stderr_path == stderr_path


def test_start_sidecar_honors_extra_env_gateway_port_zero(monkeypatch):
    captured = {}

    def fake_popen(cmd, **kwargs):
        captured["cmd"] = list(cmd)
        captured["kwargs"] = dict(kwargs)
        return _FakeProc()

    monkeypatch.setattr("subprocess.Popen", fake_popen)
    monkeypatch.setenv("DCC_MCP_GATEWAY_PORT", "9765")

    start_sidecar(
        maya_pid=1234,
        binary_override=Path("dcc-mcp-server"),
        qt_port_override=45555,
        start_qt_server_fn=lambda port: {
            "host": "127.0.0.1",
            "port": port,
            "qt_binding": "fake-test-stub",
        },
        extra_env={"DCC_MCP_GATEWAY_PORT": "0"},
    )

    assert _flag_value(captured["cmd"], "--gateway-port") == "0"
    assert captured["kwargs"]["env"]["DCC_MCP_GATEWAY_PORT"] == "0"


def test_start_qt_server_imports_core_dispatcher(monkeypatch):
    captured = {}

    def fake_start_qt_server(**kwargs):
        captured.update(kwargs)
        return {
            "host": "127.0.0.1",
            "port": 45555,
            "qt_binding": "fake-core",
        }

    monkeypatch.setattr("dcc_mcp_core.qt_dispatcher.start_qt_server", fake_start_qt_server)

    info = _supervisor._start_qt_server(0, start_qt_server_fn=None)

    assert info["port"] == 45555
    assert captured["port"] == 0
    current_dispatcher = sys.modules["dcc_mcp_maya.sidecar._dispatcher"]
    assert captured["dispatch_handler"] is current_dispatcher.dispatch_payload

"""Behavioral coverage for non-interactive Maya GUI bootstrap diagnostics."""

from __future__ import annotations

import json
import sys
import threading
import time
from types import ModuleType, SimpleNamespace
from typing import Any
from unittest.mock import MagicMock, patch

import pytest

from dcc_mcp_maya import gui_bootstrap
from dcc_mcp_maya.gui_bootstrap import (
    bootstrap_in_maya,
    build_maya_launch_args,
    launch_maya_gui,
    main,
    probe_gui_readiness,
    record_bootstrap_stage,
)


@pytest.fixture(autouse=True)
def isolate_local_launch_inventory(tmp_path, monkeypatch):
    monkeypatch.setattr(gui_bootstrap, "_MAYA_GUI_LOCK_PATH", tmp_path / "maya-launch.lock")
    monkeypatch.setattr(gui_bootstrap, "_local_maya_pids", lambda executable: ())


def test_maya_gui_launch_args_use_one_fixed_lowest_priority_bootstrap() -> None:
    args = build_maya_launch_args("C:/Program Files/Autodesk/Maya2025/bin/maya.exe")

    assert args[:2] == ["C:/Program Files/Autodesk/Maya2025/bin/maya.exe", "-command"]
    assert len(args) == 3
    assert "cmds.evalDeferred" in args[2]
    assert "lowestPriority=True" in args[2]
    assert "dcc_mcp_maya.gui_bootstrap" in args[2]
    assert "bootstrap_in_maya" in args[2]
    assert "-script" not in args


def test_default_bootstrap_command_is_byte_equivalent() -> None:
    command = (
        "import maya.cmds as cmds; "
        "cmds.evalDeferred(lambda: __import__('dcc_mcp_maya.gui_bootstrap', "
        "fromlist=['bootstrap_in_maya']).bootstrap_in_maya(), lowestPriority=True)"
    )
    expected = 'python("{}")'.format(command.replace("\\", "\\\\").replace('"', '\\"'))
    assert build_maya_launch_args("maya.exe") == ["maya.exe", "-command", expected]
    assert build_maya_launch_args("maya.exe", bootstrap_module=None) == ["maya.exe", "-command", expected]


@pytest.mark.parametrize(
    "module", ["", ".owner", "owner.", "owner..start", "a;b", "a()", "a:b", "a b", "for.a", "a.class"]
)
def test_invalid_bootstrap_module_rejected_before_launch(monkeypatch, module) -> None:
    popen = MagicMock()
    monkeypatch.setattr(gui_bootstrap.subprocess, "Popen", popen)
    with pytest.raises(ValueError, match="dotted Python module"):
        launch_maya_gui(maya_executable="missing-maya.exe", bootstrap_module=module)
    popen.assert_not_called()


def test_operator_bootstrap_module_uses_only_the_fixed_entry_point() -> None:
    args = build_maya_launch_args("maya.exe", bootstrap_module="studio.maya_owner")
    assert "__import__('studio.maya_owner', fromlist=['bootstrap_in_maya']).bootstrap_in_maya()" in args[2]
    assert "lowestPriority=True" in args[2]


def test_cli_passes_explicit_bootstrap_module_to_launcher(monkeypatch, capsys) -> None:
    captured = {}

    def launch(**kwargs):
        captured.update(kwargs)
        return {"ready": False}

    monkeypatch.setitem(main.__globals__, "launch_maya_gui", launch)
    assert main(["launch", "--maya-executable", "maya.exe", "--bootstrap-module", "studio.maya_owner"]) == 10
    assert captured["bootstrap_module"] == "studio.maya_owner"
    assert json.loads(capsys.readouterr().out)["ready"] is False


def _configured_bootstrap_fixture(tmp_path, monkeypatch, *, already_loaded=False):
    log_path = tmp_path / "bootstrap.jsonl"
    plugin_dir = tmp_path / "plug-ins"
    plugin_dir.mkdir()
    (plugin_dir / "dcc_mcp_maya_plugin.py").write_text("# controlled plugin fixture", encoding="utf-8")
    monkeypatch.setenv("DCC_MCP_MAYA_BOOTSTRAP_LOG", str(log_path))
    monkeypatch.setenv("MAYA_PLUG_IN_PATH", str(plugin_dir))
    maya_module = ModuleType("maya")
    cmds_module = ModuleType("maya.cmds")
    cmds_module.pluginInfo = MagicMock(return_value=already_loaded)
    cmds_module.loadPlugin = MagicMock()
    maya_module.cmds = cmds_module
    monkeypatch.setitem(sys.modules, "maya", maya_module)
    monkeypatch.setitem(sys.modules, "maya.cmds", cmds_module)
    return log_path, cmds_module


def test_trusted_options_configured_before_plugin_load(tmp_path, monkeypatch) -> None:
    from dcc_mcp_maya import server

    log_path, cmds = _configured_bootstrap_fixture(tmp_path, monkeypatch)
    selected = object()
    ordering = []
    monkeypatch.setattr(
        server, "configure_bootstrap", lambda **kwargs: ordering.append(("configure", kwargs["ui_control"]))
    )
    cmds.loadPlugin.side_effect = lambda *_args, **_kwargs: ordering.append(("load", None))

    bootstrap_in_maya(ui_control=selected)

    assert ordering == [("configure", selected), ("load", None)]
    events = [json.loads(line) for line in log_path.read_text(encoding="utf-8").splitlines()]
    assert {"stage": "ui_control_configuration", "status": "succeeded"}.items() <= events[-2].items()


def test_default_bootstrap_does_not_configure_new_core_surface(tmp_path, monkeypatch) -> None:
    from dcc_mcp_maya import server

    _, cmds = _configured_bootstrap_fixture(tmp_path, monkeypatch)
    configure = MagicMock(side_effect=AssertionError("default path must not configure"))
    monkeypatch.setattr(server, "configure_bootstrap", configure)
    bootstrap_in_maya()
    configure.assert_not_called()
    cmds.loadPlugin.assert_called_once()


def test_trusted_options_reject_already_loaded_plugin(tmp_path, monkeypatch) -> None:
    from dcc_mcp_maya import server

    log_path, cmds = _configured_bootstrap_fixture(tmp_path, monkeypatch, already_loaded=True)
    configure = MagicMock()
    monkeypatch.setattr(server, "configure_bootstrap", configure)
    with pytest.raises(server.BootstrapConfigurationError, match="unloaded"):
        bootstrap_in_maya(ui_control=object())
    configure.assert_not_called()
    cmds.loadPlugin.assert_not_called()
    events = [json.loads(line) for line in log_path.read_text(encoding="utf-8").splitlines()]
    assert events[-1]["stage"] == "plugin_load"
    assert events[-1]["status"] == "failed"


def test_configuration_failure_stops_before_plugin_load(tmp_path, monkeypatch) -> None:
    from dcc_mcp_maya import server

    log_path, cmds = _configured_bootstrap_fixture(tmp_path, monkeypatch)
    configure = MagicMock(side_effect=server.BootstrapConfigurationError("controlled startup already attempted"))
    monkeypatch.setattr(server, "configure_bootstrap", configure)
    with pytest.raises(server.BootstrapConfigurationError, match="already attempted"):
        bootstrap_in_maya(ui_control=object())
    cmds.loadPlugin.assert_not_called()
    events = [json.loads(line) for line in log_path.read_text(encoding="utf-8").splitlines()]
    assert events[-1]["error_type"] == "BootstrapConfigurationError"


def test_in_maya_bootstrap_resolves_and_loads_the_plugin_without_changing_autoload(tmp_path, monkeypatch) -> None:
    log_path = tmp_path / "bootstrap.jsonl"
    plugin_dir = tmp_path / "plug-ins"
    plugin_dir.mkdir()
    plugin_path = plugin_dir / "dcc_mcp_maya_plugin.py"
    plugin_path.write_text("# packaged plugin", encoding="utf-8")
    monkeypatch.setenv("DCC_MCP_MAYA_BOOTSTRAP_LOG", str(log_path))
    monkeypatch.setenv("MAYA_PLUG_IN_PATH", str(plugin_dir))

    maya_module = ModuleType("maya")
    cmds_module = ModuleType("maya.cmds")
    cmds_module.pluginInfo = MagicMock(return_value=False)
    cmds_module.loadPlugin = MagicMock(return_value=["dcc_mcp_maya_plugin"])
    maya_module.cmds = cmds_module

    with patch.dict(sys.modules, {"maya": maya_module, "maya.cmds": cmds_module}):
        bootstrap_in_maya()

    events = [json.loads(line) for line in log_path.read_text(encoding="utf-8").splitlines()]
    assert [(event["stage"], event["status"]) for event in events] == [
        ("plugin_invoked", "started"),
        ("plugin_resolution", "started"),
        ("plugin_resolution", "succeeded"),
        ("plugin_load", "started"),
        ("plugin_load", "succeeded"),
    ]
    assert events[2]["plugin_path"] == str(plugin_path.resolve())
    cmds_module.loadPlugin.assert_called_once_with(str(plugin_path.resolve()), quiet=True)
    assert all("autoload" not in call.kwargs for call in cmds_module.pluginInfo.call_args_list)


def test_in_maya_bootstrap_records_resolution_failure_before_raising(tmp_path, monkeypatch) -> None:
    log_path = tmp_path / "bootstrap.jsonl"
    monkeypatch.setenv("DCC_MCP_MAYA_BOOTSTRAP_LOG", str(log_path))
    monkeypatch.setenv("MAYA_PLUG_IN_PATH", str(tmp_path / "missing"))

    with pytest.raises(RuntimeError, match="packaged dcc-mcp Maya plug-in"):
        bootstrap_in_maya()

    events = [json.loads(line) for line in log_path.read_text(encoding="utf-8").splitlines()]
    assert [(event["stage"], event["status"]) for event in events] == [
        ("plugin_invoked", "started"),
        ("plugin_resolution", "started"),
        ("plugin_resolution", "failed"),
    ]
    assert events[-1]["error_type"] == "FileNotFoundError"


def test_in_maya_bootstrap_accepts_plugin_manager_autoload_without_reloading(tmp_path, monkeypatch) -> None:
    log_path = tmp_path / "bootstrap.jsonl"
    plugin_dir = tmp_path / "plug-ins"
    plugin_dir.mkdir()
    (plugin_dir / "dcc_mcp_maya_plugin.py").write_text("# packaged plugin", encoding="utf-8")
    monkeypatch.setenv("DCC_MCP_MAYA_BOOTSTRAP_LOG", str(log_path))
    monkeypatch.setenv("MAYA_PLUG_IN_PATH", str(plugin_dir))

    maya_module = ModuleType("maya")
    cmds_module = ModuleType("maya.cmds")
    cmds_module.pluginInfo = MagicMock(return_value=True)
    cmds_module.loadPlugin = MagicMock()
    maya_module.cmds = cmds_module

    with patch.dict(sys.modules, {"maya": maya_module, "maya.cmds": cmds_module}):
        bootstrap_in_maya()

    events = [json.loads(line) for line in log_path.read_text(encoding="utf-8").splitlines()]
    assert events[-1]["stage"] == "bootstrap_complete"
    assert events[-1]["status"] == "succeeded"
    assert events[-1]["already_loaded"] is True
    cmds_module.loadPlugin.assert_not_called()


def test_plugin_manager_autoload_does_not_mask_an_existing_sidecar_failure(tmp_path, monkeypatch) -> None:
    log_path = tmp_path / "bootstrap.jsonl"
    plugin_dir = tmp_path / "plug-ins"
    plugin_dir.mkdir()
    (plugin_dir / "dcc_mcp_maya_plugin.py").write_text("# packaged plugin", encoding="utf-8")
    monkeypatch.setenv("DCC_MCP_MAYA_BOOTSTRAP_LOG", str(log_path))
    monkeypatch.setenv("MAYA_PLUG_IN_PATH", str(plugin_dir))
    record_bootstrap_stage(log_path, "sidecar_spawn", "failed", error_type="SidecarSpawnError")

    maya_module = ModuleType("maya")
    cmds_module = ModuleType("maya.cmds")
    cmds_module.pluginInfo = MagicMock(return_value=True)
    cmds_module.loadPlugin = MagicMock()
    maya_module.cmds = cmds_module

    with patch.dict(sys.modules, {"maya": maya_module, "maya.cmds": cmds_module}):
        bootstrap_in_maya()

    events = [json.loads(line) for line in log_path.read_text(encoding="utf-8").splitlines()]
    assert events[-1]["stage"] == "sidecar_spawn"
    assert events[-1]["status"] == "failed"
    assert events[-1]["error_type"] == "SidecarSpawnError"


def test_launch_maya_gui_passes_only_fixed_command_and_waits_for_target_registry(tmp_path, monkeypatch) -> None:
    maya_executable = tmp_path / "maya.exe"
    maya_executable.write_bytes(b"")
    log_path = tmp_path / "bootstrap.jsonl"
    registry_base = tmp_path / "registry-base"
    captured = {}

    def fake_popen(args, *, env):
        captured["args"] = args
        captured["env"] = env
        record_bootstrap_stage(log_path, "plugin_invoked", "started")
        record_bootstrap_stage(log_path, "plugin_load", "succeeded")
        record_bootstrap_stage(log_path, "bootstrap_complete", "succeeded")
        registry_base.mkdir(parents=True)
        (registry_base / "services.json").write_text(
            json.dumps([{"instance_id": "maya-gui", "dcc_type": "maya", "pid": 4125}]),
            encoding="utf-8",
        )
        return SimpleNamespace(pid=4125)

    monkeypatch.setattr("dcc_mcp_maya.gui_bootstrap.subprocess.Popen", fake_popen)

    result = launch_maya_gui(
        maya_executable=maya_executable,
        log_path=log_path,
        registry_base=registry_base,
        timeout_secs=0.1,
    )

    assert result["ready"] is True
    assert result["maya_pid"] == 4125
    assert captured["args"] == build_maya_launch_args(maya_executable)
    assert captured["env"]["DCC_MCP_MAYA_BOOTSTRAP_LOG"] == str(log_path.resolve())
    assert captured["env"]["DCC_MCP_REGISTRY_DIR"] == str(registry_base.resolve())


def test_launch_without_registry_override_targets_the_shared_user_registry(tmp_path, monkeypatch) -> None:
    maya_executable = tmp_path / "maya.exe"
    maya_executable.write_bytes(b"")
    log_path = tmp_path / "bootstrap.jsonl"
    shared_registry = tmp_path / "home" / ".dcc-mcp" / "registry-live"
    monkeypatch.delenv("DCC_MCP_REGISTRY_DIR", raising=False)
    monkeypatch.setenv("USERPROFILE" if sys.platform == "win32" else "HOME", str(tmp_path / "home"))
    monkeypatch.setenv("TEMP", str(tmp_path / "agent-temp"))
    monkeypatch.setenv("TMP", str(tmp_path / "agent-temp"))
    captured = {}

    def fake_popen(args, *, env):
        captured["env"] = env
        record_bootstrap_stage(log_path, "bootstrap_complete", "succeeded")
        shared_registry.mkdir(parents=True)
        (shared_registry / "services.json").write_text(
            json.dumps([{"instance_id": "maya-gui", "dcc_type": "maya", "pid": 4126}]),
            encoding="utf-8",
        )
        return SimpleNamespace(pid=4126)

    monkeypatch.setattr("dcc_mcp_maya.gui_bootstrap.subprocess.Popen", fake_popen)

    result = launch_maya_gui(maya_executable=maya_executable, log_path=log_path, timeout_secs=0.1)

    assert result["ready"] is True
    assert captured["env"]["DCC_MCP_REGISTRY_DIR"] == str(shared_registry.resolve())


def _install_fake_reuse_rule(monkeypatch, action: str) -> None:
    """Inject a minimal stand-in for the core reuse rule module."""
    module = ModuleType("dcc_mcp_core._runtime.instance_reuse")
    module.ATTACH = "attach"
    module.NEW_SCENE = "new_scene"
    module.BLOCKED = "blocked"
    module.LAUNCH = "launch"
    module.ObservedProcess = lambda dcc_type, pid: SimpleNamespace(dcc_type=dcc_type, pid=pid)

    class ObservedInstance:
        def __init__(self, *, instance_id, dcc_type, pid=0, routable=True, scene_dirty=False):
            self.instance_id = instance_id
            self.dcc_type = dcc_type
            self.pid = pid
            self.routable = routable
            self.scene_dirty = scene_dirty

    def decide(observations, dcc_type, *, replace_scene=True, local_processes=()):
        routable = [item for item in observations if item.routable]
        if not routable:
            if observations or local_processes:
                return SimpleNamespace(
                    action="blocked", instance_id=None, pid=0, reason="pending_instance_registration"
                )
            return SimpleNamespace(action="launch")
        first = routable[0]
        if replace_scene and first.scene_dirty:
            return SimpleNamespace(action="save_first", reason="scene_dirty")
        return SimpleNamespace(
            action=action if replace_scene else "attach",
            instance_id=first.instance_id,
            pid=first.pid,
            reason="scene_clean",
        )

    module.ObservedInstance = ObservedInstance
    module.decide_instance_reuse = decide
    monkeypatch.setitem(sys.modules, "dcc_mcp_core._runtime.instance_reuse", module)


def test_local_maya_pending_registration_blocks_spawn_without_registry(tmp_path, monkeypatch) -> None:
    _install_fake_reuse_rule(monkeypatch, "new_scene")
    executable = tmp_path / "maya.exe"
    executable.touch()
    monkeypatch.setattr(gui_bootstrap, "_local_maya_pids", lambda _: (4126,))
    popen = MagicMock()
    monkeypatch.setattr(gui_bootstrap.subprocess, "Popen", popen)

    result = launch_maya_gui(maya_executable=executable, registry_base=tmp_path / "registry")

    assert result["reuse_action"] == "blocked"
    assert result["reuse_reason"] == "pending_instance_registration"
    popen.assert_not_called()


def test_maya_launch_blocks_when_process_inventory_fails(tmp_path, monkeypatch) -> None:
    _install_fake_reuse_rule(monkeypatch, "new_scene")
    executable = tmp_path / "maya.exe"
    executable.touch()
    monkeypatch.setattr(gui_bootstrap, "_local_maya_pids", MagicMock(side_effect=OSError))
    popen = MagicMock()
    monkeypatch.setattr(gui_bootstrap.subprocess, "Popen", popen)

    result = launch_maya_gui(maya_executable=executable, registry_base=tmp_path / "registry")

    assert result["reuse_reason"] == "process_inventory_unavailable"
    popen.assert_not_called()


def test_an_in_progress_boot_claim_blocks_a_second_launcher(tmp_path, monkeypatch) -> None:
    executable = tmp_path / "maya.exe"
    executable.touch()
    popen = MagicMock()
    monkeypatch.setattr(gui_bootstrap.subprocess, "Popen", popen)

    with gui_bootstrap._maya_launch_guard() as blocked:
        assert blocked is None
        result = launch_maya_gui(maya_executable=executable, registry_base=tmp_path / "another-registry")

    assert result["reuse_reason"] == "launch_in_progress"
    popen.assert_not_called()


@pytest.mark.parametrize("replace_scene", [False, True])
def test_existing_routable_maya_is_reused_without_spawning_a_host(tmp_path, monkeypatch, replace_scene) -> None:
    _install_fake_reuse_rule(monkeypatch, "new_scene")
    maya_executable = tmp_path / "maya.exe"
    maya_executable.write_bytes(b"")
    log_path = tmp_path / "bootstrap.jsonl"
    registry_base = tmp_path / "registry"
    registry_base.mkdir()
    (registry_base / "services.json").write_text(
        json.dumps(
            [
                {
                    "instance_id": "aaaaaaaa-bbbb-4ccc-8ddd-eeeeeeeeeeee",
                    "dcc_type": "maya",
                    "pid": 4125,
                    "port": 18080,
                    "metadata": {
                        "mcp_url": "http://127.0.0.1:18080/mcp",
                        "dispatch_status": "ready",
                    },
                }
            ]
        ),
        encoding="utf-8",
    )
    popen = MagicMock()
    monkeypatch.setattr(gui_bootstrap.subprocess, "Popen", popen)
    dispatched = {}

    def fake_call_tool(url, tool_name, timeout_secs=30.0, *, arguments):
        if tool_name == "load_skill":
            assert arguments == {"skill_name": "maya-scene"}
            return {"ok": True, "result": {"loaded": True}}
        assert arguments == {"force": False, "safe_dirty_check": True}
        dispatched["url"] = url
        dispatched["tool"] = tool_name
        return {"ok": True, "result": {"success": True}}

    monkeypatch.setattr(gui_bootstrap, "_call_tool", fake_call_tool)

    result = launch_maya_gui(
        maya_executable=maya_executable,
        log_path=log_path,
        registry_base=registry_base,
        timeout_secs=0.1,
        **({"replace_scene": True} if replace_scene else {}),
    )

    assert result["reused"] is True
    assert result["reuse_action"] == ("new_scene" if replace_scene else "attach")
    assert result["maya_pid"] == 4125
    assert result["instance_id"] == "aaaaaaaa-bbbb-4ccc-8ddd-eeeeeeeeeeee"
    assert result["ready"] is True
    if replace_scene:
        assert dispatched == {"url": "http://127.0.0.1:18080/mcp", "tool": "maya_scene__new_scene"}
        assert result["scene_result"]["ok"] is True
    else:
        assert not dispatched
        assert "scene_result" not in result
    popen.assert_not_called()


def test_launch_still_spawns_when_rule_says_launch(tmp_path, monkeypatch) -> None:
    _install_fake_reuse_rule(monkeypatch, "launch")
    maya_executable = tmp_path / "maya.exe"
    maya_executable.write_bytes(b"")
    log_path = tmp_path / "bootstrap.jsonl"
    registry_base = tmp_path / "registry"
    registry_base.mkdir()
    (registry_base / "services.json").write_text(json.dumps([]), encoding="utf-8")
    captured = {}

    def fake_popen(args, *, env):
        captured["env"] = env
        record_bootstrap_stage(log_path, "bootstrap_complete", "succeeded")
        return SimpleNamespace(pid=4125)

    monkeypatch.setattr(gui_bootstrap.subprocess, "Popen", fake_popen)

    result = launch_maya_gui(
        maya_executable=maya_executable,
        log_path=log_path,
        registry_base=registry_base,
        timeout_secs=0.1,
    )

    assert captured, "Popen must be called when the rule requests a launch"
    assert result["maya_pid"] == 4125


def test_endpoint_less_stale_row_is_not_reported_as_ready(tmp_path, monkeypatch) -> None:
    """Review finding: a stale row with no endpoint must not claim ready=True."""
    _install_fake_reuse_rule(monkeypatch, "new_scene")
    maya_executable = tmp_path / "maya.exe"
    maya_executable.write_bytes(b"")
    log_path = tmp_path / "bootstrap.jsonl"
    registry_base = tmp_path / "registry"
    registry_base.mkdir()
    (registry_base / "services.json").write_text(
        json.dumps([{"instance_id": "stale", "dcc_type": "maya", "pid": 2147483647}]),
        encoding="utf-8",
    )
    popen = MagicMock()
    monkeypatch.setattr(gui_bootstrap.subprocess, "Popen", popen)

    result = launch_maya_gui(
        maya_executable=maya_executable,
        log_path=log_path,
        registry_base=registry_base,
        timeout_secs=0.1,
    )

    assert result.get("reused") is not True
    assert result.get("ready") is not True
    assert result.get("reuse_action") == "blocked"


def test_ambiguous_candidates_are_blocked_not_spawned(tmp_path, monkeypatch) -> None:
    """Review finding: two candidate rows must not call Popen."""
    module = ModuleType("dcc_mcp_core._runtime.instance_reuse")
    module.ATTACH = "attach"
    module.NEW_SCENE = "new_scene"
    module.BLOCKED = "blocked"
    module.LAUNCH = "launch"
    module.ObservedProcess = lambda dcc_type, pid: SimpleNamespace(dcc_type=dcc_type, pid=pid)

    class ObservedInstance:
        def __init__(self, *, instance_id, dcc_type, pid=0, routable=True, scene_dirty=False):
            self.instance_id = instance_id
            self.dcc_type = dcc_type
            self.pid = pid
            self.routable = routable
            self.scene_dirty = scene_dirty

    def decide(observations, dcc_type, **_kwargs):
        return SimpleNamespace(action="blocked", instance_id=None, pid=0, reason="ambiguous_instances")

    module.ObservedInstance = ObservedInstance
    module.decide_instance_reuse = decide
    monkeypatch.setitem(sys.modules, "dcc_mcp_core._runtime.instance_reuse", module)

    maya_executable = tmp_path / "maya.exe"
    maya_executable.write_bytes(b"")
    log_path = tmp_path / "bootstrap.jsonl"
    registry_base = tmp_path / "registry"
    registry_base.mkdir()
    (registry_base / "services.json").write_text(
        json.dumps(
            [
                {
                    "instance_id": "aaaaaaaa-bbbb-4ccc-8ddd-eeeeeeeeeeee",
                    "dcc_type": "maya",
                    "port": 18080,
                    "metadata": {"dispatch_status": "ready"},
                },
                {
                    "instance_id": "bbbbbbbb-cccc-4ddd-8eee-ffffffffffff",
                    "dcc_type": "maya",
                    "port": 18081,
                    "metadata": {"dispatch_status": "ready"},
                },
            ]
        ),
        encoding="utf-8",
    )
    popen = MagicMock()
    monkeypatch.setattr(gui_bootstrap.subprocess, "Popen", popen)

    result = launch_maya_gui(
        maya_executable=maya_executable,
        log_path=log_path,
        registry_base=registry_base,
        timeout_secs=0.1,
    )

    assert result.get("reuse_action") == "blocked"
    popen.assert_not_called()


def test_explicit_bootstrap_module_skips_reuse_and_spawns_fresh_host(tmp_path, monkeypatch) -> None:
    """Review finding: a trusted bootstrap module must run in a new process."""
    _install_fake_reuse_rule(monkeypatch, "new_scene")
    maya_executable = tmp_path / "maya.exe"
    maya_executable.write_bytes(b"")
    log_path = tmp_path / "bootstrap.jsonl"
    registry_base = tmp_path / "registry"
    registry_base.mkdir()
    (registry_base / "services.json").write_text(
        json.dumps(
            [
                {
                    "instance_id": "aaaaaaaa-bbbb-4ccc-8ddd-eeeeeeeeeeee",
                    "dcc_type": "maya",
                    "port": 18080,
                    "metadata": {
                        "mcp_url": "http://127.0.0.1:18080/mcp",
                        "dispatch_status": "ready",
                    },
                }
            ]
        ),
        encoding="utf-8",
    )
    popen = MagicMock(return_value=SimpleNamespace(pid=4125))
    monkeypatch.setattr(gui_bootstrap.subprocess, "Popen", popen)
    monkeypatch.setattr(gui_bootstrap, "probe_gui_readiness", lambda **_kw: {"ready": True})
    monkeypatch.setattr(gui_bootstrap, "_call_tool", MagicMock())

    result = launch_maya_gui(
        maya_executable=maya_executable,
        log_path=log_path,
        registry_base=registry_base,
        timeout_secs=0.1,
        bootstrap_module="studio.maya_owner",
    )

    assert result["ready"] is True
    assert result.get("reused") is None
    popen.assert_called_once()


def test_call_tool_posts_standard_mcp_tools_call(tmp_path, monkeypatch) -> None:
    """The dispatcher uses the existing JSON-RPC tools/call wire method."""
    captured = {}

    class FakeResponse:
        status = 200

        def read(self):
            payload = dict(captured["payload"])
            return json.dumps({"jsonrpc": "2.0", "id": payload["id"], "result": {"content": []}}).encode()

        def __enter__(self):
            return self

        def __exit__(self, *_args):
            return False

    def fake_urlopen(request, timeout):
        captured["url"] = request.full_url
        captured["payload"] = json.loads(request.data.decode("utf-8"))
        captured["accept"] = request.headers.get("Accept")
        return FakeResponse()

    monkeypatch.setattr(gui_bootstrap.urllib.request, "urlopen", fake_urlopen)

    result = gui_bootstrap._call_tool("http://127.0.0.1:18080/mcp", "new_scene")

    assert result["ok"] is True
    assert captured["url"] == "http://127.0.0.1:18080/mcp"
    assert captured["payload"]["method"] == "tools/call"
    assert captured["payload"]["params"]["name"] == "new_scene"
    assert "text/event-stream" in captured["accept"]


def _respond_with(body: str):
    class FakeResponse:
        status = 200

        def read(self):
            return body.encode("utf-8")

        def __enter__(self):
            return self

        def __exit__(self, *_args):
            return False

    return FakeResponse()


def _respond_echoing_id(monkeypatch, field: str, value: Any) -> None:
    """Reply with a JSON-RPC envelope whose id matches the outgoing request."""

    def fake_urlopen(request, timeout):
        rid = json.loads(request.data.decode("utf-8"))["id"]
        return _respond_with(json.dumps({"jsonrpc": "2.0", "id": rid, field: value}))

    monkeypatch.setattr(gui_bootstrap.urllib.request, "urlopen", fake_urlopen)


def test_call_tool_rejects_json_rpc_error_and_malformed_results(monkeypatch) -> None:
    """Review finding: JSON-RPC errors / malformed results must not be success."""
    _respond_echoing_id(monkeypatch, "error", {"code": -32603})
    assert gui_bootstrap._call_tool("http://127.0.0.1:18080/mcp", "new_scene")["ok"] is False
    # A text-only failure body is not a valid tools/call object result.
    monkeypatch.setattr(
        gui_bootstrap.urllib.request,
        "urlopen",
        lambda *_a, **_k: _respond_with("boom"),
    )
    assert gui_bootstrap._call_tool("http://127.0.0.1:18080/mcp", "new_scene")["ok"] is False
    # A JSON reply whose result is not an object is likewise a failure.
    _respond_echoing_id(monkeypatch, "result", "failed")
    assert gui_bootstrap._call_tool("http://127.0.0.1:18080/mcp", "new_scene")["ok"] is False


def test_call_tool_accepts_sse_framed_success(monkeypatch) -> None:
    def fake_urlopen(request, timeout):
        rid = json.loads(request.data.decode("utf-8"))["id"]
        return _respond_with('data: {{"jsonrpc":"2.0","id":"{}","result":{{"content":[]}}}}\n\n'.format(rid))

    monkeypatch.setattr(gui_bootstrap.urllib.request, "urlopen", fake_urlopen)
    assert gui_bootstrap._call_tool("http://127.0.0.1:18080/mcp", "new_scene")["ok"] is True


def test_missing_dispatch_status_is_not_routable(tmp_path, monkeypatch) -> None:
    """Review finding: missing/empty dispatch_status must not mean ready."""
    _install_fake_reuse_rule(monkeypatch, "new_scene")
    maya_executable = tmp_path / "maya.exe"
    maya_executable.write_bytes(b"")
    log_path = tmp_path / "bootstrap.jsonl"
    registry_base = tmp_path / "registry"
    registry_base.mkdir()
    (registry_base / "services.json").write_text(
        json.dumps(
            [
                {
                    "instance_id": "aaaaaaaa-bbbb-4ccc-8ddd-eeeeeeeeeeee",
                    "dcc_type": "maya",
                    "port": 18080,
                    "metadata": {"mcp_url": "http://127.0.0.1:18080/mcp"},
                }
            ]
        ),
        encoding="utf-8",
    )
    popen = MagicMock()
    monkeypatch.setattr(gui_bootstrap.subprocess, "Popen", popen)

    result = launch_maya_gui(
        maya_executable=maya_executable,
        log_path=log_path,
        registry_base=registry_base,
        timeout_secs=0.1,
    )

    assert result.get("reuse_action") == "blocked"
    popen.assert_not_called()


def test_cli_prints_one_json_diagnosis_and_uses_stable_not_ready_exit(monkeypatch, capsys) -> None:
    monkeypatch.setitem(
        main.__globals__,
        "launch_maya_gui",
        lambda **_kwargs: {
            "ready": False,
            "failure_reason": "plugin_not_invoked",
            "last_stage": None,
            "next_action": {"action": "retry_gui_launch"},
            "maya_pid": 4125,
        },
    )

    exit_code = main(["launch", "--maya-executable", "maya.exe", "--timeout", "0"])

    assert exit_code == 10
    payload = json.loads(capsys.readouterr().out)
    assert payload["schema_version"] == 1
    assert payload["ready"] is False
    assert payload["failure_reason"] == "plugin_not_invoked"


def test_cli_probe_without_explicit_registry_dir_uses_core_default(tmp_path, monkeypatch, capsys) -> None:
    log_path = tmp_path / "bootstrap.jsonl"
    registry_dir = tmp_path / "registry-live"
    registry_dir.mkdir()
    monkeypatch.setenv("DCC_MCP_REGISTRY_DIR", str(registry_dir))
    record_bootstrap_stage(log_path, "bootstrap_complete", "succeeded")
    (registry_dir / "services.json").write_text(
        json.dumps([{"instance_id": "maya-default", "dcc_type": "maya", "host_pid": 4125}]),
        encoding="utf-8",
    )

    exit_code = main(
        [
            "probe",
            "--maya-pid",
            "4125",
            "--log-path",
            str(log_path),
            "--timeout",
            "0",
        ]
    )

    assert exit_code == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["ready"] is True
    assert payload["instance"]["instance_id"] == "maya-default"


def test_probe_reports_plugin_not_invoked_when_maya_never_writes_a_stage(tmp_path) -> None:
    result = probe_gui_readiness(
        log_path=tmp_path / "bootstrap.jsonl",
        registry_dir=tmp_path / "registry",
        maya_pid=4125,
        timeout_secs=0,
    )

    assert result["ready"] is False
    assert result["failure_reason"] == "plugin_not_invoked"
    assert result["last_stage"] is None
    assert result["next_action"] == {
        "action": "retry_gui_launch",
        "command": "python -m dcc_mcp_maya.gui_bootstrap launch",
    }


def test_probe_reports_plugin_load_failed_with_the_last_deterministic_stage(tmp_path) -> None:
    log_path = tmp_path / "bootstrap.jsonl"
    record_bootstrap_stage(log_path, "plugin_invoked", "started")
    record_bootstrap_stage(log_path, "plugin_resolution", "succeeded", plugin_name="dcc_mcp_maya_plugin")
    record_bootstrap_stage(log_path, "plugin_load", "failed", error_type="RuntimeError")

    result = probe_gui_readiness(
        log_path=log_path,
        registry_dir=tmp_path / "registry",
        maya_pid=4125,
        timeout_secs=0,
    )

    assert result["ready"] is False
    assert result["failure_reason"] == "plugin_load_failed"
    assert result["last_stage"] == {
        "stage": "plugin_load",
        "status": "failed",
        "error_type": "RuntimeError",
    }
    assert result["next_action"] == {
        "action": "inspect_bootstrap_log",
        "stage": "plugin_load",
    }


def test_probe_reports_sidecar_failed_after_plugin_startup(tmp_path) -> None:
    log_path = tmp_path / "bootstrap.jsonl"
    record_bootstrap_stage(log_path, "plugin_invoked", "started")
    record_bootstrap_stage(log_path, "plugin_load", "succeeded")
    record_bootstrap_stage(log_path, "registry_registration", "succeeded")
    record_bootstrap_stage(log_path, "sidecar_spawn", "failed", error_type="SidecarSpawnError")

    result = probe_gui_readiness(
        log_path=log_path,
        registry_dir=tmp_path / "registry",
        maya_pid=4125,
        timeout_secs=0,
    )

    assert result["ready"] is False
    assert result["failure_reason"] == "sidecar_failed"
    assert result["last_stage"]["stage"] == "sidecar_spawn"
    assert result["next_action"] == {
        "action": "inspect_sidecar_logs",
        "stage": "sidecar_spawn",
    }


def test_probe_reports_registry_registration_failed_after_bootstrap_completes(tmp_path) -> None:
    log_path = tmp_path / "bootstrap.jsonl"
    record_bootstrap_stage(log_path, "plugin_invoked", "started")
    record_bootstrap_stage(log_path, "plugin_load", "succeeded")
    record_bootstrap_stage(log_path, "sidecar_spawn", "succeeded")
    record_bootstrap_stage(log_path, "bootstrap_complete", "succeeded")

    result = probe_gui_readiness(
        log_path=log_path,
        registry_dir=tmp_path / "registry",
        maya_pid=4125,
        timeout_secs=0,
    )

    assert result["ready"] is False
    assert result["failure_reason"] == "registry_registration_failed"
    assert result["last_stage"]["stage"] == "bootstrap_complete"
    assert result["next_action"] == {
        "action": "inspect_registry",
        "dcc_type": "maya",
        "maya_pid": 4125,
    }


def test_probe_reports_explicit_registry_write_failure(tmp_path) -> None:
    log_path = tmp_path / "bootstrap.jsonl"
    record_bootstrap_stage(log_path, "plugin_load", "succeeded")
    record_bootstrap_stage(log_path, "adapter_import", "succeeded")
    record_bootstrap_stage(log_path, "registry_registration", "failed", error_type="OSError")

    result = probe_gui_readiness(
        log_path=log_path,
        registry_dir=tmp_path / "registry",
        maya_pid=4125,
        timeout_secs=0,
    )

    assert result["ready"] is False
    assert result["failure_reason"] == "registry_registration_failed"
    assert result["last_stage"]["stage"] == "registry_registration"
    assert result["next_action"] == {
        "action": "inspect_registry",
        "dcc_type": "maya",
        "maya_pid": 4125,
    }


def test_probe_reports_ready_only_for_the_launched_maya_registry_row(tmp_path) -> None:
    log_path = tmp_path / "bootstrap.jsonl"
    registry_dir = tmp_path / "registry"
    registry_dir.mkdir()
    record_bootstrap_stage(log_path, "plugin_invoked", "started")
    record_bootstrap_stage(log_path, "plugin_load", "succeeded")
    record_bootstrap_stage(log_path, "sidecar_spawn", "succeeded")
    record_bootstrap_stage(log_path, "bootstrap_complete", "succeeded")
    (registry_dir / "services.json").write_text(
        json.dumps(
            [
                {"instance_id": "stale", "dcc_type": "maya", "pid": 9000},
                {
                    "instance_id": "maya-4125",
                    "dcc_type": "maya",
                    "pid": 5000,
                    "host_pid": 4125,
                    "metadata": {"mcp_url": "http://127.0.0.1:49152/mcp"},
                },
            ]
        ),
        encoding="utf-8",
    )

    result = probe_gui_readiness(
        log_path=log_path,
        registry_dir=registry_dir,
        maya_pid=4125,
        timeout_secs=0,
    )

    assert result["ready"] is True
    assert result["failure_reason"] is None
    assert result["instance"] == {
        "instance_id": "maya-4125",
        "dcc_type": "maya",
        "pid": 5000,
        "host_pid": 4125,
        "mcp_url": "http://127.0.0.1:49152/mcp",
    }
    assert result["next_action"] == {"action": "use_registered_instance", "instance_id": "maya-4125"}


def test_probe_rejects_a_registry_row_for_a_different_maya_pid(tmp_path) -> None:
    log_path = tmp_path / "bootstrap.jsonl"
    registry_dir = tmp_path / "registry"
    registry_dir.mkdir()
    record_bootstrap_stage(log_path, "bootstrap_complete", "succeeded")
    (registry_dir / "services.json").write_text(
        json.dumps([{"instance_id": "other-maya", "dcc_type": "maya", "host_pid": 9000}]),
        encoding="utf-8",
    )

    result = probe_gui_readiness(
        log_path=log_path,
        registry_dir=registry_dir,
        maya_pid=4125,
        timeout_secs=0,
    )

    assert result["ready"] is False
    assert result["failure_reason"] == "registry_registration_failed"
    assert result["next_action"]["maya_pid"] == 4125


def test_probe_ignores_malformed_registry_rows_instead_of_crashing(tmp_path) -> None:
    log_path = tmp_path / "bootstrap.jsonl"
    registry_dir = tmp_path / "registry"
    registry_dir.mkdir()
    record_bootstrap_stage(log_path, "bootstrap_complete", "succeeded")
    (registry_dir / "services.json").write_text(
        json.dumps(
            [
                {"dcc_type": None, "metadata": ["not", "a", "mapping"]},
                {"dcc_type": "maya", "pid": [4125]},
            ]
        ),
        encoding="utf-8",
    )

    result = probe_gui_readiness(
        log_path=log_path,
        registry_dir=registry_dir,
        maya_pid=4125,
        timeout_secs=0,
    )

    assert result["ready"] is False
    assert result["failure_reason"] == "registry_registration_failed"


def test_probe_treats_invalid_registry_json_as_not_registered(tmp_path) -> None:
    log_path = tmp_path / "bootstrap.jsonl"
    registry_dir = tmp_path / "registry"
    registry_dir.mkdir()
    record_bootstrap_stage(log_path, "bootstrap_complete", "succeeded")
    (registry_dir / "services.json").write_text("{not-json", encoding="utf-8")

    result = probe_gui_readiness(
        log_path=log_path,
        registry_dir=registry_dir,
        maya_pid=4125,
        timeout_secs=0,
    )

    assert result["ready"] is False
    assert result["failure_reason"] == "registry_registration_failed"


def test_probe_rejects_non_finite_timeout(tmp_path) -> None:
    with pytest.raises(ValueError, match="timeout_secs must be finite"):
        probe_gui_readiness(
            log_path=tmp_path / "bootstrap.jsonl",
            registry_dir=tmp_path / "registry",
            maya_pid=4125,
            timeout_secs=float("nan"),
        )


# Enough headroom for a CI runner to schedule the publisher thread: the row takes
# a few milliseconds to write, so 10 s is ~300x the work instead of the 16x that
# made this test flaky on the coverage-instrumented macOS ARM64 lane.
PUBLISH_TIMEOUT_SECS = 10.0


def test_probe_waits_only_until_the_target_registry_row_becomes_ready(tmp_path, monkeypatch) -> None:
    log_path = tmp_path / "bootstrap.jsonl"
    registry_dir = tmp_path / "registry"
    first_probe_done = threading.Event()
    row_published = threading.Event()

    def publish_bootstrap_result() -> None:
        # Publish only after the probe has taken its first look, so the waiting
        # path is exercised deterministically rather than racing the publisher
        # thread against the probe deadline.
        if not first_probe_done.wait(timeout=PUBLISH_TIMEOUT_SECS):
            return
        registry_dir.mkdir()
        record_bootstrap_stage(log_path, "plugin_invoked", "started")
        record_bootstrap_stage(log_path, "plugin_load", "succeeded")
        record_bootstrap_stage(log_path, "bootstrap_complete", "succeeded")
        (registry_dir / "services.json").write_text(
            json.dumps([{"instance_id": "maya-ready", "dcc_type": "maya", "pid": 4125}]),
            encoding="utf-8",
        )
        row_published.set()

    probe_once = gui_bootstrap._probe_gui_readiness_once

    def probe_once_and_release_publisher(**kwargs):
        outcome = probe_once(**kwargs)
        first_probe_done.set()
        return outcome

    monkeypatch.setattr(gui_bootstrap, "_probe_gui_readiness_once", probe_once_and_release_publisher)
    publisher = threading.Thread(target=publish_bootstrap_result)
    publisher.start()
    started = time.monotonic()
    result = probe_gui_readiness(
        log_path=log_path,
        registry_dir=registry_dir,
        maya_pid=4125,
        timeout_secs=PUBLISH_TIMEOUT_SECS,
        poll_interval_secs=0.005,
    )
    elapsed = time.monotonic() - started
    publisher.join(timeout=PUBLISH_TIMEOUT_SECS)

    assert first_probe_done.is_set()
    assert row_published.wait(timeout=PUBLISH_TIMEOUT_SECS) is True
    assert result["ready"] is True
    assert result["instance"]["instance_id"] == "maya-ready"
    assert elapsed < PUBLISH_TIMEOUT_SECS


@pytest.mark.parametrize("case", ["dirty", "bad_registry", "missing_rule"])
def test_unknown_or_dirty_gui_state_never_authorizes_a_fresh_process(tmp_path, monkeypatch, case):
    _install_fake_reuse_rule(monkeypatch, "new_scene")
    if case == "missing_rule":
        monkeypatch.setitem(sys.modules, "dcc_mcp_core._runtime.instance_reuse", None)
    executable = tmp_path / "maya.exe"
    executable.touch()
    row = {
        "dcc_type": "maya",
        "host_pid": 4055,
        "port": 18081,
        "instance_id": "aaaaaaaa-bbbb-4ccc-8ddd-eeeeeeeeeeee",
        "metadata": {"dispatch_status": "ready", "scene_dirty": True},
    }
    contents = "{" if case == "bad_registry" else json.dumps([row])
    (tmp_path / "services.json").write_text(contents, encoding="utf-8")
    monkeypatch.setattr(gui_bootstrap.subprocess, "Popen", MagicMock(side_effect=AssertionError))
    monkeypatch.setattr(gui_bootstrap, "_call_tool", MagicMock(side_effect=AssertionError))
    result = launch_maya_gui(maya_executable=executable, registry_base=tmp_path, replace_scene=True)
    assert result["reuse_action"] == "blocked"
    assert not result["ready"]


@pytest.mark.parametrize(
    "terminal",
    [
        {"core_job_id": "wrong-job", "status": "completed", "result": {"success": True}},
        {"tool": "other", "status": "completed", "result": {"success": True}},
        {"status": "cancelled"},
        {"status": "failed"},
        {"status": "completed", "result": {"success": False}},
        {"status": "completed", "result": {}},
    ],
)
def test_scene_reuse_never_replays_or_accepts_an_unconfirmed_job(monkeypatch, terminal):
    responses = [
        {"ok": True, "result": {"content": [{"type": "text", "text": '{"loaded":true}'}]}},
        {"ok": True, "result": {"structuredContent": {"core_job_id": "job-a"}}},
        {
            "ok": True,
            "result": {
                "structuredContent": {
                    "core_job_id": "job-a",
                    "tool": "maya_scene__new_scene",
                    **terminal,
                }
            },
        },
    ]
    call = MagicMock(side_effect=responses)
    monkeypatch.setattr(gui_bootstrap, "_call_tool", call)
    result = gui_bootstrap._new_scene_on_instance("http://127.0.0.1:18080/mcp", 1)
    assert not result["ok"]
    assert result["core_job_id"] == "job-a"
    assert [item[0][1] for item in call.call_args_list] == [
        "load_skill",
        "maya_scene__new_scene",
        "jobs_get_status",
    ]


def test_scene_reuse_requires_confirmed_skill_load(monkeypatch):
    call = MagicMock(return_value={"ok": True, "result": {"loaded": False}})
    monkeypatch.setattr(gui_bootstrap, "_call_tool", call)
    assert not gui_bootstrap._new_scene_on_instance("http://127.0.0.1:18080/mcp", 1)["ok"]
    call.assert_called_once()


def test_scene_timeout_after_submission_preserves_job_identity(monkeypatch):
    clock = MagicMock()
    clock.monotonic.side_effect = [0, 0, 0, 2]
    monkeypatch.setattr(gui_bootstrap, "time", clock)
    call = MagicMock(
        side_effect=[
            {"ok": True, "result": {"loaded": True}},
            {"ok": True, "result": {"core_job_id": "pending-a"}},
        ]
    )
    monkeypatch.setattr(gui_bootstrap, "_call_tool", call)
    result = gui_bootstrap._new_scene_on_instance("http://127.0.0.1:18080/mcp", 1)
    assert result["ok"] is False
    assert result["core_job_id"] == "pending-a"
    assert call.call_count == 2

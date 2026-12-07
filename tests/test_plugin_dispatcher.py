"""Tests for plugin host-dispatcher resolution (PIP-2570)."""

# Import future modules
from __future__ import annotations

# Import built-in modules
import sys
import types
from pathlib import Path
from unittest.mock import MagicMock, patch

# Import third-party modules
import pytest

from dcc_mcp_maya._plugin_dispatcher import (
    BACKEND_STANDALONE,
    PluginDispatcherError,
    resolve_embedded_plugin_startup,
    resolve_plugin_host_startup,
)


class TestResolveEmbeddedPluginStartup:
    """The plug-in never drives a host dispatcher off Maya's main thread."""

    def test_batch_load_uses_cooperative_standalone_without_host_dispatcher(self):
        host_startup = MagicMock(name="resolve_plugin_host_startup")
        with patch.dict(resolve_embedded_plugin_startup.__globals__, {"resolve_plugin_host_startup": host_startup}):
            startup = resolve_embedded_plugin_startup(is_batch=True)

        host_startup.assert_not_called()
        assert startup.dispatcher is None
        assert startup.host is None
        assert startup.ui_pump is None
        assert startup.backend == BACKEND_STANDALONE

    def test_interactive_load_keeps_main_loop_host_dispatcher(self):
        expected = MagicMock(name="startup")
        host_startup = MagicMock(name="resolve_plugin_host_startup", return_value=expected)
        with patch.dict(resolve_embedded_plugin_startup.__globals__, {"resolve_plugin_host_startup": host_startup}):
            startup = resolve_embedded_plugin_startup(is_batch=False)

        host_startup.assert_called_once_with(is_batch=False)
        assert startup is expected


class TestResolvePluginHostStartup:
    def test_uses_core_queue_dispatcher_when_callable(self):
        dispatcher_instance = MagicMock(name="queue-dispatcher")
        host_mod = types.ModuleType("dcc_mcp_core.host")
        host_mod.BlockingDispatcher = MagicMock(name="BlockingDispatcher")
        host_mod.QueueDispatcher = MagicMock(return_value=dispatcher_instance)

        with patch.dict(
            sys.modules,
            {
                "dcc_mcp_core.host": host_mod,
            },
        ):
            startup = resolve_plugin_host_startup(is_batch=False)

        assert startup.dispatcher is dispatcher_instance
        assert startup.host is not None
        assert startup.ui_pump is None
        assert startup.backend == "core-rust"
        host_mod.QueueDispatcher.assert_called_once_with()

    def test_falls_back_when_core_dispatcher_is_none(self):
        host_mod = types.ModuleType("dcc_mcp_core.host")
        host_mod.BlockingDispatcher = MagicMock(name="BlockingDispatcher")
        host_mod.QueueDispatcher = None

        ui_dispatcher = MagicMock(name="MayaUiDispatcher")
        ui_pump = MagicMock(name="MayaUiPump")

        with patch.dict(sys.modules, {"dcc_mcp_core.host": host_mod}), patch(
            "dcc_mcp_maya.dispatcher.create_dispatcher",
            return_value=(ui_dispatcher, ui_pump),
        ):
            type(ui_dispatcher).__name__ = "MayaUiDispatcher"
            startup = resolve_plugin_host_startup(is_batch=False)

        assert startup.dispatcher is ui_dispatcher
        assert startup.ui_pump is ui_pump
        assert startup.host is None
        assert startup.backend == "python-fallback"

    def test_falls_back_to_standalone_in_batch_mode(self):
        host_mod = types.ModuleType("dcc_mcp_core.host")
        host_mod.BlockingDispatcher = None
        host_mod.QueueDispatcher = MagicMock(name="QueueDispatcher")

        standalone = MagicMock(name="MayaStandaloneDispatcher")
        type(standalone).__name__ = "MayaStandaloneDispatcher"

        with patch.dict(sys.modules, {"dcc_mcp_core.host": host_mod}), patch(
            "dcc_mcp_maya.dispatcher.create_dispatcher",
            return_value=(standalone, None),
        ):
            startup = resolve_plugin_host_startup(is_batch=True)

        assert startup.dispatcher is standalone
        assert startup.host is None
        assert startup.ui_pump is None
        assert startup.backend == "python-fallback"

    def test_fail_fast_when_core_and_fallback_unavailable(self):
        host_mod = types.ModuleType("dcc_mcp_core.host")
        host_mod.BlockingDispatcher = None
        host_mod.QueueDispatcher = None

        with patch.dict(sys.modules, {"dcc_mcp_core.host": host_mod}), patch(
            "dcc_mcp_maya.dispatcher.create_dispatcher",
            side_effect=RuntimeError("maya.cmds missing"),
        ):
            with pytest.raises(PluginDispatcherError) as excinfo:
                resolve_plugin_host_startup(is_batch=False)

        err = excinfo.value
        detail = err.as_dict()
        assert detail["error"] == "dispatcher-unavailable"
        assert detail["context"]["core_version"] not in ("", "unknown")
        assert detail["context"]["possible_solutions"]


def _plugin_adapter_modules(startup):
    """Build a self-contained ``dcc_mcp_maya`` module tree for plugin startup tests.

    The plugin resolves its dispatcher helpers through ``import`` at call time.
    Injecting dedicated fake modules into ``sys.modules`` keeps the test from
    ever reaching the real host adapter (whose ``start()`` requires a live Qt
    application) regardless of import order in the wider test suite.
    """
    adapter = types.ModuleType("dcc_mcp_maya._plugin_dispatcher")
    adapter.resolve_plugin_host_startup = MagicMock(return_value=startup)
    adapter.resolve_embedded_plugin_startup = MagicMock(return_value=startup)
    adapter.install_plugin_host_startup = MagicMock()
    adapter.PluginDispatcherError = type("PluginDispatcherError", (RuntimeError,), {})

    hygiene = types.ModuleType("dcc_mcp_maya._maya_commandport_hygiene")
    hygiene.configure_commandport_hygiene = MagicMock()

    package = types.ModuleType("dcc_mcp_maya")
    package.__path__ = []
    package.start_server = MagicMock(return_value=MagicMock())
    package._plugin_dispatcher = adapter
    package._maya_commandport_hygiene = hygiene

    return {
        "dcc_mcp_maya": package,
        "dcc_mcp_maya._plugin_dispatcher": adapter,
        "dcc_mcp_maya._maya_commandport_hygiene": hygiene,
    }, package.start_server


class TestPluginStartHostLifecycle:
    def test_start_impl_skips_host_start_in_batch_mode(self, monkeypatch):
        import importlib.util

        plugin_path = Path(__file__).resolve().parents[1] / "maya" / "plugin" / "dcc_mcp_maya_plugin.py"
        fake_maya = MagicMock(name="maya")
        fake_cmds = MagicMock(name="maya.cmds")
        fake_maya.cmds = fake_cmds
        fake_cmds.about.side_effect = lambda **kw: True if kw.get("batch") else "2024"
        fake_om = MagicMock(name="maya.api.OpenMaya")
        modules = {
            "maya": fake_maya,
            "maya.cmds": fake_cmds,
            "maya.api": MagicMock(),
            "maya.api.OpenMaya": fake_om,
            "maya.utils": MagicMock(),
        }
        host = MagicMock(name="MayaHost")
        host.is_background.return_value = True
        dispatcher = MagicMock(name="BlockingDispatcher")
        startup = MagicMock(dispatcher=dispatcher, host=host, ui_pump=None, backend="core-rust")

        adapter_modules, start_server = _plugin_adapter_modules(startup)
        modules.update(adapter_modules)
        with patch.dict(sys.modules, modules):
            spec = importlib.util.spec_from_file_location("_dcc_mcp_maya_plugin_batch_test", plugin_path)
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            try:
                monkeypatch.setattr(mod, "_export_worker_env", lambda: None)
                monkeypatch.setattr(mod, "_enable_faulthandler_for_plugin", lambda: None)
                monkeypatch.setattr(
                    mod,
                    "_resolve_config",
                    lambda: {
                        "port": 0,
                        "server_name": "maya-mcp",
                        "gateway_port": 0,
                        "registry_dir": None,
                        "dcc_version": "2024",
                    },
                )
                monkeypatch.setattr(mod, "_post_start", lambda _cfg: True)
                mod._start_impl()
                start_server.assert_called_once()
                host.start.assert_not_called()
            finally:
                sys.modules.pop("_dcc_mcp_maya_plugin_batch_test", None)

    def test_start_impl_starts_host_in_interactive_mode(self, monkeypatch):
        import importlib.util

        plugin_path = Path(__file__).resolve().parents[1] / "maya" / "plugin" / "dcc_mcp_maya_plugin.py"
        fake_maya = MagicMock(name="maya")
        fake_cmds = MagicMock(name="maya.cmds")
        fake_maya.cmds = fake_cmds
        fake_cmds.about.side_effect = lambda **kw: False if kw.get("batch") else "2024"
        fake_om = MagicMock(name="maya.api.OpenMaya")
        modules = {
            "maya": fake_maya,
            "maya.cmds": fake_cmds,
            "maya.api": MagicMock(),
            "maya.api.OpenMaya": fake_om,
            "maya.utils": MagicMock(),
        }
        host = MagicMock(name="MayaHost")
        host.is_background.return_value = False
        dispatcher = MagicMock(name="QueueDispatcher")
        startup = MagicMock(dispatcher=dispatcher, host=host, ui_pump=None, backend="core-rust")

        adapter_modules, start_server = _plugin_adapter_modules(startup)
        modules.update(adapter_modules)
        with patch.dict(sys.modules, modules):
            spec = importlib.util.spec_from_file_location("_dcc_mcp_maya_plugin_gui_test", plugin_path)
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            try:
                monkeypatch.setattr(mod, "_export_worker_env", lambda: None)
                monkeypatch.setattr(mod, "_enable_faulthandler_for_plugin", lambda: None)
                monkeypatch.setattr(
                    mod,
                    "_resolve_config",
                    lambda: {
                        "port": 0,
                        "server_name": "maya-mcp",
                        "gateway_port": 0,
                        "registry_dir": None,
                        "dcc_version": "2024",
                    },
                )
                monkeypatch.setattr(mod, "_post_start", lambda _cfg: True)
                mod._start_impl()
                start_server.assert_called_once()
                host.start.assert_called_once_with()
            finally:
                sys.modules.pop("_dcc_mcp_maya_plugin_gui_test", None)

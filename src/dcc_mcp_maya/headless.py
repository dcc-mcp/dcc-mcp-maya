"""Foreground Mayapy serving through Core's owning-thread dispatcher."""

from __future__ import annotations

import threading
from typing import Callable, List, Optional

from dcc_mcp_core import __version__ as core_version
from dcc_mcp_core.host import BlockingDispatcher

from dcc_mcp_maya._version_contract import Version
from dcc_mcp_maya.host import MayaHost
from dcc_mcp_maya.server import MayaMcpServer, stop_server


def _retire_autoloaded_plugin_server() -> None:
    """Release any server auto-loaded by ``userSetup.py`` in this PID.

    When ``dcc-mcp-maya`` is installed in Maya's module path, calling
    ``maya.standalone.initialize()`` before ``serve_headless()`` executes
    ``userSetup.py``, which loads ``dcc_mcp_maya_plugin`` and starts the
    singleton server holding ``dcc-mcp-maya-<pid>-jobs.db``. Retiring that
    auto-loaded server first lets the owning-thread ``BlockingDispatcher``
    server take clean ownership of this ``mayapy`` process.
    """
    try:
        import maya.cmds as cmds  # noqa: PLC0415
    except ImportError:
        cmds = None

    if cmds is not None:
        eval_deferred = getattr(cmds, "evalDeferred", None)
        if callable(eval_deferred):
            try:
                eval_deferred("pass")
            except Exception:
                pass
        plugin_info = getattr(cmds, "pluginInfo", None)
        unload_plugin = getattr(cmds, "unloadPlugin", None)
        if callable(plugin_info) and callable(unload_plugin):
            try:
                if plugin_info("dcc_mcp_maya_plugin", query=True, loaded=True):
                    unload_plugin("dcc_mcp_maya_plugin", force=True)
            except Exception:
                pass

    # ``stop_server()`` is a no-op when no singleton exists; it checks the
    # list-backed holder under the server lock. Call it unconditionally so a
    # leftover auto-loaded server is released even when the plug-in unload
    # above failed or was unavailable.
    try:
        stop_server()
    except Exception:
        pass


def serve_headless(
    *,
    port: Optional[int] = None,
    gateway_port: Optional[int] = None,
    registry_dir: Optional[str] = None,
    extra_skill_paths: Optional[List[str]] = None,
    stop_event: Optional[threading.Event] = None,
    on_started: Optional[Callable[[MayaMcpServer], None]] = None,
) -> None:
    """Serve initialized batch Maya; pump tools on this calling main thread.

    The caller owns Maya standalone initialization. This function owns only
    its server and dispatcher, and never starts the host's background driver.
    """
    if threading.current_thread() is not threading.main_thread():
        raise RuntimeError("serve_headless() must run on Mayapy's main thread")
    if Version(core_version) < Version("0.19.64"):
        raise RuntimeError("serve_headless() requires dcc-mcp-core>=0.19.64 for standalone instance registration")
    dispatcher = BlockingDispatcher()
    host = MayaHost(dispatcher)
    if not host.is_background():
        host.stop()
        raise RuntimeError("serve_headless() requires initialized batch Maya; use start_server() in the GUI")
    _retire_autoloaded_plugin_server()
    server = None
    try:
        server = MayaMcpServer(
            port=port,
            gateway_port=gateway_port,
            registry_dir=registry_dir,
            host_dispatcher=dispatcher,
            instance_type="standalone",
        )
        server.register_builtin_actions(extra_skill_paths=extra_skill_paths)
        server.start()
        if on_started is not None:
            on_started(server)
        host.run_headless(stop_event=stop_event)
    finally:
        try:
            if server is not None:
                server.stop()
        finally:
            host.stop()

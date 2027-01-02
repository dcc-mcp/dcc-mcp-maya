"""MayaMcpServer — embedded MCP Streamable HTTP server for Maya.

Composition root after the issue #127 SRP decomposition.  The heavy
lifting lives in private sibling modules so this file stays focused on
wiring:

================  ===========================================================
Module            Responsibility
================  ===========================================================
``_env``          ``DCC_MCP_MAYA_*`` env-var resolution
``_executor``    In-process skill execution + handler registration
``_skill_loader`` Minimal-mode skill loading (constants + loaders)
``_version_probe`` Maya availability + version string detection
``_version_check`` Runtime version provenance + drift self-check
``_transport``    ``TransportManager`` wrappers (bind/find/rank)
``_pyexec``       ``DCC_MCP_PYTHON_EXECUTABLE`` auto-correction (#125)
================  ===========================================================

All public surface is preserved 1:1.
"""

# Import future modules
from __future__ import annotations

# Import built-in modules
import logging
import os
import sys
import threading
from dataclasses import dataclass, replace
from pathlib import Path
from typing import TYPE_CHECKING, Any, Dict, List, Optional

# Import third-party modules
from dcc_mcp_core import DccServerOptions, HostExecutionBridge, scan_and_load_strict
from dcc_mcp_core.factory import create_dcc_server
from dcc_mcp_core.server_base import DccServerBase

# Import local modules
from dcc_mcp_maya import (
    _env,
    _executor,
    _native_mcp_reporter,
    _native_mcp_watch,
    _project_tools,
    _readiness,
    _resources,
    _skill_loader,
    _transport,
    _version_check,
    _version_probe,
)
from dcc_mcp_maya.__version__ import __version__
from dcc_mcp_maya._pyexec import auto_correct as _auto_correct_pyexec
from dcc_mcp_maya._version_check import run_version_self_check
from dcc_mcp_maya.capability_manifest import (
    MayaCapabilityManifestBuilder,
    build_manifest_payload,
    register_capability_mcp_tool,
)
from dcc_mcp_maya.context_snapshot import (
    MayaContextSnapshotProvider,
    collect_gateway_metadata,
)
from dcc_mcp_maya.host import MayaCallableDispatcher

try:
    from dcc_mcp_core.factory import snapshot_instance_id as _snapshot_instance_id
except ImportError:  # Supported older Core releases do not expose this API.
    _snapshot_instance_id = None

if TYPE_CHECKING:
    from dcc_mcp_core.server import UiControlRuntimeOptions

logger = logging.getLogger(__name__)

#: Fallback MCP HTTP port (``0`` = let the OS choose).  Re-exported from
#: :mod:`dcc_mcp_maya._env` so the env-var resolver and the public constant
#: cannot drift apart.
DEFAULT_PORT = _env.DEFAULT_PORT
DEFAULT_SERVER_VERSION = __version__

#: Built-in skills directory shipped with this package.
_BUILTIN_SKILLS_DIR = Path(__file__).resolve().parent / "skills"


def _logger_has_closed_stream(target_logger: logging.Logger) -> bool:
    """Return true when a handler in the propagation chain cannot write."""
    current: Optional[logging.Logger] = target_logger
    while current is not None:
        for handler in current.handlers:
            stream = getattr(handler, "stream", None)
            if stream is not None and getattr(stream, "closed", False):
                return True
        if not current.propagate:
            break
        current = current.parent
    return False


def _log_dispatcher_shutdown(dcc_name: str, signalled: Any) -> None:
    """Best-effort dispatcher shutdown log for late interpreter teardown."""
    if _logger_has_closed_stream(logger):
        return
    logger.info(
        "[%s] dispatcher.shutdown signalled %s job(s)",
        dcc_name,
        0 if signalled is None else signalled,
    )


@dataclass
class MayaServerOptions:
    """Maya adapter options collapsed for the core 0.17.31 server contract.

    ``port=None`` means "unspecified": :meth:`to_core_options` resolves it via
    :func:`dcc_mcp_maya._env.resolve_port` (``DCC_MCP_MAYA_PORT``, then
    :data:`DEFAULT_PORT`) so a concrete integer always reaches
    ``DccServerOptions.from_env``.
    """

    port: Optional[int] = None
    server_name: str = "maya-mcp"
    server_version: str = DEFAULT_SERVER_VERSION
    gateway_port: Optional[int] = None
    registry_dir: Optional[str] = None
    dcc_version: Optional[str] = None
    scene: Optional[str] = None
    enable_gateway_failover: Optional[bool] = None
    metrics_enabled: Optional[bool] = None
    job_storage_path: Optional[str] = None
    job_recovery: Optional[str] = None
    dcc_pid: Optional[int] = None
    dcc_window_title: Optional[str] = None
    dcc_window_handle: Optional[int] = None
    enable_workflows: Optional[bool] = None
    host_dispatcher: Optional[Any] = None
    readiness_timeout_secs: Optional[int] = None
    instance_type: Optional[str] = None
    ui_control: Optional[UiControlRuntimeOptions] = None

    def to_core_options(self) -> DccServerOptions:
        _validate_ui_control(self.ui_control)
        return DccServerOptions.from_env(
            dcc_name="maya",
            builtin_skills_dir=_BUILTIN_SKILLS_DIR,
            port=_env.resolve_port(self.port),
            server_name=self.server_name,
            server_version=self.server_version,
            gateway_port=self.gateway_port,
            registry_dir=self.registry_dir,
            dcc_version=self.dcc_version,
            scene=self.scene,
            enable_gateway_failover=_env.resolve_enable_gateway_failover(
                self.enable_gateway_failover,
                default=True,
            ),
            dcc_pid=self.dcc_pid,
            dcc_window_title=self.dcc_window_title,
            dcc_window_handle=self.dcc_window_handle,
            **({"instance_type": self.instance_type} if self.instance_type is not None else {}),
            **({"ui_control": self.ui_control} if self.ui_control is not None else {}),
        )


class MayaMcpServer(DccServerBase):
    """MCP Streamable HTTP server embedded inside Maya.

    Thin composition root that extends
    :class:`~dcc_mcp_core.server_base.DccServerBase` with Maya-specific
    behaviour:

    * Maya built-in skills directory (``skills/``).
    * Maya version detection via :func:`_version_probe.get_maya_version_string`.
    * Minimal-mode startup — only core skills are loaded; the rest
      remain as ``__skill__`` stubs for progressive activation.
    * In-process skill execution via :mod:`_executor`.
    * Maya-specific :class:`TransportManager` wrappers (delegated to
      :mod:`_transport`).
    * Prometheus ``/metrics`` endpoint (issue #87) and SQLite job
      persistence (issue #89) — env vars resolved by :mod:`_env`.

    Example::

        server = MayaMcpServer()
        server.register_builtin_actions()
        handle = server.start()
        print(handle.mcp_url())    # exact OS-assigned instance endpoint
        handle.shutdown()
    """

    def __init__(
        self,
        port: Optional[int] = None,
        server_name: str = "maya-mcp",
        server_version: str = DEFAULT_SERVER_VERSION,
        gateway_port: Optional[int] = None,
        registry_dir: Optional[str] = None,
        dcc_version: Optional[str] = None,
        scene: Optional[str] = None,
        enable_gateway_failover: Optional[bool] = None,
        metrics_enabled: Optional[bool] = None,
        job_storage_path: Optional[str] = None,
        job_recovery: Optional[str] = None,
        dcc_pid: Optional[int] = None,
        dcc_window_title: Optional[str] = None,
        dcc_window_handle: Optional[int] = None,
        enable_workflows: Optional[bool] = None,
        host_dispatcher: Optional[Any] = None,
        readiness_timeout_secs: Optional[int] = None,
        options: Optional[MayaServerOptions] = None,
        instance_type: Optional[str] = None,
        ui_control: Optional[UiControlRuntimeOptions] = None,
    ) -> None:
        if options is None:
            options = MayaServerOptions(
                port=port,
                server_name=server_name,
                server_version=server_version,
                gateway_port=gateway_port,
                registry_dir=registry_dir,
                dcc_version=dcc_version,
                scene=scene,
                enable_gateway_failover=enable_gateway_failover,
                metrics_enabled=metrics_enabled,
                job_storage_path=job_storage_path,
                job_recovery=job_recovery,
                dcc_pid=dcc_pid,
                dcc_window_title=dcc_window_title,
                dcc_window_handle=dcc_window_handle,
                enable_workflows=enable_workflows,
                host_dispatcher=host_dispatcher,
                readiness_timeout_secs=readiness_timeout_secs,
                instance_type=instance_type,
                ui_control=ui_control,
            )
        elif ui_control is not None and ui_control != options.ui_control:
            raise BootstrapConfigurationError("ui_control conflicts with MayaServerOptions")

        super().__init__(options=options.to_core_options())

        metrics_enabled = options.metrics_enabled
        job_storage_path = options.job_storage_path
        job_recovery = options.job_recovery
        enable_workflows = options.enable_workflows
        gateway_port = options.gateway_port
        enable_gateway_failover = _env.resolve_enable_gateway_failover(
            options.enable_gateway_failover,
            default=True,
        )
        host_dispatcher = options.host_dispatcher
        readiness_timeout_secs = options.readiness_timeout_secs

        # ── Prometheus metrics (issue #87) ──────────────────────────────
        if _env.resolve_metrics_enabled(metrics_enabled):
            self._config.enable_prometheus = True
            logger.info("[%s] Prometheus /metrics endpoint enabled", "maya")

        # ── Job persistence + notifications (issue #89) ─────────────────
        effective_job_path = _env.resolve_job_storage(job_storage_path)
        if effective_job_path:
            self._config.job_storage_path = effective_job_path
            logger.info("[%s] Job storage: %s", "maya", effective_job_path)
        elif effective_job_path == "":
            # Explicit "disable persistence" — clear the path that
            # ``DccServerBase._init_job_persistence`` may have set.
            self._config.job_storage_path = ""

        self._job_recovery: str = _env.resolve_job_recovery(job_recovery)
        # Propagate the chosen recovery policy into the inner Rust config so
        # the upstream JobRecoveryPolicy contract (dcc-mcp-core#567) actually
        # honours ``DCC_MCP_MAYA_JOB_RECOVERY=requeue`` instead of always
        # dropping interrupted jobs (issue #139).
        self._config.job_recovery = self._job_recovery
        if self._job_recovery == "requeue":
            logger.info("[%s] Job recovery policy: requeue idempotent interrupted jobs", "maya")

        # ── Workflow engine (issue #139 / dcc-mcp-core#565) ─────────────
        if _env.resolve_enable_workflows(enable_workflows):
            try:
                self._config.enable_workflows = True
                logger.info(
                    "[%s] Workflow engine enabled (workflows.run / .resume / .list_runs)",
                    "maya",
                )
            except Exception as exc:  # noqa: BLE001
                logger.warning(
                    "[%s] Could not enable workflows on inner config: %s",
                    "maya",
                    exc,
                )

        if gateway_port == 0 or (gateway_port is None and not enable_gateway_failover):
            self._config.gateway_port = 0

        # Host dispatcher attached by the plugin/bootstrap.  The core
        # HostExecutionBridge is the single adapter-facing execution path
        # for direct host callables and in-process skill scripts.
        # Version provenance snapshot filled in by ``_run_version_self_check``
        # during ``start()`` (issue: dist metadata vs runtime ``__version__``).
        self._version_report: Optional[Dict[str, Any]] = None
        self._version_self_checked: bool = False

        self._maya_dispatcher: Any = None
        self._host_dispatcher: Any = None
        self._auto_ui_pump: Any = None
        self._execution_bridge: HostExecutionBridge

        # ── Runtime readiness binder (issue #184) ──────────────────────
        # Constructed *before* dispatcher attachment so ``attach_dispatcher``
        # can re-bind through ``self._readiness`` unconditionally — no
        # ``getattr`` guard, no ``try/except``.  Bound for real at the end
        # of ``__init__`` once the executor wiring is settled.
        self._readiness_timeout_secs: Optional[int] = _readiness.resolve_readiness_timeout_secs(readiness_timeout_secs)
        self._readiness: _readiness.ReadinessBinder = _readiness.ReadinessBinder(
            timeout_secs=self._readiness_timeout_secs,
        )

        if host_dispatcher is None:
            host_dispatcher = self._default_host_dispatcher()

        if host_dispatcher is not None:
            self.attach_dispatcher(host_dispatcher)
        else:
            self._register_execution_bridge(None)

        # ── Context snapshot + capability manifest (issues #163 / #165) ──
        # Maya-specific context provider feeds both:
        #   * the core post-tool ``append_context_snapshot`` wrapper, and
        #   * the per-DCC ``GET /v1/context`` REST endpoint.
        # The builder is instantiated here so it shares lifetime with the
        # server and can be exposed via ``_capability_builder`` for tests.
        self._snapshot_provider_impl: MayaContextSnapshotProvider = MayaContextSnapshotProvider()
        try:
            self.set_context_snapshot_provider(self._snapshot_provider_impl)
        except Exception as exc:  # noqa: BLE001
            logger.debug("[%s] set_context_snapshot_provider failed: %s", "maya", exc)

        self._capability_builder: MayaCapabilityManifestBuilder = MayaCapabilityManifestBuilder(
            dcc_name="maya",
            skill_lister=self.list_skills,
            action_lister=self.list_actions,
            is_loaded=self.is_skill_loaded,
            skill_info_lister=self.get_skill_info,
        )

        # ── Project-state persistence (issue #576 / core 0.14.21) ──────
        # Populated by :meth:`register_builtin_actions` once the inner
        # registry is fully wired.  ``None`` means the surface was
        # disabled by the operator (``DCC_MCP_MAYA_PROJECT_TOOLS=0``)
        # or the underlying core call failed at registration time.
        self._project_tools: Optional[_project_tools.ProjectToolsIntegration] = None

        # Bind the readiness binder now that the executor and dispatcher
        # state are settled.  ``attach_dispatcher`` above may have already
        # bound it (``bound_server is self``); :meth:`bind` is idempotent
        # so calling again is a no-op when the server is unchanged.
        self._readiness.bind(self)

        # ── Resource publishing (issue #187 / core 0.15.0) ─────────────
        # Populated by :meth:`register_builtin_actions` once the inner
        # ``McpHttpServer`` is fully constructed.  Hosts every Maya
        # call into ``server._server.resources()`` (per the resources-
        # API memory rule) so skill scripts and plugin code never
        # touch the raw ``ResourceHandle`` directly.
        self._resources: Optional[_resources.MayaResourceBinder] = None

    # ── Lifecycle additions ────────────────────────────────────────────

    def _default_host_dispatcher(self) -> Optional[Any]:
        """Create the implicit Maya dispatcher for direct ``start_server()`` calls.

        Batch / mayapy use the standalone dispatcher. Interactive Maya needs a
        UI dispatcher plus an idle pump so ``affinity: main`` tools marshal to
        the main thread even when callers do not pass ``host_dispatcher``.
        """
        standalone = self._default_standalone_dispatcher()
        if standalone is not None:
            return standalone

        try:
            import maya.cmds as cmds  # noqa: PLC0415

            is_batch = bool(cmds.about(batch=True))
        except Exception:  # noqa: BLE001
            return None

        if is_batch:
            return None

        try:
            from dcc_mcp_maya.dispatcher import MayaUiDispatcher, MayaUiPump  # noqa: PLC0415
        except Exception as exc:  # noqa: BLE001
            logger.warning("[%s] Could not create Maya UI dispatcher: %s", self._dcc_name, exc)
            return None

        dispatcher = MayaUiDispatcher()
        pump = MayaUiPump(dispatcher)
        self._auto_ui_pump = pump
        try:
            pump.install()
        except Exception as exc:  # noqa: BLE001
            logger.warning("[%s] Maya UI pump install failed: %s", self._dcc_name, exc)
        return dispatcher

    @staticmethod
    def _default_standalone_dispatcher() -> Optional[Any]:
        """Use the batch dispatcher automatically inside real mayapy.

        Plain Python and unit tests keep the historical inline path.  Real
        mayapy exposes ``maya.cmds`` but does not consistently report
        ``about(batch=True)`` after ``maya.standalone.initialize()``. It may
        also report Autodesk's internal ``python-bin`` as ``sys.executable``,
        so we recognise the loaded ``maya.standalone`` module too. In that
        environment we still need one serialized gateway into Maya APIs.
        """
        try:
            import maya.cmds as cmds  # noqa: PLC0415
        except Exception:  # noqa: BLE001
            return None
        executable = Path(sys.executable or "").name.lower()
        try:
            is_batch = bool(cmds.about(batch=True))
        except Exception:  # noqa: BLE001
            is_batch = False
        is_mayapy = executable in {"mayapy", "mayapy.exe"}
        is_standalone_module_loaded = "maya.standalone" in sys.modules
        if not (is_batch or is_mayapy or is_standalone_module_loaded):
            return None
        try:
            from dcc_mcp_maya.dispatcher import MayaStandaloneDispatcher  # noqa: PLC0415
        except Exception:  # noqa: BLE001
            return None
        return MayaStandaloneDispatcher()

    @staticmethod
    def _resolve_host_queue_dispatcher(dispatcher: Any, native_attached: bool) -> Any:
        """Resolve the underlying core queue dispatcher for ``HostExecutionBridge``."""
        if dispatcher is None:
            return None
        if native_attached:
            return dispatcher
        if callable(getattr(dispatcher, "post", None)) and callable(getattr(dispatcher, "tick", None)):
            return dispatcher
        nested = getattr(dispatcher, "host_dispatcher", None)
        if nested is not None and callable(getattr(nested, "post", None)) and callable(getattr(nested, "tick", None)):
            return nested
        return None

    def attach_dispatcher(self, dispatcher: Any) -> None:
        """Attach the Maya host dispatcher before skills are registered."""
        self._maya_dispatcher = dispatcher
        self._host_dispatcher = dispatcher
        if dispatcher is None:
            self._register_execution_bridge(None)
            return

        native_attached = False
        attach = getattr(self._server, "attach_dispatcher", None)
        if callable(attach):
            try:
                attach(dispatcher)
                native_attached = True
            except RuntimeError as exc:
                logger.debug("[%s] host dispatcher already attached: %s", self._dcc_name, exc)
                native_attached = True
            except TypeError as exc:
                logger.debug("[%s] dispatcher is not a native core dispatcher: %s", self._dcc_name, exc)
        bridge_dispatcher = MayaCallableDispatcher(dispatcher) if native_attached else dispatcher
        host_queue_dispatcher = self._resolve_host_queue_dispatcher(dispatcher, native_attached)
        self._register_execution_bridge(bridge_dispatcher, host_dispatcher=host_queue_dispatcher)

        # ── Readiness (issue #184) ─────────────────────────────────────
        # Re-bind through the readiness binder so a late
        # ``attach_dispatcher`` (e.g. plugin bootstrap wires the
        # dispatcher after ``MayaMcpServer.__init__`` ran) flips
        # ``dispatcher=true`` and schedules the dcc probe on the new
        # dispatcher.  The binder is always constructed before the
        # first dispatcher attachment inside ``__init__``.
        self._readiness.bound_server = None  # force re-bind
        self._readiness.bind(self)

    def _register_execution_bridge(self, dispatcher: Any, host_dispatcher: Any = None) -> None:
        kwargs: Dict[str, Any] = {
            "dispatcher": dispatcher,
            "runner": _executor.run_skill_script,
            "default_thread_affinity": "main",
        }
        if host_dispatcher is not None:
            kwargs["host_dispatcher"] = host_dispatcher
        try:
            self._execution_bridge = HostExecutionBridge(**kwargs)
        except TypeError:
            kwargs.pop("host_dispatcher", None)
            self._execution_bridge = HostExecutionBridge(**kwargs)
        self.register_host_execution_bridge(self._execution_bridge)

    def stop(self) -> None:
        """Stop the HTTP server and drain any attached Maya dispatcher.

        Order matters: the dispatcher is drained **before** the HTTP
        server shuts down so any thread blocked inside
        ``submit_callable`` observes the drained outcome
        (``Interrupted``) and returns before the HTTP handler that
        originally enqueued the job gives up and closes the response.
        """
        binding = getattr(self, "_native_mcp_binding", None)
        if binding is not None:
            binding.close()
            self._native_mcp_binding = None
        watch = getattr(self, "_native_mcp_watch", None)
        if watch is not None:
            watch.uninstall()
            self._native_mcp_watch = None
        dispatcher = self._maya_dispatcher
        disarm = getattr(dispatcher, "on_first_drain", None)
        if callable(disarm):
            disarm(None)
        if dispatcher is not None:
            try:
                shutdown = getattr(dispatcher, "shutdown", None)
                if callable(shutdown):
                    try:
                        signalled = shutdown("Interrupted")
                    except TypeError:
                        signalled = shutdown()
                    _log_dispatcher_shutdown(self._dcc_name, signalled)
            except Exception as exc:  # noqa: BLE001
                logger.warning(
                    "[%s] Error draining Maya dispatcher during stop(): %s",
                    self._dcc_name,
                    exc,
                )

        pump = getattr(self, "_auto_ui_pump", None)
        if pump is not None:
            try:
                uninstall = getattr(pump, "uninstall", None)
                if callable(uninstall):
                    uninstall()
            except Exception as exc:  # noqa: BLE001
                logger.debug("[%s] Error uninstalling Maya UI pump during stop(): %s", self._dcc_name, exc)
            finally:
                self._auto_ui_pump = None

        # Detach scriptJobs and pending throttle timers before the inner
        # Rust server tears down (issue #187).
        if self._resources is not None:
            try:
                self._resources.unbind()
            except Exception as exc:  # noqa: BLE001
                logger.debug("[%s] resources.unbind failed: %s", self._dcc_name, exc)

        super().stop()

    # ── Skill loading + executor wiring ────────────────────────────────

    def register_builtin_actions(
        self,
        extra_skill_paths: Optional[List[str]] = None,
        include_bundled: bool = True,
        minimal: Optional[bool] = None,
        strict_scan: Optional[bool] = None,
    ) -> "MayaMcpServer":
        """Discover Maya skills and attach Maya-specific core integrations."""
        minimal_mode = self._build_minimal_mode_config(minimal)
        report = self.run_registration(
            extra_skill_paths=extra_skill_paths,
            include_bundled=include_bundled,
            minimal=minimal,
            minimal_mode=minimal_mode,
            strict_scan=strict_scan,
        )
        logger.info(
            "[%s] builtin action registration completed success=%s phases=%s elapsed=%.3fs",
            self._dcc_name,
            report.success,
            len(report.outcomes),
            report.elapsed_secs,
        )
        return self

    def _register_core_builtin_actions(self, context: Any) -> None:
        """Run core skill discovery without re-entering Maya's phase pipeline."""
        minimal_mode = self._build_minimal_mode_config(context.minimal)
        self._configure_skill_load_transform()
        self._bind_native_mcp_metadata()
        super().register_builtin_actions(
            extra_skill_paths=context.extra_skill_paths,
            include_bundled=context.include_bundled,
            minimal_mode=minimal_mode,
        )

    def _configure_skill_load_transform(self) -> None:
        """Keep declared affinity enforcement in standalone as well as GUI mode."""
        self.clear_skill_load_transform()

    def _build_minimal_mode_config(self, minimal: Optional[bool]) -> Any:
        """Return Maya's core MinimalModeConfig or ``None`` for full mode."""
        if minimal is False:
            return None
        return _skill_loader.build_minimal_mode_config()

    def _run_strict_skill_scan_phase(self, context: Any) -> None:
        # Core's StrictSkillScanPhase calls this hook by name.
        if _env.resolve_strict_skill_scan(context.strict_scan):
            self._strict_skill_scan(context.extra_skill_paths, context.include_bundled)

    def _register_capability_manifest_tool(self, context: Any) -> None:
        try:
            register_capability_mcp_tool(self, builder=self._capability_builder)
        except Exception as exc:  # noqa: BLE001
            logger.debug("[%s] capability manifest MCP tool registration failed: %s", "maya", exc)

    def _attach_project_tools(self, context: Any) -> None:
        try:
            self._project_tools = _project_tools.attach_to_server(self)
        except Exception as exc:  # noqa: BLE001
            logger.debug("[%s] project tools registration failed: %s", "maya", exc)

    def _attach_resources(self, context: Any) -> None:
        try:
            self._resources = _resources.install_resources(
                self,
                snapshot_provider=self._snapshot_provider_impl.collect,
                busy_checker=_executor.is_busy,
            )
        except Exception as exc:  # noqa: BLE001
            logger.debug("[%s] resources registration failed: %s", "maya", exc)

    def _bind_native_mcp_metadata(self) -> None:
        """Publish the ``native_mcp_*`` contract into this server's registry row.

        The binding stages the keys into ``config.instance_metadata`` (read at
        registration) and pushes updates through
        ``handle.update_gateway_metadata`` whenever the reporter re-probes.
        The initial probe happens here, on the main thread, so the first
        registration already carries the contract.
        """
        if getattr(self, "_native_mcp_binding", None) is not None:
            return
        try:
            self._native_mcp_binding = _native_mcp_reporter.install_registry_binding(self)
            if self._native_mcp_binding is not None:
                # Publish the (possibly off-main-thread) sample directly so the
                # first registration does not depend on the reporter notifying
                # from the main thread.
                state = _native_mcp_reporter.get_reporter().snapshot(refresh=True)
                self._native_mcp_binding.publish(state)
                self._install_native_mcp_watch()
        except Exception as exc:  # noqa: BLE001 - never block startup
            logger.debug("[%s] native MCP metadata binding failed: %s", self._dcc_name, exc)

    def _install_native_mcp_watch(self) -> None:
        """Re-sample when Autodesk writes a contract-relevant ``mcp*`` optionVar."""
        if getattr(self, "_native_mcp_watch", None) is not None:
            return
        self._native_mcp_watch = _native_mcp_watch.NativeMcpStateWatch(_native_mcp_reporter.get_reporter())
        self._native_mcp_watch.install()

    def refresh_native_mcp_metadata(self) -> None:
        """Re-sample the native bridge (TTL-bounded); listeners publish changes."""
        try:
            _native_mcp_reporter.get_reporter().snapshot()
        except Exception as exc:  # noqa: BLE001
            logger.debug("[%s] native MCP metadata refresh failed: %s", self._dcc_name, exc)

    def _strict_skill_scan(
        self,
        extra_skill_paths: Optional[List[str]] = None,
        include_bundled: bool = True,
    ) -> None:
        """Re-scan with :func:`scan_and_load_strict` and raise on skipped dirs.

        Issue #138: surfaces silently-skipped skill directories at
        startup so packaging / CI failures are visible instead of
        appearing as missing tools at run-time.

        Raises
        ------
        ValueError
            When any skill directory failed validation. The exception
            message lists the offending directories.
        """
        scan_paths = self.collect_skill_search_paths(
            extra_paths=extra_skill_paths,
            include_bundled=include_bundled,
            filter_existing=True,
        )
        try:
            scan_and_load_strict(extra_paths=scan_paths, dcc_name=self._dcc_name)
        except ValueError:
            raise
        except Exception as exc:  # noqa: BLE001
            logger.warning(
                "[%s] strict skill scan unavailable, falling back to lenient discovery: %s",
                self._dcc_name,
                exc,
            )

    def load_skill(self, skill_name: str) -> bool:
        """Load *skill_name* and register in-process handlers for its actions.

        Extends the base implementation so dynamically-loaded skills
        (via the ``load_skill`` MCP tool) also get in-process Python
        handlers — not just skills loaded during startup via
        :meth:`register_builtin_actions`.

        The gateway capability index refreshes on its own schedule via the
        FileRegistry heartbeat; we deliberately do **not** call
        :meth:`publish_capability_snapshot` here because an unconditional
        ``update_gateway_metadata`` during load_skill was observed to
        perturb the registry's group-stub bookkeeping in multi-instance
        runs (dropping ``__group__scene-management`` after a sibling
        skill was loaded).  Callers that must force an immediate
        publish can invoke :meth:`publish_capability_snapshot` directly.
        """
        try:
            return bool(super().load_skill(skill_name))
        except Exception as exc:  # noqa: BLE001
            logger.debug("[%s] load_skill(%r) failed: %s", self._dcc_name, skill_name, exc)
            return False

    def unload_skill(self, skill_name: str) -> bool:
        """Unload *skill_name*.

        Wraps :meth:`DccServerBase.unload_skill`.  Like :meth:`load_skill`,
        we avoid calling :meth:`publish_capability_snapshot` automatically —
        see the note there for the multi-instance rationale.
        """
        try:
            return bool(super().unload_skill(skill_name))
        except Exception as exc:  # noqa: BLE001
            logger.debug("[%s] unload_skill(%r) failed: %s", self._dcc_name, skill_name, exc)
            return False

    def search_actions(self, *args: Any, **kwargs: Any) -> list:
        # Inject Maya-specific default for dcc_name
        if "dcc_name" not in kwargs:
            kwargs["dcc_name"] = self._dcc_name
        try:
            return list(super().search_actions(*args, **kwargs))
        except Exception as exc:  # noqa: BLE001
            logger.debug("[%s] search_actions failed: %s", self._dcc_name, exc)
            return []

    def unregister_skill(self, name: str, dcc_name: Optional[str] = None) -> None:
        try:
            super().unregister_skill(name, dcc_name=dcc_name)
        except Exception as exc:  # noqa: BLE001
            logger.debug("[%s] unregister_skill(%r) failed: %s", self._dcc_name, name, exc)

    def search_skills(
        self, query: Optional[str] = None, tags: Optional[list] = None, dcc: Optional[str] = None
    ) -> list:
        # Inject Maya-specific default for dcc
        if dcc is None:
            dcc = self._dcc_name
        try:
            return list(super().search_skills(query=query, tags=tags, dcc=dcc))
        except Exception as exc:  # noqa: BLE001
            logger.debug("[%s] search_skills failed: %s", self._dcc_name, exc)
            return []

    def get_skill_categories(self) -> list:
        try:
            return list(super().get_skill_categories())
        except Exception as exc:  # noqa: BLE001
            logger.debug("[%s] get_skill_categories failed: %s", self._dcc_name, exc)
            return []

    def get_skill_tags(self, dcc_name: str = "maya") -> list:
        try:
            return list(super().get_skill_tags(dcc_name=dcc_name))
        except Exception as exc:  # noqa: BLE001
            logger.debug("[%s] get_skill_tags failed: %s", self._dcc_name, exc)
            return []

    def is_skill_loaded(self, name: str) -> bool:
        try:
            return bool(super().is_skill_loaded(name))
        except Exception as exc:  # noqa: BLE001
            logger.debug("[%s] is_skill_loaded(%r) failed: %s", self._dcc_name, name, exc)
            return False

    def get_skill_info(self, name: str) -> Any:
        try:
            return super().get_skill_info(name)
        except Exception as exc:  # noqa: BLE001
            logger.debug("[%s] get_skill_info(%r) failed: %s", self._dcc_name, name, exc)
            return None

    # ── Lifecycle: start() + gateway capability metadata ───────────────

    def version_report(self) -> Dict[str, Any]:
        """Return the version provenance payload (see :mod:`_version_check`).

        Reports both the imported-module version (:data:`__version__`, which
        is also ``server_version`` in the MCP ``initialize`` response and in
        the gateway registry) and the installed distribution metadata for
        ``dcc-mcp-maya`` / ``dcc-mcp-core``.  Used by diagnostics and by
        :meth:`_run_version_self_check`; never raises — an unexpected failure
        yields an empty dict.
        """
        try:
            return _version_check.version_report()
        except Exception as exc:  # noqa: BLE001 - diagnostics must not break startup
            logger.debug("[%s] version report unavailable: %s", self._dcc_name, exc)
            return {}

    def _run_version_self_check(self) -> None:
        """Log the running versions once and warn when metadata disagrees.

        A host can end up with a stale ``.dist-info`` (or an editable install
        that was never upgraded) next to a newer module on ``sys.path``, so
        ``importlib.metadata.version("dcc-mcp-maya")`` and
        ``dcc_mcp_maya.__version__`` answer differently.  Silently accepting
        that makes bug reports and compatibility matrices untrustworthy, so
        the drift is logged as a warning with both paths.  The check never
        raises and never blocks startup; opt out with
        ``DCC_MCP_MAYA_VERSION_CHECK=0``.
        """
        if getattr(self, "_version_self_checked", False):
            return
        self._version_self_checked = True
        if not _env.resolve_version_check_enabled():
            return
        try:
            self._version_report = run_version_self_check(logger)
        except Exception as exc:  # noqa: BLE001 - never block startup on diagnostics
            logger.debug("[%s] version self-check skipped: %s", self._dcc_name, exc)

    def start(self) -> Any:
        """Start the HTTP server.

        The base class ``start()`` brings the Rust ``McpHttpServer`` up.
        The initial ``update_gateway_metadata`` publish is intentionally
        **deferred** until the first ``load_skill`` / ``unload_skill``
        call (or an explicit :meth:`publish_capability_snapshot`): pushing
        a half-formed snapshot during startup can clobber fresh
        FileRegistry entries written by sibling Maya instances that
        registered before the local election won.  The gateway's own
        heartbeat (5 s) publishes our metadata anyway.

        Before that, :meth:`_run_version_self_check` logs which adapter/core
        version is actually executing and warns on distribution drift.
        """
        self._run_version_self_check()
        handle = super().start()
        # An HTTP listener alone does not establish a working Maya dispatcher.
        # Publish only for this embedded handle after its host pump has run.
        dispatcher = self._maya_dispatcher
        arm = getattr(dispatcher, "on_first_drain", None)
        metadata = getattr(self._config, "instance_metadata", None) or {}
        if callable(arm) and "dispatch_status" not in metadata:

            def publish_ready() -> None:
                if self._handle is handle and self._maya_dispatcher is dispatcher:
                    try:
                        handle.update_gateway_metadata({"dispatch_status": "ready"})
                    except Exception as exc:  # noqa: BLE001
                        logger.warning("Could not publish Maya dispatcher readiness: %s", exc)

            arm(publish_ready)
        # Core seeds the embedded registry row before this binding can stage
        # host-observed state.  Republish once the handle exists so the first
        # row carries the native MCP contract immediately (issue #630).
        binding = getattr(self, "_native_mcp_binding", None)
        if binding is not None:
            binding.reconcile()
        return handle

    def _upgrade_to_gateway(self) -> bool:
        """Promote to gateway on the Maya UI thread when possible.

        :class:`~dcc_mcp_core.gateway_election.DccGatewayElection` runs on a
        daemon thread. The default implementation shuts down the inner HTTP
        handle and calls ``McpHttpServer.start()``, which uses Tokio
        ``Runtime::block_on`` — that path must match the initial bootstrap
        thread (Maya main thread) so promotion and MCP restart stay reliable.
        """

        def promoted() -> bool:
            result = parent_upgrade()
            # Promotion rebuilds the handle and re-registers with a fresh
            # instance id; reapply the contract to that new row.
            binding = getattr(self, "_native_mcp_binding", None)
            if binding is not None:
                binding.reconcile()
            return result

        parent_upgrade = super()._upgrade_to_gateway
        try:
            import maya.cmds as cmds  # noqa: PLC0415
            import maya.utils as mu  # noqa: PLC0415
        except ImportError:
            return promoted()

        try:
            if bool(cmds.about(batch=True)):
                return promoted()
        except Exception as exc:  # noqa: BLE001
            logger.warning("[%s] cmds.about(batch) failed during gateway promotion: %s", self._dcc_name, exc)
            return promoted()

        try:
            return bool(mu.executeInMainThreadWithResult(promoted))
        except Exception as exc:  # noqa: BLE001
            logger.warning(
                "[%s] executeInMainThreadWithResult gateway promotion failed: %s — falling back",
                self._dcc_name,
                exc,
            )
            return promoted()

    def publish_capability_snapshot(self, *, reason: str = "manual") -> bool:
        """Push current Maya context into the gateway registry.

        Returns ``True`` when :meth:`update_gateway_metadata` succeeded.  No
        exception escapes — this is a best-effort housekeeping call.

        ``reason`` is only used for log lines; it lets us trace **why** the
        capability index was bumped (startup / load_skill / unload_skill /
        manual).

        Safety
        ------
        When the context snapshot reports no actionable Maya state
        (``available=False``, empty scene, no version), the call is
        short-circuited.  This prevents clobbering existing FileRegistry
        entries with "empty" metadata during startup — the registry will
        pick up accurate values on the first meaningful scene change
        instead.
        """
        if not self.is_running:
            return False
        # Refresh the native MCP contract at the same cadence as the rest of
        # the capability snapshot.  The reporter caches for ~5 s, so this
        # costs at most one ``cmds.mcpBridge(query=True)`` per heartbeat.
        self.refresh_native_mcp_metadata()
        gateway_port = getattr(self._config, "gateway_port", 0)
        if not gateway_port or gateway_port <= 0:
            # Single-process mode: nothing to publish to.
            return False
        try:
            meta = collect_gateway_metadata(self._snapshot_provider_impl)
        except Exception as exc:  # noqa: BLE001
            logger.debug("[%s] capability snapshot: provider failed: %s", self._dcc_name, exc)
            return False

        # Short-circuit when there's nothing useful to push — avoids
        # clobbering fresh FileRegistry entries with empty values during
        # headless/standalone startup.
        if not any((meta.get("scene"), meta.get("version"), meta.get("display_name"))):
            logger.debug(
                "[%s] capability snapshot (%s): skipped — no actionable Maya state",
                self._dcc_name,
                reason,
            )
            return False

        try:
            ok = self.update_gateway_metadata(
                scene=meta.get("scene"),
                version=meta.get("version"),
                documents=meta.get("documents"),
                display_name=meta.get("display_name"),
            )
        except Exception as exc:  # noqa: BLE001
            logger.debug(
                "[%s] update_gateway_metadata failed (%s): %s",
                self._dcc_name,
                reason,
                exc,
            )
            return False

        if ok:
            logger.debug(
                "[%s] published capability snapshot (%s): scene=%s version=%s",
                self._dcc_name,
                reason,
                meta.get("scene"),
                meta.get("version"),
            )
        return bool(ok)

    # ── Readiness (issue #184) ─────────────────────────────────────────

    def readiness_report(self) -> dict:
        """Return the current three-state readiness snapshot as a dict.

        Keys: ``process`` / ``dispatcher`` / ``dcc`` (all booleans).  The
        backend is considered ready only when all three are ``True``.
        During Maya's boot window the expected sequence is::

            {"process": True, "dispatcher": False, "dcc": False}
            {"process": True, "dispatcher": True,  "dcc": False}  # after executor attached
            {"process": True, "dispatcher": True,  "dcc": True}   # after first main-thread pump

        See :mod:`dcc_mcp_maya._readiness` for the full contract.
        """
        return self._readiness.report()

    @property
    def readiness(self) -> _readiness.ReadinessBinder:
        """Expose the :class:`ReadinessBinder` for tests and orchestrators.

        The underlying three-state probe is available as
        ``server.readiness.probe`` (a :class:`dcc_mcp_core.ReadinessProbe`).
        """
        return self._readiness

    # ── Gateway capability manifest + metadata (issues #163 / #165) ────

    def build_capability_manifest(self, *, loaded_only: bool = False) -> dict:
        """Return the compact Maya capability manifest as a dict.

        Mirrors the payload emitted by the ``dcc_capability_manifest`` MCP
        tool so tests (and programmatic callers) can inspect it without
        going through HTTP.
        """
        records = self._capability_builder.build()
        if loaded_only:
            records = [r for r in records if r.loaded]
        instance_id = getattr(self, "instance_id", None)
        scene = getattr(self._config, "scene", None)
        version = getattr(self._config, "dcc_version", None)
        return build_manifest_payload(
            records,
            dcc_name="maya",
            dcc_version=version,
            scene=scene,
            instance_id=instance_id,
        )

    # ── Maya version + transport wrappers ──────────────────────────────

    def _version_string(self) -> str:
        """Return the Maya version via :func:`_version_probe.get_maya_version_string`."""
        return _version_probe.get_maya_version_string()

    def bind_and_register(
        self,
        transport_manager: Any,
        version: Optional[str] = None,
        metadata: Optional[Any] = None,
    ) -> Any:
        """Register this Maya instance via ``TransportManager.bind_and_register``.

        Auto-detects the Maya version when ``version`` is omitted.  Returns
        the ``(instance_id, listener)`` tuple, or ``None`` when the call
        fails.  Delegates to :func:`_transport.bind_and_register`.
        """
        return _transport.bind_and_register(
            transport_manager,
            version=version,
            metadata=metadata,
        )

    @staticmethod
    def find_best_service(transport_manager: Any, dcc_type: str = "maya") -> Any:
        """Find the best available Maya MCP service via the transport manager.

        Delegates to :func:`_transport.find_best_service` for callers that
        operate on an externally-owned :class:`TransportManager`.
        """
        return _transport.find_best_service(transport_manager, dcc_type)

    @staticmethod
    def rank_services(transport_manager: Any, dcc_type: str = "maya") -> List[Any]:
        """Rank all active Maya MCP instances via the transport manager.

        Delegates to :func:`_transport.rank_services` for callers that operate
        on an externally-owned :class:`TransportManager`.
        """
        return _transport.rank_services(transport_manager, dcc_type)

    def _execute_in_process(
        self,
        script_path: str,
        params: dict,
        action_name: str,
    ) -> dict:
        """Execute a skill script directly for unit tests and internal probes."""
        return _executor.execute_in_process(self, script_path, params, action_name)


# ── Module-level singleton helpers ─────────────────────────────────────────

_server_lock = threading.RLock()
_instance_holder: List[Optional[MayaMcpServer]] = [None]
_server_instance: Optional[MayaMcpServer] = None
_bootstrap_ui_control: Optional[UiControlRuntimeOptions] = None
_startup_attempted = False


class BootstrapConfigurationError(RuntimeError):
    """Trusted bootstrap selection conflicts with this process's startup."""


def _validate_ui_control(ui_control: Optional[UiControlRuntimeOptions]) -> None:
    if ui_control is None:
        return
    try:
        from dcc_mcp_core.server import UiControlRuntimeOptions
    except ImportError as exc:
        raise BootstrapConfigurationError("This Core does not support typed UI Control runtime options") from exc
    if not isinstance(ui_control, UiControlRuntimeOptions):
        raise TypeError("ui_control must be the public Core UiControlRuntimeOptions")


def configure_bootstrap(*, ui_control: UiControlRuntimeOptions) -> None:
    """Select trusted UI Control options before the singleton's first start.

    Selection is process-scoped. Identical calls before startup are idempotent;
    after any startup attempt use a fresh process rather than reconfiguring it.
    This does not start a server, task, or host.
    """
    global _bootstrap_ui_control
    _validate_ui_control(ui_control)
    if ui_control is None:
        raise TypeError("configure_bootstrap requires UiControlRuntimeOptions")
    with _server_lock:
        if _startup_attempted or _instance_holder[0] is not None:
            raise BootstrapConfigurationError("Bootstrap must be configured before any server startup attempt")
        if _bootstrap_ui_control is not None and _bootstrap_ui_control != ui_control:
            raise BootstrapConfigurationError("A different UI Control runtime is already configured")
        if _bootstrap_ui_control is None:
            _bootstrap_ui_control = ui_control


def _resolve_bootstrap(ui_control: Optional[UiControlRuntimeOptions], kwargs: Dict[str, Any]) -> None:
    """Freeze selection under the server lock and forward its original object."""
    global _bootstrap_ui_control, _startup_attempted
    options = kwargs.get("options")
    option_ui_control = options.ui_control if options is not None else None
    _validate_ui_control(ui_control)
    _validate_ui_control(option_ui_control)
    if ui_control is not None and option_ui_control is not None and ui_control != option_ui_control:
        raise BootstrapConfigurationError("ui_control conflicts with MayaServerOptions")
    selected = ui_control if ui_control is not None else option_ui_control
    if (_startup_attempted or _bootstrap_ui_control is not None) and selected is not None:
        if selected != _bootstrap_ui_control:
            raise BootstrapConfigurationError("UI Control runtime cannot change after bootstrap selection")
    if not _startup_attempted and _bootstrap_ui_control is None:
        _bootstrap_ui_control = selected
    _startup_attempted = True
    if _bootstrap_ui_control is not None:
        if options is None:
            kwargs["ui_control"] = _bootstrap_ui_control
        elif options.ui_control is not _bootstrap_ui_control:
            kwargs["options"] = replace(options, ui_control=_bootstrap_ui_control)


def start_server(
    port: Optional[int] = None,
    register_builtins: bool = True,
    extra_skill_paths: Optional[List[str]] = None,
    include_bundled: bool = True,
    enable_hot_reload: bool = False,
    minimal: Optional[bool] = None,
    metrics_enabled: Optional[bool] = None,
    job_storage_path: Optional[str] = None,
    job_recovery: Optional[str] = None,
    dcc_pid: Optional[int] = None,
    dcc_window_title: Optional[str] = None,
    dcc_window_handle: Optional[int] = None,
    host_dispatcher: Optional[Any] = None,
    readiness_timeout_secs: Optional[int] = None,
    ui_control: Optional[UiControlRuntimeOptions] = None,
    **kwargs: Any,
) -> Any:
    """Start (or return the already-running) Maya MCP server.

    Creates a module-level :class:`MayaMcpServer` singleton, optionally
    discovers all skills, and starts the MCP Streamable HTTP server.

    ``port`` semantics — ``None`` (the default) means "unspecified": the port
    is then taken from ``DCC_MCP_MAYA_PORT`` and falls back to an OS-assigned
    free port (``0``).  Call ``handle.mcp_url()`` / ``handle.port`` on the
    returned handle to learn the port that was actually bound.

    All keyword arguments accepted by :class:`MayaMcpServer` may be passed
    via ``**kwargs``.

    Returns
    -------
    Any
        ``McpServerHandle`` with ``.mcp_url()`` / ``.port`` / ``.shutdown()``.
    """
    global _server_instance

    with _server_lock:
        _resolve_bootstrap(ui_control, kwargs)
        dcc_window_title = _env.resolve_window_title(dcc_window_title)

        # Issue #125 — fix DCC_MCP_PYTHON_EXECUTABLE if it points at a GUI binary.
        _auto_correct_pyexec()

        if register_builtins:
            if _instance_holder[0] is not None and _instance_holder[0].is_running:
                return _instance_holder[0]._handle  # type: ignore[return-value]

            server = MayaMcpServer(
                port=port,
                metrics_enabled=metrics_enabled,
                job_storage_path=job_storage_path,
                job_recovery=job_recovery,
                dcc_pid=dcc_pid,
                dcc_window_title=dcc_window_title,
                dcc_window_handle=dcc_window_handle,
                host_dispatcher=host_dispatcher,
                readiness_timeout_secs=readiness_timeout_secs,
                **kwargs,
            )
            _instance_holder[0] = server
            server.register_builtin_actions(
                extra_skill_paths=extra_skill_paths,
                include_bundled=include_bundled,
                minimal=minimal,
            )

            # Hot-reload setup — reuse the core ``DccServerBase.enable_hot_reload``
            # helper so this branch matches the factory-driven
            # ``register_builtins=False`` branch below (core renamed the
            # module to ``hotreload`` and the class to ``DccSkillHotReloader``
            # — issue dcc-mcp-core#1391).
            effective_hot_reload = enable_hot_reload
            if not effective_hot_reload:
                env_val = os.environ.get("DCC_MCP_MAYA_HOT_RELOAD", "").strip()
                effective_hot_reload = env_val == "1"
            if effective_hot_reload:
                try:
                    if server.enable_hot_reload():
                        logger.info("[%s] Skill hot-reload enabled", server._dcc_name)
                    else:
                        logger.warning("[%s] Failed to enable skill hot-reload", server._dcc_name)
                except Exception as exc:  # noqa: BLE001
                    logger.warning("Error enabling hot-reload: %s", exc)

            handle = server.start()
            _server_instance = server
            return handle

        # The factory calls start() even on an existing running owner. Keep
        # reentrant reads unbound until that invocation has also returned.
        _server_instance = None
        handle = create_dcc_server(
            instance_holder=_instance_holder,
            lock=_server_lock,
            server_class=MayaMcpServer,
            port=port,
            register_builtins=False,
            extra_skill_paths=extra_skill_paths,
            include_bundled=include_bundled,
            enable_hot_reload=enable_hot_reload,
            hot_reload_env_var="DCC_MCP_MAYA_HOT_RELOAD",
            metrics_enabled=metrics_enabled,
            job_storage_path=job_storage_path,
            job_recovery=job_recovery,
            dcc_pid=dcc_pid,
            dcc_window_title=dcc_window_title,
            dcc_window_handle=dcc_window_handle,
            host_dispatcher=host_dispatcher,
            readiness_timeout_secs=readiness_timeout_secs,
            **kwargs,
        )
        _server_instance = _instance_holder[0]
        return handle


def get_current_embedded_instance_id() -> Optional[str]:
    """Snapshot this process's running embedded singleton UUID without starting or waiting.

    Use ``dcc_mcp_maya.get_current_instance_id()`` for the confirmed sidecar
    registration in default plug-in mode. Returns ``None`` if the installed
    Core lacks the snapshot API or the embedded identity is unavailable.
    This is a routing hint, not proof of a grant.
    """
    if _snapshot_instance_id is None:
        return None
    # The holder can be populated before start() completes. A callback on
    # the lifecycle thread can re-enter the RLock, so use the published alias.
    return _snapshot_instance_id(lambda: _server_instance, lock=_server_lock)


def stop_server() -> None:
    """Stop the module-level singleton Maya MCP server."""
    global _server_instance
    with _server_lock:
        # Withdraw before stop() can call back on this same thread, even if
        # teardown fails. The holder remains available for a cleanup retry.
        _server_instance = None
        if _instance_holder[0] is not None:
            _instance_holder[0].stop()
            _instance_holder[0] = None

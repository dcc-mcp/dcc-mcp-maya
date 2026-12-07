"""Publish Maya's native MCP bridge state into the DCC-MCP registry contract.

Why a reporter and not a poller
===============================
Maya 2027's third-party bridge exposes no event or scriptJob when its state
changes, so the adapter cannot subscribe.  Polling on a timer would either
steal main-thread ticks from the artist or add a background thread that is
unsafe for ``maya.cmds``.  Instead this reporter *samples on demand* at the
refresh points that already exist (context snapshot, capability snapshot,
and the heartbeat-driven registry update), with a short TTL so a burst of
tool calls collapses into one ``cmds.mcpBridge(query=True)`` call.

Contract
========
``metadata()`` returns the cross-repo contract consumed by ``dcc-mcp-core``:

``native_mcp_bridge``                 serving | stopped | forced_off | unsupported | unknown
``native_mcp_bridge_url``             ``http://127.0.0.1:<port>/mcp`` (serving only)
``native_mcp_bridge_tool_level``      read_only | read_write
``native_mcp_bridge_token_mode``      per_open | persistent
``native_mcp_bridge_probed_at_unix``  seconds since epoch, as a string
``native_mcp_assistant``              enabled | disabled | unsupported

The payload never contains the bridge token or anything derived from it.

Threading
=========
The probe is main-thread-only.  Off the main thread the reporter returns the
last sampled value (or an ``unknown`` snapshot if it has never probed), so it
is always safe to call from the registry heartbeat path.

See ``docs/guide/maya-2027-native-mcp.md``.
"""

from __future__ import annotations

import logging
import os
import threading
import time
from typing import Any, Callable, Dict, List, Optional

from dcc_mcp_maya import _native_bridge

logger = logging.getLogger(__name__)

__all__ = [
    "ENV_DISABLED",
    "METADATA_KEYS",
    "NativeMcpRegistryBinding",
    "NativeMcpReporter",
    "get_reporter",
    "install_registry_binding",
    "reset_for_tests",
]

#: Set to ``0`` to stop probing and publishing the native MCP contract.
ENV_DISABLED = "DCC_MCP_MAYA_NATIVE_MCP_REPORT"

#: Default freshness window.  Matches the 5 s registry heartbeat so each
#: heartbeat samples at most once, while a burst of tool calls reuses one
#: probe result.
DEFAULT_TTL_SECS = 5.0

#: Every key of the cross-repo ``native_mcp_*`` registry contract.
METADATA_KEYS = (
    "native_mcp_bridge",
    "native_mcp_bridge_url",
    "native_mcp_bridge_tool_level",
    "native_mcp_bridge_token_mode",
    "native_mcp_bridge_probed_at_unix",
    "native_mcp_assistant",
)

MetadataListener = Callable[[_native_bridge.NativeMcpState], None]


class NativeMcpReporter:
    """TTL-cached, main-thread-safe reporter for :mod:`_native_bridge`."""

    def __init__(
        self,
        probe: Optional[Callable[[], _native_bridge.NativeMcpState]] = None,
        *,
        ttl_secs: float = DEFAULT_TTL_SECS,
        clock: Optional[Callable[[], float]] = None,
        is_main_thread: Optional[Callable[[], bool]] = None,
        enabled: Optional[bool] = None,
    ) -> None:
        self._probe = probe or _native_bridge.probe_native_mcp_bridge
        self._ttl_secs = max(0.0, float(ttl_secs))
        self._clock = clock or time.monotonic
        self._is_main_thread = is_main_thread or _native_bridge.is_main_thread
        self._enabled = self._resolve_enabled(enabled)
        self._lock = threading.RLock()
        self._cached: Optional[_native_bridge.NativeMcpState] = None
        self._cached_at = 0.0
        self._listeners: List[MetadataListener] = []

    # ------------------------------------------------------------------ API

    @property
    def enabled(self) -> bool:
        return self._enabled

    def add_listener(self, listener: MetadataListener) -> None:
        """Call *listener* with the fresh state after every probe."""
        with self._lock:
            if listener not in self._listeners:
                self._listeners.append(listener)

    def remove_listener(self, listener: MetadataListener) -> None:
        with self._lock:
            if listener in self._listeners:
                self._listeners.remove(listener)

    def snapshot(self, *, refresh: bool = False) -> _native_bridge.NativeMcpState:
        """Return a fresh-enough native MCP state (never raises)."""
        if not self._enabled:
            return _unknown_state()
        if not self._is_main_thread():
            with self._lock:
                return self._cached if self._cached is not None else _unknown_state()
        with self._lock:
            now = self._clock()
            if not refresh and self._is_fresh(now):
                return self._cached  # type: ignore[return-value]
            state = self._safe_probe()
            self._cached = state
            self._cached_at = now
            listeners = list(self._listeners)
        self._notify(listeners, state)
        return state

    def metadata(self) -> Dict[str, str]:
        """Return the ``native_mcp_*`` registry contract (empty when disabled)."""
        if not self._enabled:
            return {}
        return self.snapshot().metadata()

    def context_fields(self) -> Dict[str, Any]:
        """Return contract keys for the context snapshot.

        Same key/value domain as :meth:`metadata`; kept as a separate name so
        callers can evolve the snapshot and registry shapes independently.
        """
        return dict(self.metadata())

    @staticmethod
    def registry_update(state: _native_bridge.NativeMcpState) -> Dict[str, str]:
        """Return every contract key, with ``""`` for keys that have no value.

        Core's ``update_gateway_metadata`` treats an empty value as "clear
        this key", so sending the full key set guarantees that, e.g., a
        stale ``native_mcp_bridge_url`` disappears once the bridge stops.
        """
        metadata = state.metadata()
        return {key: metadata.get(key, "") for key in METADATA_KEYS}

    # ------------------------------------------------------------ internals

    def _notify(self, listeners: List[MetadataListener], state: _native_bridge.NativeMcpState) -> None:
        if not listeners:
            return
        for listener in listeners:
            try:
                listener(state)
            except Exception as exc:  # noqa: BLE001 - one listener must not break others
                logger.debug("native MCP reporter listener failed: %s", exc)

    def _is_fresh(self, now: float) -> bool:
        return self._cached is not None and (now - self._cached_at) < self._ttl_secs

    def _safe_probe(self) -> _native_bridge.NativeMcpState:
        try:
            return self._probe()
        except Exception as exc:  # noqa: BLE001 - reporting must never break callers
            logger.debug("native MCP reporter probe failed: %s", exc)
            return _unknown_state()

    @staticmethod
    def _resolve_enabled(explicit: Optional[bool]) -> bool:
        if explicit is not None:
            return bool(explicit)
        raw = os.environ.get(ENV_DISABLED)
        if raw is None:
            return True
        return raw.strip().lower() not in {"0", "false", "off", "no"}


def _unknown_state() -> _native_bridge.NativeMcpState:
    return _native_bridge.NativeMcpState(
        supported=True,
        bridge=_native_bridge.BRIDGE_UNKNOWN,
        assistant=_native_bridge.ASSISTANT_UNSUPPORTED,
        probed_at_unix=int(time.time()),
        probe_seq=_native_bridge.next_probe_seq(),
    )


class NativeMcpRegistryBinding:
    """Publish reporter updates into one server's FileRegistry row.

    Two sinks, both owned by ``dcc-mcp-core``:

    * ``config.instance_metadata`` — read when the row is (re)registered,
      e.g. at ``start()`` or after gateway promotion;
    * ``handle.update_gateway_metadata(dict)`` — merged into the live row on
      the next heartbeat; empty values clear keys.

    Core 0.22.x clones ``instance_metadata`` during server construction,
    before this binding stages anything, and drops empty string values from
    the heartbeat patch.  For the embedded path we therefore also reconcile
    this adapter's own FileRegistry row directly (see
    :mod:`dcc_mcp_maya._native_mcp_registry`).  Per-DCC sidecar rows are
    written by the Rust sidecar process through the ``--metadata-file``
    channel instead (see :mod:`dcc_mcp_maya.sidecar._metadata`).
    """

    def __init__(self, server: Any, reporter: NativeMcpReporter) -> None:
        self._server = server
        self._reporter = reporter
        self._lock = threading.RLock()
        self._last_seq = -1
        self._last_update: Dict[str, str] = {}
        reporter.add_listener(self.publish)

    def publish(self, state: _native_bridge.NativeMcpState) -> None:
        """Publish *state*, ignoring samples older than the last published one.

        Probes can arrive out of order (a background-thread ``unknown`` sample
        published after a main-thread ``serving`` one would otherwise clear
        ``native_mcp_bridge_url``).  ``probe_seq`` orders samples within this
        process, so a stale sample is dropped outright.
        """
        with self._lock:
            if state.probe_seq <= self._last_seq:
                logger.debug(
                    "native MCP metadata: dropping stale sample seq=%s (last=%s)",
                    state.probe_seq,
                    self._last_seq,
                )
                return
            self._last_seq = state.probe_seq
            update = NativeMcpReporter.registry_update(state)
            self._last_update = update
            self._stage_config(update)
            handle = getattr(self._server, "_handle", None)
            push = getattr(handle, "update_gateway_metadata", None)
            if push is not None:
                try:
                    push(update)
                except Exception as exc:  # noqa: BLE001 - registry publish is best effort
                    logger.debug("native MCP metadata publish failed: %s", exc)
            self._reconcile_registry(update)

    def reconcile(self) -> None:
        """Reapply the last published state to the embedded registry row.

        Used after ``start()`` creates the handle: the first probe happened
        before the row existed, so it was staged only on the config object.
        """
        with self._lock:
            update = dict(self._last_update)
        if update:
            self._reconcile_registry(update)

    def close(self) -> None:
        self._reporter.remove_listener(self.publish)

    def _reconcile_registry(self, update: Dict[str, str]) -> None:
        """Patch the embedded row directly when Core cannot carry the contract.

        Only runs for an embedded handle with an ``instance_id``: the sidecar
        path writes its row through ``--metadata-file`` and must not be touched.
        """
        handle = getattr(self._server, "_handle", None)
        instance_id = getattr(handle, "instance_id", None)
        if not instance_id:
            return
        config = getattr(self._server, "_config", None)
        registry_dir = getattr(config, "registry_dir", None)
        if not registry_dir:
            try:
                from dcc_mcp_core.install_lifecycle import default_registry_dir  # noqa: PLC0415

                registry_dir = default_registry_dir()
            except Exception:  # noqa: BLE001 - older Core without the resolver
                return
        try:
            from dcc_mcp_maya import _native_mcp_registry  # noqa: PLC0415

            _native_mcp_registry.reconcile_instance_metadata(registry_dir, instance_id, update)
        except Exception as exc:  # noqa: BLE001 - reporting must never break callers
            logger.debug("native MCP registry reconcile failed: %s", exc)

    def _stage_config(self, update: Dict[str, str]) -> None:
        config = getattr(self._server, "_config", None)
        if config is None:
            return
        current = dict(getattr(config, "instance_metadata", None) or {})
        for key, value in update.items():
            if value:
                current[key] = value
            else:
                current.pop(key, None)
        try:
            config.instance_metadata = current
        except Exception as exc:  # noqa: BLE001 - config may be read-only
            logger.debug("native MCP instance_metadata staging failed: %s", exc)


def install_registry_binding(server: Any) -> Optional[NativeMcpRegistryBinding]:
    """Bind the process reporter to *server*; ``None`` when reporting is disabled."""
    reporter = get_reporter()
    if not reporter.enabled:
        return None
    return NativeMcpRegistryBinding(server, reporter)


_reporter: Optional[NativeMcpReporter] = None
_reporter_lock = threading.Lock()


def get_reporter() -> NativeMcpReporter:
    """Return the process-wide reporter singleton."""
    global _reporter
    if _reporter is None:
        with _reporter_lock:
            if _reporter is None:
                _reporter = NativeMcpReporter()
    return _reporter


def reset_for_tests() -> None:
    """Drop the singleton and its cache (tests only)."""
    global _reporter
    with _reporter_lock:
        _reporter = None

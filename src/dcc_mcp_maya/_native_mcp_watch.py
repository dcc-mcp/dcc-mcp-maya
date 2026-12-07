"""Event-driven refresh of the native MCP contract (Maya 2027+).

Maya exposes no event for the third-party bridge opening or closing, but
Autodesk's own enable path (``mcpSetBridgeEnabled`` and the preferences sync)
writes ``mcp*`` optionVars around every open, close and level change.  Maya's
``scriptJob -optionVarChanged`` reports those writes, so the adapter can
re-sample right after a change instead of polling, and without overriding any
Autodesk MEL proc.

Callbacks only schedule work: bursts of writes from one Autodesk call collapse
into a single deferred :meth:`NativeMcpReporter.snapshot` on the main thread,
which then notifies the registry binding and the sidecar metadata sink.  The
token optionVar (``mcpBridgeSavedToken``) is never watched.
"""

from __future__ import annotations

import logging
import threading
from typing import Any, Callable, List, Optional

from dcc_mcp_maya import _native_bridge
from dcc_mcp_maya._main_thread import is_main_thread, run_on_main_thread

__all__ = ["WATCHED_OPTION_VARS", "NativeMcpStateWatch"]

logger = logging.getLogger(__name__)

#: optionVars that change a ``native_mcp_*`` contract value when written.
WATCHED_OPTION_VARS = (
    "mcpBridgeEnabled",
    "mcpBridgeAppliedToolLevel",
    "mcpBridgeToolLevel",
    "mcpBridgeTokenMode",
    "mcpServerEnabled",
)


def _maya_cmds() -> Optional[Any]:
    try:
        import maya.cmds as cmds  # noqa: PLC0415
    except Exception:  # noqa: BLE001 - not running inside Maya
        return None
    return cmds


def _maya_defer(fn: Callable[[], Any]) -> None:
    import maya.utils  # noqa: PLC0415

    maya.utils.executeDeferred(fn)


class NativeMcpStateWatch:
    """Own the ``optionVarChanged`` scriptJobs that refresh the reporter."""

    def __init__(
        self,
        reporter: Any,
        *,
        cmds_provider: Callable[[], Optional[Any]] = _maya_cmds,
        defer: Callable[[Callable[[], Any]], Any] = _maya_defer,
        available: Callable[[], bool] = _native_bridge.native_bridge_available,
    ) -> None:
        self._reporter = reporter
        self._cmds_provider = cmds_provider
        self._defer = defer
        self._available = available
        self._lock = threading.Lock()
        self._job_ids: List[int] = []
        self._installed = False
        self._closed = False
        self._refresh_pending = False

    @property
    def job_ids(self) -> List[int]:
        with self._lock:
            return list(self._job_ids)

    def install(self) -> None:
        """Register the scriptJobs on the main thread; no-op before Maya 2027."""
        if not self._reporter.enabled:
            return
        if not is_main_thread():
            run_on_main_thread(self._install_now)
            return
        self._install_now()

    def uninstall(self) -> None:
        """Kill the scriptJobs; ids whose kill failed are kept for a retry."""
        with self._lock:
            self._closed = True
            ids = list(self._job_ids)
        if not ids:
            return
        if not is_main_thread():
            run_on_main_thread(self.uninstall)
            return
        cmds = self._cmds_provider()
        if cmds is None:
            return
        remaining = []
        for job_id in ids:
            try:
                cmds.scriptJob(kill=job_id, force=True)
            except Exception as exc:  # noqa: BLE001
                logger.debug("native MCP watch: scriptJob kill(%s) failed: %s", job_id, exc)
                remaining.append(job_id)
        with self._lock:
            self._job_ids = remaining

    def _install_now(self) -> None:
        with self._lock:
            if self._installed or self._closed:
                return
            self._installed = True
        if not self._available():
            return
        cmds = self._cmds_provider()
        if cmds is None:
            return
        ids = []
        for name in WATCHED_OPTION_VARS:
            try:
                ids.append(int(cmds.scriptJob(optionVarChanged=(name, self._on_change), protected=True)))
            except Exception as exc:  # noqa: BLE001 - one refusal must not block the rest
                logger.debug("native MCP watch: scriptJob(optionVarChanged=%s) refused: %s", name, exc)
        with self._lock:
            self._job_ids.extend(ids)
            closed = self._closed
        if closed:
            self.uninstall()

    def _on_change(self) -> None:
        with self._lock:
            if self._closed or self._refresh_pending:
                return
            self._refresh_pending = True
        try:
            self._defer(self._refresh)
        except Exception as exc:  # noqa: BLE001
            logger.debug("native MCP watch: cannot defer refresh: %s", exc)
            with self._lock:
                self._refresh_pending = False

    def _refresh(self) -> None:
        with self._lock:
            self._refresh_pending = False
            if self._closed:
                return
        self._reporter.snapshot(refresh=True)

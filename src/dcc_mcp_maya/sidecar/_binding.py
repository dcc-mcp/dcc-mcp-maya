"""One-shot, generation-fenced identity observations for the Maya UI plug-in."""

from __future__ import annotations

import logging
import os
import threading
import time
from typing import Callable, Optional

logger = logging.getLogger(__name__)

# Even a successful sample must not be delivered after a long modal UI stall.
_MAX_SAMPLE_AGE_SECONDS = 2.0


def _confirm(handle):
    # The supported floor predates this API. Never substitute a PID scan.
    try:
        from dcc_mcp_core.deployment import confirm_sidecar_registration
    except ImportError:
        return None
    return confirm_sidecar_registration(handle.launch_contract, handle.proc)


class _SidecarBinding:
    def __init__(self):
        self._lock = threading.RLock()
        self._handle = None
        self._pending = False  # One worker OR one queued delivery, across replacements.

    def attach(self, handle):
        with self._lock:
            self._handle = handle

    def detach(self, handle):
        with self._lock:
            if self._handle is handle:
                self._handle = None

    def request(self, on_result, post_to_ui):
        if not self._lock.acquire(False):
            return False
        try:
            handle = self._handle
            if self._pending or handle is None or handle.maya_pid != os.getpid():
                return False
            self._pending = True
        finally:
            self._lock.release()

        def release_slot():
            with self._lock:
                self._pending = False

        def deliver(confirmed, sampled_at):
            # UI lifecycle changes serialize on this lock, including shutdown
            # from a non-UI thread. Hand off before detach can return (never
            # after it). The callback must be short; the RLock allows local
            # reentry without admitting another pending request.
            with self._lock:
                try:
                    if self._handle is not handle or threading.current_thread() is not threading.main_thread():
                        return
                    live = False
                    if confirmed is not None and time.monotonic() - sampled_at <= _MAX_SAMPLE_AGE_SECONDS:
                        try:
                            live = handle.proc.poll() is None
                        except OSError:
                            pass
                    on_result(confirmed if live else None)
                finally:
                    self._pending = False

        def sample():
            sampled_at = time.monotonic()
            try:
                confirmed = _confirm(handle)
            except Exception:
                logger.debug("Sidecar registration sample unavailable", exc_info=True)
                confirmed = None

            try:
                post_to_ui(lambda: deliver(confirmed, sampled_at))
            except Exception:
                release_slot()
                logger.debug("Could not schedule sidecar identity delivery", exc_info=True)

        try:
            threading.Thread(target=sample, name="dcc-mcp-sidecar-identity", daemon=True).start()
        except RuntimeError:
            release_slot()
            return False
        return True


# Only the Maya plug-in publishes its actual launch here; headless/standalone
# start_sidecar() users never replace it. No UUID or registry state is cached.
_plugin_binding = _SidecarBinding()


def request_current_sidecar_instance_id(on_result: Callable[[Optional[str]], None]) -> bool:
    """Request a fresh observation from the Maya UI thread, without waiting.

    False means no request was accepted. For an accepted request, `on_result`
    receives a UUID or None on a later Maya UI tick. Detach, unload or failure
    to schedule delivery drops the callback. An ID is a sample, not a grant.
    """
    if threading.current_thread() is not threading.main_thread() or not callable(on_result):
        return False
    try:
        from maya.utils import executeDeferred
    except ImportError:
        return False
    return _plugin_binding.request(on_result, executeDeferred)

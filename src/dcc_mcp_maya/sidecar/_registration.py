"""Nonblocking snapshots for the one sidecar launched by this Maya process."""

from __future__ import annotations

import os
import threading
from concurrent.futures import ThreadPoolExecutor
from time import monotonic
from typing import Optional

from dcc_mcp_maya._identity import normalize_instance_id

_lock = threading.Lock()
_active = None
_MAX_AGE = 2.0
_POLL_INTERVAL = 0.5


class Registration:
    """Keep the launch generation local. Core owns all registry interpretation."""

    def __init__(self, launch, process, confirm):
        self._process = process
        self._confirm = confirm
        self._launch = {
            key: launch.get(key) for key in ("success", "role", "dcc_type", "host_rpc", "registry_dir", "watch_pid")
        }
        # The launch also contains command/environment data. Never retain it here.
        for key in ("readiness_selector", "dispatch_contract"):
            self._launch[key] = dict(launch[key]) if isinstance(launch.get(key), dict) else {}
        self._expected = normalize_instance_id(self._launch["readiness_selector"].get("instance_id"))
        self._guard = threading.Lock()
        self._worker = None
        self._pending = None
        self._started = None
        self._sample = None

    def _is_alive(self):
        try:
            return self._process is not None and self._process.poll() is None
        except OSError:
            return False

    def snapshot(self) -> Optional[str]:
        """Return a fresh launch-bound observation without waiting for disk or a worker."""
        if not self._guard.acquire(blocking=False):
            return None
        try:
            if (
                not self._expected
                or self._launch["watch_pid"] != os.getpid()
                or self._launch["dcc_type"] != "maya"
                or not self._is_alive()
            ):
                self._sample = None
                return None
            now = monotonic()
            if self._pending is not None and self._pending.done():
                try:
                    value = self._pending.result()
                except Exception:  # noqa: BLE001 - an unavailable registry must not break Maya
                    value = None
                self._sample = (self._started, value) if value == self._expected else None
                self._pending = None
            if self._pending is None and (self._started is None or now - self._started >= _POLL_INTERVAL):
                self._started = now
                try:
                    if self._worker is None:
                        self._worker = ThreadPoolExecutor(max_workers=1, thread_name_prefix="maya-registration")
                    self._pending = self._worker.submit(self._confirm, self._launch, self._process)
                except RuntimeError:
                    self._sample = None
            if self._sample is not None and now - self._sample[0] <= _MAX_AGE:
                return self._sample[1]
            return None
        finally:
            self._guard.release()

    def detach(self) -> None:
        """Invalidate in-flight results before a replacement is made visible."""
        with self._guard:
            self._process = None
            self._sample = None
            self._pending = None
            worker, self._worker = self._worker, None
        if worker is not None:
            worker.shutdown(wait=False)


def publish_current_sidecar(registration) -> None:
    """Replace the published owner and withdraw its predecessor."""
    global _active
    with _lock:
        previous, _active = _active, registration
    if previous is not None and previous is not registration:
        previous.detach()


def get_current_instance_id() -> Optional[str]:
    """Return only the confirmed registration of this plug-in's current sidecar."""
    if not _lock.acquire(blocking=False):
        return None
    try:
        return _active.snapshot() if _active is not None else None
    finally:
        _lock.release()

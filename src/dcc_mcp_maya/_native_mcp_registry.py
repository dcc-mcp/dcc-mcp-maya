"""Adapter-scoped reconciliation of embedded FileRegistry rows.

Why this exists
===============
With ``dcc-mcp-core`` 0.22.x the embedded HTTP server seeds its FileRegistry
row from a *clone* of ``McpHttpConfig.instance_metadata`` taken inside
``DccServerBase.__init__`` — before an adapter can publish host-observed
state.  On top of that, the heartbeat's string-metadata patch drops empty
values, so an adapter cannot delete a stale key (for example
``native_mcp_bridge_url`` after the bridge stops) through
``handle.update_gateway_metadata``.

The GUI sidecar path already solves both problems with ``--metadata-file``
(see :mod:`dcc_mcp_maya.sidecar._metadata`).  The embedded path has no such
channel, so this module applies a small, targeted patch directly to **this
adapter's own row**, using the same ``services.lock`` first-byte protocol
that Core's own Python registry helpers use.  No other row is touched.

When the lock is held by another process at publish time, the patch is queued
for a bounded background retry so a stop event is never lost just because a
peer held the registry lock for a moment.  The queued patch stays pending
until it succeeds or the retry budget expires: a second lock contention must
not discard it.  Writes for one instance carry a monotonic generation; a
queued retry superseded by a newer submission is skipped, so an older
``serving`` sample cannot restore a URL a newer ``stopped`` sample removed.
All operations are best effort: a persistently locked or missing registry is
skipped without raising.
"""

from __future__ import annotations

import json
import logging
import os
import tempfile
import threading
import time
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Dict, Iterator, Optional

logger = logging.getLogger(__name__)

__all__ = ["reconcile_instance_metadata"]

_LOCK_TIMEOUT_SECS = 2.0
_RETRY_DELAY_SECS = 0.1
_ROW_WAIT_SECS = 1.0
_RETRY_MAX_SECS = 15.0
_REGISTRY_FILE = "services.json"
_LOCK_FILE = "services.lock"


def _lock_byte(handle: Any, timeout_secs: float) -> bool:
    """Take the registry lock byte without blocking past *timeout_secs*."""
    if os.name == "nt":
        try:
            import msvcrt
        except ImportError:
            return False
        deadline = time.monotonic() + timeout_secs
        while True:
            try:
                msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
                return True
            except OSError:
                if time.monotonic() >= deadline:
                    return False
                time.sleep(_RETRY_DELAY_SECS)
    try:
        import fcntl
    except ImportError:
        return False
    try:
        fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        return True
    except OSError:
        return False


def _unlock_byte(handle: Any) -> None:
    try:
        if os.name == "nt":
            import msvcrt

            msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
        else:
            import fcntl

            fcntl.flock(handle.fileno(), fcntl.LOCK_UN)
    except (ImportError, OSError):
        pass


@contextmanager
def _registry_lock(lock_path: Path, timeout_secs: float) -> Iterator[bool]:
    """Yield ``True`` when the cross-process registry lock was acquired."""
    lock_path.parent.mkdir(parents=True, exist_ok=True)
    with lock_path.open("a+b") as handle:
        handle.seek(0)
        acquired = _lock_byte(handle, timeout_secs)
        try:
            yield acquired
        finally:
            if acquired:
                handle.seek(0)
                _unlock_byte(handle)


def _load_rows(path: Path) -> Any:
    if not path.exists():
        return []
    raw = path.read_text(encoding="utf-8")
    return json.loads(raw) if raw.strip() else []


def _iter_rows(data: Any) -> Iterator[Dict[str, Any]]:
    if isinstance(data, list):
        for row in data:
            if isinstance(row, dict):
                yield row
    elif isinstance(data, dict):
        for row in data.values():
            if isinstance(row, dict):
                yield row


def _atomic_write(path: Path, data: Any) -> None:
    fd, temp_name = tempfile.mkstemp(prefix=".native-mcp-", suffix=".json", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(data, handle, indent=2)
            handle.write("\n")
        os.replace(temp_name, str(path))
    except Exception:
        try:
            os.unlink(temp_name)
        except OSError:
            pass
        raise


def _merge_row(data: Any, target_id: str, update: Dict[str, str]) -> bool:
    """Merge *update* into the row with *target_id* in place.

    Returns ``True`` when a matching row was found and patched.
    """
    row = next(
        (item for item in _iter_rows(data) if str(item.get("instance_id", "")) == target_id),
        None,
    )
    if row is None:
        return False
    metadata = row.get("metadata")
    if not isinstance(metadata, dict):
        metadata = {}
        row["metadata"] = metadata
    for key, value in update.items():
        key = str(key)
        if key == _GENERATION_KEY:
            continue
        value = str(value)
        if value:
            metadata[key] = value
        else:
            metadata.pop(key, None)
    return True


_GENERATION_KEY = "__native_mcp_generation__"
_generation_lock = threading.Lock()
_latest_generation: Dict[str, int] = {}


def _next_generation(target_id: str) -> int:
    with _generation_lock:
        value = _latest_generation.get(target_id, 0) + 1
        _latest_generation[target_id] = value
        return value


def _is_stale(target_id: str, generation: int) -> bool:
    with _generation_lock:
        return _latest_generation.get(target_id, generation) != generation


def _attempt(
    directory: Path,
    path: Path,
    target_id: str,
    update: Dict[str, str],
) -> str:
    """One patch attempt. Returns ``"ok"``, ``"retry"``, ``"missing"`` or ``"stale"``.

    The generation travels inside *update* under a reserved key (never written
    to the registry), so a queued retry carries its submission order with it.
    The write is applied only while it is still the newest submission for the
    instance; the check is made under the registry lock immediately before
    writing.  This keeps the four-argument call shape intact for callers that
    drive the write primitive directly.
    """
    deadline = time.monotonic() + _ROW_WAIT_SECS
    raw_generation = update.get(_GENERATION_KEY)
    generation = int(raw_generation) if raw_generation is not None else None
    while True:
        try:
            with _registry_lock(directory / _LOCK_FILE, _LOCK_TIMEOUT_SECS) as acquired:
                if not acquired:
                    return "retry"
                if generation is not None and _is_stale(target_id, generation):
                    return "stale"
                data = _load_rows(path)
                if not _merge_row(data, target_id, update):
                    if time.monotonic() < deadline:
                        continue
                    return "missing"
                _atomic_write(path, data)
                return "ok"
        except (OSError, ValueError, TypeError) as exc:
            logger.debug("native MCP registry reconcile failed: %s", exc)
            return "retry"


class _RetryWorker:
    """Bounded daemon that retries a failed reconcile until the lock frees.

    The pending job is consumed on success, when a newer submission makes it
    stale, or when the retry budget is exhausted.  On another lock failure it
    stays queued; otherwise a second contended attempt would drop a stop event
    before the lock was released.  A newer submission replaces the pending job
    so a fresh state wins.
    """

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._pending: Optional[tuple] = None
        self._thread: Optional[threading.Thread] = None
        # Set only while a worker is between claiming the pending job and
        # deciding whether to keep running.  A submit() that sees no active
        # worker starts a fresh thread even if an old one is still unwinding.
        self._active = False

    def submit(self, directory: Path, path: Path, target_id: str, update: Dict[str, str]) -> None:
        with self._lock:
            self._pending = (time.monotonic(), directory, path, target_id, dict(update))
            if self._active:
                return
            self._active = True
            self._thread = threading.Thread(
                target=self._run,
                name="dcc-mcp-native-mcp-registry",
                daemon=True,
            )
            self._thread.start()

    def _run(self) -> None:
        while True:
            with self._lock:
                job = self._pending
                if job is None:
                    self._active = False
                    return
            submitted_at, directory, path, target_id, update = job
            result = _attempt(directory, path, target_id, update)
            expired = time.monotonic() - submitted_at >= _RETRY_MAX_SECS
            with self._lock:
                still_current = self._pending is job
                done = result in ("ok", "stale") or expired
                # Commit to exit under the same lock submit() uses.  A submit()
                # arriving after this point starts a fresh worker instead of
                # trusting one that has already decided to return.
                exiting = still_current and done
                if exiting:
                    self._pending = None
                    self._active = False
            if exiting:
                if result in ("ok", "stale"):
                    return
                logger.debug("native MCP registry reconcile gave up after lock contention")
                return
            # Either the attempt failed and the job stays pending, or a newer
            # state replaced it — in both cases loop again after a short pause.
            time.sleep(_RETRY_DELAY_SECS)


_retry_worker = _RetryWorker()


def reconcile_instance_metadata(
    registry_dir: Any,
    instance_id: Any,
    update: Dict[str, str],
) -> bool:
    """Merge *update* into exactly one FileRegistry row.

    Empty values in *update* delete the matching metadata key, matching the
    contract of :meth:`NativeMcpReporter.registry_update`.  The row is
    selected by the exact ``instance_id`` of the local embedded handle; an
    unknown id is a no-op.  On lock contention the write is queued for a
    bounded background retry.  Returns ``True`` when patched immediately.
    """
    if not registry_dir or not instance_id or not update:
        return False
    directory = Path(str(registry_dir))
    path = directory / _REGISTRY_FILE
    target_id = str(instance_id)
    stamped = dict(update)
    stamped[_GENERATION_KEY] = _next_generation(target_id)
    result = _attempt(directory, path, target_id, stamped)
    if result == "retry":
        _retry_worker.submit(directory, path, target_id, stamped)
        return False
    return result == "ok"

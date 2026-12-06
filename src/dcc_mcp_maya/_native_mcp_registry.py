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

All operations are best effort: a locked or missing registry is simply
skipped and retried on the next reporter sample.
"""

from __future__ import annotations

import json
import logging
import os
import tempfile
import time
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Dict, Iterator

logger = logging.getLogger(__name__)

__all__ = ["reconcile_instance_metadata"]

_LOCK_TIMEOUT_SECS = 2.0
_RETRY_DELAY_SECS = 0.1
_ROW_WAIT_SECS = 1.0
_REGISTRY_FILE = "services.json"
_LOCK_FILE = "services.lock"


@contextmanager
def _registry_lock(lock_path: Path, timeout_secs: float) -> Iterator[bool]:
    """Yield ``True`` when the cross-process registry lock was acquired."""
    lock_path.parent.mkdir(parents=True, exist_ok=True)
    with lock_path.open("a+b") as handle:
        handle.seek(0)
        acquired = False
        try:
            if os.name == "nt":
                import msvcrt

                deadline = time.monotonic() + timeout_secs
                while True:
                    try:
                        msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
                        acquired = True
                        break
                    except OSError:
                        if time.monotonic() >= deadline:
                            break
                        time.sleep(_RETRY_DELAY_SECS)
            else:
                import fcntl

                try:
                    fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                    acquired = True
                except OSError:
                    pass
            yield acquired
        finally:
            if acquired:
                handle.seek(0)
                try:
                    if os.name == "nt":
                        import msvcrt

                        msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
                    else:
                        import fcntl

                        fcntl.flock(handle.fileno(), fcntl.LOCK_UN)
                except OSError:
                    pass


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


def reconcile_instance_metadata(
    registry_dir: Any,
    instance_id: Any,
    update: Dict[str, str],
) -> bool:
    """Merge *update* into exactly one FileRegistry row.

    Empty values in *update* delete the matching metadata key, matching the
    contract of :meth:`NativeMcpReporter.registry_update`.  The row is
    selected by the exact ``instance_id`` of the local embedded handle; an
    unknown id is a no-op.  Returns ``True`` when a row was patched.
    """
    if not registry_dir or not instance_id or not update:
        return False
    directory = Path(str(registry_dir))
    target_id = str(instance_id)
    path = directory / _REGISTRY_FILE
    deadline = time.monotonic() + _ROW_WAIT_SECS
    attempt = 0
    while True:
        attempt += 1
        try:
            with _registry_lock(directory / _LOCK_FILE, _LOCK_TIMEOUT_SECS) as acquired:
                if not acquired:
                    return False
                data = _load_rows(path)
                row = next(
                    (item for item in _iter_rows(data) if str(item.get("instance_id", "")) == target_id),
                    None,
                )
                if row is None:
                    if time.monotonic() < deadline:
                        continue
                    return False
                metadata = row.get("metadata")
                if not isinstance(metadata, dict):
                    metadata = {}
                    row["metadata"] = metadata
                changed = False
                for key, value in update.items():
                    key = str(key)
                    value = str(value)
                    if value:
                        if metadata.get(key) != value:
                            metadata[key] = value
                            changed = True
                    elif key in metadata:
                        del metadata[key]
                        changed = True
                if changed:
                    _atomic_write(path, data)
                return True
        except (OSError, ValueError, TypeError) as exc:
            logger.debug("native MCP registry reconcile failed: %s", exc)
            return False
        if time.monotonic() >= deadline:
            return False
        time.sleep(_RETRY_DELAY_SECS)

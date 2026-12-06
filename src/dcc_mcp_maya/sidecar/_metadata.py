"""Sidecar ``--metadata-file`` channel for adapter-observed registry metadata.

In GUI Maya the FileRegistry row belongs to the ``dcc-mcp-server sidecar``
process, so keys only the adapter can observe (Maya 2027's native MCP bridge
state) cannot reach the row through the in-process server.  dcc-mcp-core
closes that gap with ``sidecar --metadata-file``: the adapter atomically
replaces one JSON file and the sidecar merges the validated ``native_mcp_*``
keys into its row on every heartbeat. The reporter queues snapshots at its
existing refresh points and a worker performs the file I/O.

Support is detected, never assumed: the flag is passed only when the
installed binary lists it in ``sidecar --help``, and the sink is attached
only when the installed dcc-mcp-core ships the atomic writer.  Older cores
keep working without the channel and without warnings.
"""

from __future__ import annotations

import logging
import re
import subprocess
import sys
import tempfile
import threading
from pathlib import Path
from typing import TYPE_CHECKING, Any, Callable, Dict, Optional
from uuid import uuid4

if TYPE_CHECKING:
    from dcc_mcp_maya._native_bridge import NativeMcpState

__all__ = [
    "METADATA_FILE_FLAG",
    "NativeMcpSidecarMetadataSink",
    "attach_native_mcp_sink",
    "resolve_native_mcp_metadata_file",
    "sidecar_supports_metadata_file",
    "sweep_orphan_metadata_files",
]

logger = logging.getLogger(__name__)

METADATA_FILE_FLAG = "--metadata-file"

_FILE_PATTERN = re.compile(r"^maya-(\d+)(?:-[0-9a-f]{32})?\.json$")
_HELP_TIMEOUT_SECS = 5.0
_CREATE_NO_WINDOW = 0x08000000
_support_cache: Dict[str, bool] = {}
_support_lock = threading.Lock()

MetadataWriter = Callable[..., Any]


def sidecar_supports_metadata_file(binary: Any, *, run: Optional[Callable[..., Any]] = None) -> bool:
    """Return whether ``<binary> sidecar --help`` lists ``--metadata-file``.

    The answer is cached per binary path, so the help probe runs at most once
    per binary in a Maya session.  Any failure means "unsupported".
    """
    key = str(binary)
    with _support_lock:
        cached = _support_cache.get(key)
    if cached is not None:
        return cached
    supported = _probe_help(key, run or subprocess.run)
    with _support_lock:
        _support_cache[key] = supported
    return supported


def _probe_help(binary: str, run: Callable[..., Any]) -> bool:
    try:
        completed = run(
            [binary, "sidecar", "--help"],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            timeout=_HELP_TIMEOUT_SECS,
            check=False,
            creationflags=_CREATE_NO_WINDOW if sys.platform.startswith("win") else 0,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        logger.debug("sidecar --help probe failed for %s: %s", binary, exc)
        return False
    output = completed.stdout or b""
    if isinstance(output, bytes):
        output = output.decode("utf-8", "replace")
    return METADATA_FILE_FLAG in output


def resolve_native_mcp_metadata_file(maya_pid: int, *, reporter: Any = None) -> Optional[Path]:
    """Allocate a path for one sidecar launch, or ``None`` when disabled.

    ``DCC_MCP_MAYA_NATIVE_MCP_REPORT=0`` disables the native MCP reporter and
    therefore the channel; no flag is passed to the sidecar in that case.
    """
    if reporter is None:
        from dcc_mcp_maya import _native_mcp_reporter  # noqa: PLC0415

        reporter = _native_mcp_reporter.get_reporter()
    if not reporter.enabled:
        return None
    # A retiring writer may still be completing an atomic replacement.
    return _metadata_dir() / "maya-{0}-{1}.json".format(int(maya_pid), uuid4().hex)


def _metadata_dir() -> Path:
    return Path(tempfile.gettempdir()) / "dcc-mcp" / "sidecar-metadata"


def sweep_orphan_metadata_files(
    directory: Optional[Path] = None,
    *,
    pid_alive: Optional[Callable[[int], bool]] = None,
) -> int:
    """Delete adapter metadata files whose Maya process is gone.

    A Maya that crashes or is killed never runs the sink's cleanup; its
    sidecar exits with it, so the file is inert but would accumulate.  Only
    files matching the adapter's own naming are touched.  Returns the number
    of files removed; never raises.
    """
    if pid_alive is None:
        from dcc_mcp_maya._stale_cleanup import _pid_alive as pid_alive  # noqa: PLC0415
    root = directory or _metadata_dir()
    removed = 0
    try:
        entries = list(root.iterdir())
    except OSError:
        return 0
    for entry in entries:
        match = _FILE_PATTERN.match(entry.name)
        if match is None or pid_alive(int(match.group(1))):
            continue
        try:
            entry.unlink()
            removed += 1
        except OSError as exc:
            logger.debug("sidecar metadata sweep could not remove %s: %s", entry, exc)
    return removed


class NativeMcpSidecarMetadataSink:
    """Mirror native MCP reporter samples into the sidecar metadata file.

    The worker writes the latest pending sample. All samples carry the full
    contract, so dropping intermediate samples also preserves removals.
    """

    def __init__(self, path: Any, reporter: Any, writer: MetadataWriter) -> None:
        self._path = Path(path)
        self._reporter = reporter
        self._writer = writer
        self._condition = threading.Condition()
        self._pending: Optional[NativeMcpState] = None
        self._last_seq = -1
        self._closed = False
        self._worker = threading.Thread(target=self._run, name="dcc-mcp-maya-metadata", daemon=True)
        self._worker.start()
        reporter.add_listener(self.publish)

    @property
    def path(self) -> Path:
        return self._path

    def publish(self, state: NativeMcpState) -> None:
        """Queue a sample without waiting for a pending write."""
        with self._condition:
            if self._closed or state.probe_seq <= self._last_seq:
                return
            self._last_seq = state.probe_seq
            self._pending = state
            self._condition.notify()

    def close(self) -> None:
        """Detach and let the worker remove its file after any in-flight write."""
        self._reporter.remove_listener(self.publish)
        with self._condition:
            self._closed = True
            self._pending = None
            self._condition.notify()

    def _run(self) -> None:
        from dcc_mcp_maya._native_mcp_reporter import NativeMcpReporter  # noqa: PLC0415

        while True:
            with self._condition:
                self._condition.wait_for(lambda: self._closed or self._pending is not None)
                if self._closed:
                    break
                state, self._pending = self._pending, None
            assert state is not None
            try:
                self._writer(
                    self._path,
                    NativeMcpReporter.registry_update(state),
                    state.probe_seq,
                    probed_at_unix=state.probed_at_unix,
                )
            except Exception as exc:  # noqa: BLE001 - the next sample supersedes this one
                logger.debug("sidecar metadata file write failed: %s", exc)

        try:
            self._path.unlink()
        except OSError:
            pass


def attach_native_mcp_sink(
    path: Any,
    *,
    reporter: Any = None,
    writer: Optional[MetadataWriter] = None,
) -> Optional[NativeMcpSidecarMetadataSink]:
    """Start mirroring native MCP state into *path*; ``None`` when unavailable.

    The current state is queued immediately for the sidecar's next heartbeat.
    """
    if reporter is None:
        from dcc_mcp_maya import _native_mcp_reporter  # noqa: PLC0415

        reporter = _native_mcp_reporter.get_reporter()
    if not reporter.enabled:
        return None
    if writer is None:
        try:
            from dcc_mcp_core.host.sidecar_metadata import write_sidecar_metadata_file  # noqa: PLC0415
        except ImportError as exc:
            logger.debug("dcc-mcp-core has no sidecar metadata writer: %s", exc)
            return None
        writer = write_sidecar_metadata_file
    sink = NativeMcpSidecarMetadataSink(path, reporter, writer)
    sink.publish(reporter.snapshot())
    return sink

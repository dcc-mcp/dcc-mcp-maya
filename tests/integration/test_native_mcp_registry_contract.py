"""Real embedded FileRegistry coverage for the native MCP contract.

Only the Maya host probe is stubbed — the embedded HTTP server, FileRegistry
and heartbeat are real.  This pins the two review findings on PR #630:

* the first registration must carry ``native_mcp_*`` keys;
* ``serving -> stopped`` must drop ``native_mcp_bridge_url``.
"""

from __future__ import annotations

import inspect
import json
import socket
import time
from contextlib import contextmanager

import pytest

from dcc_mcp_maya import MayaMcpServer, _native_bridge, _native_mcp_reporter

pytestmark = pytest.mark.integration


def _native_fields(metadata):
    return {k: v for k, v in metadata.items() if k.startswith("native_mcp_")}


@contextmanager
def hold_registry_lock(directory):
    """Hold the real ``services.lock`` first byte, cross-platform."""
    import os

    with (directory / "services.lock").open("a+b") as handle:
        handle.seek(0)
        if os.name == "nt":
            import msvcrt

            msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
            try:
                yield
            finally:
                handle.seek(0)
                msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
        else:
            import fcntl

            fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            try:
                yield
            finally:
                fcntl.flock(handle.fileno(), fcntl.LOCK_UN)


@pytest.fixture()
def embedded_registry(tmp_path, monkeypatch):
    monkeypatch.setenv("DCC_MCP_MAYA_NATIVE_MCP_REPORT", "1")
    monkeypatch.setenv("DCC_MCP_MAYA_RESOURCES", "0")
    monkeypatch.setenv("DCC_MCP_REGISTRY_DIR", str(tmp_path))
    monkeypatch.setenv("DCC_MCP_DATA_DIR", str(tmp_path))
    monkeypatch.delenv("DCC_MCP_MAYA_SIDECAR", raising=False)

    reporter = _native_mcp_reporter.get_reporter()
    old_probe = reporter._probe
    state = {"bridge": "serving"}
    _native_mcp_reporter.reset_for_tests()
    reporter = _native_mcp_reporter.get_reporter()

    def probe():
        serving = state["bridge"] == "serving"
        return _native_bridge.NativeMcpState(
            supported=True,
            bridge=state["bridge"],
            assistant="enabled",
            probed_at_unix=int(time.time()),
            probe_seq=_native_bridge.next_probe_seq(),
            bridge_url="http://127.0.0.1:27210/mcp" if serving else None,
        )

    reporter._probe = probe
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    server = MayaMcpServer(
        port=0,
        gateway_port=port,
        registry_dir=str(tmp_path),
        dcc_version="2027.3",
        enable_gateway_failover=False,
    )
    server.register_builtin_actions(minimal=True)

    def read_metadata():
        path = tmp_path / "services.json"
        for _ in range(50):
            if path.exists():
                rows = json.loads(path.read_text(encoding="utf-8"))
                if isinstance(rows, dict):
                    rows = list(rows.values())
                for row in rows:
                    if row.get("dcc_type") == "maya" and row.get("metadata"):
                        if str(row["metadata"].get("native_mcp_bridge", "")):
                            return row["metadata"]
            time.sleep(0.1)
        return {}

    try:
        server.start()
        yield server, reporter, state, read_metadata
    finally:
        server.stop()
        _native_mcp_reporter.reset_for_tests()
        if old_probe is not None:
            _native_mcp_reporter.get_reporter()._probe = old_probe


def test_first_registration_and_stopped_url_deletion(embedded_registry):
    server, reporter, state, read = embedded_registry
    first = _native_fields(read())
    assert first["native_mcp_bridge"] == "serving"
    assert first["native_mcp_bridge_url"] == "http://127.0.0.1:27210/mcp"
    assert first["native_mcp_assistant"] == "enabled"

    state["bridge"] = "stopped"
    reporter.snapshot(refresh=True)
    deadline = time.monotonic() + 8.0
    fields = first
    while time.monotonic() < deadline:
        time.sleep(0.2)
        fields = _native_fields(read())
        if fields.get("native_mcp_bridge") == "stopped":
            break
    assert fields["native_mcp_bridge"] == "stopped"
    assert "native_mcp_bridge_url" not in fields


def test_stopped_url_deletion_survives_registry_lock_contention(embedded_registry, tmp_path):
    """A transient peer lock must not strand the stale bridge URL."""
    import os

    if os.name != "nt":
        import fcntl

        lock = (tmp_path / "services.lock").open("a+b")
        fcntl.flock(lock.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
    else:
        import msvcrt

        lock = (tmp_path / "services.lock").open("a+b")
        lock.seek(0)
        msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)

    server, reporter, state, read = embedded_registry
    try:
        state["bridge"] = "stopped"
        # The first write attempt times out against the held lock; a bounded
        # background retry must apply the deletion once the lock is freed.
        reporter.snapshot(refresh=True)
    finally:
        if os.name == "nt":
            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)
        else:
            fcntl.flock(lock.fileno(), fcntl.LOCK_UN)
        lock.close()

    deadline = time.monotonic() + 12.0
    fields = {}
    while time.monotonic() < deadline:
        time.sleep(0.2)
        fields = _native_fields(read())
        if fields.get("native_mcp_bridge") == "stopped" and "native_mcp_bridge_url" not in fields:
            break
    assert fields["native_mcp_bridge"] == "stopped"
    assert "native_mcp_bridge_url" not in fields


def test_stale_retry_cannot_restore_stopped_url(embedded_registry, tmp_path, monkeypatch):
    """A queued older sample must not overwrite a newer successful write.

    Regression for the ``8e731618`` finding: the worker used to apply a queued
    ``serving`` retry even after a newer ``stopped`` publication succeeded,
    resurrecting ``native_mcp_bridge_url`` on the real registry.  A generation
    stamped on every submission lets the retry detect it was superseded and
    skip the write.
    """
    import os
    import threading

    from dcc_mcp_maya import _native_mcp_registry as registry

    server, reporter, state, read = embedded_registry

    # Publish stopped so the registry is clean before the interleaving.
    state["bridge"] = "stopped"
    reporter.snapshot(refresh=True)
    clean = _native_fields(read())
    assert clean["native_mcp_bridge"] == "stopped"
    assert "native_mcp_bridge_url" not in clean

    actual_attempt = registry._attempt
    worker_gate = threading.Event()
    worker_done = threading.Event()

    def pause_old_worker(directory, path, target_id, update):
        if threading.current_thread().name != "dcc-mcp-native-mcp-registry":
            return actual_attempt(directory, path, target_id, update)
        # Hold the worker right before it applies the stale serving sample.
        worker_gate.set()
        assert worker_done.wait(10)
        return actual_attempt(directory, path, target_id, update)

    monkeypatch.setattr(registry, "_attempt", pause_old_worker)
    try:
        # Publish a stale serving sample while the registry lock is held so
        # its direct write fails and the retry worker picks it up.
        if os.name == "nt":
            import msvcrt

            lock = (tmp_path / "services.lock").open("a+b")
            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl

            lock = (tmp_path / "services.lock").open("a+b")
            fcntl.flock(lock.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        try:
            state["bridge"] = "serving"
            reporter.snapshot(refresh=True)
            assert worker_gate.wait(5)
        finally:
            if os.name == "nt":
                lock.seek(0)
                msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(lock.fileno(), fcntl.LOCK_UN)
            lock.close()

        # A newer stopped sample succeeds while the stale retry is paused.
        state["bridge"] = "stopped"
        reporter.snapshot(refresh=True)
        newer = _native_fields(read())
        assert newer["native_mcp_bridge"] == "stopped"
        assert "native_mcp_bridge_url" not in newer
    finally:
        worker_done.set()

    # Let the stale worker finish. It must not restore the removed URL.
    deadline = time.monotonic() + 8.0
    while time.monotonic() < deadline:
        time.sleep(0.2)
        fields = _native_fields(read())
        assert fields["native_mcp_bridge"] == "stopped"
        assert "native_mcp_bridge_url" not in fields


def test_stopped_url_deletion_survives_two_lock_contention_rounds(embedded_registry, tmp_path):
    """A retry that also hits the lock must not lose the pending deletion.

    Regression for the ``d61a3f84`` finding: the worker used to clear its
    pending job before the first background attempt, so two consecutive
    contentions stranded the stale URL even after the lock was released.
    """
    import os

    if os.name != "nt":
        import fcntl

        lock = (tmp_path / "services.lock").open("a+b")
        fcntl.flock(lock.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
    else:
        import msvcrt

        lock = (tmp_path / "services.lock").open("a+b")
        lock.seek(0)
        msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)

    server, reporter, state, read = embedded_registry
    try:
        state["bridge"] = "stopped"
        # The direct attempt times out after ~2s; hold through the first
        # background retry's ~2s window too, then release so a later retry
        # can land.  The old worker dropped the job after that first retry.
        reporter.snapshot(refresh=True)
        time.sleep(4.5)
    finally:
        if os.name == "nt":
            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)
        else:
            fcntl.flock(lock.fileno(), fcntl.LOCK_UN)
        lock.close()

    deadline = time.monotonic() + 12.0
    fields = {}
    while time.monotonic() < deadline:
        time.sleep(0.2)
        fields = _native_fields(read())
        if fields.get("native_mcp_bridge") == "stopped" and "native_mcp_bridge_url" not in fields:
            break
    assert fields["native_mcp_bridge"] == "stopped"
    assert "native_mcp_bridge_url" not in fields


def test_stop_submitted_at_worker_exit_removes_url(embedded_registry, tmp_path, monkeypatch):
    """A stop queued as the worker exits must still clear the registry URL.

    Regression for the ``95165be8`` finding: the worker could commit to exit
    while a newly enqueued stop saw the old thread alive and skipped starting
    a replacement.  The real registry then kept advertising the stale URL.
    """
    import threading

    from dcc_mcp_maya import _native_mcp_registry as registry
    from dcc_mcp_maya import _native_mcp_reporter as reporter_mod

    server, reporter, state, read = embedded_registry
    state["bridge"] = "serving"
    reporter.snapshot(refresh=True)
    assert "native_mcp_bridge_url" in read()

    # Build the same stop payload the reporter produces, including the URL
    # deletion keys, and target the local instance in the real registry.
    instance_id = str(server._handle.instance_id)
    state["bridge"] = "stopped"
    stop_state = reporter.snapshot(refresh=True)
    update = reporter_mod.NativeMcpReporter.registry_update(stop_state)

    actual_attempt = registry._attempt
    worker_gate = threading.Event()
    worker_go = threading.Event()

    def pause_worker(directory, path, target_id, job_update):
        if threading.current_thread().name == "dcc-mcp-native-mcp-registry":
            worker_gate.set()
            assert worker_go.wait(10)
        return actual_attempt(directory, path, target_id, job_update)

    monkeypatch.setattr(registry, "_attempt", pause_worker)
    worker = registry._RetryWorker()
    monkeypatch.setattr(registry, "_retry_worker", worker)
    directory = tmp_path
    path = tmp_path / "services.json"
    try:
        worker.submit(directory, path, instance_id, dict(update))
        assert worker_gate.wait(5)
        # While that worker is paused, a newer stop replaces the pending job.
        worker.submit(directory, path, instance_id, dict(update))
    finally:
        worker_go.set()

    deadline = time.monotonic() + 10.0
    fields = {}
    while time.monotonic() < deadline:
        time.sleep(0.2)
        fields = _native_fields(read())
        if fields.get("native_mcp_bridge") == "stopped":
            break
    assert fields["native_mcp_bridge"] == "stopped"
    assert "native_mcp_bridge_url" not in fields


def test_stop_at_worker_exit_commit_removes_url(embedded_registry, tmp_path, monkeypatch):
    """A stop enqueued at the worker's exit decision must still clear the URL.

    Regression for the ``73020851`` finding: the existing exit-window test
    queued its jobs while the first worker was still blocked inside its
    attempt, so the worker never reached its exit commit and both the buggy
    and fixed implementations passed.  This test drives the worker to a
    *stale* outcome (the exit branch), then holds the real registry lock and
    enqueues a fresh stop while the worker is between that decision and its
    return.  The buggy ``95165be8`` worker cleared ``_pending`` and returned
    with no live thread to drain the new job, stranding the stale URL.  The
    fixed worker commits its exit and the ``active`` marker under one lock, so
    the new submission starts a replacement that deletes the URL on unlock.
    """
    import threading

    from dcc_mcp_maya import _native_mcp_registry as registry

    server, reporter, state, read = embedded_registry
    directory = tmp_path

    def publish(bridge):
        state["bridge"] = bridge
        reporter.snapshot(refresh=True)

    # Locate the worker's outer exit check — after the pending job is cleared
    # and before the thread returns — in both the fixed and the parent form.
    lines, first_lineno = inspect.getsourcelines(registry._RetryWorker._run)
    exit_lineno = next(
        first_lineno + offset
        for offset, line in enumerate(lines)
        if line.startswith("            ")
        and not line.startswith("                ")
        and line.strip()
        in (
            'if still_current and result in ("ok", "stale"):',
            "if exiting:",
        )
    )

    actual_attempt = registry._attempt
    picked = threading.Event()
    run_old = threading.Event()
    at_exit = threading.Event()
    exit_now = threading.Event()
    stale_results = []

    def pause_old_attempt(reg_dir, reg_path, target_id, update):
        if threading.current_thread().name == "dcc-mcp-native-mcp-registry":
            picked.set()
            assert run_old.wait(15)
        result = actual_attempt(reg_dir, reg_path, target_id, update)
        if threading.current_thread().name == "dcc-mcp-native-mcp-registry":
            stale_results.append(result)
        return result

    def trace_exit(frame, event, arg):
        if frame.f_code is not registry._RetryWorker._run.__code__:
            return None
        if event == "line" and frame.f_lineno == exit_lineno and frame.f_locals.get("result") == "stale":
            at_exit.set()
            assert exit_now.wait(15)
        return trace_exit

    monkeypatch.setattr(registry, "_attempt", pause_old_attempt)
    threading.settrace(trace_exit)
    try:
        assert "native_mcp_bridge_url" in read()
        # Hold the real lock while a stop is queued, then supersede it with a
        # serving sample so the held job resolves stale and the worker heads
        # for its exit.  Pause it at that exit decision.
        with hold_registry_lock(directory):
            publish("stopped")
            assert picked.wait(5)
        publish("serving")
        run_old.set()
        assert at_exit.wait(5)
        assert stale_results == ["stale"]
        # Lock held again: enqueue a fresh stop while the old worker sits
        # between its exit commit and return.  The buggy worker leaves it
        # pending with no live thread; the fixed one starts a replacement.
        with hold_registry_lock(directory):
            publish("stopped")
            assert registry._retry_worker._pending is not None
            assert registry._retry_worker._thread.is_alive()
        exit_now.set()

        deadline = time.monotonic() + 12.0
        fields = {}
        while time.monotonic() < deadline:
            time.sleep(0.2)
            fields = _native_fields(read())
            if fields.get("native_mcp_bridge") == "stopped" and "native_mcp_bridge_url" not in fields:
                return
        assert fields.get("native_mcp_bridge") == "stopped"
        pytest.fail("stop enqueued at worker exit was stranded")
    finally:
        run_old.set()
        exit_now.set()
        threading.settrace(None)

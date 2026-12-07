"""Tests for the embedded FileRegistry reconciliation path (Maya 2027 P2).

Core 0.22.x cannot carry adapter-published ``native_mcp_*`` keys into the
first embedded registration, and its heartbeat cannot delete string metadata.
These tests pin the adapter-scoped patch that closes both gaps.
"""

from __future__ import annotations

import json
import threading
import time

import pytest

from dcc_mcp_maya import _native_mcp_registry


def _write_rows(directory, rows):
    path = directory / "services.json"
    path.write_text(json.dumps(rows), encoding="utf-8")
    return path


def _read_rows(directory):
    path = directory / "services.json"
    return json.loads(path.read_text(encoding="utf-8"))


def _row(instance_id, metadata=None, dcc_type="maya"):
    return {
        "dcc_type": dcc_type,
        "instance_id": instance_id,
        "host": "127.0.0.1",
        "port": 12345,
        "metadata": dict(metadata or {}),
    }


def test_reconcile_adds_and_deletes_only_target_row(tmp_path):
    own = "local-instance"
    other = "other-instance"
    _write_rows(
        tmp_path,
        [
            _row(own, {"dcc_mcp_instance_type": "gui"}),
            _row(other, {"native_mcp_bridge": "serving"}),
        ],
    )

    added = _native_mcp_registry.reconcile_instance_metadata(
        str(tmp_path),
        own,
        {"native_mcp_bridge": "serving", "native_mcp_bridge_url": "http://127.0.0.1:1/mcp"},
    )
    assert added is True
    rows = _read_rows(tmp_path)
    own_row = next(r for r in rows if r["instance_id"] == own)
    other_row = next(r for r in rows if r["instance_id"] == other)
    assert own_row["metadata"]["native_mcp_bridge"] == "serving"
    assert own_row["metadata"]["native_mcp_bridge_url"] == "http://127.0.0.1:1/mcp"
    assert own_row["metadata"]["dcc_mcp_instance_type"] == "gui"
    assert other_row["metadata"] == {"native_mcp_bridge": "serving"}

    deleted = _native_mcp_registry.reconcile_instance_metadata(
        str(tmp_path),
        own,
        {"native_mcp_bridge": "stopped", "native_mcp_bridge_url": ""},
    )
    assert deleted is True
    rows = _read_rows(tmp_path)
    own_row = next(r for r in rows if r["instance_id"] == own)
    assert own_row["metadata"]["native_mcp_bridge"] == "stopped"
    assert "native_mcp_bridge_url" not in own_row["metadata"]


def test_reconcile_ignores_unknown_instance(tmp_path):
    _write_rows(tmp_path, [_row("other-instance")])
    assert (
        _native_mcp_registry.reconcile_instance_metadata(str(tmp_path), "missing", {"native_mcp_bridge": "serving"})
        is False
    )
    assert _read_rows(tmp_path)[0]["metadata"] == {}


def test_reconcile_handles_dict_shaped_registry(tmp_path):
    _write_rows(tmp_path, {"maya:local": _row("local-instance")})
    assert (
        _native_mcp_registry.reconcile_instance_metadata(
            str(tmp_path), "local-instance", {"native_mcp_bridge": "serving"}
        )
        is True
    )
    rows = _read_rows(tmp_path)
    assert rows["maya:local"]["metadata"]["native_mcp_bridge"] == "serving"


def test_reconcile_noops_without_identity(tmp_path):
    assert _native_mcp_registry.reconcile_instance_metadata(str(tmp_path), "", {"a": "b"}) is False
    assert _native_mcp_registry.reconcile_instance_metadata("", "id", {"a": "b"}) is False
    assert _native_mcp_registry.reconcile_instance_metadata(str(tmp_path), "id", {}) is False


def test_reconcile_skips_when_lock_is_held(tmp_path, monkeypatch):
    """A contended registry is skipped, never waited on indefinitely."""
    _write_rows(tmp_path, [_row("local-instance")])

    import os

    if os.name == "nt":
        import msvcrt

        lock_path = tmp_path / "services.lock"
        handle = lock_path.open("a+b")
        handle.seek(0)
        msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
        try:
            assert (
                _native_mcp_registry.reconcile_instance_metadata(
                    str(tmp_path), "local-instance", {"native_mcp_bridge": "serving"}
                )
                is False
            )
        finally:
            handle.seek(0)
            msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
            handle.close()
    else:
        pytest.skip("Windows lock contention test")


def test_retry_keeps_job_after_two_lock_failures(monkeypatch):
    """A second contention must not drop the queued stop deletion.

    Regression for the review finding on ``d61a3f84``: the worker used to
    clear ``_pending`` as soon as it took the job, so if the first background
    retry also hit the lock the stale ``native_mcp_bridge_url`` was stranded.
    """
    attempts = []

    def fake_attempt(directory, path, target_id, update):
        attempts.append(dict(update))
        return "retry" if len(attempts) < 3 else "ok"

    monkeypatch.setattr(_native_mcp_registry, "_attempt", fake_attempt)
    monkeypatch.setattr(_native_mcp_registry, "_RETRY_DELAY_SECS", 0.01)
    worker = _native_mcp_registry._RetryWorker()
    worker.submit(None, None, "local-instance", {"native_mcp_bridge_url": ""})
    deadline = time.monotonic() + 5.0
    while len(attempts) < 3 and time.monotonic() < deadline:
        time.sleep(0.01)
    assert len(attempts) == 3
    deadline = time.monotonic() + 5.0
    while worker._pending is not None and time.monotonic() < deadline:
        time.sleep(0.01)
    assert worker._pending is None


def test_superseded_retry_is_discarded(monkeypatch):
    """A write reported stale must be dropped without another attempt.

    Regression for the ``8e731618`` finding: a stale ``serving`` retry could
    restore a URL that a newer ``stopped`` write had already removed.  The
    worker treats ``stale`` as terminal, so the superseded job never runs
    again and never writes to the registry.
    """
    attempts = []
    release = threading.Event()

    def fake_attempt(directory, path, target_id, update):
        attempts.append(dict(update))
        release.wait(5)
        return "stale"

    monkeypatch.setattr(_native_mcp_registry, "_attempt", fake_attempt)
    monkeypatch.setattr(_native_mcp_registry, "_RETRY_DELAY_SECS", 0.01)
    worker = _native_mcp_registry._RetryWorker()
    worker.submit(None, None, "local-instance", {"native_mcp_bridge": "serving"})
    deadline = time.monotonic() + 5.0
    while not attempts and time.monotonic() < deadline:
        time.sleep(0.01)
    assert len(attempts) == 1

    release.set()
    deadline = time.monotonic() + 5.0
    while worker._pending is not None and time.monotonic() < deadline:
        time.sleep(0.01)
    assert worker._pending is None
    # The worker must not retry a job that a newer submission superseded.
    time.sleep(0.3)
    assert len(attempts) == 1


def test_submit_while_worker_busy_is_drained(monkeypatch):
    """A submit arriving while the worker retries must still be processed.

    Regression for the ``95165be8`` finding: a stop enqueued while the worker
    was about to exit could sit pending with no live thread to drain it.  The
    worker commits its exit decision and the active marker under one lock,
    so a concurrent submit either joins the running worker or starts a new
    one; the queue is never left stranded.
    """
    attempts = []
    release = threading.Event()
    in_attempt = threading.Event()

    def gated_attempt(directory, path, target_id, update):
        attempts.append(dict(update))
        if len(attempts) == 1:
            in_attempt.set()
            assert release.wait(5)
        return "ok"

    monkeypatch.setattr(_native_mcp_registry, "_attempt", gated_attempt)
    monkeypatch.setattr(_native_mcp_registry, "_RETRY_DELAY_SECS", 0.01)
    worker = _native_mcp_registry._RetryWorker()

    worker.submit(None, None, "local-instance", {"native_mcp_bridge": "serving"})
    assert in_attempt.wait(5)
    worker.submit(None, None, "local-instance", {"native_mcp_bridge": "stopped"})
    release.set()

    deadline = time.monotonic() + 5.0
    while worker._pending is not None and time.monotonic() < deadline:
        time.sleep(0.01)
    assert worker._pending is None
    assert [a["native_mcp_bridge"] for a in attempts] == ["serving", "stopped"]

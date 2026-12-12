"""Observe only the active Maya launch through the public Core sampler."""

import os
import threading
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from dcc_mcp_maya import get_current_instance_id
from dcc_mcp_maya.sidecar import _registration as registrations

A = "804dfae2-64e3-496d-a584-b131951766c4"
B = "9b5c2c60-f9e8-405d-bff7-829ea6182dbd"


@pytest.fixture(autouse=True)
def cleanup():
    registrations.publish_current_sidecar(None)
    yield
    registrations.publish_current_sidecar(None)


def launch(instance_id=A):
    return {
        "watch_pid": os.getpid(),
        "dcc_type": "maya",
        "readiness_selector": {"instance_id": instance_id},
        "environment": {"set": {"NOT_RETAINED": "fixture"}},
    }


def test_confirmation_only_runs_off_the_ui_thread_and_does_not_poll_in_parallel(monkeypatch):
    owner = threading.get_ident()
    entered = threading.Event()
    release = threading.Event()
    clock = [1.0]
    monkeypatch.setattr(registrations, "monotonic", lambda: clock[0])
    proc = SimpleNamespace(poll=lambda: None)
    calls = []

    def confirm(contract, process):
        assert threading.get_ident() != owner
        assert process is proc
        assert "environment" not in contract
        calls.append(contract["readiness_selector"]["instance_id"])
        entered.set()
        assert release.wait(5)
        return A

    registry = registrations.Registration(launch(), proc, confirm)
    registrations.publish_current_sidecar(registry)
    assert get_current_instance_id() is None
    try:
        assert entered.wait(3)
        for _ in range(8):
            assert get_current_instance_id() is None
        assert calls == [A]
    finally:
        release.set()
    assert registry._pending.result(timeout=3) == A
    assert get_current_instance_id() == A
    assert calls == [A]
    clock[0] += 2.1
    assert get_current_instance_id() is None
    assert registry._pending.result(timeout=3) == A
    assert get_current_instance_id() == A
    proc.poll = lambda: 0
    assert get_current_instance_id() is None


def test_late_first_launch_never_overwrites_the_successor():
    entered = threading.Event()
    release = threading.Event()
    proc = SimpleNamespace(poll=lambda: None)

    def first_provider(*_):
        entered.set()
        assert release.wait(5)
        return A

    first = registrations.Registration(launch(), proc, first_provider)
    next_owner = registrations.Registration(launch(B), proc, lambda *_: B)
    registrations.publish_current_sidecar(first)
    assert get_current_instance_id() is None
    pending = first._pending
    try:
        assert entered.wait(3)
        registrations.publish_current_sidecar(next_owner)
        assert get_current_instance_id() is None
        assert next_owner._pending.result(timeout=3) == B
        assert get_current_instance_id() == B
    finally:
        release.set()
    assert pending.result(timeout=3) == A
    assert first.snapshot() is None
    assert get_current_instance_id() == B
    registrations.publish_current_sidecar(None)
    assert get_current_instance_id() is None


def test_invalid_or_foreign_launch_never_schedules_a_registry_read():
    probe = Mock()
    for attrs in ({"watch_pid": os.getpid() + 1}, {"dcc_type": "unreal"}, {"readiness_selector": {}}):
        registry = registrations.Registration({**launch(), **attrs}, Mock(), probe)
        registrations.publish_current_sidecar(registry)
        assert get_current_instance_id() is None
    probe.assert_not_called()


def test_refresh_failure_and_mismatched_identity_revoke_cached_identity(monkeypatch):
    clock = [0.0]
    monkeypatch.setattr(registrations, "monotonic", lambda: clock[0])
    probe = Mock(side_effect=[A, OSError("offline"), B])
    registration = registrations.Registration(launch(), SimpleNamespace(poll=lambda: None), probe)
    registrations.publish_current_sidecar(registration)
    assert get_current_instance_id() is None
    registration._pending.result(timeout=3)
    assert get_current_instance_id() == A
    clock[0] += 0.6
    assert get_current_instance_id() == A
    with pytest.raises(OSError):
        registration._pending.result(timeout=3)
    assert get_current_instance_id() is None
    clock[0] += 0.6
    assert get_current_instance_id() is None
    registration._pending.result(timeout=3)
    assert get_current_instance_id() is None


def test_public_core_registry_round_trip_retains_only_this_launch(tmp_path, monkeypatch):
    import json
    import time

    from dcc_mcp_core import deployment

    confirm = getattr(deployment, "confirm_sidecar_registration", None)
    if confirm is None:
        pytest.skip("Core predates the launch registration API")
    clock = [3.0]
    monkeypatch.setattr(registrations, "monotonic", lambda: clock[0])
    host_pid = os.getpid()
    rpc = "qtserver://127.0.0.1:11888"
    contract = deployment.build_sidecar_command(
        dcc_type="maya", host_rpc=rpc, watch_pid=host_pid, registry_dir=tmp_path, instance_id=A
    )
    assert contract["success"]
    proc = SimpleNamespace(pid=4421, poll=lambda: None)
    row = {
        "last_heartbeat": time.time(),
        "instance_id": A,
        "dcc_type": "maya",
        "pid": proc.pid,
        "host_pid": host_pid,
        "status": "available",
        "metadata": {
            "dcc_mcp_role": "per-dcc-sidecar",
            "dispatch_status": "ready",
            "sidecar_pid": str(proc.pid),
            "host_rpc_uri": rpc,
            "mcp_url": "http://127.0.0.1:11889/mcp",
        },
    }
    other = dict(row, instance_id=B)
    registry_file = tmp_path / "services.json"
    registry_file.write_text(json.dumps([other, row]), encoding="utf-8")
    registration = registrations.Registration(contract, proc, confirm)
    registrations.publish_current_sidecar(registration)
    assert get_current_instance_id() is None
    registration._pending.result(timeout=3)
    assert get_current_instance_id() == A
    registry_file.write_text(json.dumps([other]), encoding="utf-8")
    clock[0] += 0.6
    get_current_instance_id()
    registration._pending.result(timeout=3)
    assert get_current_instance_id() is None

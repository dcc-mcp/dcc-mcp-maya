"""Sidecar observations do not grant execution or persist beyond one UI handoff."""

import json
import os
import queue
import sys
import threading
import time
from types import SimpleNamespace
from unittest.mock import Mock
from uuid import uuid4

import pytest
from dcc_mcp_core import deployment

from dcc_mcp_maya import request_current_sidecar_instance_id
from dcc_mcp_maya.sidecar import _binding


def handle(pid=201):
    return SimpleNamespace(maya_pid=os.getpid(), proc=SimpleNamespace(pid=pid, poll=lambda: None), launch_contract={})


def test_only_one_check_and_one_ui_delivery_are_accepted(monkeypatch):
    started = threading.Event()
    release = threading.Event()
    worker_threads = []
    delivered = []
    posted = queue.Queue()
    bound = _binding._SidecarBinding()
    owner = handle()
    bound.attach(owner)
    identity = str(uuid4())

    def confirm(actual):
        assert actual is owner
        worker_threads.append(threading.current_thread())
        started.set()
        assert release.wait(5)
        return identity

    monkeypatch.setattr(_binding, "_confirm", confirm)
    assert bound.request(delivered.append, posted.put)
    try:
        assert started.wait(5)
        assert not bound.request(delivered.append, posted.put)
        assert delivered == []
    finally:
        release.set()
    deliver = posted.get(timeout=5)
    assert not bound.request(delivered.append, posted.put)
    assert delivered == []
    deliver()
    assert delivered == [identity]
    assert worker_threads[0] is not threading.main_thread()
    worker_threads[0].join(5)
    assert not worker_threads[0].is_alive()


@pytest.mark.parametrize("when", ["checking", "queued"])
def test_detach_drops_old_delivery_and_never_retargets(monkeypatch, when):
    old, new = handle(), handle()  # Simulate PID reuse with a different Popen/launch.
    a, b = str(uuid4()), str(uuid4())
    entered, release = threading.Event(), threading.Event()
    posted, results = queue.Queue(), []
    bound = _binding._SidecarBinding()
    bound.attach(old)

    def confirm(h):
        if h is not old:
            assert h is new
            return b
        entered.set()
        assert release.wait(5)
        return a

    monkeypatch.setattr(_binding, "_confirm", confirm)
    assert bound.request(results.append, posted.put)
    assert entered.wait(5)
    if when == "queued":
        release.set()
        deliver = posted.get(timeout=5)
    bound.detach(old)
    assert not bound.request(results.append, posted.put)
    bound.attach(new)
    bound.detach(old)  # A late detach cannot withdraw the replacement.
    if when == "checking":
        release.set()
        deliver = posted.get(timeout=5)
    deliver()
    assert results == []
    assert bound.request(results.append, posted.put)
    posted.get(timeout=5)()
    assert results == [b]


@pytest.mark.parametrize("change", ["exited", "expired", "worker_error"])
def test_no_cached_positive_after_failure(monkeypatch, change):
    posted, results = queue.Queue(), []
    owner = handle()
    bound = _binding._SidecarBinding()
    bound.attach(owner)
    outcome = Mock(return_value=str(uuid4()))
    monkeypatch.setattr(_binding, "_confirm", outcome)
    assert bound.request(results.append, posted.put)
    posted.get(timeout=5)()
    if change == "worker_error":
        outcome.side_effect = OSError("unavailable")
    assert bound.request(results.append, posted.put)
    deliver = posted.get(timeout=5)
    if change == "exited":
        owner.proc.poll = lambda: 1
    if change == "expired":
        monkeypatch.setattr(_binding, "_MAX_SAMPLE_AGE_SECONDS", -1)
    deliver()
    assert results == [outcome.return_value, None]
    assert outcome.call_count == 2


def test_public_entry_is_ui_only_and_rejects_nonlocal_host(monkeypatch):
    posted, results = queue.Queue(), []
    owner = handle()
    bound = _binding._SidecarBinding()
    monkeypatch.setattr(_binding, "_plugin_binding", bound)
    monkeypatch.setitem(sys.modules, "maya.utils", SimpleNamespace(executeDeferred=posted.put))
    assert not request_current_sidecar_instance_id(results.append)
    owner.maya_pid += 1
    bound.attach(owner)
    assert not request_current_sidecar_instance_id(results.append)
    owner.maya_pid = os.getpid()
    monkeypatch.setattr(_binding, "_confirm", lambda _owner: None)
    thread = threading.Thread(target=lambda: results.append(request_current_sidecar_instance_id(results.append)))
    thread.start()
    thread.join(5)
    assert results == [False]
    assert request_current_sidecar_instance_id(results.append)
    posted.get(timeout=5)()
    assert results == [False, None]


def test_callback_can_detach_and_its_exception_does_not_consume_slot(monkeypatch):
    bound, owner, posted = _binding._SidecarBinding(), handle(), queue.Queue()
    bound.attach(owner)
    monkeypatch.setattr(_binding, "_confirm", lambda _: None)

    def closing_panel(_value):
        bound.detach(owner)
        raise RuntimeError("panel closed")

    assert bound.request(closing_panel, posted.put)
    with pytest.raises(RuntimeError, match="panel closed"):
        posted.get(timeout=5)()
    replacement = handle()
    bound.attach(replacement)
    assert bound.request(lambda _: None, posted.put)
    posted.get(timeout=5)()


def test_fresh_registration_for_two_distinct_launches(tmp_path):
    # Use the real Core API when installed. No mocked verifier or registry API.
    # Native release, candidate wheel and live Maya evidence are separate gates.
    supported = hasattr(deployment, "confirm_sidecar_registration")
    owners = []
    rows = []
    for index in (0, 1):
        owner = handle(201 + index)
        identity = str(uuid4())
        rpc = "qtserver://127.0.0.1:{}".format(18001 + index)
        owner.launch_contract = deployment.build_sidecar_command(
            dcc_type="maya",
            host_rpc=rpc,
            instance_id=identity,
            watch_pid=owner.maya_pid,
            registry_dir=tmp_path,
            server_bin=sys.executable,
        )
        assert owner.launch_contract["success"]
        owners.append(owner)
        rows.append(
            {
                "instance_id": identity,
                "dcc_type": "maya",
                "status": "available",
                "pid": owner.proc.pid,
                "last_heartbeat": time.time(),
                "host_pid": owner.maya_pid,
                "metadata": {
                    "dcc_mcp_role": "per-dcc-sidecar",
                    "dispatch_status": "ready",
                    "sidecar_pid": str(owner.proc.pid),
                    "host_rpc_uri": rpc,
                    "mcp_url": "http://127.0.0.1:{}/mcp".format(18101 + index),
                },
            }
        )

    def write(records):
        (tmp_path / "services.json").write_text(json.dumps(records), encoding="utf-8")

    a, b = _binding._SidecarBinding(), _binding._SidecarBinding()
    a.attach(owners[0])
    b.attach(owners[1])
    results = []

    def read(bound):
        posted = queue.Queue()
        assert bound.request(results.append, posted.put)
        posted.get(timeout=5)()

    read(a)  # No registration is not evidence, even with a requested ID.
    write(rows[::-1])
    read(a)
    read(b)
    write(rows[1:])
    read(a)
    read(b)
    rows[1]["last_heartbeat"] = time.time() - 120
    write(rows[1:])
    read(b)  # Same child/UUID, but its heartbeat has expired.
    ids = [r["instance_id"] if supported else None for r in rows]
    assert results == [None, ids[0], ids[1], None, ids[1], None]

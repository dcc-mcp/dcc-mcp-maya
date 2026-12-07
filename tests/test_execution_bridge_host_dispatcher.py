"""Regression tests for forwarding native queue dispatchers to HostExecutionBridge."""

from __future__ import annotations

from types import SimpleNamespace

from dcc_mcp_maya import server as maya_server


def test_attach_dispatcher_forwards_host_queue_dispatcher_to_execution_bridge(monkeypatch):
    captured = {}

    class FakeBridge:
        def __init__(self, **kwargs):
            captured.update(kwargs)

    class FakeQueueDispatcher:
        def post(self, fn):
            return fn()

        def tick(self):
            return 0

    monkeypatch.setattr(maya_server, "HostExecutionBridge", FakeBridge)
    monkeypatch.setattr(maya_server, "MayaCallableDispatcher", lambda d: ("callable_wrapper", d))

    queue_dispatcher = FakeQueueDispatcher()
    registered = []
    fake_self = SimpleNamespace(
        _dcc_name="maya",
        _maya_dispatcher=None,
        _host_dispatcher=None,
        _execution_bridge=None,
        _server=SimpleNamespace(attach_dispatcher=lambda d: None),
        _readiness=SimpleNamespace(bound_server=None, bind=lambda s: None),
        _resolve_host_queue_dispatcher=maya_server.MayaMcpServer._resolve_host_queue_dispatcher,
        register_host_execution_bridge=lambda b: registered.append(b),
    )
    fake_self._register_execution_bridge = lambda dispatcher, host_dispatcher=None: (
        maya_server.MayaMcpServer._register_execution_bridge(
            fake_self,
            dispatcher,
            host_dispatcher=host_dispatcher,
        )
    )

    maya_server.MayaMcpServer.attach_dispatcher(fake_self, queue_dispatcher)

    assert captured["dispatcher"] == ("callable_wrapper", queue_dispatcher)
    assert captured["host_dispatcher"] is queue_dispatcher
    assert captured["default_thread_affinity"] == "main"
    assert len(registered) == 1


def test_register_execution_bridge_falls_back_cleanly_when_core_lacks_host_dispatcher_kwarg(monkeypatch):
    captured = {}

    class LegacyFakeBridge:
        def __init__(self, *, dispatcher=None, runner=None, default_thread_affinity="any"):
            captured["dispatcher"] = dispatcher
            captured["default_thread_affinity"] = default_thread_affinity

    monkeypatch.setattr(maya_server, "HostExecutionBridge", LegacyFakeBridge)

    registered = []
    fake_self = SimpleNamespace(
        _execution_bridge=None,
        register_host_execution_bridge=lambda b: registered.append(b),
    )

    maya_server.MayaMcpServer._register_execution_bridge(
        fake_self,
        "wrapped",
        host_dispatcher="native_queue",
    )

    assert captured == {"dispatcher": "wrapped", "default_thread_affinity": "main"}
    assert len(registered) == 1

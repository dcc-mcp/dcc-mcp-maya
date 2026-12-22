"""Only an already-published embedded Maya singleton can supply the process-local ID."""

import threading
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from dcc_mcp_core import factory

import dcc_mcp_maya
from dcc_mcp_maya import server
from dcc_mcp_maya.sidecar import _registration as sidecar_registration

UUID = "aaaaaaaa-bbbb-4ccc-8ddd-eeeeeeeeeeee"
# During the rollout the same suite runs against Core releases with and without snapshot_instance_id.
HAS_CORE_SNAPSHOT = hasattr(factory, "snapshot_instance_id")


def test_public_exports_do_not_shadow_sidecar_identity():
    assert dcc_mcp_maya.get_current_instance_id is sidecar_registration.get_current_instance_id
    assert dcc_mcp_maya.get_current_embedded_instance_id is server.get_current_embedded_instance_id
    assert dcc_mcp_maya.__all__.count("get_current_instance_id") == 1
    assert dcc_mcp_maya.__all__.count("get_current_embedded_instance_id") == 1


@pytest.fixture(autouse=True)
def isolated_singleton(monkeypatch):
    monkeypatch.setattr(server, "_instance_holder", [None])
    monkeypatch.setattr(server, "_server_instance", None)
    monkeypatch.setattr(server, "_server_lock", threading.RLock())
    monkeypatch.setattr(server, "_bootstrap_ui_control", None)
    monkeypatch.setattr(server, "_startup_attempted", False)
    monkeypatch.setattr(server, "_auto_correct_pyexec", lambda: None)


@pytest.mark.parametrize(
    ("running", "raw", "expected"),
    [(True, UUID.upper(), UUID), (True, "unknown", None), (True, None, None), (False, UUID, None)],
)
def test_local_singleton_only(monkeypatch, running, raw, expected):
    owner = SimpleNamespace(is_running=running, instance_id=raw)
    monkeypatch.setattr(server, "_server_instance", owner)
    server._instance_holder[0] = owner
    assert dcc_mcp_maya.get_current_embedded_instance_id() == (expected if HAS_CORE_SNAPSHOT else None)
    assert server._instance_holder[0] is owner


def test_core_without_snapshot_leaves_public_lookup_unbound(monkeypatch):
    # A running owner is *not* enough on legacy Core. Never recreate the
    # snapshot locally, wait on its lock, or try to restart the server.
    owner = SimpleNamespace(is_running=True, instance_id=UUID)
    monkeypatch.setattr(server, "_snapshot_instance_id", None)
    monkeypatch.setattr(server, "_server_instance", owner)
    server._instance_holder[0] = owner
    monkeypatch.setattr(server, "_server_lock", object())
    monkeypatch.setattr(server, "start_server", Mock(side_effect=AssertionError("must not start")))
    assert dcc_mcp_maya.get_current_embedded_instance_id() is None
    server.start_server.assert_not_called()


def test_does_not_bootstrap_or_guess(monkeypatch):
    start = Mock(side_effect=AssertionError("lookup must not boot a server"))
    monkeypatch.setattr(server, "start_server", start)
    server._instance_holder[0] = SimpleNamespace(is_running=True, instance_id=UUID)
    assert dcc_mcp_maya.get_current_embedded_instance_id() is None
    start.assert_not_called()


def test_busy_lifecycle_lock_does_not_block_host_thread(monkeypatch):
    monkeypatch.setattr(server, "_server_instance", SimpleNamespace(is_running=True, instance_id=UUID))
    results = []
    finished = threading.Event()

    def lookup():
        results.append(dcc_mcp_maya.get_current_embedded_instance_id())
        finished.set()

    reader = threading.Thread(target=lookup)
    with server._server_lock:
        reader.start()
        before_release = finished.wait(5)
    reader.join(5)
    assert before_release and not reader.is_alive()
    assert results == [None]


@pytest.mark.parametrize("register_builtins", [True, False])
def test_only_completed_start_is_visible_to_reentrant_callbacks(monkeypatch, register_builtins):
    observations = []

    class ControlledServer:
        instance_id = UUID
        is_running = False

        def __init__(self, **_kwargs):
            self._handle = object()

        def register_builtin_actions(self, **_kwargs):
            pass

        def start(self):
            self.is_running = True  # The native handle exists before Maya start() returns.
            observations.append(dcc_mcp_maya.get_current_embedded_instance_id())
            return self._handle

        def stop(self):
            observations.append(dcc_mcp_maya.get_current_embedded_instance_id())
            self.is_running = False

    monkeypatch.setattr(server, "MayaMcpServer", ControlledServer)
    read_id = dcc_mcp_maya.get_current_embedded_instance_id
    assert read_id() is None
    first = server.start_server(register_builtins=register_builtins)
    assert read_id() == (UUID if HAS_CORE_SNAPSHOT else None)
    assert server.start_server(register_builtins=register_builtins) is first
    assert read_id() == (UUID if HAS_CORE_SNAPSHOT else None)
    server.stop_server()
    assert read_id() is None
    # Maya short-circuits a second builtins start; the Core factory invokes
    # the existing owner's start() again, on the same reentrant lock.
    assert observations == ([None, None] if register_builtins else [None, None, None])


def test_failed_start_does_not_publish_partial_owner(monkeypatch):
    owner = SimpleNamespace(
        instance_id=UUID,
        is_running=True,
        register_builtin_actions=Mock(),
        start=Mock(side_effect=RuntimeError("incomplete startup")),
    )
    monkeypatch.setattr(server, "MayaMcpServer", lambda **_kwargs: owner)
    with pytest.raises(RuntimeError, match="incomplete startup"):
        server.start_server()
    assert server._instance_holder[0] is owner  # It can still be cleaned up.
    assert server._server_instance is None
    assert dcc_mcp_maya.get_current_embedded_instance_id() is None


def test_failed_stop_stays_unpublished_and_can_retry(monkeypatch):
    owner = SimpleNamespace(is_running=True, instance_id=UUID, stop=Mock(side_effect=[RuntimeError("teardown"), None]))
    monkeypatch.setattr(server, "_server_instance", owner)
    server._instance_holder[0] = owner
    with pytest.raises(RuntimeError, match="teardown"):
        server.stop_server()
    assert dcc_mcp_maya.get_current_embedded_instance_id() is None
    assert server._server_instance is None
    server.stop_server()
    assert server._instance_holder[0] is None

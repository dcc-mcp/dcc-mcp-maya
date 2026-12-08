"""In-process lookup is read-only; gateways still verify readiness and grants."""

from types import SimpleNamespace
from unittest.mock import Mock

import pytest

import dcc_mcp_maya
from dcc_mcp_maya import server


@pytest.mark.parametrize(
    ("running", "raw", "expected"),
    [
        (True, "AAAAAAAA-BBBB-4CCC-8DDD-EEEEEEEEEEEE", "aaaaaaaa-bbbb-4ccc-8ddd-eeeeeeeeeeee"),
        (True, "unknown", None),
        (True, None, None),
        (False, "aaaaaaaa-bbbb-4ccc-8ddd-eeeeeeeeeeee", None),
    ],
)
def test_local_singleton_only(monkeypatch, running, raw, expected):
    owner = SimpleNamespace(is_running=running, instance_id=raw)
    monkeypatch.setattr(server, "_instance_holder", [owner])
    assert dcc_mcp_maya.get_current_instance_id() == expected
    assert server._instance_holder[0] is owner


def test_does_not_bootstrap_or_guess(monkeypatch):
    start = Mock(side_effect=AssertionError("lookup must not boot a server"))
    monkeypatch.setattr(server, "start_server", start)
    monkeypatch.setattr(server, "_instance_holder", [None])
    assert dcc_mcp_maya.get_current_instance_id() is None
    start.assert_not_called()


def test_in_progress_lifecycle_does_not_block_host_thread(monkeypatch):
    lock = Mock()
    lock.acquire.return_value = False
    monkeypatch.setattr(server, "_server_lock", lock)
    assert dcc_mcp_maya.get_current_instance_id() is None
    lock.acquire.assert_called_once_with(False)
    lock.release.assert_not_called()

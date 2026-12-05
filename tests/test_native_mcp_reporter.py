"""Unit tests for :mod:`dcc_mcp_maya._native_mcp_reporter` (Maya 2027 P2).

The reporter is the adapter-side half of the cross-repo contract: it probes
the native bridge at existing refresh points, caches the result briefly, and
exposes ``native_mcp_*`` keys for the registry row and the context snapshot.
"""

from __future__ import annotations

import json

import pytest

from dcc_mcp_maya import _native_bridge, _native_mcp_reporter


def _state(**overrides):
    defaults = dict(
        supported=True,
        bridge=_native_bridge.BRIDGE_STOPPED,
        assistant=_native_bridge.ASSISTANT_ENABLED,
        probed_at_unix=1700000000,
        probe_seq=_native_bridge.next_probe_seq(),
    )
    defaults.update(overrides)
    return _native_bridge.NativeMcpState(**defaults)


@pytest.fixture()
def reset_cache():
    _native_mcp_reporter.reset_for_tests()
    yield
    _native_mcp_reporter.reset_for_tests()


def test_snapshot_probes_once_within_ttl(reset_cache):
    calls = []
    reporter = _native_mcp_reporter.NativeMcpReporter(
        probe=lambda: calls.append(1) or _state(),
        ttl_secs=60.0,
        clock=lambda: 100.0,
        is_main_thread=lambda: True,
    )
    reporter.snapshot()
    reporter.snapshot()
    assert len(calls) == 1


def test_snapshot_reprobes_after_ttl(reset_cache):
    calls = []
    clock = {"now": 0.0}
    reporter = _native_mcp_reporter.NativeMcpReporter(
        probe=lambda: calls.append(1) or _state(),
        ttl_secs=5.0,
        clock=lambda: clock["now"],
        is_main_thread=lambda: True,
    )
    reporter.snapshot()
    clock["now"] = 6.0
    reporter.snapshot()
    assert len(calls) == 2


def test_off_main_thread_reuses_last_value(reset_cache):
    main = {"on": True}
    calls = []
    reporter = _native_mcp_reporter.NativeMcpReporter(
        probe=lambda: (
            calls.append(1) or _state(bridge=_native_bridge.BRIDGE_SERVING, bridge_url="http://127.0.0.1:27210/mcp")
        ),
        ttl_secs=0.0,
        clock=lambda: 10.0,
        is_main_thread=lambda: main["on"],
    )
    first = reporter.snapshot()
    main["on"] = False
    second = reporter.snapshot()
    assert first is second
    assert len(calls) == 1


def test_off_main_thread_without_cache_is_unknown(reset_cache):
    reporter = _native_mcp_reporter.NativeMcpReporter(
        probe=lambda: pytest.fail("must not probe off the main thread"),
        is_main_thread=lambda: False,
    )
    state = reporter.snapshot()
    assert state.bridge == _native_bridge.BRIDGE_UNKNOWN


def test_metadata_round_trips_contract_keys(reset_cache):
    reporter = _native_mcp_reporter.NativeMcpReporter(
        probe=lambda: _state(
            bridge=_native_bridge.BRIDGE_SERVING,
            bridge_port=27215,
            bridge_url="http://127.0.0.1:27215/mcp",
            applied_tool_level="read_write",
            token_mode="per_open",
        ),
        clock=lambda: 0.0,
        is_main_thread=lambda: True,
    )
    metadata = reporter.metadata()
    assert metadata["native_mcp_bridge"] == "serving"
    assert metadata["native_mcp_bridge_url"] == "http://127.0.0.1:27215/mcp"
    assert metadata["native_mcp_bridge_tool_level"] == "read_write"
    assert metadata["native_mcp_bridge_token_mode"] == "per_open"
    assert metadata["native_mcp_bridge_probed_at_unix"].isdigit()
    assert metadata["native_mcp_assistant"] == "enabled"
    json.dumps(metadata)


def test_context_fields_strip_internal_details(reset_cache):
    reporter = _native_mcp_reporter.NativeMcpReporter(
        probe=lambda: _state(bridge=_native_bridge.BRIDGE_STOPPED),
        clock=lambda: 0.0,
        is_main_thread=lambda: True,
    )
    fields = reporter.context_fields()
    assert fields["native_mcp_bridge"] == "stopped"
    assert "native_mcp_bridge_url" not in fields
    # Internal detail stays out of the registry/context contract.
    assert "bridge" not in fields


def test_probe_exception_degrades_to_unknown(reset_cache):
    def boom():
        raise RuntimeError("probe exploded")

    reporter = _native_mcp_reporter.NativeMcpReporter(probe=boom, clock=lambda: 0.0, is_main_thread=lambda: True)
    state = reporter.snapshot()
    assert state.bridge == _native_bridge.BRIDGE_UNKNOWN


def test_disabled_by_env(monkeypatch, reset_cache):
    monkeypatch.setenv(_native_mcp_reporter.ENV_DISABLED, "0")
    reporter = _native_mcp_reporter.NativeMcpReporter(
        probe=lambda: pytest.fail("disabled reporter must not probe"),
        clock=lambda: 0.0,
        is_main_thread=lambda: True,
    )
    assert reporter.enabled is False
    assert reporter.metadata() == {}


def test_module_singleton_is_reused(reset_cache):
    assert _native_mcp_reporter.get_reporter() is _native_mcp_reporter.get_reporter()


def test_force_refresh_bypasses_ttl(reset_cache):
    calls = []
    reporter = _native_mcp_reporter.NativeMcpReporter(
        probe=lambda: calls.append(1) or _state(),
        ttl_secs=600.0,
        clock=lambda: 0.0,
        is_main_thread=lambda: True,
    )
    reporter.snapshot()
    reporter.snapshot(refresh=True)
    assert len(calls) == 2


# ---------------------------------------------------------------------------
# Registry binding
# ---------------------------------------------------------------------------


class _FakeHandle(object):
    def __init__(self):
        self.updates = []

    def update_gateway_metadata(self, metadata):
        self.updates.append(dict(metadata))


class _FakeConfig(object):
    def __init__(self):
        self.instance_metadata = {"dcc_mcp_instance_type": "gui"}


class _FakeServer(object):
    def __init__(self):
        self._config = _FakeConfig()
        self._handle = _FakeHandle()


def _serving_state():
    return _state(
        bridge=_native_bridge.BRIDGE_SERVING,
        bridge_port=27211,
        bridge_url="http://127.0.0.1:27211/mcp",
        applied_tool_level="read_write",
        token_mode="persistent",
    )


def test_binding_publishes_contract_to_handle_and_config(reset_cache):
    reporter = _native_mcp_reporter.NativeMcpReporter(
        probe=_serving_state, ttl_secs=0.0, clock=lambda: 0.0, is_main_thread=lambda: True
    )
    server = _FakeServer()
    _native_mcp_reporter.NativeMcpRegistryBinding(server, reporter)
    reporter.snapshot()

    update = server._handle.updates[-1]
    assert set(update) == set(_native_mcp_reporter.METADATA_KEYS)
    assert update["native_mcp_bridge"] == "serving"
    assert update["native_mcp_bridge_url"] == "http://127.0.0.1:27211/mcp"
    staged = server._config.instance_metadata
    assert staged["dcc_mcp_instance_type"] == "gui"
    assert staged["native_mcp_bridge_token_mode"] == "persistent"
    assert all(key.startswith("native_mcp_") or key == "dcc_mcp_instance_type" for key in staged)


def test_binding_clears_url_when_bridge_stops(reset_cache):
    states = [_serving_state(), _state(bridge=_native_bridge.BRIDGE_STOPPED)]
    reporter = _native_mcp_reporter.NativeMcpReporter(
        probe=lambda: states.pop(0), ttl_secs=0.0, clock=lambda: 0.0, is_main_thread=lambda: True
    )
    server = _FakeServer()
    _native_mcp_reporter.NativeMcpRegistryBinding(server, reporter)
    reporter.snapshot()
    reporter.snapshot()

    assert server._handle.updates[-1]["native_mcp_bridge_url"] == ""
    assert "native_mcp_bridge_url" not in server._config.instance_metadata


def test_binding_ignores_a_stale_sample_that_would_clear_the_url(reset_cache):
    """An older ``unknown`` sample must not overwrite a newer ``serving`` one."""
    reporter = _native_mcp_reporter.NativeMcpReporter(
        probe=_serving_state, ttl_secs=0.0, clock=lambda: 0.0, is_main_thread=lambda: True
    )
    server = _FakeServer()
    binding = _native_mcp_reporter.NativeMcpRegistryBinding(server, reporter)

    serving = _serving_state()
    binding.publish(serving)
    stale_unknown = _state(
        bridge=_native_bridge.BRIDGE_UNKNOWN,
        assistant=_native_bridge.ASSISTANT_UNSUPPORTED,
        probe_seq=serving.probe_seq - 5,
    )
    binding.publish(stale_unknown)

    assert len(server._handle.updates) == 1
    assert server._handle.updates[-1]["native_mcp_bridge"] == "serving"
    assert server._handle.updates[-1]["native_mcp_bridge_url"] == "http://127.0.0.1:27211/mcp"
    assert server._config.instance_metadata["native_mcp_bridge_url"] == "http://127.0.0.1:27211/mcp"


def test_binding_accepts_a_newer_sample_after_a_stale_one(reset_cache):
    reporter = _native_mcp_reporter.NativeMcpReporter(
        probe=_serving_state, ttl_secs=0.0, clock=lambda: 0.0, is_main_thread=lambda: True
    )
    server = _FakeServer()
    binding = _native_mcp_reporter.NativeMcpRegistryBinding(server, reporter)

    serving = _serving_state()
    binding.publish(serving)
    binding.publish(_state(bridge=_native_bridge.BRIDGE_STOPPED, probe_seq=serving.probe_seq - 1))
    newer = _state(bridge=_native_bridge.BRIDGE_STOPPED, probe_seq=serving.probe_seq + 1)
    binding.publish(newer)

    assert len(server._handle.updates) == 2
    assert server._handle.updates[-1]["native_mcp_bridge_url"] == ""


def test_binding_close_stops_publishing(reset_cache):
    reporter = _native_mcp_reporter.NativeMcpReporter(
        probe=_serving_state, ttl_secs=0.0, clock=lambda: 0.0, is_main_thread=lambda: True
    )
    server = _FakeServer()
    binding = _native_mcp_reporter.NativeMcpRegistryBinding(server, reporter)
    binding.close()
    reporter.snapshot()
    assert server._handle.updates == []


def test_binding_tolerates_missing_handle(reset_cache):
    reporter = _native_mcp_reporter.NativeMcpReporter(
        probe=_serving_state, ttl_secs=0.0, clock=lambda: 0.0, is_main_thread=lambda: True
    )
    server = _FakeServer()
    server._handle = None
    _native_mcp_reporter.NativeMcpRegistryBinding(server, reporter)
    reporter.snapshot()
    assert server._config.instance_metadata["native_mcp_bridge"] == "serving"


def test_install_binding_returns_none_when_disabled(monkeypatch, reset_cache):
    monkeypatch.setenv(_native_mcp_reporter.ENV_DISABLED, "0")
    assert _native_mcp_reporter.install_registry_binding(_FakeServer()) is None


def test_registry_update_never_contains_token_material(reset_cache):
    update = _native_mcp_reporter.NativeMcpReporter.registry_update(_serving_state())
    for key, value in update.items():
        assert "token" not in key or key == "native_mcp_bridge_token_mode"
        assert (
            value in ("", "serving", "http://127.0.0.1:27211/mcp", "read_write", "persistent", "enabled")
            or value.isdigit()
        )


def test_first_registration_from_a_background_thread_still_carries_contract(reset_cache, monkeypatch):
    """The first registration must publish even when it runs off the main thread."""
    import threading

    from dcc_mcp_maya import server as server_module
    from dcc_mcp_maya.server import MayaMcpServer

    reporter = _native_mcp_reporter.NativeMcpReporter(
        probe=lambda: pytest.fail("off-main-thread bind must not probe"),
        is_main_thread=lambda: False,
    )
    # server.py holds a module-level reference, so patch the object it sees.
    monkeypatch.setattr(server_module._native_mcp_reporter, "get_reporter", lambda: reporter)
    server = _FakeServer()
    server._native_mcp_binding = None
    server._dcc_name = "maya"
    errors = []

    def run():
        try:
            MayaMcpServer._bind_native_mcp_metadata(server)
        except Exception as exc:  # noqa: BLE001
            errors.append(exc)

    thread = threading.Thread(target=run)
    thread.start()
    thread.join(timeout=10)

    assert errors == []
    assert server._config.instance_metadata["native_mcp_bridge"] == "unknown"
    assert server._handle.updates
    assert server._handle.updates[-1]["native_mcp_bridge"] == "unknown"
    assert set(server._handle.updates[-1]) == set(_native_mcp_reporter.METADATA_KEYS)

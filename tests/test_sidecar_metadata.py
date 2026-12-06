"""Unit tests for the sidecar ``--metadata-file`` channel (Maya side).

The sidecar owns the GUI registry row; these tests pin how the adapter
detects the channel, writes ``native_mcp_*`` samples with monotonic ``seq``,
and degrades silently on older cores.
"""

from __future__ import annotations

import json
import subprocess
import sys
import types

import pytest

from dcc_mcp_maya import _native_bridge, _native_mcp_reporter
from dcc_mcp_maya.sidecar import _metadata


def _state(**overrides):
    defaults = dict(
        supported=True,
        bridge=_native_bridge.BRIDGE_STOPPED,
        assistant=_native_bridge.ASSISTANT_ENABLED,
        probed_at_unix=1700000000,
        probe_seq=_native_bridge.next_probe_seq(),
        configured_tool_level="read_only",
        token_mode="per_open",
    )
    defaults.update(overrides)
    return _native_bridge.NativeMcpState(**defaults)


def _reporter(probe=None, enabled=True):
    return _native_mcp_reporter.NativeMcpReporter(
        probe=probe or _state,
        ttl_secs=0.0,
        is_main_thread=lambda: True,
        enabled=enabled,
    )


class _RecordingWriter:
    def __init__(self, fail=False):
        self.calls = []
        self.fail = fail

    def __call__(self, path, metadata, seq, probed_at_unix=None):
        if self.fail:
            raise OSError("disk full")
        self.calls.append({"path": path, "metadata": dict(metadata), "seq": seq, "probed_at_unix": probed_at_unix})


@pytest.fixture(autouse=True)
def _clear_support_cache():
    _metadata._support_cache.clear()
    yield
    _metadata._support_cache.clear()


def _help_runner(output, calls=None):
    def run(cmd, **kwargs):
        if calls is not None:
            calls.append((list(cmd), kwargs))
        return types.SimpleNamespace(stdout=output, returncode=0)

    return run


def test_supports_metadata_file_when_help_lists_flag():
    calls = []
    run = _help_runner(b"Options:\n      --metadata-file <PATH>\n", calls)

    assert _metadata.sidecar_supports_metadata_file("bin/dcc-mcp-server", run=run) is True
    assert calls[0][0] == ["bin/dcc-mcp-server", "sidecar", "--help"]
    if sys.platform.startswith("win"):
        assert calls[0][1]["creationflags"] == 0x08000000


def test_unsupported_when_help_lacks_flag():
    assert _metadata.sidecar_supports_metadata_file("old", run=_help_runner(b"--app-version\n")) is False


def test_unsupported_when_help_probe_fails():
    def run(cmd, **kwargs):
        raise subprocess.TimeoutExpired(cmd, 5)

    assert _metadata.sidecar_supports_metadata_file("hung", run=run) is False


def test_support_probe_is_cached_per_binary():
    calls = []
    run = _help_runner("--metadata-file", calls)

    assert _metadata.sidecar_supports_metadata_file("a", run=run)
    assert _metadata.sidecar_supports_metadata_file("a", run=run)
    assert len(calls) == 1


def test_resolve_path_is_per_process(monkeypatch, tmp_path):
    monkeypatch.setattr(_metadata.tempfile, "gettempdir", lambda: str(tmp_path))

    path = _metadata.resolve_native_mcp_metadata_file(4321, reporter=_reporter())

    assert path == tmp_path / "dcc-mcp" / "sidecar-metadata" / "maya-4321.json"


def test_resolve_path_is_none_when_reporting_disabled():
    assert _metadata.resolve_native_mcp_metadata_file(4321, reporter=_reporter(enabled=False)) is None


def test_sink_writes_full_contract_with_probe_seq(tmp_path):
    writer = _RecordingWriter()
    reporter = _reporter()
    sink = _metadata.NativeMcpSidecarMetadataSink(tmp_path / "m.json", reporter, writer)
    state = _state(bridge=_native_bridge.BRIDGE_SERVING, bridge_port=27210, bridge_url="http://127.0.0.1:27210/mcp")

    sink.publish(state)

    call = writer.calls[-1]
    assert call["seq"] == state.probe_seq
    assert call["probed_at_unix"] == state.probed_at_unix
    assert set(call["metadata"]) == set(_native_mcp_reporter.METADATA_KEYS)
    assert call["metadata"]["native_mcp_bridge"] == "serving"
    assert call["metadata"]["native_mcp_bridge_url"] == "http://127.0.0.1:27210/mcp"


def test_sink_clears_url_when_bridge_stops(tmp_path):
    writer = _RecordingWriter()
    sink = _metadata.NativeMcpSidecarMetadataSink(tmp_path / "m.json", _reporter(), writer)

    sink.publish(_state(bridge=_native_bridge.BRIDGE_SERVING, bridge_url="http://127.0.0.1:27210/mcp"))
    sink.publish(_state())

    assert writer.calls[-1]["metadata"]["native_mcp_bridge_url"] == ""


def test_sink_drops_stale_and_duplicate_samples(tmp_path):
    writer = _RecordingWriter()
    sink = _metadata.NativeMcpSidecarMetadataSink(tmp_path / "m.json", _reporter(), writer)
    older = _state()
    newer = _state(bridge=_native_bridge.BRIDGE_SERVING, bridge_url="http://127.0.0.1:27210/mcp")

    sink.publish(newer)
    sink.publish(older)
    sink.publish(newer)

    assert [call["seq"] for call in writer.calls] == [newer.probe_seq]


def test_failed_write_is_retried_with_next_sample(tmp_path):
    writer = _RecordingWriter(fail=True)
    sink = _metadata.NativeMcpSidecarMetadataSink(tmp_path / "m.json", _reporter(), writer)
    first = _state()
    sink.publish(first)

    writer.fail = False
    sink.publish(first)

    assert [call["seq"] for call in writer.calls] == [first.probe_seq]


def test_sink_follows_reporter_probes(tmp_path):
    writer = _RecordingWriter()
    reporter = _reporter()
    _metadata.NativeMcpSidecarMetadataSink(tmp_path / "m.json", reporter, writer)

    reporter.snapshot(refresh=True)

    assert len(writer.calls) == 1


def test_close_detaches_and_removes_file(tmp_path):
    writer = _RecordingWriter()
    reporter = _reporter()
    path = tmp_path / "m.json"
    path.write_text("{}", encoding="ascii")
    sink = _metadata.NativeMcpSidecarMetadataSink(path, reporter, writer)

    sink.close()
    sink.close()
    reporter.snapshot(refresh=True)
    sink.publish(_state())

    assert not path.exists()
    assert writer.calls == []


def test_repeated_close_keeps_replacement_sink_file(tmp_path):
    path = tmp_path / "m.json"
    path.write_text("{}", encoding="ascii")
    first = _metadata.NativeMcpSidecarMetadataSink(path, _reporter(), _RecordingWriter())
    first.close()

    path.write_text('{"seq": 2}', encoding="ascii")
    replacement = _metadata.NativeMcpSidecarMetadataSink(path, _reporter(), _RecordingWriter())
    first.close()

    assert path.read_text(encoding="ascii") == '{"seq": 2}'
    replacement.close()
    assert not path.exists()


def test_attach_writes_current_state_immediately(tmp_path):
    writer = _RecordingWriter()

    sink = _metadata.attach_native_mcp_sink(tmp_path / "m.json", reporter=_reporter(), writer=writer)

    assert sink is not None
    assert len(writer.calls) == 1
    assert writer.calls[0]["metadata"]["native_mcp_bridge"] == "stopped"


def test_attach_is_none_when_reporting_disabled(tmp_path):
    writer = _RecordingWriter()

    assert (
        _metadata.attach_native_mcp_sink(tmp_path / "m.json", reporter=_reporter(enabled=False), writer=writer) is None
    )
    assert writer.calls == []


def test_attach_is_none_on_core_without_writer(monkeypatch, tmp_path):
    monkeypatch.setitem(sys.modules, "dcc_mcp_core.host.sidecar_metadata", None)

    assert _metadata.attach_native_mcp_sink(tmp_path / "m.json", reporter=_reporter()) is None


def test_file_never_carries_token_material(tmp_path):
    core_writer = pytest.importorskip("dcc_mcp_core.host.sidecar_metadata").write_sidecar_metadata_file
    path = tmp_path / "m.json"
    sink = _metadata.attach_native_mcp_sink(path, reporter=_reporter(), writer=core_writer)
    assert sink is not None

    sample = json.loads(path.read_text(encoding="ascii"))

    assert sample["schema"] == 1
    assert all(key.startswith("native_mcp_") for key in sample["metadata"])
    assert not any("token" in key and key != "native_mcp_bridge_token_mode" for key in sample["metadata"])
    assert "Bearer" not in path.read_text(encoding="ascii")


def test_sweep_removes_only_dead_pid_files(tmp_path):
    for name in ("maya-111.json", "maya-222.json", "maya-abc.json", "notes.txt", "maya-333.json.tmp"):
        (tmp_path / name).write_text("{}", encoding="ascii")

    removed = _metadata.sweep_orphan_metadata_files(tmp_path, pid_alive=lambda pid: pid == 222)

    assert removed == 1
    assert sorted(p.name for p in tmp_path.iterdir()) == [
        "maya-222.json",
        "maya-333.json.tmp",
        "maya-abc.json",
        "notes.txt",
    ]


def test_sweep_tolerates_missing_directory(tmp_path):
    assert _metadata.sweep_orphan_metadata_files(tmp_path / "absent", pid_alive=lambda pid: False) == 0

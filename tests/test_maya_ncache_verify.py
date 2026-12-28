"""Unit tests for read-only nCache verification and Nucleus/cloth clock inspection."""

from __future__ import annotations

import pathlib
from typing import Any, Callable, Dict, List, Optional, Tuple

import pytest
import yaml
from conftest import load_and_call

from dcc_mcp_maya.ncache_verify import (
    MAX_DECLARED_FRAME_SPAN,
    REFUSAL_MISSING_DESCRIPTOR,
    REFUSAL_RANGE_MISMATCH,
    REFUSAL_STALE,
    REFUSAL_STALLED_CLOCK,
    REFUSAL_STATIC,
    REFUSAL_TIME_NOT_RESTORED,
    REFUSAL_UNATTACHED,
    REFUSAL_UNVERIFIED_CLOCK,
    REFUSAL_UNVERIFIED_MOTION,
    discover_cache_files,
    inspect_clocks,
    inspect_ncache_playback,
    parse_cache_descriptor,
)

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
DYNAMICS_SKILL = REPO_ROOT / "src" / "dcc_mcp_maya" / "skills" / "maya-dynamics"


def _write_xml(
    cache_dir: pathlib.Path,
    name: str,
    *,
    cache_type: str = "OneFile",
    data_format: str = "mcc",
    start_frame: int = 1,
    end_frame: int = 5,
    tpf: int = 250,
    channel_name: str = "nClothShape1",
) -> pathlib.Path:
    xml_path = cache_dir / "{}.xml".format(name)
    start_tick = start_frame * tpf
    end_tick = end_frame * tpf
    xml_path.write_text(
        """<?xml version="1.0"?>
<Autodesk_Cache_File>
  <cacheType Type="{cache_type}" Format="{data_format}"/>
  <time Range="{start_tick}-{end_tick}"/>
  <cacheTimePerFrame TimePerFrame="{tpf}"/>
  <cacheVersion Version="2.0"/>
  <Channels>
    <channel0 ChannelName="{channel_name}" ChannelType="FloatVectorArray" ChannelInterpretation="positions" SamplingType="Regular" SamplingRate="{tpf}" StartTime="{start_tick}" EndTime="{end_tick}"/>
  </Channels>
</Autodesk_Cache_File>
""".format(
            cache_type=cache_type,
            data_format=data_format,
            start_tick=start_tick,
            end_tick=end_tick,
            tpf=tpf,
            channel_name=channel_name,
        ),
        encoding="utf-8",
    )
    return xml_path


class _ReadOnlyFakeCmds:
    """Minimal maya.cmds double that fails if any mutating cache/eval call happens."""

    def __init__(
        self,
        *,
        existing: Optional[Dict[str, str]] = None,
        history: Optional[Dict[str, List[str]]] = None,
        attrs: Optional[Dict[str, Any]] = None,
        connections: Optional[Dict[str, List[str]]] = None,
        initial_time: float = 10.0,
        cloth_time_fn: Optional[Callable[[float], float]] = None,
        solver_time_fn: Optional[Callable[[float], float]] = None,
        vertex_pos_fn: Optional[Callable[[float], List[Tuple[float, float, float]]]] = None,
    ) -> None:
        self.existing = dict(existing or {})
        self.history = dict(history or {})
        self.attrs = dict(attrs or {})
        self.connections = dict(connections or {})
        self.time = float(initial_time)
        self.time_calls: List[Tuple[str, float]] = []
        self.cloth_time_fn = cloth_time_fn or (lambda t: t)
        self.solver_time_fn = solver_time_fn or (lambda t: t)
        self.vertex_pos_fn = vertex_pos_fn or (lambda t: [(0.0, -t, 0.0), (1.0, -t, 0.0)])
        self.forbidden_calls: List[str] = []

    def objExists(self, name: str) -> bool:
        return name in self.existing

    def nodeType(self, name: str) -> str:
        return self.existing[name]

    def listHistory(self, node: str) -> List[str]:
        return list(self.history.get(node, []))

    def listConnections(self, plug: str, **kwargs: Any) -> List[str]:
        return list(self.connections.get(plug, []))

    def getAttr(self, plug: str) -> Any:
        if plug in self.attrs:
            return self.attrs[plug]
        if plug.endswith(".currentTime"):
            node = plug.rsplit(".", 1)[0]
            ntype = self.existing.get(node)
            if ntype == "nCloth":
                return self.cloth_time_fn(self.time)
            if ntype == "nucleus":
                return self.solver_time_fn(self.time)
        raise RuntimeError("Missing attr: " + plug)

    def currentTime(self, *args: Any, **kwargs: Any) -> float:
        if kwargs.get("query"):
            return self.time
        if args:
            self.time = float(args[0])
            self.time_calls.append(("set", self.time))
        return self.time

    def polyEvaluate(self, node: str, **kwargs: Any) -> int:
        if kwargs.get("vertex"):
            return len(self.vertex_pos_fn(self.time))
        return 0

    def xform(self, target: str, **kwargs: Any) -> List[float]:
        # Extract vertex index from "shape.vtx[i]".
        idx_str = target.split("[", 1)[1].rstrip("]")
        pos = self.vertex_pos_fn(self.time)[int(idx_str)]
        return [pos[0], pos[1], pos[2]]

    def ls(self, **kwargs: Any) -> List[str]:
        return []

    # Guardrails: none of these may ever be called by read-only inspection.
    def cacheFile(self, *args: Any, **kwargs: Any) -> Any:
        self.forbidden_calls.append("cacheFile")
        raise AssertionError("cacheFile must not be called during read-only inspection")

    def evaluationManager(self, *args: Any, **kwargs: Any) -> Any:
        self.forbidden_calls.append("evaluationManager")
        raise AssertionError("evaluationManager must not be called during read-only inspection")

    def connectAttr(self, *args: Any, **kwargs: Any) -> Any:
        self.forbidden_calls.append("connectAttr")
        raise AssertionError("connectAttr must not be called during read-only inspection")

    def setAttr(self, *args: Any, **kwargs: Any) -> Any:
        self.forbidden_calls.append("setAttr")
        raise AssertionError("setAttr must not be called during read-only inspection")

    def createNode(self, *args: Any, **kwargs: Any) -> Any:
        self.forbidden_calls.append("createNode")
        raise AssertionError("createNode must not be called during read-only inspection")


def _make_attached_cmds(
    cache_dir: pathlib.Path,
    cache_name: str,
    **kwargs: Any,
) -> _ReadOnlyFakeCmds:
    return _ReadOnlyFakeCmds(
        existing={
            "nClothShape1": "nCloth",
            "clothOutMesh": "mesh",
            "nucleus1": "nucleus",
            "cacheFile1": "cacheFile",
        },
        history={"nClothShape1": ["nClothShape1", "cacheFile1"]},
        attrs={
            "cacheFile1.cachePath": str(cache_dir),
            "cacheFile1.cacheName": cache_name,
            "cacheFile1.enable": True,
        },
        connections={
            "nClothShape1.nextState": ["nucleus1"],
            "nClothShape1.outputMesh": ["clothOutMesh"],
        },
        **kwargs,
    )


def _refusal_codes(report: Dict[str, Any]) -> List[str]:
    return [r["code"] for r in report["refusals"]]


@pytest.mark.parametrize("ext", ["mcc", "mc", "mcx"])
def test_one_file_pass_across_supported_extensions(tmp_path: pathlib.Path, ext: str) -> None:
    _write_xml(tmp_path, "hero", cache_type="OneFile", data_format=ext, start_frame=1, end_frame=5)
    (tmp_path / "hero.{}".format(ext)).write_bytes(b"binary-cache-bytes")
    cmds = _make_attached_cmds(tmp_path, "hero", initial_time=3.0)

    report = inspect_ncache_playback(cmds, "nClothShape1", directory=str(tmp_path), file_name="hero")

    assert report["ok"] is True, report
    assert report["verdict"] == "pass"
    assert report["read_only"] is True
    assert report["proves_collision"] is False
    assert report["descriptor"]["frame_range"] == [1.0, 5.0]
    assert report["descriptor"]["data_format"] == ext
    assert report["attachment"]["matches_expected"] is True
    assert report["sampling"]["time_restored"] is True
    assert report["sampling"]["restored_time"] == 3.0
    assert cmds.time == 3.0
    assert cmds.forbidden_calls == []


def test_one_file_per_frame_pass_and_missing_frame_refusal(tmp_path: pathlib.Path) -> None:
    _write_xml(tmp_path, "cape", cache_type="OneFilePerFrame", data_format="mcx", start_frame=1, end_frame=3)
    for frame in (1, 2, 3):
        (tmp_path / "capeFrame{}.mcx".format(frame)).write_bytes(b"frame")
    cmds = _make_attached_cmds(tmp_path, "cape")

    ok_report = inspect_ncache_playback(cmds, "nClothShape1")
    assert ok_report["ok"] is True, ok_report
    assert ok_report["data_files"]["frame_numbers"] == [1, 2, 3]

    (tmp_path / "capeFrame2.mcx").unlink()
    stale_report = inspect_ncache_playback(cmds, "nClothShape1")
    assert stale_report["ok"] is False
    assert REFUSAL_STALE in _refusal_codes(stale_report)


def test_discover_cache_files_avoids_prefix_collision(tmp_path: pathlib.Path) -> None:
    (tmp_path / "hero.xml").write_text("<x/>", encoding="utf-8")
    (tmp_path / "hero.mcc").write_bytes(b"1")
    (tmp_path / "heroine.xml").write_text("<x/>", encoding="utf-8")
    (tmp_path / "heroine.mcc").write_bytes(b"2")
    (tmp_path / "heroineFrame1.mcc").write_bytes(b"3")

    found = discover_cache_files(str(tmp_path), "hero")
    assert pathlib.Path(found["descriptor_path"]).name == "hero.xml"
    assert [pathlib.Path(p).name for p in found["data_files"]] == ["hero.mcc"]


def test_refusal_unattached_when_files_exist_without_cache_node(tmp_path: pathlib.Path) -> None:
    _write_xml(tmp_path, "cloth", start_frame=1, end_frame=5)
    (tmp_path / "cloth.mcc").write_bytes(b"data")
    cmds = _ReadOnlyFakeCmds(
        existing={"nClothShape1": "nCloth", "clothOutMesh": "mesh", "nucleus1": "nucleus"},
        history={"nClothShape1": ["nClothShape1"]},
        connections={"nClothShape1.nextState": ["nucleus1"], "nClothShape1.outputMesh": ["clothOutMesh"]},
    )

    report = inspect_ncache_playback(cmds, "nClothShape1", directory=str(tmp_path), file_name="cloth")
    assert report["ok"] is False
    assert report["verdict"] == REFUSAL_UNATTACHED
    assert report["attachment"]["attached"] is False
    assert cmds.forbidden_calls == []


def test_refusal_unattached_when_cache_node_points_to_different_descriptor(tmp_path: pathlib.Path) -> None:
    _write_xml(tmp_path, "target", start_frame=1, end_frame=5)
    (tmp_path / "target.mcc").write_bytes(b"data")
    cmds = _make_attached_cmds(tmp_path, "other_cache")

    report = inspect_ncache_playback(cmds, "nClothShape1", directory=str(tmp_path), file_name="target")
    assert report["ok"] is False
    assert REFUSAL_UNATTACHED in _refusal_codes(report)
    assert report["attachment"]["attached"] is True
    assert report["attachment"]["matches_expected"] is False
    assert report["attachment"]["reason"] == "cache_descriptor_mismatch"


@pytest.mark.parametrize("case", ["missing", "empty", "whitespace", "malformed"])
def test_refusal_missing_descriptor(tmp_path: pathlib.Path, case: str) -> None:
    xml_path = tmp_path / "bad.xml"
    if case == "empty":
        xml_path.write_text("", encoding="utf-8")
    elif case == "whitespace":
        xml_path.write_text("   \n\t ", encoding="utf-8")
    elif case == "malformed":
        xml_path.write_text("<broken", encoding="utf-8")

    descriptor, refusal = parse_cache_descriptor(str(xml_path))
    assert descriptor is None
    assert refusal is not None
    assert refusal["code"] == REFUSAL_MISSING_DESCRIPTOR


def test_refusal_stale_for_empty_data_file(tmp_path: pathlib.Path) -> None:
    _write_xml(tmp_path, "empty_data", data_format="mcc", start_frame=1, end_frame=5)
    (tmp_path / "empty_data.mcc").write_bytes(b"")
    cmds = _make_attached_cmds(tmp_path, "empty_data")

    report = inspect_ncache_playback(cmds, "nClothShape1")
    assert report["ok"] is False
    assert REFUSAL_STALE in _refusal_codes(report)


def test_refusal_range_mismatch_for_frames_format_and_channels(tmp_path: pathlib.Path) -> None:
    _write_xml(tmp_path, "ranged", data_format="mcc", start_frame=1, end_frame=5, channel_name="posA")
    (tmp_path / "ranged.mcc").write_bytes(b"data")
    cmds = _make_attached_cmds(tmp_path, "ranged")

    report = inspect_ncache_playback(
        cmds,
        "nClothShape1",
        start_frame=1,
        end_frame=10,
        data_format="mcx",
        expected_channels=["posB"],
    )
    codes = _refusal_codes(report)
    assert report["ok"] is False
    assert codes.count(REFUSAL_RANGE_MISMATCH) == 3


def test_refusal_stalled_clock_distinguishes_cloth_and_solver(tmp_path: pathlib.Path) -> None:
    _write_xml(tmp_path, "stalled", start_frame=1, end_frame=5)
    (tmp_path / "stalled.mcc").write_bytes(b"data")
    cmds = _make_attached_cmds(
        tmp_path,
        "stalled",
        cloth_time_fn=lambda _t: 1.0,
        solver_time_fn=lambda _t: 1.0,
    )

    report = inspect_ncache_playback(cmds, "nClothShape1")
    assert report["ok"] is False
    assert REFUSAL_STALLED_CLOCK in _refusal_codes(report)
    stalled_entry = next(r for r in report["refusals"] if r["code"] == REFUSAL_STALLED_CLOCK)
    assert set(stalled_entry["details"]["stalled_targets"]) == {"nCloth.currentTime", "nucleus.currentTime"}


def test_refusal_static_fixture(tmp_path: pathlib.Path) -> None:
    _write_xml(tmp_path, "static", start_frame=1, end_frame=5)
    (tmp_path / "static.mcc").write_bytes(b"data")
    cmds = _make_attached_cmds(
        tmp_path,
        "static",
        vertex_pos_fn=lambda _t: [(0.0, 0.0, 0.0), (1.0, 0.0, 0.0)],
    )

    report = inspect_ncache_playback(cmds, "nClothShape1")
    assert report["ok"] is False
    assert REFUSAL_STATIC in _refusal_codes(report)
    assert report["sampling"]["scene_advanced"] is True
    assert report["sampling"]["positions_changed"] is False


def test_current_time_restored_in_finally_on_reader_exception(tmp_path: pathlib.Path) -> None:
    _write_xml(tmp_path, "err", start_frame=1, end_frame=5)
    (tmp_path / "err.mcc").write_bytes(b"data")
    cmds = _make_attached_cmds(tmp_path, "err", initial_time=7.0)

    def boom(_cmds: Any, _shape: str) -> None:
        raise RuntimeError("boom")

    with pytest.raises(RuntimeError, match="boom"):
        inspect_ncache_playback(cmds, "nClothShape1", position_reader=boom)

    assert cmds.time == 7.0
    assert cmds.forbidden_calls == []


def test_inspect_clocks_reports_missing_and_ambiguous_solvers() -> None:
    missing_cmds = _ReadOnlyFakeCmds(existing={"nClothShape1": "nCloth"}, connections={})
    missing_clocks = inspect_clocks(missing_cmds, "nClothShape1")
    assert missing_clocks["solver_missing"] is True
    assert missing_clocks["solver_ambiguous"] is False
    assert missing_clocks["solver"] is None

    amb_cmds = _ReadOnlyFakeCmds(
        existing={"nClothShape1": "nCloth", "nucleus1": "nucleus", "nucleus2": "nucleus"},
        connections={"nClothShape1.nextState": ["nucleus2", "nucleus1"]},
    )
    amb_clocks = inspect_clocks(amb_cmds, "nClothShape1")
    assert amb_clocks["solver_missing"] is False
    assert amb_clocks["solver_ambiguous"] is True
    assert amb_clocks["solvers"] == ["nucleus1", "nucleus2"]
    assert amb_clocks["solver"] is None


def test_skill_inspect_ncache_playback_success_and_refusal(tmp_path: pathlib.Path) -> None:
    _write_xml(tmp_path, "hero", start_frame=1, end_frame=5)
    (tmp_path / "hero.mcc").write_bytes(b"data")
    cmds = _make_attached_cmds(tmp_path, "hero")

    ok = load_and_call(
        "maya-dynamics/scripts/inspect_ncache_playback.py",
        cmds,
        "main",
        node="nClothShape1",
        directory=str(tmp_path),
        file_name="hero",
    )
    assert ok["success"] is True, ok
    assert ok["context"]["verdict"] == "pass"
    assert ok["context"]["proves_collision"] is False

    bad_cmds = _ReadOnlyFakeCmds(
        existing={"nClothShape1": "nCloth", "clothOutMesh": "mesh", "nucleus1": "nucleus"},
        history={"nClothShape1": ["nClothShape1"]},
        connections={"nClothShape1.nextState": ["nucleus1"], "nClothShape1.outputMesh": ["clothOutMesh"]},
    )
    refused = load_and_call(
        "maya-dynamics/scripts/inspect_ncache_playback.py",
        bad_cmds,
        "main",
        node="nClothShape1",
        directory=str(tmp_path),
        file_name="hero",
    )
    assert refused["success"] is False, refused
    assert refused["context"]["verdict"] == REFUSAL_UNATTACHED


def test_maya_dynamics_registers_read_only_inspect_tool() -> None:
    tools = yaml.safe_load((DYNAMICS_SKILL / "tools.yaml").read_text(encoding="utf-8"))["tools"]
    groups = yaml.safe_load((DYNAMICS_SKILL / "groups.yaml").read_text(encoding="utf-8"))["groups"]

    entry = next(t for t in tools if t["name"] == "inspect_ncache_playback")
    assert entry["group"] == "cache"
    assert entry["annotations"]["read_only_hint"] is True

    cache_group = next(g for g in groups if g["name"] == "cache")
    assert "inspect_ncache_playback" in cache_group["tools"]


def test_parse_descriptor_rejects_invalid_encoding_and_non_ncache_xml(tmp_path: pathlib.Path) -> None:
    bad_bytes = tmp_path / "bad_utf.xml"
    bad_bytes.write_bytes(b"\xff\xfe")
    desc, refusal = parse_cache_descriptor(str(bad_bytes))
    assert desc is None
    assert refusal is not None
    assert refusal["code"] == REFUSAL_MISSING_DESCRIPTOR

    stub_xml = tmp_path / "stub.xml"
    stub_xml.write_text("<x/>", encoding="utf-8")
    desc2, refusal2 = parse_cache_descriptor(str(stub_xml))
    assert desc2 is None
    assert refusal2 is not None
    assert refusal2["code"] == REFUSAL_MISSING_DESCRIPTOR
    assert refusal2["details"]["root_tag"] == "x"

    missing_meta = tmp_path / "missing_meta.xml"
    missing_meta.write_text("<Autodesk_Cache_File/>", encoding="utf-8")
    desc3, refusal3 = parse_cache_descriptor(str(missing_meta))
    assert desc3 is None
    assert refusal3 is not None
    assert refusal3["code"] == REFUSAL_MISSING_DESCRIPTOR
    assert "cacheType.Type" in refusal3["details"]["missing_fields"]


def test_discover_cache_files_mcc_accepts_mc_extension(tmp_path: pathlib.Path) -> None:
    _write_xml(tmp_path, "hero", cache_type="OneFile", data_format="mcc", start_frame=1, end_frame=5)
    (tmp_path / "hero.mc").write_bytes(b"mc-bytes")

    found = discover_cache_files(str(tmp_path), "hero", expected_format="mcc")
    assert [pathlib.Path(p).name for p in found["non_empty_data_files"]] == ["hero.mc"]

    cmds = _make_attached_cmds(tmp_path, "hero")
    report = inspect_ncache_playback(cmds, "nClothShape1", data_format="mcc")
    assert report["ok"] is True, report


def test_one_file_descriptor_not_masked_by_unrelated_per_frame_mcx(tmp_path: pathlib.Path) -> None:
    _write_xml(tmp_path, "hero", cache_type="OneFile", data_format="mcc", start_frame=1, end_frame=5)
    (tmp_path / "heroFrame1.mcx").write_bytes(b"unrelated-per-frame-data")
    cmds = _make_attached_cmds(tmp_path, "hero")

    report = inspect_ncache_playback(cmds, "nClothShape1")
    assert report["ok"] is False
    assert REFUSAL_STALE in _refusal_codes(report)


def test_discover_cache_files_case_sensitive_on_posix(tmp_path: pathlib.Path) -> None:
    probe_lower = tmp_path / "_case_probe"
    probe_upper = tmp_path / "_CASE_PROBE"
    probe_lower.write_bytes(b"a")
    if probe_upper.exists():
        pytest.skip("Temporary filesystem is case-insensitive")
    probe_lower.unlink()

    (tmp_path / "hero.xml").write_text("<x/>", encoding="utf-8")
    (tmp_path / "hero.mcc").write_bytes(b"lower")
    (tmp_path / "Hero.xml").write_text("<x/>", encoding="utf-8")
    (tmp_path / "Hero.mcc").write_bytes(b"")

    found = discover_cache_files(str(tmp_path), "hero")
    assert pathlib.Path(found["descriptor_path"]).name == "hero.xml"
    assert [pathlib.Path(p).name for p in found["non_empty_data_files"]] == ["hero.mcc"]
    assert found["empty_data_files"] == []


def test_refusal_disabled_cache_file_explicit_and_derived(tmp_path: pathlib.Path) -> None:
    _write_xml(tmp_path, "disabled", start_frame=1, end_frame=5)
    (tmp_path / "disabled.mcc").write_bytes(b"data")
    cmds = _make_attached_cmds(tmp_path, "disabled")
    cmds.attrs["cacheFile1.enable"] = False

    derived = inspect_ncache_playback(cmds, "nClothShape1")
    assert derived["ok"] is False
    assert REFUSAL_UNATTACHED in _refusal_codes(derived)
    assert derived["attachment"]["reason"] == "cache_disabled"
    assert derived["attachment"]["matched_node"] is not None

    explicit = inspect_ncache_playback(cmds, "nClothShape1", directory=str(tmp_path), file_name="disabled")
    assert explicit["ok"] is False
    assert REFUSAL_UNATTACHED in _refusal_codes(explicit)
    assert explicit["attachment"]["reason"] == "cache_disabled"


def test_default_sampling_includes_interior_frames_for_looping_cache(tmp_path: pathlib.Path) -> None:
    _write_xml(tmp_path, "loop", start_frame=1, end_frame=5)
    (tmp_path / "loop.mcc").write_bytes(b"data")

    def loop_pos(t: float) -> List[Tuple[float, float, float]]:
        # Endpoints (1 and 5) match, interior frame 3 moves.
        y = 1.0 if abs(t - 3.0) < 0.1 else 0.0
        return [(0.0, y, 0.0), (1.0, y, 0.0)]

    cmds = _make_attached_cmds(tmp_path, "loop", vertex_pos_fn=loop_pos)
    report = inspect_ncache_playback(cmds, "nClothShape1")
    assert report["ok"] is True, report
    assert report["sampling"]["positions_changed"] is True
    assert 3.0 in report["sampling"]["frames"]


def test_one_file_per_frame_excessive_span_rejected_without_allocating(tmp_path: pathlib.Path) -> None:
    _write_xml(
        tmp_path,
        "huge",
        cache_type="OneFilePerFrame",
        data_format="mcx",
        start_frame=1,
        end_frame=MAX_DECLARED_FRAME_SPAN + 10,
    )
    (tmp_path / "hugeFrame1.mcx").write_bytes(b"frame")
    cmds = _make_attached_cmds(tmp_path, "huge")

    report = inspect_ncache_playback(cmds, "nClothShape1", advance_time=False)
    assert report["ok"] is False
    assert REFUSAL_RANGE_MISMATCH in _refusal_codes(report)


def test_sample_frames_out_of_range_refused_before_advancing_time(tmp_path: pathlib.Path) -> None:
    _write_xml(tmp_path, "bounded", start_frame=1, end_frame=5)
    (tmp_path / "bounded.mcc").write_bytes(b"data")
    cmds = _make_attached_cmds(tmp_path, "bounded", initial_time=3.0)

    report = inspect_ncache_playback(cmds, "nClothShape1", sample_frames=[100, 200])
    assert report["ok"] is False
    assert REFUSAL_RANGE_MISMATCH in _refusal_codes(report)
    assert cmds.time_calls == []
    assert cmds.time == 3.0


def test_single_explicit_sample_frame_is_visited_and_restored(tmp_path: pathlib.Path) -> None:
    _write_xml(tmp_path, "single", start_frame=1, end_frame=5)
    (tmp_path / "single.mcc").write_bytes(b"data")
    cmds = _make_attached_cmds(tmp_path, "single", initial_time=3.0)

    report = inspect_ncache_playback(cmds, "nClothShape1", sample_frames=[2])
    assert ("set", 2.0) in cmds.time_calls
    assert cmds.time == 3.0
    assert report["sampling"]["time_restored"] is True
    assert report["sampling"]["samples"][0]["frame"] == 2.0
    assert report["sampling"]["positions_available"] is False


def test_unverified_cloth_and_solver_clocks_refused_when_advancing(tmp_path: pathlib.Path) -> None:
    _write_xml(tmp_path, "unreadable_clock", start_frame=1, end_frame=5)
    (tmp_path / "unreadable_clock.mcc").write_bytes(b"data")

    def boom_clock(_t: float) -> float:
        raise RuntimeError("unreadable")

    cmds = _make_attached_cmds(tmp_path, "unreadable_clock", cloth_time_fn=boom_clock)
    report = inspect_ncache_playback(cmds, "nClothShape1")
    assert report["ok"] is False
    assert REFUSAL_UNVERIFIED_CLOCK in _refusal_codes(report)

    missing_solver = _make_attached_cmds(tmp_path, "unreadable_clock")
    missing_solver.connections["nClothShape1.nextState"] = []
    report_missing = inspect_ncache_playback(missing_solver, "nClothShape1")
    assert report_missing["ok"] is False
    assert REFUSAL_UNVERIFIED_CLOCK in _refusal_codes(report_missing)


def test_unavailable_positions_refused_when_advancing_but_not_metadata_only(tmp_path: pathlib.Path) -> None:
    _write_xml(tmp_path, "nopos", start_frame=1, end_frame=5)
    (tmp_path / "nopos.mcc").write_bytes(b"data")
    cmds = _make_attached_cmds(tmp_path, "nopos")

    advancing = inspect_ncache_playback(cmds, "nClothShape1", position_reader=lambda _c, _s: None)
    assert advancing["ok"] is False
    assert REFUSAL_UNVERIFIED_MOTION in _refusal_codes(advancing)
    assert advancing["sampling"]["positions_available"] is False
    assert advancing["sampling"]["positions_changed"] is None

    metadata_only = inspect_ncache_playback(
        cmds,
        "nClothShape1",
        advance_time=False,
        position_reader=lambda _c, _s: None,
    )
    assert metadata_only["ok"] is True, metadata_only


def test_time_not_restored_refuses_verification(tmp_path: pathlib.Path) -> None:
    _write_xml(tmp_path, "no_restore", start_frame=1, end_frame=5)
    (tmp_path / "no_restore.mcc").write_bytes(b"data")
    cmds = _make_attached_cmds(tmp_path, "no_restore", initial_time=3.0)

    def stuck_restore(*args: Any, **kwargs: Any) -> float:
        if kwargs.get("query"):
            return 99.0 if cmds.time_calls else cmds.time
        if args:
            cmds.time = float(args[0])
            cmds.time_calls.append(("set", cmds.time))
        return cmds.time

    cmds.currentTime = stuck_restore  # type: ignore[method-assign]
    report = inspect_ncache_playback(cmds, "nClothShape1")
    assert report["ok"] is False
    assert REFUSAL_TIME_NOT_RESTORED in _refusal_codes(report)
    assert report["sampling"]["time_restored"] is False


def test_parse_descriptor_rejects_unknown_encoding_and_non_finite_tpf(tmp_path: pathlib.Path) -> None:
    unknown_enc = tmp_path / "bogus_enc.xml"
    unknown_enc.write_bytes(b'<?xml version="1.0" encoding="bogus"?><Autodesk_Cache_File/>')
    desc, refusal = parse_cache_descriptor(str(unknown_enc))
    assert desc is None
    assert refusal is not None
    assert refusal["code"] == REFUSAL_MISSING_DESCRIPTOR

    inf_tpf = tmp_path / "inf_tpf.xml"
    inf_tpf.write_text(
        '<?xml version="1.0"?><Autodesk_Cache_File>'
        '<cacheType Type="OneFile" Format="mcc"/>'
        '<time Range="250-1250"/>'
        '<cacheTimePerFrame TimePerFrame="inf"/>'
        "</Autodesk_Cache_File>",
        encoding="utf-8",
    )
    desc2, refusal2 = parse_cache_descriptor(str(inf_tpf))
    assert desc2 is None
    assert refusal2 is not None
    assert refusal2["code"] == REFUSAL_MISSING_DESCRIPTOR
    assert "cacheTimePerFrame.TimePerFrame" in refusal2["details"]["missing_fields"]


def test_standalone_mesh_cache_skips_ncloth_clock_refusal(tmp_path: pathlib.Path) -> None:
    _write_xml(tmp_path, "geo", cache_type="OneFile", data_format="mcc", start_frame=1, end_frame=5)
    (tmp_path / "geo.mcc").write_bytes(b"data")
    cmds = _ReadOnlyFakeCmds(
        existing={"pSphereShape1": "mesh", "cacheFile1": "cacheFile"},
        history={"pSphereShape1": ["pSphereShape1", "cacheFile1"]},
        attrs={
            "cacheFile1.cachePath": str(tmp_path),
            "cacheFile1.cacheName": "geo",
            "cacheFile1.enable": True,
        },
        connections={},
    )

    report = inspect_ncache_playback(cmds, "pSphereShape1")
    assert report["ok"] is True, report
    assert report["sampling"]["clocks_applicable"] is False
    assert report["sampling"]["clock_target"] is None
    assert report["sampling"]["positions_changed"] is True


def test_mesh_with_upstream_ncloth_resolves_and_checks_clocks(tmp_path: pathlib.Path) -> None:
    _write_xml(tmp_path, "driven", cache_type="OneFile", data_format="mcc", start_frame=1, end_frame=5)
    (tmp_path / "driven.mcc").write_bytes(b"data")
    cmds = _ReadOnlyFakeCmds(
        existing={
            "clothOutMesh": "mesh",
            "nClothShape1": "nCloth",
            "nucleus1": "nucleus",
            "cacheFile1": "cacheFile",
        },
        history={"clothOutMesh": ["clothOutMesh", "nClothShape1", "cacheFile1"]},
        attrs={
            "cacheFile1.cachePath": str(tmp_path),
            "cacheFile1.cacheName": "driven",
            "cacheFile1.enable": True,
        },
        connections={"nClothShape1.nextState": ["nucleus1"]},
    )

    report = inspect_ncache_playback(cmds, "clothOutMesh")
    assert report["ok"] is True, report
    assert report["sampling"]["clocks_applicable"] is True
    assert report["sampling"]["clock_target"] == "nClothShape1"
    assert report["sampling"]["cloth_advanced"] is True
    assert report["sampling"]["solver_advanced"] is True

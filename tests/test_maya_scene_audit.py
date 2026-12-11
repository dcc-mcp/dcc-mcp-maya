"""Contract tests for the read-only maya-scene-audit skill.

The fixture scene models the issue acceptance case: two overlapping cubes,
a default-named ``pCube3`` object with a material, and a fourth object with
no material and no overlap.
"""

from __future__ import annotations

from pathlib import Path
from unittest.mock import MagicMock

from conftest import load_and_call

ROOT = Path(__file__).resolve().parents[1]
SKILL = "maya-scene-audit"

# Bounds are centred on the origin in Maya internal centimetres.
_BOX_OVERLAP_A = [-1.0, -1.0, -1.0, 1.0, 1.0, 1.0]
_BOX_OVERLAP_B = [-0.5, -0.5, -0.5, 1.5, 1.5, 1.5]
_BOX_NAMED = [10.0, 10.0, 10.0, 11.0, 11.0, 11.0]
_BOX_NO_MATERIAL = [30.0, 30.0, 30.0, 31.0, 31.0, 31.0]

_TRANSFORMS = {
    "|pCube1": ("pCube1Shape", _BOX_OVERLAP_A, True),
    "|pCube2": ("pCube2Shape", _BOX_OVERLAP_B, True),
    "|pCube3": ("pCube3Shape", _BOX_NAMED, True),
    "|hero_mesh": ("heroShape", _BOX_NO_MATERIAL, False),
}
_LOOKUP = {
    "pCube1": "|pCube1",
    "pCube2": "|pCube2",
    "pCube3": "|pCube3",
    "hero_mesh": "|hero_mesh",
    "pCube1Shape": "|pCube1",
    "pCube2Shape": "|pCube2",
    "pCube3Shape": "|pCube3",
    "heroShape": "|hero_mesh",
}


def _audit_cmds() -> MagicMock:
    cmds = MagicMock()

    def _ls(*args, **kwargs):
        if kwargs.get("type") == "mesh":
            return [info[0] for info in _TRANSFORMS.values()]
        if args:
            name = str(args[0])
            if name in _LOOKUP:
                return [_LOOKUP[name]]
            return []
        return list(_LOOKUP)

    def _node_type(node):
        return "mesh" if str(node).endswith("Shape") else "transform"

    def _list_relatives(node, **kwargs):
        node = str(node)
        if kwargs.get("parent"):
            for transform, info in _TRANSFORMS.items():
                if info[0] == node:
                    return [transform]
            return []
        if kwargs.get("shapes"):
            for transform, info in _TRANSFORMS.items():
                if transform == node:
                    return [info[0]]
            return []
        if kwargs.get("allDescendents"):
            return []
        return []

    def _bounds(node):
        for transform, info in _TRANSFORMS.items():
            if transform == str(node):
                return info[1]
        return None

    def _list_connections(node, **kwargs):
        node = str(node)
        if node.endswith(".instObjGroups"):
            shape = node.split(".")[0]
            for info in _TRANSFORMS.values():
                if info[0] == shape:
                    return ["{}_SG".format(shape)] if info[2] else None
            return None
        if node.endswith(".surfaceShader"):
            return ["{}_mat".format(node.split("_SG")[0])]
        return []

    cmds.ls.side_effect = _ls
    cmds.nodeType.side_effect = _node_type
    cmds.listRelatives.side_effect = _list_relatives
    cmds.exactWorldBoundingBox.side_effect = _bounds
    cmds.listConnections.side_effect = _list_connections
    cmds.currentUnit.return_value = "cm"
    return cmds


def _audit(**kwargs):
    return load_and_call(
        "maya-scene-audit/scripts/audit_scene.py",
        _audit_cmds(),
        **kwargs,
    )


def _clearance(**kwargs):
    return load_and_call(
        "maya-scene-audit/scripts/check_scene_clearance.py",
        _audit_cmds(),
        **kwargs,
    )


def test_audit_scene_reports_fixture_findings():
    result = _audit()

    assert result["success"] is True, result
    audit = result["context"]["audit"]
    assert audit["object_count"] == 4
    assert audit["default_name_count"] == 3  # pCube1/2/3
    assert audit["missing_material_count"] == 1  # hero_mesh
    assert audit["overlap_pair_count"] == 1  # pCube1 <-> pCube2
    kinds = [finding["type"] for finding in audit["findings"]]
    assert kinds.count("overlap") == 1
    assert kinds.count("missing_material") == 1
    assert kinds.count("default_name") == 3
    overlap = next(f for f in audit["findings"] if f["type"] == "overlap")
    assert set(overlap["objects"]) == {"pCube1", "pCube2"}
    assert audit["truncated"] is False
    assert audit["unavailable"] == []


def test_audit_scene_clean_scene_returns_explicit_empty_result():
    cmds = MagicMock()
    cmds.ls.side_effect = lambda *args, **kwargs: ["|assetShape"] if kwargs.get("type") == "mesh" else ["|asset"]
    cmds.nodeType.return_value = "transform"
    cmds.listRelatives.side_effect = lambda node, **kwargs: (
        ["|assetShape"] if kwargs.get("shapes") else ["|asset"] if kwargs.get("parent") else []
    )
    cmds.exactWorldBoundingBox.return_value = [0.0, 0.0, 0.0, 1.0, 1.0, 1.0]
    cmds.listConnections.side_effect = lambda node, **kwargs: (
        ["assetSG"] if kwargs.get("type") == "shadingEngine" else ["assetMat"]
    )
    cmds.currentUnit.return_value = "cm"

    result = load_and_call("maya-scene-audit/scripts/audit_scene.py", cmds)

    assert result["success"] is True, result
    audit = result["context"]["audit"]
    assert audit["object_count"] == 1
    assert audit["default_name_count"] == 0
    assert audit["missing_material_count"] == 0
    assert audit["overlap_pair_count"] == 0
    assert audit["findings"] == []


def test_audit_scene_excludes_parent_child_overlap():
    cmds = MagicMock()
    cmds.ls.side_effect = lambda *args, **kwargs: (
        ["|parentShape", "|childShape"] if kwargs.get("type") == "mesh" else []
    )
    cmds.nodeType.return_value = "transform"
    cmds.listRelatives.side_effect = lambda node, **kwargs: (
        ["|parentShape" if "parent" in str(node) else "|childShape"]
        if kwargs.get("shapes")
        else ["|parent"]
        if kwargs.get("parent") and "child" in str(node)
        else ["|child"]
        if kwargs.get("allDescendents") and "parent" in str(node)
        else []
    )
    cmds.exactWorldBoundingBox.return_value = [0.0, 0.0, 0.0, 1.0, 1.0, 1.0]
    cmds.listConnections.side_effect = lambda node, **kwargs: (
        ["sg"] if kwargs.get("type") == "shadingEngine" else ["mat"]
    )

    result = load_and_call("maya-scene-audit/scripts/audit_scene.py", cmds)

    assert result["success"] is True, result
    assert result["context"]["audit"]["overlap_pair_count"] == 0


def test_audit_scene_summary_and_bounded_findings():
    result = _audit(format="summary", max_findings=2)

    assert result["success"] is True, result
    audit = result["context"]["audit"]
    assert audit["format"] == "summary"
    assert "default names" in result["message"]
    assert audit["truncated"] is True


def test_audit_scene_rejects_invalid_arguments():
    bad = _audit(max_objects=0)
    assert bad["success"] is False
    bad = _audit(format="yaml")
    assert bad["success"] is False
    bad = _audit(object_names="pCube1")
    assert bad["success"] is False


def test_check_scene_clearance_fails_when_too_close():
    result = _clearance(objects=["pCube1", "pCube2"], min_distance=5.0)

    assert result["success"] is True, result
    clearance = result["context"]["clearance"]
    assert clearance["passed"] is False
    assert clearance["violation_count"] == 1
    assert clearance["minimum_distance"] == 0.0  # overlapping boxes
    assert clearance["pair_count"] == 1
    assert clearance["linear_unit"] == "cm"
    assert clearance["pairs"][0]["objects"] == ["pCube1", "pCube2"]


def test_check_scene_clearance_passes_when_far_apart():
    result = _clearance(objects=["pCube3", "hero_mesh"], min_distance=5.0)

    assert result["success"] is True, result
    clearance = result["context"]["clearance"]
    assert clearance["passed"] is True
    assert clearance["violation_count"] == 0
    # 30 - 11 = 19 cm gap between the two boxes on each axis
    assert clearance["minimum_distance"] > 18.0


def test_check_scene_clearance_pairwise_multiple_objects():
    result = _clearance(objects=["pCube1", "pCube2", "pCube3"], min_distance=2.0)

    assert result["success"] is True, result
    clearance = result["context"]["clearance"]
    assert clearance["pair_count"] == 3
    assert clearance["violation_count"] == 1
    assert clearance["passed"] is False


def test_check_scene_clearance_reports_missing_object():
    result = _clearance(objects=["pCube1", "missing"], min_distance=1.0)

    assert result["success"] is False
    assert result["error"] == "missing_objects"
    assert "missing" in result["context"]["missing_objects"]


def test_check_scene_clearance_rejects_invalid_arguments():
    bad = _clearance(objects=["pCube1"], min_distance=1.0)
    assert bad["success"] is False
    bad = _clearance(objects=["pCube1", "pCube2"], min_distance=-1)
    assert bad["success"] is False
    bad = _clearance(objects=["pCube1", "pCube2"], min_distance=1.0, format="yaml")
    assert bad["success"] is False


def test_check_scene_clearance_summary_format():
    result = _clearance(objects=["pCube3", "hero_mesh"], min_distance=5.0, format="summary")

    assert result["success"] is True, result
    clearance = result["context"]["clearance"]
    assert clearance["format"] == "summary"
    assert "pairs meet min_distance" in result["message"]


def test_both_tools_are_read_only_annotations():
    import yaml

    tools = yaml.safe_load((ROOT / "src/dcc_mcp_maya/skills" / SKILL / "tools.yaml").read_text(encoding="utf-8"))[
        "tools"
    ]
    assert len(tools) == 2
    for tool in tools:
        assert tool["read_only"] is True
        assert tool["destructive"] is False
        assert tool["annotations"]["read_only_hint"] is True

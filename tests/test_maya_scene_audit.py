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

    def _node_type(node, **kwargs):
        if kwargs.get("isShape"):
            return str(node).endswith("Shape")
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
    """Parent and child overlapping meshes must not be reported as a collision.

    The mock deliberately reports an actual parent/child relationship
    (``allDescendents`` on the parent returns the child). Without the exclusion
    logic this test would fail because the two boxes fully overlap.
    """
    cmds = MagicMock()
    cmds.ls.side_effect = lambda *args, **kwargs: (
        ["|parentShape", "|childShape"] if kwargs.get("type") == "mesh" else []
    )

    def _node_type(node, **kwargs):
        if kwargs.get("isShape"):
            return str(node).endswith("Shape")
        return "mesh" if str(node).endswith("Shape") else "transform"

    def _relatives(node, **kwargs):
        node = str(node)
        if kwargs.get("parent"):
            if node == "|parentShape":
                return ["|parent"]
            if node == "|childShape":
                return ["|child"]
        if kwargs.get("shapes"):
            return ["|parentShape"] if node == "|parent" else ["|childShape"]
        if kwargs.get("allDescendents") and node == "|parent":
            return ["|child"]
        return []

    cmds.nodeType.side_effect = _node_type
    cmds.listRelatives.side_effect = _relatives
    cmds.exactWorldBoundingBox.return_value = [0.0, 0.0, 0.0, 2.0, 2.0, 2.0]
    cmds.listConnections.side_effect = lambda node, **kwargs: (
        ["sg"] if kwargs.get("type") == "shadingEngine" else ["mat"]
    )

    result = load_and_call("maya-scene-audit/scripts/audit_scene.py", cmds)

    assert result["success"] is True, result
    audit = result["context"]["audit"]
    assert audit["object_count"] == 2
    assert audit["overlap_pair_count"] == 0
    assert audit["findings"] == []  # no default names/materials missing either
    # Guard against a vacuous pass: removing the exclusion would find 1 pair.
    assert all(finding["type"] != "overlap" for finding in audit["findings"])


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


def test_audit_scene_material_query_failure_is_reported_unknown():
    cmds = _audit_cmds()
    original = cmds.listConnections.side_effect

    def _list_connections(node, **kwargs):
        if str(node).endswith(".surfaceShader") and "pCube3Shape" in str(node):
            raise RuntimeError("surfaceShader query unavailable")
        return original(node, **kwargs)

    cmds.listConnections.side_effect = _list_connections
    result = load_and_call("maya-scene-audit/scripts/audit_scene.py", cmds)

    assert result["success"] is True, result
    audit = result["context"]["audit"]
    assert "materials" in audit["unavailable"]
    # pCube3 must not be reported as missing material when the query failed.
    assert all(f["transform"] != "|pCube3" for f in audit["findings"] if f["type"] == "missing_material")


def test_audit_scene_explicit_scope_ignores_discovery_cap():
    result = _audit(object_names=["pCube1", "hero_mesh"], max_objects=1)

    assert result["success"] is True, result
    audit = result["context"]["audit"]
    assert audit["object_count"] == 2
    assert audit["missing_material_count"] == 1  # hero_mesh still checked
    assert audit["truncated"] is False
    assert any(f["object"] == "hero_mesh" for f in audit["findings"] if f["type"] == "missing_material")


def test_check_scene_clearance_uses_display_unit():
    """Bounds are already in the display unit in real Maya; compare directly."""
    cmds = _audit_cmds()
    cmds.currentUnit.return_value = "m"  # display metres

    # Maya scales exactWorldBoundingBox with the display unit, so model metres
    # by scaling the mock's centimetre bounds down by 100.
    def _bounds_in_metres(node):
        box = _audit_cmds().exactWorldBoundingBox.side_effect(node)
        return [value / 100.0 for value in box]

    cmds.exactWorldBoundingBox.side_effect = _bounds_in_metres
    result = load_and_call(
        "maya-scene-audit/scripts/check_scene_clearance.py",
        cmds,
        objects=["pCube3", "hero_mesh"],
        min_distance=0.1,  # 0.1 m; boxes are ~0.329 m apart
    )

    assert result["success"] is True, result
    clearance = result["context"]["clearance"]
    expected_m = 19.0 * (3**0.5) / 100.0  # 19 cm gap on each of 3 axes
    assert clearance["linear_unit"] == "m"
    assert abs(clearance["minimum_distance"] - expected_m) < 1e-9
    assert clearance["passed"] is True
    assert all(abs(pair["distance"] - expected_m) < 1e-9 for pair in clearance["pairs"])


def test_check_scene_clearance_metre_threshold_fails_small_gap():
    """A 0.1 m threshold must fail a 0.0016 m gap (regression for unit mismatch)."""
    cmds = _audit_cmds()
    cmds.currentUnit.return_value = "m"
    small_box = {"pCubeA": [0.0, 0.0, 0.0, 0.001, 0.001, 0.001], "pCubeB": [0.01, 0.01, 0.01, 0.011, 0.011, 0.011]}

    def _ls(*args, **kwargs):
        if kwargs.get("type") == "mesh":
            return []
        if args and str(args[0]) in small_box:
            return [str(args[0])]
        return []

    def _bounds(node):
        return small_box.get(str(node))

    cmds.ls.side_effect = _ls
    cmds.nodeType.return_value = "transform"
    cmds.exactWorldBoundingBox.side_effect = _bounds
    result = load_and_call(
        "maya-scene-audit/scripts/check_scene_clearance.py",
        cmds,
        objects=["pCubeA", "pCubeB"],
        min_distance=0.1,
    )

    assert result["success"] is True, result
    clearance = result["context"]["clearance"]
    assert clearance["passed"] is False
    assert clearance["minimum_distance"] < 0.1  # ~0.0156 m < 0.1 m threshold


def test_check_scene_clearance_dedup_aliases_and_rejects_single_object():
    # Shape + transform aliases of one object plus a second object: dedup to 2.
    ok = _clearance(objects=["pCube3", "pCube3Shape", "hero_mesh"], min_distance=1.0)
    assert ok["success"] is True, ok
    clearance = ok["context"]["clearance"]
    assert clearance["pair_count"] == 1
    assert clearance["objects"] == ["pCube3", "hero_mesh"]

    # Two aliases of the same object only: must not vacuously pass with 0 pairs.
    bad = _clearance(objects=["pCube3", "pCube3"], min_distance=1.0)
    assert bad["success"] is False
    assert bad["error"] == "objects must resolve to at least two distinct transforms"


def test_skills_index_does_not_claim_audit_default_loaded():
    from dcc_mcp_maya._skill_loader import MINIMAL_SKILLS

    index = (ROOT / "src/dcc_mcp_maya/skills/SKILLS_INDEX.md").read_text(encoding="utf-8")
    validation_row = next(line for line in index.splitlines() if "| `validation` |" in line)
    assert "maya-scene-audit" in validation_row
    assert "maya-scene-audit" not in MINIMAL_SKILLS
    assert "partial" not in validation_row


def test_audit_scene_discovers_all_instanced_mesh_parents():
    """An instanced shape has multiple parents; all must be audited."""
    cmds = MagicMock()
    cmds.ls.side_effect = lambda *args, **kwargs: ["|instShape"] if kwargs.get("type") == "mesh" else []
    cmds.nodeType.side_effect = lambda node, **kwargs: str(node).endswith("Shape") if kwargs.get("isShape") else "mesh"

    def _relatives(node, **kwargs):
        node = str(node)
        if kwargs.get("parent"):
            # Instanced shape: two distinct transform parents.
            return ["|instA", "|instB"] if node == "|instShape" else []
        if kwargs.get("shapes"):
            return ["|instShape"] if node in ("|instA", "|instB") else []
        if kwargs.get("allDescendents"):
            return []
        return []

    cmds.listRelatives.side_effect = _relatives
    cmds.exactWorldBoundingBox.side_effect = lambda node: (
        [-1.0, -1.0, -1.0, 1.0, 1.0, 1.0] if str(node) == "|instA" else [-0.5, -0.5, -0.5, 1.5, 1.5, 1.5]
    )
    cmds.listConnections.side_effect = lambda node, **kwargs: (
        ["sg"] if kwargs.get("type") == "shadingEngine" else ["mat"]
    )
    cmds.currentUnit.return_value = "cm"

    result = load_and_call("maya-scene-audit/scripts/audit_scene.py", cmds)

    assert result["success"] is True, result
    audit = result["context"]["audit"]
    assert audit["object_count"] == 2  # both instances discovered
    assert audit["overlap_pair_count"] == 1  # overlapping instances detected
    assert audit["unavailable"] == []


def test_audit_scene_instanced_parents_respect_cap_and_flag_truncation():
    cmds = MagicMock()
    cmds.ls.side_effect = lambda *args, **kwargs: ["|instShape"] if kwargs.get("type") == "mesh" else []
    cmds.nodeType.side_effect = lambda node, **kwargs: str(node).endswith("Shape") if kwargs.get("isShape") else "mesh"
    cmds.listRelatives.side_effect = lambda node, **kwargs: (
        ["|instA", "|instB"] if kwargs.get("parent") and str(node) == "|instShape" else []
    )
    cmds.exactWorldBoundingBox.return_value = [0.0, 0.0, 0.0, 1.0, 1.0, 1.0]
    cmds.listConnections.side_effect = lambda node, **kwargs: (
        ["sg"] if kwargs.get("type") == "shadingEngine" else ["mat"]
    )

    result = load_and_call("maya-scene-audit/scripts/audit_scene.py", cmds, max_objects=1)

    assert result["success"] is True, result
    audit = result["context"]["audit"]
    assert audit["object_count"] == 1
    assert audit["truncated"] is True


def test_audit_scene_failed_descendant_query_marks_hierarchy_unknown():
    cmds = MagicMock()
    cmds.ls.side_effect = lambda *args, **kwargs: ["|aShape", "|bShape"] if kwargs.get("type") == "mesh" else []
    cmds.nodeType.side_effect = lambda node, **kwargs: str(node).endswith("Shape") if kwargs.get("isShape") else "mesh"

    def _relatives(node, **kwargs):
        node = str(node)
        if kwargs.get("parent"):
            return ["|a"] if node == "|aShape" else ["|b"] if node == "|bShape" else []
        if kwargs.get("shapes"):
            return ["|aShape"] if node == "|a" else ["|bShape"]
        if kwargs.get("allDescendents"):
            raise RuntimeError("hierarchy query unavailable")
        return []

    cmds.listRelatives.side_effect = _relatives
    cmds.exactWorldBoundingBox.return_value = [0.0, 0.0, 0.0, 1.0, 1.0, 1.0]
    cmds.listConnections.side_effect = lambda node, **kwargs: (
        ["sg"] if kwargs.get("type") == "shadingEngine" else ["mat"]
    )

    result = load_and_call("maya-scene-audit/scripts/audit_scene.py", cmds)

    assert result["success"] is True, result
    audit = result["context"]["audit"]
    assert "hierarchy" in audit["unavailable"]
    assert audit["overlap_pair_count"] == 0  # uncertain pair not reported definite


def test_audit_scene_checks_every_mesh_shape_for_material():
    cmds = MagicMock()
    cmds.ls.side_effect = lambda *args, **kwargs: (
        ["|shadedShape", "|unshadedShape"] if kwargs.get("type") == "mesh" else []
    )
    cmds.nodeType.side_effect = lambda node, **kwargs: str(node).endswith("Shape") if kwargs.get("isShape") else "mesh"

    def _relatives(node, **kwargs):
        node = str(node)
        if kwargs.get("parent"):
            return ["|asset"]
        if kwargs.get("shapes"):
            # One transform owning both shapes: the shaded one must not hide
            # the unshaded sibling.
            return ["|shadedShape", "|unshadedShape"] if node == "|asset" else []
        return []

    cmds.listRelatives.side_effect = _relatives
    cmds.exactWorldBoundingBox.return_value = [0.0, 0.0, 0.0, 1.0, 1.0, 1.0]

    def _connections(node, **kwargs):
        node = str(node)
        if node.endswith(".instObjGroups"):
            shape = node.split(".")[0].lstrip("|")
            return ["shadedSG"] if shape == "shadedShape" else ["unshadedSG"]
        if node.endswith(".surfaceShader"):
            engine = node.split(".")[0]
            return ["mat"] if engine == "shadedSG" else []
        return []

    cmds.listConnections.side_effect = _connections
    cmds.currentUnit.return_value = "cm"

    result = load_and_call("maya-scene-audit/scripts/audit_scene.py", cmds)

    assert result["success"] is True, result
    audit = result["context"]["audit"]
    assert audit["missing_material_count"] == 1
    assert any(f["type"] == "missing_material" for f in audit["findings"])


def test_clearance_normalizes_non_mesh_shape_aliases():
    """A curve transform and its shape alias must not form a distinct pair."""
    cmds = MagicMock()

    def _ls(*args, **kwargs):
        if args and str(args[0]) in ("|guide", "|guideShape", "|other"):
            return [str(args[0])]
        return []

    cmds.ls.side_effect = _ls
    cmds.nodeType.side_effect = lambda node, **kwargs: (
        str(node).endswith("Shape")
        if kwargs.get("isShape")
        else "nurbsCurve"
        if str(node).endswith("Shape")
        else "transform"
    )
    cmds.listRelatives.side_effect = lambda node, **kwargs: (
        ["|guide"] if kwargs.get("parent") and str(node) == "|guideShape" else []
    )
    cmds.exactWorldBoundingBox.side_effect = lambda node: (
        [0.0, 0.0, 0.0, 1.0, 1.0, 1.0] if str(node) == "|guide" else [10.0, 10.0, 10.0, 11.0, 11.0, 11.0]
    )
    cmds.currentUnit.return_value = "cm"

    ok = load_and_call(
        "maya-scene-audit/scripts/check_scene_clearance.py",
        cmds,
        objects=["|guide", "|guideShape", "|other"],
        min_distance=1.0,
    )
    assert ok["success"] is True, ok
    assert ok["context"]["clearance"]["pair_count"] == 1

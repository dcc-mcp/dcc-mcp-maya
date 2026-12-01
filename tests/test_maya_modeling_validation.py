"""Contract tests for the Maya cross-DCC modeling validation skill."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import MagicMock

import yaml
from conftest import load_and_call

ROOT = Path(__file__).resolve().parents[1]
SKILL_ROOT = ROOT / "src/dcc_mcp_maya/skills/maya-modeling-validation"


def _export_cmds():
    cmds = MagicMock()

    def _ls(*args, **kwargs):
        if kwargs.get("type") == "mesh":
            return ["|asset|bodyShape"]
        return ["|asset|body"]

    def _node_type(node):
        if str(node).endswith("Shape"):
            return "mesh"
        if str(node) == "polyBevel1":
            return "polyBevel3"
        return "transform"

    def _list_relatives(node, **kwargs):
        if kwargs.get("parent"):
            return ["|asset|body"]
        if kwargs.get("type") == "mesh":
            return ["|asset|bodyShape"]
        return []

    def _poly_evaluate(_node, **kwargs):
        return {
            "vertex": 8,
            "edge": 12,
            "face": 6,
            "uvcoord": 14,
        }.get(next(iter(kwargs)), 0)

    def _list_connections(node, **kwargs):
        if str(node).endswith(".instObjGroups"):
            return ["bodySG"]
        if str(node).endswith(".surfaceShader"):
            return ["bodyMaterial"]
        return []

    def _get_attr(attribute):
        if attribute == "|asset|body.scale":
            return [(1.0, 1.0, 1.0)]
        if attribute.endswith(".offset"):
            return 0.25
        if attribute.endswith(".segments"):
            return 2
        return 0

    cmds.ls.side_effect = _ls
    cmds.nodeType.side_effect = _node_type
    cmds.listRelatives.side_effect = _list_relatives
    cmds.polyEvaluate.side_effect = _poly_evaluate
    cmds.polyUVSet.return_value = ["map1"]
    cmds.listConnections.side_effect = _list_connections
    cmds.polyInfo.return_value = None
    cmds.exactWorldBoundingBox.return_value = [-1.0, 0.0, -1.0, 1.0, 2.0, 1.0]
    cmds.xform.side_effect = lambda _node, **kwargs: (
        [0.0, 1.0, 0.0]
        if kwargs.get("translation")
        else [0.0, 0.0, 0.0]
        if kwargs.get("rotation")
        else [0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
        if kwargs.get("pivots")
        else None
    )
    cmds.listHistory.return_value = ["polyBevel1"]
    cmds.getAttr.side_effect = _get_attr
    return cmds


def test_export_model_state_has_versioned_core_shape_and_native_evidence():
    cmds = _export_cmds()
    result = load_and_call(
        "maya-modeling-validation/scripts/export_model_state.py",
        cmds,
        object_names=["body"],
    )

    assert result["success"] is True, result
    state = result["context"]["state"]
    assert state["schema_name"] == "dcc-mcp/model-state"
    assert state["schema_version"] == 1
    assert state["parts"] == ["body"]
    assert state["meshes"][0]["vertex_count"] == 8
    assert state["meshes"][0]["uv_sets"] == 1
    assert state["meshes"][0]["material"] == "bodyMaterial"
    assert state["meshes"][0]["is_non_manifold"] is False
    assert state["objects"][0]["native_history"][0]["type"] == "polyBevel3"


def test_export_model_state_marks_unavailable_non_manifold_evidence():
    cmds = _export_cmds()
    cmds.polyInfo.side_effect = RuntimeError("native query unavailable")

    result = load_and_call(
        "maya-modeling-validation/scripts/export_model_state.py",
        cmds,
        object_names=["body"],
    )

    assert result["success"] is True, result
    state = result["context"]["state"]
    assert state["partial"] is True
    assert "non_manifold" in state["unavailable"]


def test_export_model_state_reads_native_revolve_sections_and_segment_alias():
    cmds = _export_cmds()
    default_node_type = cmds.nodeType.side_effect
    default_get_attr = cmds.getAttr.side_effect
    cmds.nodeType.side_effect = lambda node: "revolve" if str(node) == "revolve1" else default_node_type(node)
    cmds.listHistory.return_value = ["revolve1"]
    cmds.getAttr.side_effect = lambda attribute: (
        8
        if attribute == "revolve1.sections"
        else 0
        if attribute.startswith("revolve1.")
        else default_get_attr(attribute)
    )

    result = load_and_call(
        "maya-modeling-validation/scripts/export_model_state.py",
        cmds,
        object_names=["body"],
    )

    assert result["success"] is True, result
    history = result["context"]["state"]["objects"][0]["native_history"][0]
    assert history["parameters"]["sections"] == 8
    assert history["parameters"]["segments"] == 8
    assert "revolve1.segments" not in [call.args[0] for call in cmds.getAttr.call_args_list]


def test_align_reference_is_read_only_until_apply_is_requested():
    cmds = MagicMock()
    cmds.objExists.return_value = True
    cmds.exactWorldBoundingBox.side_effect = [
        [-1.0, -1.0, -1.0, 1.0, 1.0, 1.0],
        [0.0, 0.0, 0.0, 4.0, 4.0, 4.0],
    ]

    result = load_and_call(
        "maya-modeling-validation/scripts/align_reference.py",
        cmds,
        object_name="model",
        reference_object="reference",
        apply=False,
    )

    assert result["success"] is True, result
    assert result["context"]["applied"] is False
    assert result["context"]["scale_ratio"] == 2.0
    cmds.scale.assert_not_called()
    cmds.move.assert_not_called()


def test_align_reference_uses_world_origin_as_the_scaling_pivot():
    cmds = MagicMock()
    cmds.objExists.return_value = True
    cmds.undoInfo.return_value = True
    source_before = [9.0, -1.0, -1.0, 11.0, 1.0, 1.0]
    reference = [18.0, -2.0, -2.0, 22.0, 2.0, 2.0]
    cmds.exactWorldBoundingBox.side_effect = [source_before, reference, reference]

    result = load_and_call(
        "maya-modeling-validation/scripts/align_reference.py",
        cmds,
        object_name="model",
        reference_object="reference",
        apply=True,
    )

    assert result["success"] is True, result
    assert result["context"]["pivot"] == [0.0, 0.0, 0.0]
    cmds.scale.assert_called_once_with(
        2.0,
        2.0,
        2.0,
        "model",
        relative=True,
        worldSpace=True,
        pivot=(0.0, 0.0, 0.0),
    )


def test_verify_modeling_operation_reads_native_parameters():
    cmds = MagicMock()
    cmds.objExists.return_value = True
    cmds.listHistory.return_value = ["bevel1"]
    cmds.nodeType.return_value = "polyBevel3"
    cmds.getAttr.side_effect = lambda attr: 0.25 if attr.endswith(".offset") else 2

    result = load_and_call(
        "maya-modeling-validation/scripts/verify_modeling_operation.py",
        cmds,
        object_name="body",
        operation="bevel",
        expected={"offset": 0.25, "segments": 2},
    )

    assert result["success"] is True, result
    assert result["context"]["status"] == "pass"
    assert result["context"]["evidence"]["native_history"][0]["type"] == "polyBevel3"


def test_verify_modeling_operation_reads_lathe_sections_and_segments_alias():
    cmds = MagicMock()
    cmds.objExists.return_value = True
    cmds.listHistory.return_value = ["revolve1"]
    cmds.nodeType.return_value = "revolve"
    cmds.getAttr.side_effect = lambda attribute: 8 if attribute == "revolve1.sections" else 0

    result = load_and_call(
        "maya-modeling-validation/scripts/verify_modeling_operation.py",
        cmds,
        object_name="body",
        operation="lathe",
        expected={"sections": 8, "segments": 8},
    )

    assert result["context"]["status"] == "pass", result
    assert "revolve1.segments" not in [call.args[0] for call in cmds.getAttr.call_args_list]


def test_verify_modeling_operation_keeps_unreadable_parameters_unknown():
    cmds = MagicMock()
    cmds.objExists.return_value = True
    cmds.listHistory.return_value = ["bevel1"]
    cmds.nodeType.return_value = "polyBevel3"

    def _get_attr(attribute):
        if attribute.endswith(".offset"):
            raise RuntimeError("offset locked")
        return 2

    cmds.getAttr.side_effect = _get_attr
    requested = load_and_call(
        "maya-modeling-validation/scripts/verify_modeling_operation.py",
        cmds,
        object_name="body",
        operation="bevel",
        expected={"offset": 0.25},
    )
    without_expectations = load_and_call(
        "maya-modeling-validation/scripts/verify_modeling_operation.py",
        cmds,
        object_name="body",
        operation="bevel",
    )

    assert requested["context"]["status"] == "unknown", requested
    history = requested["context"]["evidence"]["native_history"][0]
    assert history["unavailable"]["offset"] == "offset locked"
    assert without_expectations["context"]["status"] == "unknown", without_expectations


def test_verify_modeling_operation_checks_array_count_with_instance_names():
    cmds = MagicMock()
    cmds.objExists.return_value = True

    result = load_and_call(
        "maya-modeling-validation/scripts/verify_modeling_operation.py",
        cmds,
        object_name="body",
        operation="array",
        expected={"count": 5},
        instance_names=["bodyA", "bodyB"],
    )

    assert result["context"]["status"] == "fail", result
    evidence = result["context"]["evidence"]
    assert evidence["verified_count"] == 2
    assert evidence["expected_count"] == 5


def test_verify_modeling_operation_requires_one_history_node_to_match_every_parameter():
    cmds = MagicMock()
    cmds.objExists.return_value = True
    cmds.listHistory.return_value = ["bevelA", "bevelB"]
    cmds.nodeType.return_value = "polyBevel3"

    def _get_attr(attribute):
        values = {
            "bevelA.segments": 3,
            "bevelA.autoFit": False,
            "bevelB.segments": 1,
            "bevelB.autoFit": True,
        }
        if attribute in values:
            return values[attribute]
        return 0

    cmds.getAttr.side_effect = _get_attr
    result = load_and_call(
        "maya-modeling-validation/scripts/verify_modeling_operation.py",
        cmds,
        object_name="body",
        operation="bevel",
        expected={"segments": 3, "autoFit": True},
    )

    assert result["context"]["status"] == "fail", result
    assert len(result["context"]["evidence"]["history_evaluations"]) == 2


def test_skill_discovery_and_capture_tool_contracts_are_explicit():
    skill = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
    tools = yaml.safe_load((SKILL_ROOT / "tools.yaml").read_text(encoding="utf-8"))
    capture = next(item for item in tools["tools"] if item["name"] == "capture_model_review")

    assert "search-aliases" not in skill
    assert "cross-DCC modeling" in skill
    assert 'activate_group("validation")' in skill
    assert capture["execution"] == "async"
    assert capture["affinity"] == "main"
    assert capture["timeout_hint_secs"] == 600


def test_verify_modeling_operation_reports_unknown_when_pivot_readback_is_missing():
    cmds = MagicMock()
    cmds.objExists.return_value = True
    cmds.xform.return_value = None

    result = load_and_call(
        "maya-modeling-validation/scripts/verify_modeling_operation.py",
        cmds,
        object_name="body",
        operation="pivot",
    )

    assert result["success"] is True, result
    assert result["context"]["status"] == "unknown"
    assert result["context"]["actionable_error"]

"""Contract tests for the Maya cross-DCC modeling validation skill."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

try:
    from importlib.resources import files
except ImportError:  # Python < 3.9
    from importlib_resources import files

import yaml
from conftest import load_and_call, load_skill_script
from jsonschema import Draft202012Validator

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
    schema = json.loads(files("dcc_mcp_core").joinpath("schemas/model-state-v1.schema.json").read_text())
    Draft202012Validator(schema).validate(state)
    assert "space" not in state["meshes"][0]["bounds"]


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


def test_export_model_state_marks_unavailable_pivot_readback():
    cmds = _export_cmds()
    transform = cmds.xform.side_effect

    def _xform(node, **kwargs):
        if kwargs.get("pivots"):
            raise RuntimeError("pivot query unavailable")
        return transform(node, **kwargs)

    cmds.xform.side_effect = _xform
    result = load_and_call(
        "maya-modeling-validation/scripts/export_model_state.py",
        cmds,
        object_names=["body"],
    )

    assert result["success"] is True, result
    state = result["context"]["state"]
    assert state["partial"] is True
    assert "pivots" in state["partial_reasons"]
    assert state["objects"][0]["pivot_readback"] == {
        "available": False,
        "error": "Maya pivot query unavailable",
    }


def test_export_model_state_marks_unavailable_bounds():
    cmds = _export_cmds()
    cmds.exactWorldBoundingBox.side_effect = RuntimeError("bounds unavailable")

    result = load_and_call(
        "maya-modeling-validation/scripts/export_model_state.py",
        cmds,
        object_names=["body"],
    )

    assert result["success"] is True, result
    state = result["context"]["state"]
    assert state["partial"] is True
    assert "bounds" in state["partial_reasons"]
    assert "bounds" not in state["meshes"][0]
    assert state["meshes"][0]["bounds_readback"] == {
        "available": False,
        "error": "exactWorldBoundingBox unavailable",
    }
    schema = json.loads(files("dcc_mcp_core").joinpath("schemas/model-state-v1.schema.json").read_text())
    Draft202012Validator(schema).validate(state)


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
    assert "revolve1.segments" not in [call[0][0] for call in cmds.getAttr.call_args_list]


def test_export_model_state_records_every_mesh_shape_on_a_transform():
    cmds = _export_cmds()
    original_list_relatives = cmds.listRelatives.side_effect

    def _list_relatives(node, **kwargs):
        if node == "|asset|body" and kwargs.get("shapes"):
            return ["|asset|bodyShape", "|asset|bodyShape2"]
        return original_list_relatives(node, **kwargs)

    cmds.listRelatives.side_effect = _list_relatives
    result = load_and_call(
        "maya-modeling-validation/scripts/export_model_state.py",
        cmds,
        object_names=["body"],
    )

    assert result["success"] is True, result
    state = result["context"]["state"]
    assert {item["shape"] for item in state["meshes"]} == {"bodyShape", "bodyShape2"}
    assert state["objects"][0]["mesh_readback"]["shapes"] == [
        "|asset|bodyShape",
        "|asset|bodyShape2",
    ]


def test_export_model_state_marks_native_history_readback_unavailable():
    cmds = _export_cmds()
    cmds.listHistory.side_effect = RuntimeError("history unavailable")

    result = load_and_call(
        "maya-modeling-validation/scripts/export_model_state.py",
        cmds,
        object_names=["body"],
    )

    assert result["success"] is True, result
    state = result["context"]["state"]
    assert state["partial"] is True
    assert "native_history" in state["partial_reasons"]
    readback = state["objects"][0]["native_history_readback"]
    assert readback["available"] is False
    assert readback["complete"] is False


def test_export_model_state_records_discovery_failures_and_truncation():
    module = load_skill_script("maya-modeling-validation", "export_model_state")
    partial_cmds = MagicMock()
    partial_cmds.ls.return_value = ["shapeA", "shapeB"]

    def _partial_parent(shape, **kwargs):
        if shape == "shapeA":
            return ["|A"]
        raise RuntimeError("parent unavailable")

    partial_cmds.listRelatives.side_effect = _partial_parent
    transforms, issues, truncated = module._resolve_targets(partial_cmds, None, 64)
    partial_state = module._build_state(MagicMock(), transforms, issues, truncated)
    assert transforms == ["|A"]
    assert any("shapeB" in issue for issue in issues)
    assert partial_state["partial"] is True
    assert partial_state["discovery"]["available"] is False

    truncated_cmds = MagicMock()
    truncated_cmds.ls.return_value = ["aShape", "bShape", "cShape"]
    truncated_cmds.listRelatives.side_effect = lambda shape, **kwargs: ["|" + shape]
    transforms, issues, truncated = module._resolve_targets(truncated_cmds, None, 2)
    truncated_state = module._build_state(MagicMock(), transforms, issues, truncated)
    assert transforms == ["|aShape", "|bShape"]
    assert issues == []
    assert truncated is True
    assert truncated_state["partial"] is True
    assert truncated_state["discovery"]["truncated"] is True


def test_capture_model_review_uses_a_distinct_sanitized_output_name_per_call():
    module = load_skill_script("maya-modeling-validation", "capture_model_review")
    cmds = MagicMock()
    cmds.objExists.return_value = True
    maya = MagicMock()
    maya.cmds = cmds
    calls = []

    def _render_frame(**kwargs):
        calls.append(kwargs)
        return {
            "success": True,
            "context": {
                "camera": "reviewCamera",
                "frame": 1,
                "width": kwargs["width"],
                "height": kwargs["height"],
            },
        }

    with patch.dict(sys.modules, {"maya": maya, "maya.cmds": cmds}), patch.object(
        module, "_load_render_frame", return_value=_render_frame
    ), patch.object(module.uuid, "uuid4") as uuid4:
        uuid4.side_effect = [SimpleNamespace(hex="first"), SimpleNamespace(hex="second")]
        first = module.capture_model_review(return_base64=False)
        second = module.capture_model_review(return_base64=False)

    assert calls[0]["output_name"] == "model_review_first"
    assert calls[1]["output_name"] == "model_review_second"
    assert first["context"]["evidence"]["output_name"] != second["context"]["evidence"]["output_name"]
    assert "requested_scope" in first["context"]["evidence"]
    assert "object_names" not in first["context"]["evidence"]


def test_align_reference_is_read_only_until_apply_is_requested():
    cmds = MagicMock()
    cmds.objExists.return_value = True
    cmds.ls.side_effect = lambda name, **kwargs: ["|" + str(name)]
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
    cmds.ls.side_effect = lambda name, **kwargs: ["|" + str(name)]
    cmds.undoInfo.return_value = True
    source_before = [9.0, -1.0, -1.0, 11.0, 1.0, 1.0]
    reference = [18.0, -2.0, -2.0, 22.0, 2.0, 2.0]
    cmds.exactWorldBoundingBox.side_effect = [source_before, reference, reference, reference]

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


def test_align_reference_rejects_dependent_dag_objects_before_mutation():
    cmds = MagicMock()
    cmds.objExists.return_value = True
    paths = {"model": "|model", "reference": "|model|reference"}
    cmds.ls.side_effect = lambda name, **kwargs: [paths[name]]

    result = load_and_call(
        "maya-modeling-validation/scripts/align_reference.py",
        cmds,
        object_name="model",
        reference_object="reference",
        apply=True,
    )

    assert result["success"] is False, result
    assert "independent" in result["message"]
    cmds.scale.assert_not_called()
    cmds.move.assert_not_called()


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
    assert "revolve1.segments" not in [call[0][0] for call in cmds.getAttr.call_args_list]


def test_verify_modeling_operation_compares_native_tuple_with_json_axis():
    cmds = MagicMock()
    cmds.objExists.return_value = True
    cmds.listHistory.return_value = ["revolve1"]
    cmds.nodeType.return_value = "revolve"
    cmds.getAttr.side_effect = lambda attribute: [(0.0, 1.0, 0.0)] if attribute == "revolve1.axis" else 0

    result = load_and_call(
        "maya-modeling-validation/scripts/verify_modeling_operation.py",
        cmds,
        object_name="body",
        operation="lathe",
        expected={"axis": [0.0, 1.0, 0.0]},
    )

    assert result["context"]["status"] == "pass", result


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
    cmds.ls.side_effect = lambda name, long=True: ["|{}".format(name)]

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


def test_verify_modeling_operation_accepts_distinct_resolved_array_instances():
    cmds = MagicMock()
    cmds.objExists.return_value = True
    cmds.ls.side_effect = lambda name, long=True: ["|group|{}".format(name)]

    result = load_and_call(
        "maya-modeling-validation/scripts/verify_modeling_operation.py",
        cmds,
        object_name="body",
        operation="array",
        expected={"count": 2},
        instance_names=["bodyA", "bodyB"],
    )

    assert result["context"]["status"] == "pass", result
    assert result["context"]["evidence"]["resolved_paths"] == ["|group|bodyA", "|group|bodyB"]


def test_verify_modeling_operation_rejects_duplicate_array_instances():
    cmds = MagicMock()
    cmds.objExists.return_value = True
    cmds.ls.side_effect = lambda name, long=True: ["|bodyA"]

    result = load_and_call(
        "maya-modeling-validation/scripts/verify_modeling_operation.py",
        cmds,
        object_name="body",
        operation="array",
        expected={"count": 2},
        instance_names=["bodyA", "bodyA"],
    )

    assert result["context"]["status"] == "unknown", result
    assert result["context"]["evidence"]["duplicate_paths"] == ["|bodyA"]
    assert "distinct" in result["context"]["actionable_error"]


def test_verify_modeling_operation_rejects_unsupported_expected_parameters():
    cmds = MagicMock()
    cmds.objExists.return_value = True

    result = load_and_call(
        "maya-modeling-validation/scripts/verify_modeling_operation.py",
        cmds,
        object_name="body",
        operation="bevel",
        expected={"offest": 0.25},
    )

    assert result["success"] is False, result
    assert result["context"]["unsupported"] == ["offest"]
    cmds.listHistory.assert_not_called()


def test_verify_modeling_operation_keeps_unreadable_history_nodes_explicit():
    cmds = MagicMock()
    cmds.objExists.return_value = True
    cmds.listHistory.return_value = ["unreadable", "bevel1"]

    def _node_type(node):
        if node == "unreadable":
            raise RuntimeError("type locked")
        return "polyBevel3"

    cmds.nodeType.side_effect = _node_type
    cmds.getAttr.side_effect = lambda attribute: 0.5 if attribute.endswith(".offset") else 2

    result = load_and_call(
        "maya-modeling-validation/scripts/verify_modeling_operation.py",
        cmds,
        object_name="body",
        operation="bevel",
        expected={"offset": 0.25},
    )

    assert result["context"]["status"] == "unknown", result
    assert result["context"]["evidence"]["unreadable_nodes"] == [
        {"node": "unreadable", "error": "type locked"}
    ]
    assert "incomplete" in result["context"]["actionable_error"]


def test_verify_modeling_operation_allows_a_fully_matching_history_node():
    cmds = MagicMock()
    cmds.objExists.return_value = True
    cmds.listHistory.return_value = ["unreadable", "bevel1"]

    def _node_type(node):
        if node == "unreadable":
            raise RuntimeError("type locked")
        return "polyBevel3"

    cmds.nodeType.side_effect = _node_type
    cmds.getAttr.side_effect = lambda attribute: 0.25 if attribute.endswith(".offset") else 2

    result = load_and_call(
        "maya-modeling-validation/scripts/verify_modeling_operation.py",
        cmds,
        object_name="body",
        operation="bevel",
        expected={"offset": 0.25},
    )

    assert result["context"]["status"] == "pass", result
    assert result["context"]["evidence"]["unreadable_nodes"] == [
        {"node": "unreadable", "error": "type locked"}
    ]


def test_verify_modeling_operation_explains_missing_native_history_node():
    cmds = MagicMock()
    cmds.objExists.return_value = True
    cmds.listHistory.return_value = ["notABevel"]
    cmds.nodeType.return_value = "transform"

    result = load_and_call(
        "maya-modeling-validation/scripts/verify_modeling_operation.py",
        cmds,
        object_name="body",
        operation="bevel",
        expected={"offset": 0.25},
    )

    assert result["context"]["status"] == "unknown", result
    assert "no matching" in result["context"]["actionable_error"]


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

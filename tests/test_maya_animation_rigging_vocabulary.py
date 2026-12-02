# Import built-in modules
import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
import yaml

# Import local modules
from conftest import load_and_call, load_skill_script, wire_named_undo_queue

# Import third-party modules
from jsonschema import Draft202012Validator

from dcc_mcp_maya import _executor

SKILLS_ROOT = Path(__file__).parent.parent / "src" / "dcc_mcp_maya" / "skills"


def _tool(skill_name, tool_name):
    tools_path = SKILLS_ROOT / skill_name / "tools.yaml"
    tools = yaml.safe_load(tools_path.read_text(encoding="utf-8"))["tools"]
    return next(tool for tool in tools if tool["name"] == tool_name)


def _dispatch_skill_script(skill_name, script_name, cmds, **params):
    mock_maya = MagicMock()
    mock_maya.cmds = cmds
    script_path = SKILLS_ROOT / skill_name / "scripts" / "{}.py".format(script_name)
    tool_name = "{}__{}".format(skill_name.replace("-", "_"), script_name)
    with patch.dict(sys.modules, {"maya": mock_maya, "maya.cmds": cmds}):
        return _executor.execute_in_process(MagicMock(spec=[]), str(script_path), params, tool_name)


def _static_tangent_state(key_count, tangent_type="linear"):
    def _key_tangent(_target, **kwargs):
        if kwargs.get("edit"):
            return []
        result_count = 1 if kwargs.get("time") else key_count
        if kwargs.get("inTangentType") or kwargs.get("outTangentType"):
            return [tangent_type] * result_count
        if kwargs.get("inAngle") or kwargs.get("outAngle"):
            return [0.0] * result_count
        if kwargs.get("inWeight") or kwargs.get("outWeight"):
            return [1.0] * result_count
        if kwargs.get("lock") or kwargs.get("weightLock"):
            return [False] * result_count
        if kwargs.get("weightedTangents"):
            return [False]
        return []

    return _key_tangent


def test_get_anim_curves_output_schema_validates_real_dispatch_success_and_failure():
    schema = _tool("maya-animation", "get_anim_curves")["output_schema"]
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema)

    success_cmds = MagicMock()
    success_cmds.objExists.return_value = True
    success_cmds.currentUnit.return_value = "film"

    def _keyframe(_target, **kwargs):
        if kwargs.get("name"):
            return ["rotorA_rotateY"]
        if kwargs.get("keyframeCount"):
            return 1
        if kwargs.get("timeChange"):
            return [1.0]
        if kwargs.get("valueChange"):
            return [90.0]
        return []

    success_cmds.keyframe.side_effect = _keyframe
    success_cmds.keyTangent.return_value = ["linear"]
    success_cmds.getAttr.return_value = 0
    success = _dispatch_skill_script(
        "maya-animation",
        "get_anim_curves",
        success_cmds,
        targets=["rotorA.rotateY"],
    )

    failure_cmds = MagicMock()
    failure_cmds.objExists.return_value = False
    failure = _dispatch_skill_script(
        "maya-animation",
        "get_anim_curves",
        failure_cmds,
        targets=["missing.rotateY"],
    )

    assert success["success"] is True, success
    assert failure["success"] is False, failure
    validator.validate(success)
    validator.validate(failure)


def test_set_keyframes_output_schema_validates_real_dispatch_success_and_failure():
    schema = _tool("maya-animation", "set_keyframes")["output_schema"]
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema)

    success_cmds = MagicMock()
    success_cmds.objExists.return_value = True
    success_cmds.currentUnit.return_value = "film"

    def _keyframe(_target, **kwargs):
        if kwargs.get("name"):
            return ["rotorA_rotateY"]
        if kwargs.get("keyframeCount"):
            return 1
        if kwargs.get("timeChange"):
            return [1.0]
        if kwargs.get("valueChange"):
            return [90.0]
        return []

    success_cmds.keyframe.side_effect = _keyframe
    success_cmds.keyTangent.side_effect = _static_tangent_state(1)
    success_cmds.getAttr.return_value = 0
    success = _dispatch_skill_script(
        "maya-animation",
        "set_keyframes",
        success_cmds,
        objects=["rotorA"],
        attribute="rotateY",
        keys=[{"time": 1.0, "value": 90.0}],
    )

    failure_cmds = MagicMock()
    failure_cmds.objExists.return_value = False
    failure = _dispatch_skill_script(
        "maya-animation",
        "set_keyframes",
        failure_cmds,
        objects=["missing"],
        attribute="rotateY",
        keys=[{"time": 1.0, "value": 90.0}],
    )

    assert success["success"] is True, success
    assert failure["success"] is False, failure
    validator.validate(success)
    validator.validate(failure)


def test_get_skin_weights_output_schema_validates_real_dispatch_success_and_failure():
    schema = _tool("maya-rigging", "get_skin_weights")["output_schema"]
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema)

    success_cmds = MagicMock()
    success_cmds.objExists.return_value = True
    success_cmds.listHistory.return_value = ["bodySkin"]
    success_cmds.ls.return_value = ["bodySkin"]
    success_cmds.skinCluster.return_value = ["root_jnt", "tip_jnt"]
    success_cmds.polyEvaluate.return_value = 1
    success_cmds.skinPercent.return_value = [0.75, 0.25]
    success = _dispatch_skill_script(
        "maya-rigging",
        "get_skin_weights",
        success_cmds,
        mesh="body_geo",
        vertices=[0],
    )

    failure_cmds = MagicMock()
    failure_cmds.objExists.return_value = False
    failure = _dispatch_skill_script(
        "maya-rigging",
        "get_skin_weights",
        failure_cmds,
        mesh="missing_geo",
    )

    assert success["success"] is True, success
    assert failure["success"] is False, failure
    validator.validate(success)
    validator.validate(failure)


def test_set_skin_weights_output_schema_validates_real_dispatch_success_and_failure():
    schema = _tool("maya-rigging", "set_skin_weights")["output_schema"]
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema)

    success_cmds = MagicMock()
    success_cmds.objExists.return_value = True
    success_cmds.listHistory.return_value = ["bodySkin"]
    success_cmds.ls.return_value = ["bodySkin"]
    success_cmds.skinCluster.return_value = ["root_jnt", "tip_jnt"]
    success_cmds.polyEvaluate.return_value = 1
    success_cmds.undoInfo.return_value = True
    success_cmds.skinPercent.return_value = [0.75, 0.25]
    vertices = [
        {
            "vertex": 0,
            "weights": [
                {"influence": "root_jnt", "weight": 0.75},
                {"influence": "tip_jnt", "weight": 0.25},
            ],
        }
    ]
    success = _dispatch_skill_script(
        "maya-rigging",
        "set_skin_weights",
        success_cmds,
        mesh="body_geo",
        vertices=vertices,
    )

    failure_cmds = MagicMock()
    failure_cmds.objExists.return_value = False
    failure = _dispatch_skill_script(
        "maya-rigging",
        "set_skin_weights",
        failure_cmds,
        mesh="missing_geo",
        vertices=vertices,
    )

    assert success["success"] is True, success
    assert failure["success"] is False, failure
    validator.validate(success)
    validator.validate(failure)


def test_export_rig_state_output_schema_validates_real_dispatch_success_and_failure():
    schema = _tool("maya-rigging", "export_rig_state")["output_schema"]
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema)

    success_cmds = MagicMock()
    success_cmds.ls.return_value = []
    success = _dispatch_skill_script(
        "maya-rigging",
        "export_rig_state",
        success_cmds,
        joints=[],
        skin_clusters=[],
        controls=[],
    )
    failure = _dispatch_skill_script(
        "maya-rigging",
        "export_rig_state",
        MagicMock(),
        normalization_tolerance=0.0,
    )

    assert success["success"] is True, success
    assert failure["success"] is False, failure
    validator.validate(success)
    validator.validate(failure)


def test_skin_weight_get_set_get_roundtrip_accepts_total_weight_evidence():
    cmds = MagicMock()
    cmds.objExists.return_value = True
    cmds.listHistory.return_value = ["bodySkin"]
    cmds.ls.return_value = ["bodySkin"]
    cmds.skinCluster.return_value = ["root_jnt", "tip_jnt"]
    cmds.polyEvaluate.return_value = 1
    cmds.undoInfo.return_value = True
    state = [0.75, 0.25]

    def _skin_percent(_cluster, _component, **kwargs):
        if kwargs.get("query") and kwargs.get("value"):
            return list(state)
        if "transformValue" in kwargs:
            requested = dict(kwargs["transformValue"])
            state[:] = [requested.get("root_jnt", 0.0), requested.get("tip_jnt", 0.0)]
        return None

    cmds.skinPercent.side_effect = _skin_percent
    first = _dispatch_skill_script(
        "maya-rigging",
        "get_skin_weights",
        cmds,
        mesh="body_geo",
        vertices=[0],
    )
    written = _dispatch_skill_script(
        "maya-rigging",
        "set_skin_weights",
        cmds,
        mesh="body_geo",
        vertices=first["context"]["vertices"],
    )
    second = _dispatch_skill_script(
        "maya-rigging",
        "get_skin_weights",
        cmds,
        mesh="body_geo",
        vertices=[0],
    )

    assert first["success"] is True, first
    assert written["success"] is True, written
    assert second["success"] is True, second
    assert second["context"]["vertices"] == first["context"]["vertices"]


def test_typed_animation_and_rigging_tools_declare_complete_execution_contracts():
    declarations = (
        ("maya-animation", "set_keyframes", False, True),
        ("maya-animation", "get_anim_curves", True, False),
        ("maya-rigging", "get_skin_weights", True, False),
        ("maya-rigging", "set_skin_weights", False, True),
        ("maya-rigging", "export_rig_state", True, False),
    )
    for skill_name, tool_name, read_only, destructive in declarations:
        spec = _tool(skill_name, tool_name)
        assert spec["execution"] == "async"
        assert spec["affinity"] == "main"
        assert spec["timeout_hint_secs"] > 0
        assert spec["annotations"]["read_only_hint"] is read_only
        assert spec["annotations"]["destructive_hint"] is destructive
        assert spec["annotations"]["open_world_hint"] is False


def test_set_keyframes_batches_multiple_objects_and_reads_back_values():
    spec = _tool("maya-animation", "set_keyframes")
    assert spec["affinity"] == "main"
    assert spec["input_schema"]["properties"]["objects"]["maxItems"] == 32
    assert spec["input_schema"]["properties"]["keys"]["maxItems"] == 512

    cmds = MagicMock()
    cmds.objExists.return_value = True
    cmds.currentUnit.return_value = "film"

    def _keyframe(_target, **kwargs):
        if kwargs.get("name"):
            return ["{}_rotateY".format(_target.split(".")[0])]
        if kwargs.get("keyframeCount"):
            return 2
        if kwargs.get("query") and kwargs.get("timeChange"):
            return [1.0, 24.0]
        if kwargs.get("query") and kwargs.get("valueChange"):
            return [0.0, 360.0]
        return []

    cmds.keyframe.side_effect = _keyframe
    cmds.keyTangent.side_effect = _static_tangent_state(2)
    cmds.getAttr.return_value = 0

    result = load_and_call(
        "maya-animation/scripts/set_keyframes.py",
        cmds,
        objects=["rotorA", "rotorB"],
        attribute="rotateY",
        keys=[
            {"time": 1.0, "value": 0.0, "in_tangent": "linear", "out_tangent": "linear"},
            {"time": 24.0, "value": 360.0, "in_tangent": "linear", "out_tangent": "linear"},
        ],
    )

    assert result["success"] is True, result
    assert result["context"]["schema"] == "dcc-mcp/anim-curves@1"
    assert result["context"]["fps"] == 24.0
    assert [curve["target"] for curve in result["context"]["curves"]] == [
        "rotorA.rotateY",
        "rotorB.rotateY",
    ]
    assert all(curve["key_count"] == 2 for curve in result["context"]["curves"])
    assert all(curve["pre_infinity"] == "constant" for curve in result["context"]["curves"])
    assert all(curve["post_infinity"] == "constant" for curve in result["context"]["curves"])
    assert cmds.setKeyframe.call_count == 4


def test_set_keyframes_fails_closed_when_native_readback_differs():
    cmds = MagicMock()
    cmds.objExists.return_value = True
    cmds.currentUnit.return_value = "film"
    cmds.undoInfo.return_value = True

    def _keyframe(_target, **kwargs):
        if kwargs.get("name"):
            return ["rotorA_rotateY"]
        if kwargs.get("keyframeCount"):
            return 1
        if kwargs.get("timeChange"):
            return [1.0]
        if kwargs.get("valueChange"):
            return [2.0]
        return []

    cmds.keyframe.side_effect = _keyframe
    cmds.keyTangent.side_effect = _static_tangent_state(1)
    cmds.getAttr.return_value = 0

    result = load_and_call(
        "maya-animation/scripts/set_keyframes.py",
        cmds,
        objects=["rotorA"],
        attribute="rotateY",
        keys=[{"time": 1.0, "value": 1.0}],
    )

    assert result["success"] is False, result
    assert "readback" in str(result).lower()


def test_set_keyframes_fails_closed_on_non_finite_native_readback():
    cmds = MagicMock()
    cmds.objExists.return_value = True
    cmds.currentUnit.return_value = "film"

    def _keyframe(_target, **kwargs):
        if kwargs.get("name"):
            return ["rotorA_rotateY"]
        if kwargs.get("keyframeCount"):
            return 1
        if kwargs.get("timeChange"):
            return [1.0]
        if kwargs.get("valueChange"):
            return [float("nan")]
        return []

    cmds.keyframe.side_effect = _keyframe
    cmds.keyTangent.side_effect = _static_tangent_state(1)
    cmds.getAttr.return_value = 0

    result = load_and_call(
        "maya-animation/scripts/set_keyframes.py",
        cmds,
        objects=["rotorA"],
        attribute="rotateY",
        keys=[{"time": 1.0, "value": 1.0}],
    )

    assert result["success"] is False, result
    assert "non-finite" in str(result)


def test_get_anim_curves_returns_values_tangents_and_infinity():
    spec = _tool("maya-animation", "get_anim_curves")
    assert spec["annotations"]["read_only_hint"] is True
    assert spec["input_schema"]["properties"]["targets"]["maxItems"] == 128

    cmds = MagicMock()
    cmds.objExists.return_value = True
    cmds.currentUnit.return_value = "film"

    def _keyframe(_target, **kwargs):
        if kwargs.get("name"):
            return ["rotorA_rotateY"]
        if kwargs.get("keyframeCount"):
            return 2
        if kwargs.get("timeChange"):
            return [1.0, 24.0]
        if kwargs.get("valueChange"):
            return [0.0, 360.0]
        return []

    def _key_tangent(_target, **kwargs):
        if kwargs.get("inTangentType"):
            return ["linear", "linear"]
        if kwargs.get("outTangentType"):
            return ["linear", "linear"]
        return []

    cmds.keyframe.side_effect = _keyframe
    cmds.keyTangent.side_effect = _key_tangent
    cmds.getAttr.side_effect = lambda plug: 0 if plug.endswith(".preInfinity") else 3

    result = load_and_call(
        "maya-animation/scripts/get_anim_curves.py",
        cmds,
        targets=["rotorA.rotateY"],
    )

    assert result["success"] is True, result
    assert result["context"]["schema"] == "dcc-mcp/anim-curves@1"
    assert result["context"]["fps"] == 24.0
    assert result["context"]["curves"] == [
        {
            "target": "rotorA.rotateY",
            "keys": [
                {"t": 1.0, "v": 0.0, "in": "linear", "out": "linear"},
                {"t": 24.0, "v": 360.0, "in": "linear", "out": "linear"},
            ],
            "pre_infinity": "constant",
            "post_infinity": "cycle",
            "key_count": 2,
        }
    ]


def test_get_anim_curves_fails_closed_on_misaligned_native_arrays():
    cmds = MagicMock()
    cmds.objExists.return_value = True
    cmds.currentUnit.return_value = "film"

    def _keyframe(_target, **kwargs):
        if kwargs.get("name"):
            return ["rotorA_rotateY"]
        if kwargs.get("keyframeCount"):
            return 2
        if kwargs.get("timeChange"):
            return [1.0, 24.0]
        if kwargs.get("valueChange"):
            return [0.0]
        return []

    cmds.keyframe.side_effect = _keyframe
    cmds.keyTangent.return_value = ["linear", "linear"]
    cmds.getAttr.return_value = 0

    result = load_and_call(
        "maya-animation/scripts/get_anim_curves.py",
        cmds,
        targets=["rotorA.rotateY"],
    )

    assert result["success"] is False, result
    assert "misaligned" in result["message"].lower() or "misaligned" in str(result).lower()


def test_get_anim_curves_fails_closed_on_non_finite_native_values():
    cmds = MagicMock()
    cmds.objExists.return_value = True
    cmds.currentUnit.return_value = "film"

    def _keyframe(_target, **kwargs):
        if kwargs.get("name"):
            return ["rotorA_rotateY"]
        if kwargs.get("keyframeCount"):
            return 1
        if kwargs.get("timeChange"):
            return [1.0]
        if kwargs.get("valueChange"):
            return [float("nan")]
        return []

    cmds.keyframe.side_effect = _keyframe
    cmds.keyTangent.return_value = ["linear"]
    cmds.getAttr.return_value = 0

    result = load_and_call(
        "maya-animation/scripts/get_anim_curves.py",
        cmds,
        targets=["rotorA.rotateY"],
    )

    assert result["success"] is False, result
    assert "non-finite" in str(result)


def test_get_skin_weights_returns_per_vertex_normalization_evidence():
    spec = _tool("maya-rigging", "get_skin_weights")
    assert spec["annotations"]["read_only_hint"] is True
    assert spec["input_schema"]["properties"]["vertices"]["maxItems"] == 4096

    cmds = MagicMock()
    cmds.objExists.return_value = True
    cmds.nodeType.return_value = "transform"
    cmds.listHistory.return_value = ["bodySkin"]
    cmds.ls.return_value = ["bodySkin"]
    cmds.polyEvaluate.return_value = 2

    def _skin_cluster(_node, **kwargs):
        if kwargs.get("query") and kwargs.get("influence"):
            return ["root_jnt", "tip_jnt"]
        return []

    def _skin_percent(_cluster, component, **kwargs):
        if kwargs.get("query") and kwargs.get("value"):
            return [0.75, 0.25] if component.endswith("[0]") else [0.2, 0.8]
        return None

    cmds.skinCluster.side_effect = _skin_cluster
    cmds.skinPercent.side_effect = _skin_percent

    result = load_and_call(
        "maya-rigging/scripts/get_skin_weights.py",
        cmds,
        mesh="body_geo",
    )

    assert result["success"] is True, result
    assert result["context"]["schema"] == "dcc-mcp/skin-weights@1"
    assert result["context"]["skin_cluster"] == "bodySkin"
    assert result["context"]["vertex_count"] == 2
    assert result["context"]["unnormalized_vertices"] == 0
    assert result["context"]["vertices"][0] == {
        "vertex": 0,
        "weights": [
            {"influence": "root_jnt", "weight": 0.75},
            {"influence": "tip_jnt", "weight": 0.25},
        ],
        "total_weight": 1.0,
    }


def test_get_skin_weights_rejects_oversized_weight_matrix_before_native_reads():
    cmds = MagicMock()
    cmds.objExists.return_value = True
    cmds.listHistory.return_value = ["bodySkin"]
    cmds.ls.return_value = ["bodySkin"]
    cmds.polyEvaluate.return_value = 300
    cmds.skinCluster.return_value = ["joint_{}".format(index) for index in range(256)]

    result = load_and_call(
        "maya-rigging/scripts/get_skin_weights.py",
        cmds,
        mesh="body_geo",
    )

    assert result["success"] is False, result
    assert "weight-value limit" in str(result)
    cmds.skinPercent.assert_not_called()


def test_set_skin_weights_replaces_rows_and_verifies_native_readback():
    spec = _tool("maya-rigging", "set_skin_weights")
    assert spec["affinity"] == "main"
    assert spec["input_schema"]["properties"]["vertices"]["maxItems"] == 4096

    cmds = MagicMock()
    cmds.objExists.return_value = True
    cmds.nodeType.return_value = "transform"
    cmds.listHistory.return_value = ["bodySkin"]
    cmds.ls.return_value = ["bodySkin"]
    cmds.polyEvaluate.return_value = 2
    cmds.skinCluster.return_value = ["root_jnt", "tip_jnt"]
    written = {
        "body_geo.vtx[0]": {"root_jnt": 1.0, "tip_jnt": 0.0},
        "body_geo.vtx[1]": {"root_jnt": 0.0, "tip_jnt": 1.0},
    }

    def _skin_percent(_cluster, component, **kwargs):
        if "transformValue" in kwargs:
            written[component] = dict(kwargs["transformValue"])
            return None
        if kwargs.get("query") and kwargs.get("value"):
            row = written[component]
            return [row["root_jnt"], row["tip_jnt"]]
        return None

    cmds.skinPercent.side_effect = _skin_percent

    result = load_and_call(
        "maya-rigging/scripts/set_skin_weights.py",
        cmds,
        mesh="body_geo",
        vertices=[
            {
                "vertex": 0,
                "weights": [
                    {"influence": "root_jnt", "weight": 0.75},
                    {"influence": "tip_jnt", "weight": 0.25},
                ],
            },
            {
                "vertex": 1,
                "weights": [
                    {"influence": "root_jnt", "weight": 0.2},
                    {"influence": "tip_jnt", "weight": 0.8},
                ],
            },
        ],
    )

    assert result["success"] is True, result
    assert result["context"]["schema"] == "dcc-mcp/skin-weights@1"
    assert result["context"]["verified_vertex_count"] == 2
    assert result["context"]["unnormalized_vertices"] == 0
    assert cmds.skinPercent.call_count == 6
    first_write = cmds.skinPercent.call_args_list[2]
    assert first_write[1]["normalize"] is True
    assert first_write[1]["zeroRemainingInfluences"] is True


def test_set_skin_weights_rejects_untyped_values_before_mutation():
    cmds = MagicMock()
    cmds.objExists.return_value = True
    cmds.listHistory.return_value = ["bodySkin"]
    cmds.ls.return_value = ["bodySkin"]
    cmds.polyEvaluate.return_value = 2
    cmds.skinCluster.return_value = ["root_jnt", "tip_jnt"]

    result = load_and_call(
        "maya-rigging/scripts/set_skin_weights.py",
        cmds,
        mesh="body_geo",
        vertices=[
            {
                "vertex": 0,
                "weights": [
                    {"influence": "root_jnt", "weight": "0.5"},
                    {"influence": "tip_jnt", "weight": 0.5},
                ],
            }
        ],
    )

    assert result["success"] is False, result
    assert "numbers" in str(result)
    cmds.skinPercent.assert_not_called()


def test_set_skin_weights_fails_closed_when_native_readback_differs():
    cmds = MagicMock()
    cmds.objExists.return_value = True
    cmds.listHistory.return_value = ["bodySkin"]
    cmds.ls.return_value = ["bodySkin"]
    cmds.polyEvaluate.return_value = 1
    cmds.skinCluster.return_value = ["root_jnt", "tip_jnt"]
    wire_named_undo_queue(cmds)
    state = [1.0, 0.0]

    def _skin_percent(_cluster, _component, **kwargs):
        if "transformValue" in kwargs:
            state[:] = [0.5, 0.5]
            return None
        if kwargs.get("query") and kwargs.get("value"):
            return list(state)
        return None

    cmds.skinPercent.side_effect = _skin_percent
    cmds.undo.side_effect = lambda: state.__setitem__(slice(None), [1.0, 0.0])

    result = load_and_call(
        "maya-rigging/scripts/set_skin_weights.py",
        cmds,
        mesh="body_geo",
        vertices=[
            {
                "vertex": 0,
                "weights": [
                    {"influence": "root_jnt", "weight": 0.75},
                    {"influence": "tip_jnt", "weight": 0.25},
                ],
            }
        ],
    )

    assert result["success"] is False, result
    assert "verification" in str(result).lower()
    assert result["context"]["rollback_verified"] is True


def test_export_rig_state_reports_hierarchy_constraints_controls_and_skin_health():
    spec = _tool("maya-rigging", "export_rig_state")
    assert spec["annotations"]["read_only_hint"] is True
    assert spec["input_schema"]["properties"]["joints"]["maxItems"] == 4096

    cmds = MagicMock()

    def _ls(*args, **kwargs):
        if args and kwargs.get("long"):
            return {
                "root_jnt": ["|rig|root_jnt"],
                "tip_jnt": ["|rig|root_jnt|tip_jnt"],
            }.get(args[0], [])
        node_type = kwargs.get("type")
        return {
            "joint": ["|rig|root_jnt", "|rig|root_jnt|tip_jnt"],
            "skinCluster": ["bodySkin"],
            "parentConstraint": ["hand_parentConstraint"],
            "pointConstraint": [],
            "orientConstraint": [],
            "scaleConstraint": [],
            "aimConstraint": [],
            "poleVectorConstraint": [],
            "nurbsCurve": ["hand_ctrlShape"],
        }.get(node_type, [])

    def _relatives(node, **kwargs):
        if kwargs.get("parent") and kwargs.get("type") == "joint":
            return ["|rig|root_jnt"] if node == "|rig|root_jnt|tip_jnt" else []
        if kwargs.get("parent") and node == "hand_ctrlShape":
            return ["hand_ctrl"]
        if kwargs.get("shapes") and node == "hand_ctrl":
            return ["hand_ctrlShape"]
        return []

    def _skin_cluster(_node, **kwargs):
        if kwargs.get("influence"):
            return ["root_jnt", "tip_jnt"]
        if kwargs.get("geometry"):
            return ["body_geo"]
        return []

    cmds.ls.side_effect = _ls
    cmds.listRelatives.side_effect = _relatives
    cmds.skinCluster.side_effect = _skin_cluster
    cmds.parentConstraint.return_value = ["root_jnt"]
    cmds.polyEvaluate.return_value = 2
    cmds.skinPercent.side_effect = lambda _cluster, component, **_kwargs: (
        [0.75, 0.25] if component.endswith("[0]") else [0.2, 0.8]
    )

    result = load_and_call(
        "maya-rigging/scripts/export_rig_state.py",
        cmds,
    )

    assert result["success"] is True, result
    state = result["context"]
    assert state["schema"] == "dcc-mcp/rig-state@1"
    assert state["joints"]["count"] == 2
    assert state["joints"]["nodes"][1]["parent"] == "|rig|root_jnt"
    assert state["constraints"]["nodes"][0]["targets"] == ["|rig|root_jnt"]
    assert state["controls"]["nodes"] == [{"name": "hand_ctrl", "shapes": ["hand_ctrlShape"]}]
    assert state["skins"][0]["unnormalized_vertices"] == 0


@pytest.mark.parametrize(
    "native_value, expected",
    [
        (0, "constant"),
        (1, "linear"),
        (3, "cycle"),
        (4, "cycle_relative"),
        (5, "oscillate"),
    ],
)
def test_curve_infinity_readback_matches_maya_native_enum(native_value, expected):
    reader = load_skill_script("maya-animation", "get_anim_curves")
    writer = load_skill_script("maya-animation", "set_keyframes")
    cmds = MagicMock()
    cmds.getAttr.return_value = native_value
    assert reader._infinity_name(native_value) == expected
    assert writer._read_infinity(cmds, "curve1", "postInfinity") == expected


def test_curve_infinity_readback_rejects_unused_native_enum():
    reader = load_skill_script("maya-animation", "get_anim_curves")
    writer = load_skill_script("maya-animation", "set_keyframes")
    cmds = MagicMock()
    cmds.getAttr.return_value = 2
    with pytest.raises(ValueError, match="unknown infinity"):
        reader._infinity_name(2)
    with pytest.raises(RuntimeError, match="unknown postInfinity"):
        writer._read_infinity(cmds, "curve1", "postInfinity")


def test_create_joint_chain_builds_oriented_hierarchy_and_validates_schema():
    schema = _tool("maya-rigging", "create_joint_chain")["output_schema"]
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema)

    cmds = MagicMock()
    existing = {"|rig"}
    created_calls = []
    cmds.objExists.side_effect = lambda node: node in existing

    def _joint(*args, **kwargs):
        if kwargs.get("edit"):
            return args[0]
        name = kwargs["name"]
        long_name = "|rig|{}".format(name)
        existing.add(long_name)
        created_calls.append((name, kwargs["position"]))
        return name

    cmds.joint.side_effect = _joint
    cmds.ls.side_effect = lambda node, **_kwargs: ["|rig|{}".format(node)]

    result = _dispatch_skill_script(
        "maya-rigging",
        "create_joint_chain",
        cmds,
        positions=[[0, 0, 0], [0, 5, 0], [0, 10, 0]],
        name_prefix="spine",
        orient_joint="xyz",
        secondary_axis_orient="yup",
        parent="|rig",
        radius=0.5,
    )

    assert result["success"] is True, result
    validator.validate(result["context"])
    assert result["context"]["joints"] == ["|rig|spine_1", "|rig|spine_2", "|rig|spine_3"]
    assert result["context"]["root_joint"] == "|rig|spine_1"
    assert result["context"]["end_joint"] == "|rig|spine_3"
    assert result["context"]["count"] == 3
    cmds.select.assert_called_once_with("|rig", replace=True)
    cmds.joint.assert_any_call(
        "|rig|spine_1",
        edit=True,
        orientJoint="xyz",
        secondaryAxisOrient="yup",
        children=True,
        zeroScaleOrient=True,
    )
    cmds.setAttr.assert_any_call("|rig|spine_1.radius", 0.5)


def test_create_joint_chain_rejects_invalid_positions_before_mutation():
    cmds = MagicMock()
    result = load_and_call(
        "maya-rigging/scripts/create_joint_chain.py",
        cmds,
        "main",
        positions=[[0, 0, 0]],
    )
    assert result["success"] is False
    cmds.joint.assert_not_called()


def test_create_joint_chain_rolls_back_partial_joints_on_failure():
    cmds = MagicMock()
    existing = set()
    cmds.objExists.side_effect = lambda node: node in existing

    def _joint(*args, **kwargs):
        if kwargs.get("edit"):
            raise RuntimeError("orient failed")
        name = kwargs["name"]
        long_name = "|{}".format(name)
        existing.add(long_name)
        return name

    cmds.joint.side_effect = _joint
    cmds.ls.side_effect = lambda node, **_kwargs: ["|{}".format(node)]
    cmds.delete.side_effect = lambda node: existing.discard(node)

    result = load_and_call(
        "maya-rigging/scripts/create_joint_chain.py",
        cmds,
        "main",
        positions=[[0, 0, 0], [1, 0, 0]],
        name_prefix="arm",
    )

    assert result["success"] is False
    assert existing == set()


def test_animation_bake_tools_declare_async_with_timeout_hint():
    for tool_name in ("bake_constraints", "bake_simulation"):
        tool = _tool("maya-animation", tool_name)
        assert tool["execution"] == "async"
        assert tool["affinity"] == "main"
        assert tool["timeout_hint_secs"] >= 60

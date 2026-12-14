"""Host-free tests for the bounded read-only maya_scene__get_scene_context tool."""

from __future__ import annotations

import json
from unittest.mock import MagicMock

import yaml
from conftest import load_and_call

SCRIPT = "maya-scene/scripts/get_scene_context.py"


def _cmds(selection=None, transforms=None, head_quirk=False):
    cmds = MagicMock()
    selection = selection or []
    transforms = transforms or ["|pCube1", "|group1|pCube2"]

    def _ls(*args, **kwargs):
        if kwargs.get("selection"):
            return list(selection)
        if kwargs.get("uuid"):
            return ["bf4503b2-5ec9-4c03-99c0-47b36e327cf7"]
        if kwargs.get("objectsOnly"):
            requested = args[0] if args else ""
            return [requested] if requested in {"|pCube1", "|group1|pCube2"} else []
        if kwargs.get("type") == "transform" and kwargs.get("long"):
            if head_quirk and "head" in kwargs:
                return []  # Maya 2025 mayapy quirk: head + type + long returns []
            return list(transforms)
        if kwargs.get("type") == "mesh":
            return ["pCubeShape1", "pCubeShape2"]
        if kwargs.get("long"):
            return [args[0]] if args else []
        return []

    def _attribute_query(attribute, **kwargs):
        if any(k in kwargs for k in ("type", "locked")):
            raise AssertionError("Use getAttr for value types and lock flags")
        if kwargs.get("exists") or kwargs.get("minExists") or kwargs.get("maxExists"):
            return True
        if kwargs.get("multi"):
            return False
        if kwargs.get("minimum"):
            return [0.0]
        if kwargs.get("maximum"):
            return [10.0]
        return None

    def _list_connections(plug, **kwargs):
        if kwargs.get("source") and not kwargs.get("destination"):
            return [plug, "|driver1.tx"]
        if kwargs.get("destination") and not kwargs.get("source"):
            return [plug, "|driven1.ty"]
        return []

    cmds.ls.side_effect = _ls
    cmds.file.side_effect = lambda **kwargs: "C:/show/hero.ma" if kwargs.get("sceneName") else False
    cmds.upAxis.return_value = "y"
    cmds.currentUnit.return_value = "cm"
    cmds.currentTime.return_value = 12.0
    cmds.objectType.return_value = "transform"
    cmds.listRelatives.side_effect = lambda node, **kwargs: ["|group1"] if kwargs.get("parent") else []
    cmds.listAttr.side_effect = lambda node, **kwargs: (
        ["width", "notes"] if kwargs.get("userDefined") else ["visibility"]
    )
    cmds.attributeQuery.side_effect = _attribute_query

    def _get(plug, **kwargs):
        if kwargs.get("type"):
            return "double" if plug.endswith(".width") else "string"
        if kwargs.get("lock"):
            return True
        if kwargs.get("keyable"):
            return False
        if plug.endswith(".notes"):
            raise AssertionError("Must not read non-numeric contents")
        return 3.5 if plug.endswith(".width") else True

    cmds.getAttr.side_effect = _get
    cmds.exactWorldBoundingBox.return_value = [0.0, 0.0, 0.0, 2.0, 3.0, 4.0]
    cmds.listConnections.side_effect = _list_connections
    return cmds


def test_get_scene_context_returns_bounded_read_only_evidence():
    cmds = _cmds(selection=["|pCube1"])

    result = load_and_call(SCRIPT, cmds, "main", node_name="|pCube1", attribute="width", max_nodes=1)
    context = result["context"]

    assert result["success"] is True, result
    assert context["scene"]["file_basename"] == "hero.ma"
    assert context["scene"]["linear_unit"] == "cm"
    assert context["scene"]["frame"] == 12.0
    assert context["selection"]["nodes"] == ["|pCube1"]
    assert context["outline"]["nodes"][0]["node"] == "|pCube1"
    assert context["outline"]["truncated"] is True
    assert context["outline"]["omitted"] == 1
    assert context["target"]["bounds"]["size"] == [2.0, 3.0, 4.0]
    assert context["target"]["attribute"] == {"type": "double", "value": 3.5}
    assert context["target"]["attribute_connections"]["upstream"]["plugs"][0]["connected_plug"] == "|driver1.tx"
    assert [item["name"] for item in context["target"]["user_defined_attributes"]] == ["width", "notes"]
    assert context["mesh_count"] == 2
    assert "attribute_enum_label" not in context["unavailable"]
    cmds.select.assert_not_called()
    cmds.currentTime.assert_called_once_with(query=True)
    cmds.viewFit.assert_not_called()
    json.dumps(result, allow_nan=False)


def test_get_scene_context_uses_single_selection_without_node_name():
    cmds = _cmds(selection=["|pCube1"])

    result = load_and_call(SCRIPT, cmds, "main")

    assert result["success"] is True, result
    assert result["context"]["target"]["node"] == "|pCube1"


def test_get_scene_context_marks_ambiguous_selection_unavailable():
    cmds = _cmds(selection=["|pCube1", "|group1|pCube2"])

    result = load_and_call(SCRIPT, cmds, "main")

    assert result["success"] is True, result
    assert result["context"]["target"] is None
    assert "selection_target_ambiguous" in result["context"]["unavailable"]


def test_get_scene_context_returns_no_target_for_empty_selection():
    cmds = _cmds(selection=[])

    result = load_and_call(SCRIPT, cmds, "main")

    assert result["success"] is True, result
    assert result["context"]["target"] is None
    assert result["context"]["unavailable"] == []


def test_get_scene_context_rejects_unsafe_names_and_attribute_without_node():
    cmds = _cmds()

    wildcard = load_and_call(SCRIPT, cmds, "main", node_name="pCube*")
    expression = load_and_call(SCRIPT, cmds, "main", node_name="|pCube1.tx")
    detached_attribute = load_and_call(SCRIPT, cmds, "main", attribute="width")

    assert wildcard["success"] is False
    assert expression["success"] is False
    assert detached_attribute["success"] is False
    # ``call.kwargs`` is Python 3.8+; use ``call[1]`` for Maya 2022 / py37 CI.
    assert not any("exact" in call[1] for call in cmds.ls.call_args_list)


def test_get_scene_context_rejects_out_of_range_max_nodes():
    cmds = _cmds()

    result = load_and_call(SCRIPT, cmds, "main", max_nodes=81)

    assert result["success"] is False
    assert "max_nodes" in result["message"]
    cmds.ls.assert_not_called()


def test_get_scene_context_registration_is_core_read_only():
    root = __file__.rsplit("tests", 1)[0]
    skill = root + "src/dcc_mcp_maya/skills/maya-scene"
    with open(skill + "/tools.yaml", encoding="utf-8") as fh:
        tools = yaml.safe_load(fh)["tools"]
    with open(skill + "/groups.yaml", encoding="utf-8") as fh:
        groups = yaml.safe_load(fh)["groups"]

    tool = next(item for item in tools if item["name"] == "get_scene_context")
    core = next(group for group in groups if group["name"] == "core")

    assert tool["execution"] == "sync"
    assert tool["affinity"] == "main"
    assert tool["group"] == "core"
    assert tool["annotations"]["read_only_hint"] is True
    assert tool["input_schema"]["properties"]["max_nodes"]["default"] == 40
    assert tool["input_schema"]["properties"]["max_nodes"]["maximum"] == 80
    assert "get_scene_context" in core["tools"]


def test_field_on_a_single_selected_object_uses_real_maya_flag_shapes():
    cmds = _cmds(selection=["|pCube1"])
    answer = load_and_call(SCRIPT, cmds, "main", attribute="width")
    assert answer["success"]
    target = answer["context"]["target"]
    assert target["attribute_name"] == "width"
    assert target["node_uuid"] == "bf4503b2-5ec9-4c03-99c0-47b36e327cf7"
    assert target["user_defined_attributes"][0]["locked"] is True
    assert target["user_defined_attributes"][0]["keyable"] is False
    assert target["attribute_connections"]["downstream"]["plugs"][0]["connected_plug"] == "|driven1.ty"
    # ``call.kwargs`` is Python 3.8+; use ``call[1]`` for Maya 2022 / py37 CI.
    assert not any("exact" in call[1] for call in cmds.ls.call_args_list)
    # The outline enumeration must not rely on ``head`` (Maya 2025 mayapy quirk).
    outline_calls = [
        call for call in cmds.ls.call_args_list if call[1].get("type") == "transform" and call[1].get("long")
    ]
    assert outline_calls
    assert all("head" not in call[1] for call in outline_calls)


def test_string_values_never_enter_context_and_ambiguous_attributes_fail():
    cmds = _cmds(selection=["|pCube1"])
    answer = load_and_call(SCRIPT, cmds, "main", attribute="notes")
    assert answer["success"]
    assert "attribute" not in answer["context"]["target"]
    assert "attribute_value_type" in answer["context"]["unavailable"]
    other = _cmds(selection=["|pCube1", "|group1|pCube2"])
    assert not load_and_call(SCRIPT, other, "main", attribute="width")["success"]


def test_numeric_values_are_finite_and_limited_to_supported_components():
    from dcc_mcp_maya._scene_context_values import scalar_or_vector

    for kind, value, accepted in [
        ("double", float("nan"), None),
        ("longArray", [1, 2, 3, 4], None),
        ("double3", [(1, 2, 3)], [1, 2, 3]),
        ("float", 34.25, 34.25),
    ]:
        cmds = _cmds()
        cmds.getAttr.side_effect = lambda plug, _kind=kind, _value=value, **opts: _kind if opts.get("type") else _value
        result, _ = scalar_or_vector(cmds, "|pCube1", "width")
        assert (result and result["value"]) == accepted


def test_attribute_definitions_flags_truncation_only_when_count_exceeds_limit():
    from dcc_mcp_maya._scene_context_values import attribute_definitions

    cmds = MagicMock()
    cmds.listAttr.return_value = ["good", "broken"]

    def _get_attr(plug, **kwargs):
        if "broken" in plug:
            raise RuntimeError("read failed")
        return "double"

    cmds.getAttr.side_effect = _get_attr

    definitions, unavailable, omitted = attribute_definitions(cmds, "|pCube1", limit=32)

    assert [item["name"] for item in definitions] == ["good"]
    assert omitted == 1
    assert "attribute_definition" in unavailable
    assert "attribute_definitions_truncated" not in unavailable


def test_attribute_definitions_flags_truncation_when_count_exceeds_limit():
    from dcc_mcp_maya._scene_context_values import attribute_definitions

    cmds = MagicMock()
    cmds.listAttr.return_value = ["a", "b", "c"]
    cmds.getAttr.return_value = "double"

    definitions, unavailable, omitted = attribute_definitions(cmds, "|pCube1", limit=2)

    assert len(definitions) == 2
    assert omitted == 1
    assert "attribute_definitions_truncated" in unavailable


def test_modified_query_failure_is_unknown_not_clean():
    cmds = _cmds(selection=["|pCube1"])

    def _file(**kwargs):
        if kwargs.get("sceneName"):
            return "C:/show/hero.ma"
        if kwargs.get("modified"):
            raise RuntimeError("query failed")
        return False

    cmds.file.side_effect = _file

    answer = load_and_call(SCRIPT, cmds, "main")

    assert answer["success"]
    assert answer["context"]["scene"]["modified"] is None
    assert "scene_modified" in answer["context"]["unavailable"]


def test_modified_query_success_preserves_false_for_clean_scene():
    cmds = _cmds(selection=["|pCube1"])

    answer = load_and_call(SCRIPT, cmds, "main")

    assert answer["success"]
    assert answer["context"]["scene"]["modified"] is False
    assert "scene_modified" not in answer["context"]["unavailable"]


def test_outline_survives_maya2025_head_kwarg_quirk():
    """head + type + long returns [] on Maya 2025 mayapy; outline must still enumerate."""
    transforms = ["|persp", "|top", "|front", "|side", "|pCube1"]
    cmds = _cmds(selection=["|pCube1"], transforms=transforms, head_quirk=True)

    answer = load_and_call(SCRIPT, cmds, "main", node_name="|pCube1", max_nodes=2)

    assert answer["success"], answer
    outline = answer["context"]["outline"]
    assert [node["node"] for node in outline["nodes"]] == ["|persp", "|top"]
    assert outline["truncated"] is True
    assert outline["omitted"] == len(transforms) - 2
    assert "outline_unavailable" not in answer["context"]["unavailable"]
    # Enumeration is bounded in Python; no head kwarg reaches the outline query.
    for call in cmds.ls.call_args_list:
        if call[1].get("type") == "transform" and call[1].get("long"):
            assert "head" not in call[1]


def test_outline_unavailable_when_enumeration_fails():
    """A failing enumeration is reported as unavailable, never an empty complete scene."""
    cmds = _cmds(selection=["|pCube1"])

    def _ls(*args, **kwargs):
        if kwargs.get("type") == "transform" and kwargs.get("long"):
            raise RuntimeError("query failed")
        return _cmds_ls(cmds, *args, **kwargs)

    _cmds_ls = cmds.ls.side_effect
    cmds.ls.side_effect = _ls

    answer = load_and_call(SCRIPT, cmds, "main")

    assert answer["success"], answer
    outline = answer["context"]["outline"]
    assert outline["nodes"] == []
    assert outline["truncated"] is None
    assert outline["omitted"] is None
    assert "outline_unavailable" in answer["context"]["unavailable"]

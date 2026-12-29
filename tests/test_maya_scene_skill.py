"""Unit tests for the maya-scene skill."""

from __future__ import annotations

import json
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import MagicMock

import pytest
from conftest import SKILLS_ROOT, load_and_call

_SELECTION = "maya-scene/scripts/set_selection.py"


def _scene_node_summary_mock(cmds: MagicMock, long_name: str = "|shotCam", uuid: str = "uuid-shotCam") -> None:
    def _ls(*args, **kwargs):
        if kwargs.get("uuid"):
            return [uuid]
        if kwargs.get("long"):
            return [long_name]
        return [str(args[0])] if args else []

    def _get_attr(plug):
        if plug.endswith(".translate"):
            return [(1.0, 2.0, 3.0)]
        if plug.endswith(".rotate"):
            return [(0.0, 0.0, 0.0)]
        if plug.endswith(".scale"):
            return [(1.0, 1.0, 1.0)]
        if plug.endswith(".visibility"):
            return True
        return 35.0

    cmds.ls.side_effect = _ls
    cmds.objExists.return_value = True
    cmds.nodeType.side_effect = lambda node: "camera" if str(node).endswith("Shape") else "transform"
    cmds.objectType.return_value = "transform"
    cmds.getAttr.side_effect = _get_attr
    cmds.exactWorldBoundingBox.return_value = [-1.0, -1.0, -1.0, 1.0, 1.0, 1.0]
    cmds.file.return_value = "C:/show/scene.ma"


def test_save_scene_without_path_rejects_unnamed_scene_before_prompt():
    cmds = MagicMock()
    cmds.file.return_value = ""

    result = load_and_call("maya-scene/scripts/save_scene.py", cmds, "main")

    assert result["success"] is False
    assert "file_path" in result["message"]
    cmds.file.assert_called_once_with(query=True, sceneName=True)


def test_get_scene_info_includes_node_refs():
    cmds = MagicMock()

    def _ls(*args, **kwargs):
        if kwargs.get("type") == "transform" and kwargs.get("long"):
            return ["|pCube1"]
        if kwargs.get("uuid"):
            return ["uuid-pCube1"]
        if kwargs.get("long"):
            return [str(args[0])]
        return [str(args[0])] if args else []

    def _get_attr(attr):
        if attr.endswith(".translate"):
            return [(1.0, 2.0, 3.0)]
        if attr.endswith(".rotate"):
            return [(0.0, 0.0, 0.0)]
        if attr.endswith(".scale"):
            return [(1.0, 1.0, 1.0)]
        if attr.endswith(".visibility"):
            return True
        return [(0.0, 0.0, 0.0)]

    cmds.ls.side_effect = _ls
    cmds.nodeType.return_value = "transform"
    cmds.objectType.return_value = "transform"
    cmds.objExists.return_value = True
    cmds.file.return_value = "C:/show/scene.ma"
    cmds.getAttr.side_effect = _get_attr
    cmds.listRelatives.return_value = []

    result = load_and_call("maya-scene/scripts/get_scene_info.py", cmds, "main")

    assert result["success"] is True
    node = result["context"]["nodes"][0]
    assert node["node_ref"]["uuid"] == "uuid-pCube1"
    assert node["node_ref"]["long_name"] == "|pCube1"
    assert node["node_ref"]["metadata"]["scene_path"] == "C:/show/scene.ma"


def test_get_scene_info_reads_scene_path_once_for_many_node_refs():
    cmds = MagicMock()

    def _ls(*args, **kwargs):
        if kwargs.get("type") == "transform" and kwargs.get("long"):
            return ["|pCube1", "|pCube2", "|pCube3"]
        if kwargs.get("uuid"):
            return ["uuid-" + str(args[0]).rsplit("|", 1)[-1]]
        if kwargs.get("long"):
            return [str(args[0])]
        return [str(args[0])] if args else []

    cmds.ls.side_effect = _ls
    cmds.nodeType.return_value = "transform"
    cmds.objectType.return_value = "transform"
    cmds.objExists.return_value = True
    cmds.file.return_value = "C:/show/scene.ma"
    cmds.getAttr.return_value = True
    cmds.listRelatives.return_value = []

    result = load_and_call("maya-scene/scripts/get_scene_info.py", cmds, "main", detail_mode="standard")

    assert result["success"] is True
    assert result["context"]["count"] == 3
    cmds.file.assert_called_once_with(query=True, sceneName=True)


def test_get_scene_info_lightweight_omits_node_refs_and_transforms():
    cmds = MagicMock()
    cmds.ls.return_value = ["|pCube1"]
    cmds.objectType.return_value = "transform"
    cmds.getAttr.return_value = True
    cmds.listRelatives.return_value = []

    result = load_and_call("maya-scene/scripts/get_scene_info.py", cmds, "main", detail_mode="lightweight")

    assert result["success"] is True
    node = result["context"]["nodes"][0]
    assert result["context"]["detail_mode"] == "lightweight"
    assert "node_ref" not in node
    assert "translate" not in node
    cmds.file.assert_not_called()


def test_get_scene_info_rejects_invalid_detail_mode():
    cmds = MagicMock()

    result = load_and_call("maya-scene/scripts/get_scene_info.py", cmds, "main", detail_mode="verbose")

    assert result["success"] is False
    assert "detail_mode" in result["message"]


def test_get_session_info_includes_renderer_and_mtoa_version():
    cmds = MagicMock()
    cmds.ls.return_value = ["persp", "pCube1"]
    cmds.about.side_effect = lambda **kwargs: "2022" if kwargs.get("version") else 20220501
    cmds.file.side_effect = lambda **kwargs: "C:/show/scene.ma" if kwargs.get("sceneName") else False
    cmds.currentUnit.return_value = "film"
    cmds.upAxis.return_value = "y"
    cmds.getAttr.return_value = "arnold"

    def _plugin_info(_plugin, **kwargs):
        if kwargs.get("loaded"):
            return True
        if kwargs.get("version"):
            return "5.0.0.3"
        return None

    cmds.pluginInfo.side_effect = _plugin_info

    result = load_and_call("maya-scene/scripts/get_session_info.py", cmds, "main")

    assert result["success"] is True, result
    assert result["context"]["current_renderer"] == "arnold"
    assert result["context"]["mtoa_loaded"] is True
    assert result["context"]["mtoa_version"] == "5.0.0.3"


def test_create_camera_sets_transform_shape_attrs_and_optional_aim():
    cmds = MagicMock()
    cmds.camera.return_value = ["camera1", "cameraShape1"]
    cmds.rename.return_value = "shotCam"
    cmds.listRelatives.side_effect = lambda node, **kwargs: ["shotCamShape"] if kwargs.get("shapes") else []
    cmds.spaceLocator.return_value = ["shotCam_look_at_tmp"]
    cmds.aimConstraint.return_value = ["aimConstraint1"]
    _scene_node_summary_mock(cmds)

    result = load_and_call(
        "maya-scene/scripts/create_camera.py",
        cmds,
        "main",
        name="shotCam",
        position=[1, 2, 3],
        look_at=[0, 1, 0],
        focal_length=50,
        renderable=True,
    )

    assert result["success"] is True, result
    assert result["context"]["camera"] == "shotCam"
    assert result["context"]["camera_shape"] == "shotCamShape"
    cmds.xform.assert_any_call("shotCam", worldSpace=True, translation=[1.0, 2.0, 3.0])
    cmds.aimConstraint.assert_called_once()
    cmds.setAttr.assert_any_call("shotCamShape.focalLength", 50.0)
    cmds.setAttr.assert_any_call("shotCamShape.renderable", True)


def test_set_camera_updates_transform_and_shape_attrs():
    cmds = MagicMock()
    cmds.listRelatives.side_effect = lambda node, **kwargs: ["shotCamShape"] if kwargs.get("shapes") else []
    _scene_node_summary_mock(cmds)

    result = load_and_call(
        "maya-scene/scripts/set_camera.py",
        cmds,
        "main",
        camera="shotCam",
        position=[4, 5, 6],
        rotation=[10, 20, 30],
        focal_length=70,
        orthographic=False,
    )

    assert result["success"] is True, result
    assert result["context"]["updates"]["focal_length"] == 70
    cmds.xform.assert_any_call("shotCam", worldSpace=True, translation=[4.0, 5.0, 6.0])
    cmds.xform.assert_any_call("shotCam", worldSpace=True, rotation=[10.0, 20.0, 30.0])
    cmds.setAttr.assert_any_call("shotCamShape.focalLength", 70)


def test_look_through_camera_uses_focused_panel_and_view_fit():
    cmds = MagicMock()
    cmds.objExists.return_value = True

    def _get_panel(*_args, **kwargs):
        if kwargs.get("withFocus"):
            return "modelPanel4"
        if kwargs.get("typeOf") == "modelPanel4":
            return "modelPanel"
        return None

    cmds.getPanel.side_effect = _get_panel
    cmds.modelPanel.return_value = "persp"

    result = load_and_call(
        "maya-scene/scripts/look_through_camera.py",
        cmds,
        "main",
        camera="shotCam",
        view_fit=True,
    )

    assert result["success"] is True, result
    cmds.lookThru.assert_called_once_with("modelPanel4", "shotCam")
    cmds.viewFit.assert_called_once_with("shotCam", allObjects=True, animate=False)
    assert result["context"]["previous_camera"] == "persp"


def test_select_by_type_clears_with_an_empty_selection_when_no_nodes_match():
    cmds = MagicMock()
    cmds.ls.return_value = []

    result = load_and_call("maya-scene/scripts/select_by_type.py", cmds, object_type="joint")

    assert result["success"] is True, result
    cmds.select.assert_called_once_with([], clear=True)


@pytest.fixture
def selection_cmds():
    cmds = MagicMock()
    cmds.file.return_value = "C:/show/shot.ma"
    cmds.namespace.return_value = False
    cmds.nodeType.return_value = "transform"
    return cmds


def test_set_selection_without_guard_keeps_legacy_multi_selection():
    cmds = MagicMock()
    objects = ["hero", "prop*"]
    result = load_and_call(_SELECTION, cmds, objects=objects)

    assert result["success"] is True
    assert result["context"]["selection"] == objects
    cmds.select.assert_called_once_with(objects, replace=True)
    cmds.file.assert_not_called()


def test_set_selection_guard_refuses_a_worker_before_any_maya_call():
    cmds = MagicMock()
    with ThreadPoolExecutor(max_workers=1) as worker:
        result = worker.submit(load_and_call, _SELECTION, cmds, objects=["hero"], expected_scene_file="/a.ma").result()
    assert result["success"] is False
    assert not cmds.mock_calls


@pytest.mark.parametrize(
    "current, expected",
    [
        ("C:/other/shot.ma", "C:/show/shot.ma"),
        ("", "C:/show/shot.ma"),
        ("shot.ma", "shot.ma"),
        ("C:/show/shot.ma", "C:shot.ma"),
        ("C:/show/shot.ma", None),
        ("C:/show/shot.ma", ""),
        ("C:/show/shot.ma", "C:/show/shot.ma\0"),
    ],
)
def test_set_selection_checks_the_absolute_scene_before_lookup(current, expected):
    cmds = MagicMock()
    cmds.file.return_value = current

    result = load_and_call(_SELECTION, cmds, objects=["hero"], expected_scene_file=expected)

    assert result["success"] is False
    assert result["error"] == "scene_mismatch"
    cmds.ls.assert_not_called()
    cmds.select.assert_not_called()


@pytest.mark.parametrize(
    "objects",
    [[], ["hero", "hero"], ["hero", "prop"], "hero", [None]]
    + [[name] for name in ("a*", "a?", "::a", "a.tx", "a.vtx[0]", "g|a", "|g||a", r"a\*", "a\n", "a;foo")],
)
def test_set_selection_rejects_non_literal_or_multiple_targets_before_lookup(selection_cmds, objects):
    result = load_and_call(_SELECTION, selection_cmds, objects=objects, expected_scene_file="C:/show/shot.ma")
    assert result["success"] is False
    selection_cmds.ls.assert_not_called()
    selection_cmds.select.assert_not_called()


@pytest.mark.parametrize(
    "name, matches, kind",
    [
        ("hero", [], "transform"),
        ("hero", ["|a|hero", "|b|hero"], "transform"),
        ("hero", ["|group|ns:hero"], "transform"),
        ("|a|hero", ["|b|hero"], "transform"),
        ("hero", ["|hero"], "mesh"),
        ("hero", ["|hero"], "objectSet"),
    ],
)
def test_set_selection_requires_one_matching_transform(selection_cmds, name, matches, kind):
    selection_cmds.ls.return_value = matches
    selection_cmds.nodeType.return_value = kind
    result = load_and_call(_SELECTION, selection_cmds, objects=[name], expected_scene_file="C:/show/shot.ma")
    assert result["success"] is False
    selection_cmds.select.assert_not_called()


def test_set_selection_stops_when_scene_changes_before_the_write(selection_cmds):
    cmds = selection_cmds
    cmds.file.side_effect = ["C:/show/shot.ma", "C:/other/shot.ma"]
    cmds.ls.side_effect = [["|hero"], [], ["|hero"]]
    result = load_and_call(_SELECTION, cmds, objects=["hero"], expected_scene_file="C:/show/shot.ma")
    assert result["success"] is False
    cmds.select.assert_not_called()


@pytest.mark.parametrize("name", ["rig:face:eye", "|group|rig:face:eye"])
def test_set_selection_returns_only_the_verified_transform_path(selection_cmds, name):
    cmds = selection_cmds
    target = "|group|rig:face:eye"
    cmds.ls.side_effect = [[target], ["|previous"], [target]]

    result = load_and_call(_SELECTION, cmds, objects=[name], expected_scene_file=r"c:\show\shot.ma")

    assert result["success"] is True, result
    assert result["context"]["selection"] == [target]
    assert result["context"]["scene_file"] == "C:/show/shot.ma"
    assert result["postcondition"]["verified"] is True
    assert cmds.ls.call_args_list[0][1]["allPaths"] is (not name.startswith("|"))
    cmds.select.assert_called_once_with([target], replace=True, noExpand=True)
    cmds.ls.assert_called_with(selection=True, long=True)


@pytest.mark.parametrize("readback", [["|other|hero"], ["|hero", "|extra"], [], RuntimeError("read failed")])
def test_set_selection_restores_the_previous_selection_on_failed_readback(selection_cmds, readback):
    cmds = selection_cmds
    cmds.file.return_value = "/shots/scene.ma"
    previous = ["|original.vtx[3]"]
    cmds.ls.side_effect = [["|hero"], previous, readback, previous]

    result = load_and_call(_SELECTION, cmds, objects=["hero"], expected_scene_file="/shots/scene.ma")

    assert result["success"] is False
    assert result["error"] == "selection_unverified"
    assert result["context"]["rollback_verified"] is True
    cmds.select.assert_called_with(previous, replace=True, noExpand=True)


def test_set_selection_never_restores_into_another_scene(selection_cmds):
    cmds = selection_cmds
    cmds.ls.side_effect = [["|hero"], ["|previous"], ["|hero"]]
    cmds.select.side_effect = lambda *args, **kwargs: setattr(cmds.file, "return_value", "C:/other/shot.ma")
    result = load_and_call(_SELECTION, cmds, objects=["hero"], expected_scene_file="C:/show/shot.ma")
    assert result["success"] is False
    assert result["context"]["rollback_attempted"] is False
    cmds.select.assert_called_once()


def test_set_selection_allows_long_resolved_path_for_short_name(selection_cmds):
    cmds = selection_cmds
    target = "|" + "|".join(f"grp_{i:02d}_ancestor" for i in range(42)) + "|hero"
    assert len(target) > 512
    cmds.ls.side_effect = [[target], ["|previous"], [target]]

    result = load_and_call(_SELECTION, cmds, objects=["hero"], expected_scene_file="C:/show/shot.ma")

    assert result["success"] is True, result
    assert result["context"]["selection"] == [target]
    cmds.select.assert_called_once_with([target], replace=True, noExpand=True)


def test_set_selection_still_rejects_overlong_caller_input(selection_cmds):
    overlong = "|" + "|".join(f"grp_{i:02d}_ancestor" for i in range(42)) + "|hero"
    assert len(overlong) > 512

    result = load_and_call(_SELECTION, selection_cmds, objects=[overlong], expected_scene_file="C:/show/shot.ma")

    assert result["success"] is False
    assert result["error"] == "invalid_selection"
    selection_cmds.ls.assert_not_called()
    selection_cmds.select.assert_not_called()


@pytest.mark.parametrize("bad_path", ["|grp|bad;name", "|grp||hero", "grp|hero", "|"])
def test_set_selection_rejects_invalid_resolved_dag_path(selection_cmds, bad_path):
    selection_cmds.ls.return_value = [bad_path]

    result = load_and_call(_SELECTION, selection_cmds, objects=["hero"], expected_scene_file="C:/show/shot.ma")

    assert result["success"] is False
    assert result["error"] == "target_not_unique"
    selection_cmds.select.assert_not_called()


def test_set_selection_advertises_an_optional_guard_in_core():
    from dcc_mcp_core import parse_skill_md

    meta = parse_skill_md(str(SKILLS_ROOT / "maya-scene"))
    tool = next(item for item in meta.tools if item.name == "set_selection")
    schema = json.loads(tool.input_schema)
    assert tool.execution == "sync" and tool.enforce_thread_affinity
    assert schema["required"] == ["objects"]
    assert schema["properties"]["expected_scene_file"]["type"] == "string"
    assert "expected_scene_file" in tool.description

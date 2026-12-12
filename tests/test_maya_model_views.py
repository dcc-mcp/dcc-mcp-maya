"""Host-free tests for bounded geometry-only model-view evidence."""

from __future__ import annotations

import base64
import struct
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import yaml
from conftest import load_and_call

SCRIPT = "maya-scene/scripts/get_model_views.py"


def _cmds(selection=None, up_axis="y"):
    cmds = MagicMock()

    def names(*args, **opts):
        assert "exact" not in opts
        if opts.get("selection"):
            return list(selection or [])
        if opts.get("uuid"):
            return ["b0300574-d27d-4bf4-b7ae-7aef58ec7d61"]
        return ["|hero_mesh"] if args else []

    cmds.ls.side_effect = names
    cmds.upAxis.return_value = up_axis
    cmds.currentTime.return_value = 1.0
    cmds.currentUnit.return_value = "cm"
    cmds.file.side_effect = lambda **opts: "D:/work/scene.ma" if opts.get("sceneName") else False
    cmds.about.return_value = True
    return cmds


def test_packed_mesh_is_bounded_little_endian_native_triangulation():
    from dcc_mcp_maya._model_views_geometry import _pack_mesh

    mesh = MagicMock(numVertices=3, numPolygons=1, numFaceVertices=3)
    mesh.getTriangles.return_value = ([1], [0, 1, 2])
    mesh.getPoints.return_value = [SimpleNamespace(x=x, y=y, z=1.0) for x, y in [(1, 2), (4, 6), (7, 4)]]
    packed = _pack_mesh(mesh, 123)
    assert packed["unit"] == "cm"
    assert struct.unpack("<9f", base64.b64decode(packed["positions"]))[:3] == (1, 2, 1)
    assert struct.unpack("<3I", base64.b64decode(packed["triangles"])) == (0, 1, 2)
    mesh.getTriangles.assert_called_once()
    mesh.getPoints.assert_called_once_with(123)


def test_large_mesh_and_bad_indices_do_not_create_misleading_geometry():
    import pytest

    from dcc_mcp_maya._model_views_geometry import MAX_VERTICES, _pack_mesh

    mesh = MagicMock(numVertices=MAX_VERTICES + 1, numPolygons=1, numFaceVertices=3)
    with pytest.raises(ValueError, match="size_limit"):
        _pack_mesh(mesh, 0)
    mesh.getTriangles.assert_not_called()
    mesh.numVertices = 3
    mesh.getTriangles.return_value = ([1], [0, 1, 9])
    mesh.getPoints.return_value = [SimpleNamespace(x=1, y=2, z=3)] * 3
    with pytest.raises(ValueError, match="topology"):
        _pack_mesh(mesh, 0)


def test_geometry_and_current_viewport_are_separate_opt_in_evidence():
    cmds = _cmds(selection=["|hero_mesh"], up_axis="z")
    with patch("dcc_mcp_maya._model_views_geometry.extract_mesh", return_value={"triangle_count": 7}):
        with patch(
            "dcc_mcp_maya._model_views_geometry.current_viewport", return_value={"kind": "current_viewport"}
        ) as capture:
            result = load_and_call(SCRIPT, cmds, "main")
            assert result["success"], result
            data = result["context"]
            assert data["node"] == "|hero_mesh" and data["schema"] == "dcc-mesh-evidence-v1"
            assert data["scene"]["up_axis"] == "z"
            assert data["mesh"] == {"triangle_count": 7}
            assert data["viewport"] is None and "viewport_not_requested" in data["unavailable"]
            capture.assert_not_called()
            result = load_and_call(SCRIPT, cmds, "main", include_viewport=True)
            assert result["context"]["viewport"]["kind"] == "current_viewport"
            capture.assert_called_once()
    for action in (cmds.select, cmds.viewFit, cmds.lookThru, cmds.setAttr, cmds.refresh):
        action.assert_not_called()


def test_unsupported_viewport_is_not_reported_as_an_observation():
    with patch("dcc_mcp_maya._model_views_geometry.extract_mesh", return_value={"triangle_count": 7}):
        result = load_and_call(SCRIPT, _cmds(selection=["|hero_mesh"]), "main", include_viewport=True)
        assert result["success"]
        assert result["context"]["viewport"] is None
        assert "viewport_unavailable" in result["context"]["unavailable"]


def test_get_model_views_rejects_empty_and_ambiguous_selection():
    empty = load_and_call(SCRIPT, _cmds(selection=[]), "main")
    ambiguous = load_and_call(SCRIPT, _cmds(selection=["|hero_mesh", "|other"]), "main")

    assert empty["success"] is False
    assert ambiguous["success"] is False


def test_get_model_views_rejects_fuzzy_node_name():
    result = load_and_call(SCRIPT, _cmds(), "main", node_name="hero*")

    assert result["success"] is False


def test_get_model_views_registration_is_core_read_only():
    root = __file__.rsplit("tests", 1)[0]
    skill = root + "src/dcc_mcp_maya/skills/maya-scene"
    with open(skill + "/tools.yaml", encoding="utf-8") as fh:
        tools = yaml.safe_load(fh)["tools"]
    with open(skill + "/groups.yaml", encoding="utf-8") as fh:
        groups = yaml.safe_load(fh)["groups"]

    tool = next(item for item in tools if item["name"] == "get_model_views")
    core = next(group for group in groups if group["name"] == "core")

    assert tool["execution"] == "sync"
    assert tool["affinity"] == "main"
    assert tool["group"] == "core"
    assert tool["annotations"]["read_only_hint"] is True
    assert set(tool["input_schema"]["properties"]) == {"node_name", "include_viewport"}
    assert tool["input_schema"]["properties"]["include_viewport"]["default"] is False
    assert "get_model_views" in core["tools"]

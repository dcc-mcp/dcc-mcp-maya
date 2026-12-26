"""Native Maya USD export readback tests; run with mayapy and mayaUsdPlugin."""

from __future__ import annotations

import hashlib
import importlib.util
import os
from pathlib import Path

import pytest

from ._support import _load_script, _new_scene, cmds

pytestmark = pytest.mark.e2e

_REPO_SKILLS = Path(__file__).resolve().parents[2] / "src" / "dcc_mcp_maya" / "skills"
_ENV_USE_CHECKOUT_SCRIPTS = "DCC_MCP_MAYA_E2E_USE_CHECKOUT_SCRIPTS"


def _load_geometry_script(script_name: str):
    """Load packaged scripts by default; opt into checkout-first loading explicitly."""
    if os.environ.get(_ENV_USE_CHECKOUT_SCRIPTS) == "1":
        candidate = _REPO_SKILLS / "maya-geometry" / "scripts" / (script_name + ".py")
        if candidate.is_file():
            spec = importlib.util.spec_from_file_location("maya_geometry_" + script_name, candidate)
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            return mod
    return _load_script("maya-geometry", script_name)


def _ensure_maya_usd() -> None:
    try:
        cmds.loadPlugin("mayaUsdPlugin", quiet=True)
    except RuntimeError as exc:
        if "was not found on MAYA_PLUG_IN_PATH" in str(exc):
            pytest.skip("Maya USD plugin is not installed in this host")
        raise


def _build_sample_scene() -> tuple:
    _new_scene()
    cube = cmds.polyCube(name="usdSampleCube")[0]
    cmds.setAttr(cube + ".translate", 2.5, 4.0, -1.5)
    cmds.setAttr(cube + ".scale", 1.5, 1.5, 1.5)

    shader = cmds.shadingNode("standardSurface", asShader=True, name="usdSampleMat")
    sg = cmds.sets(renderable=True, noSurfaceShader=True, empty=True, name="usdSampleMatSG")
    cmds.connectAttr(shader + ".outColor", sg + ".surfaceShader", force=True)
    cmds.setAttr(shader + ".baseColor", 0.8, 0.2, 0.1, type="double3")
    cmds.sets(cube, edit=True, forceElement=sg)
    return cube, shader


@pytest.mark.parametrize("ext", ["usda", "usdc"])
def test_export_usd_roundtrip_readback(tmp_path, monkeypatch, ext):
    _ensure_maya_usd()
    from pxr import Usd, UsdGeom, UsdShade

    monkeypatch.setenv("DCC_MCP_MAYA_EXPORT_ROOTS", str(tmp_path))
    cube, _shader = _build_sample_scene()
    out_path = tmp_path / ("sample." + ext)

    export_mod = _load_geometry_script("export_usd")
    result = export_mod.export_usd(
        file_path=str(out_path),
        objects=[cube],
        export_materials=True,
    )
    assert result["success"] is True, result
    ctx = result["context"]
    assert out_path.is_file()
    assert ctx["size_bytes"] == out_path.stat().st_size
    assert ctx["sha256"] == hashlib.sha256(out_path.read_bytes()).hexdigest()
    assert ctx["asset_descriptor"]["variants"][0]["format"] == "usd"

    # Overwrite guard refuses silent clobbering.
    blocked = export_mod.export_usd(file_path=str(out_path), objects=[cube])
    assert blocked["success"] is False

    # Independent USD stage readback: geometry, transform, material.
    stage = Usd.Stage.Open(str(out_path))
    assert stage is not None
    meshes = [p for p in stage.Traverse() if p.IsA(UsdGeom.Mesh)]
    assert len(meshes) == 1
    mesh_prim = meshes[0]
    mesh = UsdGeom.Mesh(mesh_prim)
    points = mesh.GetPointsAttr().Get()
    assert points is not None and len(points) == 8
    counts = mesh.GetFaceVertexCountsAttr().Get()
    assert counts is not None and len(counts) == 6

    xform_cache = UsdGeom.XformCache()
    world_xf = xform_cache.GetLocalToWorldTransform(mesh_prim)
    translation = world_xf.ExtractTranslation()
    assert abs(translation[0] - 2.5) < 1e-3
    assert abs(translation[1] - 4.0) < 1e-3
    assert abs(translation[2] + 1.5) < 1e-3

    binding = UsdShade.MaterialBindingAPI(mesh_prim)
    bound_mat, _rel = binding.ComputeBoundMaterial()
    assert bound_mat.GetPrim().IsValid()

    # Round-trip import into a clean scene preserves geometry count.
    _new_scene()
    import_mod = _load_geometry_script("import_file")
    imp = import_mod.import_file(str(out_path), namespace="rt")
    assert imp["success"] is True, imp
    imported_meshes = cmds.ls(type="mesh", long=True) or []
    assert len(imported_meshes) == 1
    assert cmds.polyEvaluate(imported_meshes[0], face=True) == 6
    assert cmds.polyEvaluate(imported_meshes[0], vertex=True) == 8


def test_export_usd_preserves_texture_target_after_publish(tmp_path, monkeypatch):
    _ensure_maya_usd()
    from pxr import Sdf, Usd

    proj = tmp_path / "proj"
    srcimg = proj / "sourceimages"
    exports = proj / "exports"
    srcimg.mkdir(parents=True)
    exports.mkdir(parents=True)
    tex_path = srcimg / "albedo.png"
    tex_path.write_bytes(b"\x89PNG\r\n\x1a\n" + b"\x00" * 16)

    monkeypatch.setenv("DCC_MCP_MAYA_EXPORT_ROOTS", str(proj))
    cmds.workspace(str(proj), openWorkspace=True)
    _new_scene()
    cmds.currentUnit(linear="m")
    cube = cmds.polyCube(name="texCube")[0]
    shader = cmds.shadingNode("standardSurface", asShader=True, name="texMat")
    sg = cmds.sets(renderable=True, noSurfaceShader=True, empty=True, name="texMatSG")
    cmds.connectAttr(shader + ".outColor", sg + ".surfaceShader", force=True)
    file_node = cmds.shadingNode("file", asTexture=True, name="albedoFile")
    cmds.setAttr(file_node + ".fileTextureName", str(tex_path).replace("\\", "/"), type="string")
    cmds.connectAttr(file_node + ".outColor", shader + ".baseColor", force=True)
    cmds.sets(cube, edit=True, forceElement=sg)

    out_path = exports / "asset.usda"
    export_mod = _load_geometry_script("export_usd")
    result = export_mod.export_usd(file_path=str(out_path), objects=[cube], export_materials=True)
    assert result["success"] is True, result

    stage = Usd.Stage.Open(str(out_path))
    assert stage is not None
    # Descriptor units match authored USD metadata (not drifted Maya UI unit).
    from pxr import UsdGeom

    desc = result["context"]["asset_descriptor"]
    assert abs(desc["meters_per_unit"] - float(UsdGeom.GetStageMetersPerUnit(stage))) < 1e-6

    asset_targets = []
    for prim in stage.Traverse():
        for attr in prim.GetAttributes():
            val = attr.Get()
            if isinstance(val, Sdf.AssetPath) and val.path:
                asset_targets.append(val)
    assert asset_targets, "Expected at least one texture Sdf.AssetPath in exported USD"
    for target in asset_targets:
        resolved = Path(target.resolvedPath) if target.resolvedPath else (out_path.parent / target.path).resolve()
        assert resolved.is_file(), (target.path, target.resolvedPath)
        assert resolved.resolve() == tex_path.resolve()

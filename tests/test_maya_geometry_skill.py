"""Unit tests for the maya-geometry skill (Interchange stage)."""

# Import future modules
from __future__ import annotations

# Import built-in modules
from pathlib import Path
from unittest.mock import MagicMock, call

import pytest

# Import local modules
from conftest import load_and_call, load_and_call_with_mel


def test_file_exists_uses_filesystem(tmp_path):
    path = tmp_path / "mesh.fbx"
    path.write_text("x")
    cmds = MagicMock()

    result = load_and_call("maya-geometry/scripts/file_exists.py", cmds, "main", path=str(path))

    assert result["success"] is True
    assert result["context"]["exists"] is True


def test_import_file_loads_required_plugin_before_import(tmp_path):
    path = tmp_path / "cache.abc"
    path.write_bytes(b"abc")
    cmds = MagicMock()
    cmds.pluginInfo.return_value = False
    cmds.file.return_value = ["cacheRoot"]

    result = load_and_call("maya-geometry/scripts/import_file.py", cmds, "main", file_path=str(path))

    assert result["success"] is True, result
    cmds.pluginInfo.assert_called_once_with("AbcImport", query=True, loaded=True)
    cmds.loadPlugin.assert_called_once_with("AbcImport")
    args, kwargs = cmds.file.call_args
    assert args[0] == str(path).replace("\\", "/")
    assert kwargs["i"] is True
    assert kwargs["returnNewNodes"] is True
    assert result["context"]["imported_nodes"] == ["cacheRoot"]
    cmds.ls.assert_not_called()
    assert result["context"]["loaded_plugins"] == ["AbcImport"]


def test_import_file_disables_maya_import_prompts(tmp_path):
    path = tmp_path / "scene.ma"
    path.write_text("// maya ascii")
    cmds = MagicMock()
    cmds.ls.return_value = ["pCube1"]

    result = load_and_call("maya-geometry/scripts/import_file.py", cmds, "main", file_path=str(path))

    assert result["success"] is True, result
    _args, kwargs = cmds.file.call_args
    assert kwargs["i"] is True
    assert kwargs["prompt"] is False


def test_import_file_skips_plugin_load_for_native_maya_file(tmp_path):
    path = tmp_path / "scene.ma"
    path.write_text("// maya ascii")
    cmds = MagicMock()
    cmds.ls.return_value = []

    result = load_and_call("maya-geometry/scripts/import_file.py", cmds, "main", file_path=str(path))

    assert result["success"] is True, result
    cmds.pluginInfo.assert_not_called()
    cmds.loadPlugin.assert_not_called()


def test_import_file_bounds_large_node_results_by_default(tmp_path):
    path = tmp_path / "groom.abc"
    path.write_bytes(b"abc")
    imported = ["curve{}".format(index) for index in range(15_111)]
    cmds = MagicMock()
    cmds.pluginInfo.return_value = True
    cmds.file.return_value = imported

    result = load_and_call("maya-geometry/scripts/import_file.py", cmds, "main", file_path=str(path))

    assert result["success"] is True, result
    assert result["context"]["count"] == 15_111
    assert result["context"]["imported_nodes"] == imported[:100]
    assert result["context"]["returned_count"] == 100
    assert result["context"]["truncated"] is True
    assert result["context"]["include_all_nodes"] is False


def test_import_file_can_explicitly_return_all_nodes(tmp_path):
    path = tmp_path / "groom.abc"
    path.write_bytes(b"abc")
    imported = ["curve{}".format(index) for index in range(101)]
    cmds = MagicMock()
    cmds.pluginInfo.return_value = True
    cmds.file.return_value = imported

    result = load_and_call(
        "maya-geometry/scripts/import_file.py",
        cmds,
        "main",
        file_path=str(path),
        include_all_nodes=True,
    )

    assert result["success"] is True, result
    assert result["context"]["imported_nodes"] == imported
    assert result["context"]["returned_count"] == 101
    assert result["context"]["truncated"] is False


@pytest.mark.parametrize("extension", ["usd", "usda", "usdc", "USD"])
def test_import_file_prepares_native_usd_translator(tmp_path, extension):
    path = tmp_path / ("tree." + extension)
    path.write_bytes(b"fixture")
    cmds = MagicMock()
    cmds.pluginInfo.return_value = False
    cmds.file.return_value = ["tree", "treeShape"]
    result = load_and_call("maya-geometry/scripts/import_file.py", cmds, file_path=str(path), namespace="treeAsset")
    assert result["success"], result
    cmds.loadPlugin.assert_called_once_with("mayaUsdPlugin")
    assert cmds.method_calls.index(call.loadPlugin("mayaUsdPlugin")) < next(
        i for i, invoked in enumerate(cmds.method_calls) if invoked[0] == "file"
    )
    file_kwargs = cmds.file.call_args[1]
    assert file_kwargs["type"] == "USD Import"
    assert file_kwargs["namespace"] == "treeAsset"
    assert result["context"]["required_plugins"] == ["mayaUsdPlugin"]


def test_import_file_missing_usd_plugin_does_not_mutate_scene(tmp_path):
    path = tmp_path / "tree.usda"
    path.write_bytes(b"fixture")
    cmds = MagicMock()
    cmds.pluginInfo.return_value = False
    cmds.loadPlugin.side_effect = RuntimeError("plugin is not installed")
    result = load_and_call("maya-geometry/scripts/import_file.py", cmds, file_path=str(path))
    assert not result["success"]
    assert result["context"]["required_plugins"] == ["mayaUsdPlugin"]
    cmds.file.assert_not_called()


@pytest.mark.parametrize("extension,translator", [("fbx", "FBX"), ("obj", "OBJ"), ("abc", "Alembic")])
def test_import_file_selects_known_translator(tmp_path, extension, translator):
    path = tmp_path / ("asset." + extension)
    path.write_bytes(b"fixture")
    cmds = MagicMock()
    cmds.file.return_value = ["asset"]
    result = load_and_call("maya-geometry/scripts/import_file.py", cmds, file_path=str(path))
    assert result["success"], result
    assert cmds.file.call_args[1]["type"] == translator


def test_import_file_rejects_directory_before_plugin_loading(tmp_path):
    cmds = MagicMock()
    result = load_and_call("maya-geometry/scripts/import_file.py", cmds, file_path=str(tmp_path))
    assert not result["success"]
    cmds.loadPlugin.assert_not_called()
    cmds.file.assert_not_called()


def test_export_fbx_pushes_options_through_mel_and_verifies(tmp_path):
    """The MEL-driven rewrite pushes every FBXExport* option through
    ``mel.eval`` before invoking the FBXExport command, then verifies the
    destination has non-zero size.
    """
    cmds = MagicMock()
    mel = MagicMock()
    cmds.pluginInfo.return_value = False
    out_path = tmp_path / "out.fbx"

    def _mel_eval(command):
        if command.startswith("FBXExport -f "):
            out_path.write_bytes(b"FBX-bytes")

    mel.eval.side_effect = _mel_eval

    result = load_and_call_with_mel(
        "maya-geometry/scripts/export_fbx.py",
        cmds,
        mel,
        "main",
        path=str(out_path),
        selected_only=True,
        bake_animation=True,
        start_frame=1,
        end_frame=10,
        fbx_version="FBX202000",
        up_axis="y",
    )

    assert result["success"] is True, result
    ctx = result["context"]
    assert ctx["selected_only"] is True
    assert ctx["size_bytes"] == len(b"FBX-bytes")
    applied = ctx["applied_options"]
    # Every meaningful option lands in the applied bag.
    assert applied["FBXExportBakeComplexAnimation"] == "true"
    assert applied["FBXExportBakeComplexStart"] == 1
    assert applied["FBXExportBakeComplexEnd"] == 10
    assert applied["FBXExportFileVersion"] == "FBX202000"
    assert applied["FBXExportUpAxis"] == "y"
    # Plugin loaded; options reset before the selected-only FBX command.
    cmds.pluginInfo.assert_any_call("fbxmaya", query=True, loaded=True)
    cmds.loadPlugin.assert_called_once_with("fbxmaya")
    mel.eval.assert_any_call("FBXResetExport")
    normalized = str(out_path).replace("\\", "/")
    mel.eval.assert_any_call('FBXExport -f "{}" -s;'.format(normalized))
    cmds.file.assert_not_called()


def test_export_fbx_does_not_depend_on_maya_2026_translator_name(tmp_path):
    """Maya 2026 exposes ``Fbx`` but FBXExport remains stable."""
    cmds = MagicMock()
    mel = MagicMock()
    out_path = tmp_path / "maya2026.fbx"

    def _plugin_info(_name, **kwargs):
        if kwargs.get("loaded"):
            return True
        if kwargs.get("translator"):
            return ["Fbx", "DAE_FBX", "DAE_FBX export"]
        return None

    cmds.pluginInfo.side_effect = _plugin_info

    def _mel_eval(command):
        if command.startswith("FBXExport -f "):
            out_path.write_bytes(b"FBX-bytes")

    mel.eval.side_effect = _mel_eval

    result = load_and_call_with_mel(
        "maya-geometry/scripts/export_fbx.py",
        cmds,
        mel,
        "main",
        path=str(out_path),
        selected_only=True,
        bake_animation=False,
    )

    assert result["success"] is True, result
    mel.eval.assert_any_call('FBXExport -f "{}" -s;'.format(str(out_path).replace("\\", "/")))
    cmds.file.assert_not_called()


def test_export_fbx_reports_zero_byte_failure(tmp_path):
    """A 0-byte FBX file must fail explicitly so the agent does not
    proceed with a corrupt round-trip."""
    cmds = MagicMock()
    mel = MagicMock()
    cmds.pluginInfo.return_value = True
    out_path = tmp_path / "empty.fbx"

    def _mel_eval(command):
        if command.startswith("FBXExport -f "):
            out_path.write_bytes(b"")

    mel.eval.side_effect = _mel_eval

    result = load_and_call_with_mel(
        "maya-geometry/scripts/export_fbx.py",
        cmds,
        mel,
        "main",
        path=str(out_path),
    )

    assert result["success"] is False
    assert "0-byte" in result["message"]
    assert result["context"]["path"].endswith("empty.fbx")


def test_export_fbx_rejects_unknown_fbx_version(tmp_path):
    cmds = MagicMock()
    mel = MagicMock()
    cmds.pluginInfo.return_value = True

    result = load_and_call_with_mel(
        "maya-geometry/scripts/export_fbx.py",
        cmds,
        mel,
        "main",
        path=str(tmp_path / "out.fbx"),
        fbx_version="FBX9999",
    )

    assert result["success"] is False
    # The export command must not be reached when parameter validation fails.
    assert not any(str(call.args[0]).startswith("FBXExport -f ") for call in mel.eval.call_args_list)
    cmds.file.assert_not_called()


def test_import_fbx_returns_new_node_names(tmp_path):
    fbx_path = tmp_path / "in.fbx"
    fbx_path.write_bytes(b"FBX-bytes")
    cmds = MagicMock()
    mel = MagicMock()
    cmds.pluginInfo.return_value = True

    # Simulate cmds.ls before/after the import.
    before_nodes = ["|persp", "|top", "|front", "|side"]
    after_nodes = before_nodes + ["|imported_grp", "|imported_grp|mesh1"]
    cmds.ls.side_effect = [before_nodes, after_nodes]
    cmds.objectType.return_value = "transform"

    result = load_and_call_with_mel(
        "maya-geometry/scripts/import_fbx.py",
        cmds,
        mel,
        "main",
        path=str(fbx_path),
        namespace="ns",
    )

    assert result["success"] is True, result
    ctx = result["context"]
    assert "imported_grp" in ctx["imported_short_names"]
    assert "mesh1" in ctx["imported_short_names"]
    assert ctx["namespace"] == "ns"
    cmds.loadPlugin.assert_not_called()  # plugin already loaded
    cmds.file.assert_called_once()


def test_import_fbx_disables_maya_import_prompts(tmp_path):
    fbx_path = tmp_path / "in.fbx"
    fbx_path.write_bytes(b"FBX-bytes")
    cmds = MagicMock()
    mel = MagicMock()
    cmds.pluginInfo.return_value = True
    cmds.ls.side_effect = [[], ["|imported_grp"]]
    cmds.objectType.return_value = "transform"

    result = load_and_call_with_mel(
        "maya-geometry/scripts/import_fbx.py",
        cmds,
        mel,
        "main",
        path=str(fbx_path),
    )

    assert result["success"] is True, result
    _args, kwargs = cmds.file.call_args
    assert kwargs["i"] is True
    assert kwargs["prompt"] is False


@pytest.mark.parametrize("merge", [False, True])
def test_import_fbx_uses_only_namespace_flags(tmp_path, merge):
    fbx_path = tmp_path / "asset.fbx"
    fbx_path.write_bytes(b"FBX-bytes")
    cmds = MagicMock()
    cmds.pluginInfo.return_value = True
    cmds.ls.side_effect = [[], ["|asset:mesh"]]
    cmds.objectType.return_value = "transform"

    result = load_and_call_with_mel(
        "maya-geometry/scripts/import_fbx.py",
        cmds,
        MagicMock(),
        "main",
        path=str(fbx_path),
        namespace="asset",
        merge_namespaces=merge,
    )

    assert result["success"] is True, result
    kwargs = cmds.file.call_args[1]
    assert kwargs["namespace"] == "asset"
    assert kwargs["mergeNamespacesOnClash"] is merge
    assert "renamingPrefix" not in kwargs


def test_import_fbx_rejects_missing_path(tmp_path):
    cmds = MagicMock()
    mel = MagicMock()
    cmds.pluginInfo.return_value = True

    result = load_and_call_with_mel(
        "maya-geometry/scripts/import_fbx.py",
        cmds,
        mel,
        "main",
        path=str(tmp_path / "nonexistent.fbx"),
    )

    assert result["success"] is False
    assert "not found" in result["message"].lower() or "missing" in result["message"].lower()


def test_export_obj_loads_plugin_and_exports_all():
    cmds = MagicMock()
    cmds.pluginInfo.return_value = False
    cmds.file.return_value = "c:/tmp/out.obj"

    result = load_and_call("maya-geometry/scripts/export_obj.py", cmds, "main", path="c:/tmp/out.obj")

    assert result["success"] is True
    cmds.pluginInfo.assert_called_once_with("objExport", query=True, loaded=True)
    cmds.loadPlugin.assert_called_once_with("objExport")
    _args, kwargs = cmds.file.call_args
    assert kwargs["type"] == "OBJexport"
    assert kwargs["exportAll"] is True


def test_export_alembic_loads_plugin_and_verifies_output(tmp_path):
    cmds = MagicMock()
    cmds.pluginInfo.return_value = False
    cmds.ls.return_value = ["pCube1"]
    out_path = tmp_path / "out.abc"

    def _write_abc(j):
        out_path.write_bytes(b"ABC-bytes")

    cmds.AbcExport.side_effect = _write_abc

    result = load_and_call(
        "maya-geometry/scripts/export_alembic.py",
        cmds,
        "main",
        file_path=str(out_path),
    )

    assert result["success"] is True, result
    assert result["context"]["size_bytes"] == len(b"ABC-bytes")
    cmds.pluginInfo.assert_called_once_with("AbcExport", query=True, loaded=True)
    cmds.loadPlugin.assert_called_once_with("AbcExport")
    cmds.AbcExport.assert_called_once()
    job = cmds.AbcExport.call_args[1]["j"]
    assert "-root pCube1" in job
    assert '-file "{}"'.format(str(out_path).replace("\\", "/")) in job


def test_geometry_tools_yaml_declares_affinity():
    tools_yaml = Path(__file__).parents[1] / "src" / "dcc_mcp_maya" / "skills" / "maya-geometry" / "tools.yaml"
    text = tools_yaml.read_text(encoding="utf-8")

    assert "name: file_exists" in text
    assert "affinity: any" in text
    assert "name: create_sphere" not in text
    assert text.count("affinity: main") >= 3
    # Interchange skill must expose both export and import contracts.
    assert "name: export_fbx" in text
    assert "name: export_alembic" in text
    assert "name: export_usd" in text
    assert "name: import_fbx" in text


def test_export_usd_loads_plugin_writes_atomically_and_returns_validated_descriptor(tmp_path):
    import hashlib

    cmds = MagicMock()
    cmds.pluginInfo.side_effect = [False, "0.32.0"]
    cmds.ls.side_effect = [
        ["|persp", "|top", "|front", "|side", "|heroCube"],
        ["|heroCube|heroCubeShape"],
    ]
    cmds.upAxis.return_value = "y"
    cmds.currentUnit.return_value = "cm"
    cmds.help.return_value = "Flags:\n  -dp -defaultPrim String\n  -rtx -exportRelativeTextures String\n"
    out_path = tmp_path / "hero.usda"
    payload = b"#usda 1.0\n"

    def _write_usd(**kwargs):
        Path(kwargs["file"]).write_bytes(payload)

    cmds.mayaUSDExport.side_effect = _write_usd

    result = load_and_call(
        "maya-geometry/scripts/export_usd.py",
        cmds,
        "main",
        file_path=str(out_path),
        default_prim="Hero",
    )

    assert result["success"] is True, result
    ctx = result["context"]
    assert out_path.read_bytes() == payload
    assert ctx["format"] == "usda"
    assert ctx["size_bytes"] == len(payload)
    assert ctx["sha256"] == hashlib.sha256(payload).hexdigest()
    assert ctx["export_scope"] == "all"
    assert ctx["exported_roots"] == ["|heroCube"]
    assert ctx["plugin_version"] == "0.32.0"
    assert ctx["applied_options"]["defaultUSDFormat"] == "usda"
    assert ctx["applied_options"]["shadingMode"] == "useRegistry"
    assert ctx["applied_options"]["convertMaterialsTo"] == "UsdPreviewSurface"
    assert ctx["applied_options"]["defaultPrim"] == "Hero"
    cmds.loadPlugin.assert_called_once_with("mayaUsdPlugin")
    cmds.select.assert_not_called()
    desc = ctx["asset_descriptor"]
    assert desc["variants"][0]["format"] == "usd"
    assert desc["variants"][0]["local_path"] == str(out_path).replace("\\", "/")
    assert desc["unit_hint"] == "centimeter"
    assert desc["meters_per_unit"] == 0.01
    assert desc["up_axis"] == "y"


def test_export_usd_refuses_overwrite_unless_explicit(tmp_path):
    cmds = MagicMock()
    out_path = tmp_path / "existing.usda"
    out_path.write_bytes(b"original")

    result = load_and_call(
        "maya-geometry/scripts/export_usd.py",
        cmds,
        "main",
        file_path=str(out_path),
    )

    assert result["success"] is False
    assert "overwrite" in result["message"].lower() or "already exists" in result["message"].lower()
    assert out_path.read_bytes() == b"original"
    cmds.mayaUSDExport.assert_not_called()


def test_export_usd_preserves_existing_file_on_failure_and_cleans_temp(tmp_path):
    cmds = MagicMock()
    cmds.pluginInfo.side_effect = [True, "0.32.0"]
    cmds.ls.side_effect = [["|cube"], ["|cube|cubeShape"]]
    out_path = tmp_path / "existing.usda"
    out_path.write_bytes(b"original")

    def _fail_after_partial(**kwargs):
        Path(kwargs["file"]).write_bytes(b"partial")
        raise RuntimeError("boom")

    cmds.mayaUSDExport.side_effect = _fail_after_partial

    result = load_and_call(
        "maya-geometry/scripts/export_usd.py",
        cmds,
        "main",
        file_path=str(out_path),
        overwrite=True,
    )

    assert result["success"] is False
    assert out_path.read_bytes() == b"original"
    leftover = [p for p in tmp_path.iterdir() if p != out_path]
    assert leftover == []


def test_export_usd_enforces_allowed_roots_and_extension(tmp_path, monkeypatch):
    allowed = tmp_path / "allowed"
    allowed.mkdir()
    outside = tmp_path / "outside"
    outside.mkdir()
    monkeypatch.setenv("DCC_MCP_MAYA_EXPORT_ROOTS", str(allowed))
    cmds = MagicMock()

    outside_res = load_and_call(
        "maya-geometry/scripts/export_usd.py",
        cmds,
        "main",
        file_path=str(outside / "asset.usda"),
    )
    assert outside_res["success"] is False
    assert "allowed export roots" in outside_res["message"].lower()

    traversal_res = load_and_call(
        "maya-geometry/scripts/export_usd.py",
        cmds,
        "main",
        file_path=str(allowed / ".." / "outside" / "asset.usda"),
    )
    assert traversal_res["success"] is False
    assert "allowed export roots" in traversal_res["message"].lower()

    bad_ext = load_and_call(
        "maya-geometry/scripts/export_usd.py",
        cmds,
        "main",
        file_path=str(allowed / "asset.fbx"),
    )
    assert bad_ext["success"] is False
    assert "extension" in bad_ext["message"].lower()
    cmds.mayaUSDExport.assert_not_called()


def test_export_usd_handles_empty_selection_empty_scene_and_missing_plugin(tmp_path):
    out_path = tmp_path / "out.usda"

    cmds_sel = MagicMock()
    cmds_sel.pluginInfo.side_effect = [True, "0.32.0"]
    cmds_sel.ls.return_value = []
    sel_res = load_and_call(
        "maya-geometry/scripts/export_usd.py",
        cmds_sel,
        "main",
        file_path=str(out_path),
        export_scope="selection",
    )
    assert sel_res["success"] is False
    assert "nothing to export" in sel_res["message"].lower()

    cmds_empty = MagicMock()
    cmds_empty.pluginInfo.side_effect = [True, "0.32.0"]
    cmds_empty.ls.side_effect = [["|persp", "|top", "|front", "|side"], []]
    empty_res = load_and_call(
        "maya-geometry/scripts/export_usd.py",
        cmds_empty,
        "main",
        file_path=str(out_path),
        export_scope="all",
    )
    assert empty_res["success"] is False
    assert "empty" in empty_res["message"].lower()

    cmds_no_plugin = MagicMock()
    cmds_no_plugin.pluginInfo.return_value = False
    cmds_no_plugin.loadPlugin.side_effect = RuntimeError("mayaUsdPlugin not found")
    no_plugin_res = load_and_call(
        "maya-geometry/scripts/export_usd.py",
        cmds_no_plugin,
        "main",
        file_path=str(out_path),
    )
    assert no_plugin_res["success"] is False
    assert "plugin unavailable" in no_plugin_res["message"].lower()
    assert not out_path.exists()


def test_export_usd_validates_frame_range_and_older_plugin_flags(tmp_path):
    out_path = tmp_path / "anim.usda"
    cmds = MagicMock()

    incomplete = load_and_call(
        "maya-geometry/scripts/export_usd.py",
        cmds,
        "main",
        file_path=str(out_path),
        start_frame=1,
    )
    assert incomplete["success"] is False
    assert "frame range" in incomplete["message"].lower()

    reversed_range = load_and_call(
        "maya-geometry/scripts/export_usd.py",
        cmds,
        "main",
        file_path=str(out_path),
        start_frame=10,
        end_frame=1,
    )
    assert reversed_range["success"] is False
    assert "frame range" in reversed_range["message"].lower()

    cmds_old = MagicMock()
    cmds_old.pluginInfo.side_effect = [True, "0.13.0"]
    cmds_old.ls.side_effect = [["|cube"], ["|cube|cubeShape"]]
    cmds_old.help.return_value = "Flags:\n  -f -file String\n"
    unsupported = load_and_call(
        "maya-geometry/scripts/export_usd.py",
        cmds_old,
        "main",
        file_path=str(out_path),
        default_prim="Root",
    )
    assert unsupported["success"] is False
    assert "defaultprim" in unsupported["message"].lower() or "defaultprim" in str(unsupported.get("error", "")).lower()
    cmds_old.mayaUSDExport.assert_not_called()


def test_export_usd_bounds_exported_roots_and_supports_explicit_objects(tmp_path):
    cmds = MagicMock()
    cmds.pluginInfo.side_effect = [True, "0.32.0"]
    many_roots = ["|grp{}".format(i) for i in range(120)]
    cmds.ls.side_effect = [many_roots, ["|grp0|mesh0"]]
    cmds.upAxis.return_value = "y"
    cmds.currentUnit.return_value = "cm"
    out_path = tmp_path / "many.usdc"
    cmds.mayaUSDExport.side_effect = lambda **kw: Path(kw["file"]).write_bytes(b"PXR-USDC-fixture")

    res = load_and_call(
        "maya-geometry/scripts/export_usd.py",
        cmds,
        "main",
        file_path=str(out_path),
        export_materials=False,
    )
    assert res["success"] is True, res
    assert res["context"]["exported_root_count"] == 120
    assert len(res["context"]["exported_roots"]) == 100
    assert res["context"]["truncated"] is True
    assert res["context"]["applied_options"]["shadingMode"] == "none"

    cmds_obj = MagicMock()
    cmds_obj.pluginInfo.side_effect = [True, "0.32.0"]
    cmds_obj.objExists.return_value = True
    cmds_obj.ls.return_value = ["|heroCube"]
    cmds_obj.upAxis.return_value = "y"
    cmds_obj.currentUnit.return_value = "cm"
    cmds_obj.help.return_value = "Flags:\n  -rtx -exportRelativeTextures String\n"
    out_path_obj = tmp_path / "obj.usda"
    cmds_obj.mayaUSDExport.side_effect = lambda **kw: Path(kw["file"]).write_bytes(b"#usda 1.0\n")

    obj_res = load_and_call(
        "maya-geometry/scripts/export_usd.py",
        cmds_obj,
        "main",
        file_path=str(out_path_obj),
        objects=["heroCube"],
    )
    assert obj_res["success"] is True, obj_res
    assert obj_res["context"]["export_scope"] == "objects"
    assert obj_res["context"]["applied_options"]["exportRoots"] == ["|heroCube"]
    assert obj_res["context"]["exported_roots"] == ["|heroCube"]


def test_export_usd_reports_zero_byte_failure_without_replacing_target(tmp_path):
    cmds = MagicMock()
    cmds.pluginInfo.side_effect = [True, "0.32.0"]
    cmds.ls.side_effect = [["|cube"], ["|cube|cubeShape"]]
    out_path = tmp_path / "empty.usda"
    cmds.mayaUSDExport.side_effect = lambda **kw: Path(kw["file"]).write_bytes(b"")

    res = load_and_call(
        "maya-geometry/scripts/export_usd.py",
        cmds,
        "main",
        file_path=str(out_path),
    )
    assert res["success"] is False
    assert "0-byte" in res["message"]
    assert not out_path.exists()


def test_export_usd_rejects_ambiguous_objects_and_orphan_frame_stride(tmp_path):
    out_path = tmp_path / "ambig.usda"
    cmds = MagicMock()
    cmds.pluginInfo.side_effect = [True, "0.32.0"]
    cmds.objExists.return_value = True
    cmds.ls.return_value = ["|grpA|cube", "|grpB|cube"]

    ambig_res = load_and_call(
        "maya-geometry/scripts/export_usd.py",
        cmds,
        "main",
        file_path=str(out_path),
        objects=["cube"],
    )
    assert ambig_res["success"] is False
    assert "ambiguous" in ambig_res["message"].lower()
    assert ambig_res["context"]["matches"] == ["|grpA|cube", "|grpB|cube"]
    cmds.mayaUSDExport.assert_not_called()

    stride_res = load_and_call(
        "maya-geometry/scripts/export_usd.py",
        cmds,
        "main",
        file_path=str(out_path),
        frame_stride=2,
    )
    assert stride_res["success"] is False
    assert "frame_stride" in stride_res["message"].lower()
    cmds.mayaUSDExport.assert_not_called()


def test_export_usd_atomic_no_clobber_and_pre_commit_descriptor_failure(tmp_path, monkeypatch):
    out_path = tmp_path / "race.usda"
    cmds = MagicMock()
    cmds.pluginInfo.side_effect = [True, "0.32.0"]
    cmds.ls.side_effect = [["|cube"], ["|cube|cubeShape"]]
    cmds.upAxis.return_value = "y"
    cmds.currentUnit.return_value = "cm"
    cmds.help.return_value = "Flags:\n  -rtx -exportRelativeTextures String\n"

    def _compete_and_write(**kwargs):
        # Simulate another process creating the destination during export.
        out_path.write_bytes(b"competing-writer")
        Path(kwargs["file"]).write_bytes(b"#usda 1.0\n")

    cmds.mayaUSDExport.side_effect = _compete_and_write
    race_res = load_and_call(
        "maya-geometry/scripts/export_usd.py",
        cmds,
        "main",
        file_path=str(out_path),
        overwrite=False,
    )
    assert race_res["success"] is False
    assert "already exists" in race_res["message"].lower()
    assert out_path.read_bytes() == b"competing-writer"
    assert [p for p in tmp_path.iterdir() if p != out_path] == []

    # Pre-commit failure (before os.replace) must preserve existing file on overwrite=True.
    cmds2 = MagicMock()
    cmds2.pluginInfo.side_effect = [True, "0.32.0"]
    cmds2.ls.side_effect = [["|cube"], ["|cube|cubeShape"]]
    cmds2.upAxis.return_value = "y"
    cmds2.currentUnit.return_value = "cm"
    cmds2.help.return_value = "Flags:\n  -rtx -exportRelativeTextures String\n"
    cmds2.mayaUSDExport.side_effect = lambda **kw: Path(kw["file"]).write_bytes(b"#usda 1.0\n")

    import dcc_mcp_core.asset_import as ai_mod

    monkeypatch.setattr(
        ai_mod.AssetDescriptor,
        "validate",
        lambda _self: (_ for _ in ()).throw(RuntimeError("descriptor boom")),
    )
    fail_res = load_and_call(
        "maya-geometry/scripts/export_usd.py",
        cmds2,
        "main",
        file_path=str(out_path),
        overwrite=True,
    )
    assert fail_res["success"] is False
    assert out_path.read_bytes() == b"competing-writer"
    assert [p for p in tmp_path.iterdir() if p != out_path] == []


def test_export_usd_normalizes_backslashes_before_canonicalizing(tmp_path):
    allowed = tmp_path / "allowed"
    allowed.mkdir()
    outside = tmp_path / "outside"
    outside.mkdir()
    import importlib.util

    script_path = (
        Path(__file__).parents[1] / "src" / "dcc_mcp_maya" / "skills" / "maya-geometry" / "scripts" / "export_usd.py"
    )
    spec = importlib.util.spec_from_file_location("export_usd_sep_test", script_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    mixed = str(allowed) + "/sub\\..\\..\\outside/asset.usda"
    resolved = mod._resolve_real_path(mixed)
    assert not mod._is_under_root(resolved, mod._resolve_real_path(str(allowed)))
    assert mod._is_under_root(resolved, mod._resolve_real_path(str(outside)))


def _load_export_usd_module(name: str = "export_usd_unit_mod", script_path: str = ""):
    import importlib.util

    if not script_path:
        script_path = str(
            Path(__file__).parents[1]
            / "src"
            / "dcc_mcp_maya"
            / "skills"
            / "maya-geometry"
            / "scripts"
            / "export_usd.py"
        )
    spec = importlib.util.spec_from_file_location(name, script_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_export_usd_posix_supports_dir_fd_uses_rename_not_replace(monkeypatch):
    import os as real_os

    script_path = str(
        Path(__file__).parents[1] / "src" / "dcc_mcp_maya" / "skills" / "maya-geometry" / "scripts" / "export_usd.py"
    )
    with monkeypatch.context() as mp:
        mp.setattr(real_os, "name", "posix")
        # Mirror CPython's os.supports_dir_fd: contains os.rename, omits os.replace.
        mp.setattr(
            real_os,
            "supports_dir_fd",
            {real_os.open, real_os.link, real_os.rename, real_os.unlink, real_os.rmdir},
        )
        mod = _load_export_usd_module("export_usd_posix_dir_fd", script_path=script_path)
    assert mod._SUPPORTS_DIR_FD is True


def test_export_usd_rejects_non_finite_and_unadvanceable_frame_stride(tmp_path):
    out_path = tmp_path / "stride.usda"
    cmds = MagicMock()
    cmds.pluginInfo.side_effect = [True, "0.32.0"]
    cmds.ls.side_effect = [["|cube"], ["|cube|cubeShape"]]
    cmds.upAxis.return_value = "y"
    cmds.currentUnit.return_value = "cm"
    cmds.help.return_value = "Flags:\n  -rtx -exportRelativeTextures String\n"
    cmds.mayaUSDExport.side_effect = lambda **kw: Path(kw["file"]).write_bytes(b"#usda 1.0\n")

    for bad_kwargs in (
        {"start_frame": float("nan"), "end_frame": 2},
        {"start_frame": 1, "end_frame": float("inf")},
        {"start_frame": True, "end_frame": 2},
        {"start_frame": 1, "end_frame": 2, "frame_stride": float("nan")},
        {"start_frame": 1, "end_frame": 2, "frame_stride": float("inf")},
        {"start_frame": 1, "end_frame": 2, "frame_stride": True},
        {"start_frame": 1, "end_frame": 2, "frame_stride": 1e-20},
        {"start_frame": 1, "end_frame": 1, "frame_stride": 1e-20},
        {"start_frame": 0, "end_frame": 100, "frame_stride": 1e-20},
        {"start_frame": 1, "end_frame": 10000, "frame_stride": 0.001},
    ):
        res = load_and_call(
            "maya-geometry/scripts/export_usd.py",
            cmds,
            "main",
            file_path=str(out_path),
            **bad_kwargs,
        )
        assert res["success"] is False, bad_kwargs
    cmds.mayaUSDExport.assert_not_called()

    # Valid fractional stride still succeeds.
    ok_res = load_and_call(
        "maya-geometry/scripts/export_usd.py",
        cmds,
        "main",
        file_path=str(out_path),
        start_frame=1,
        end_frame=2,
        frame_stride=0.25,
    )
    assert ok_res["success"] is True, ok_res
    assert ok_res["context"]["applied_options"]["frameStride"] == 0.25


def test_export_usd_propagates_cancelled_error_before_commit(tmp_path, monkeypatch):
    import sys

    from dcc_mcp_core.cancellation import CancelledError

    out_path = tmp_path / "cancel.usda"
    out_path.write_bytes(b"keep-me")
    cancelled = {"flag": False}

    def _raise_if_cancelled():
        if cancelled["flag"]:
            raise CancelledError("job cancelled mid-export")

    fake_pkg = MagicMock()
    fake_pkg.check_maya_cancelled = _raise_if_cancelled
    monkeypatch.setitem(sys.modules, "dcc_mcp_maya", fake_pkg)

    cmds = MagicMock()
    cmds.pluginInfo.side_effect = [True, "0.32.0"]
    cmds.ls.side_effect = [["|cube"], ["|cube|cubeShape"]]
    cmds.upAxis.return_value = "y"
    cmds.currentUnit.return_value = "cm"
    cmds.help.return_value = "Flags:\n  -rtx -exportRelativeTextures String\n"

    def _write_then_cancel(**kwargs):
        Path(kwargs["file"]).write_bytes(b"#usda 1.0\nnew")
        cancelled["flag"] = True

    cmds.mayaUSDExport.side_effect = _write_then_cancel

    fake_maya = MagicMock()
    fake_maya.cmds = cmds
    monkeypatch.setitem(sys.modules, "maya", fake_maya)
    monkeypatch.setitem(sys.modules, "maya.cmds", cmds)
    mod = _load_export_usd_module("export_usd_cancel_mod")

    with pytest.raises(CancelledError, match="cancelled mid-export"):
        mod.export_usd(file_path=str(out_path), overwrite=True)
    assert out_path.read_bytes() == b"keep-me"
    assert [p for p in tmp_path.iterdir() if p != out_path] == []


def test_export_usd_requests_absolute_textures_when_supported(tmp_path):
    out_path = tmp_path / "tex.usda"
    cmds = MagicMock()
    cmds.pluginInfo.side_effect = [True, "0.32.0"]
    cmds.ls.side_effect = [["|cube"], ["|cube|cubeShape"]]
    cmds.upAxis.return_value = "y"
    cmds.currentUnit.return_value = "cm"
    cmds.help.return_value = "Flags:\n  -rtx -exportRelativeTextures String\n"
    cmds.mayaUSDExport.side_effect = lambda **kw: Path(kw["file"]).write_bytes(b"#usda 1.0\n")

    res = load_and_call(
        "maya-geometry/scripts/export_usd.py",
        cmds,
        "main",
        file_path=str(out_path),
    )
    assert res["success"] is True, res
    assert cmds.mayaUSDExport.call_args[1]["exportRelativeTextures"] == "absolute"
    assert res["context"]["applied_options"]["exportRelativeTextures"] == "absolute"


def test_export_usd_prefers_stage_metrics_over_maya_ui_units(tmp_path, monkeypatch):
    import sys

    out_path = tmp_path / "units.usda"
    cmds = MagicMock()
    cmds.pluginInfo.side_effect = [True, "0.13.0"]
    cmds.ls.side_effect = [["|cube"], ["|cube|cubeShape"]]
    cmds.upAxis.return_value = "z"
    cmds.currentUnit.return_value = "m"
    cmds.mayaUSDExport.side_effect = lambda **kw: Path(kw["file"]).write_bytes(b"#usda 1.0\n")

    fake_usd = MagicMock()
    fake_usd.Stage.Open.return_value = object()
    fake_geom = MagicMock()
    fake_geom.GetStageMetersPerUnit.return_value = 0.01
    fake_geom.GetStageUpAxis.return_value = "Y"
    fake_layer = MagicMock()
    fake_layer.Save.return_value = True
    fake_sdf = MagicMock()
    fake_sdf.Layer.FindOrOpen.return_value = fake_layer
    fake_pxr = MagicMock()
    fake_pxr.Usd = fake_usd
    fake_pxr.UsdGeom = fake_geom
    fake_pxr.Sdf = fake_sdf
    monkeypatch.setitem(sys.modules, "pxr", fake_pxr)
    monkeypatch.setitem(sys.modules, "pxr.Usd", fake_usd)
    monkeypatch.setitem(sys.modules, "pxr.UsdGeom", fake_geom)
    monkeypatch.setitem(sys.modules, "pxr.Sdf", fake_sdf)

    res = load_and_call(
        "maya-geometry/scripts/export_usd.py",
        cmds,
        "main",
        file_path=str(out_path),
    )
    assert res["success"] is True, res
    desc = res["context"]["asset_descriptor"]
    assert desc["unit_hint"] == "centimeter"
    assert desc["meters_per_unit"] == 0.01
    assert desc["up_axis"] == "y"


def test_export_usd_normalizes_component_selection_and_short_staging_name(tmp_path):
    out_path = tmp_path / "comp.usda"
    cmds = MagicMock()
    cmds.pluginInfo.side_effect = [True, "0.32.0"]
    cmds.ls.return_value = ["|pCube1.f[0]", "|pCube1.f[1]", "|pSphere1.vtx[2]"]
    cmds.upAxis.return_value = "y"
    cmds.currentUnit.return_value = "cm"
    cmds.help.return_value = "Flags:\n  -rtx -exportRelativeTextures String\n"

    seen_temp_names = []

    def _capture(**kwargs):
        p = Path(kwargs["file"])
        seen_temp_names.append(p.name)
        p.write_bytes(b"#usda 1.0\n")

    cmds.mayaUSDExport.side_effect = _capture

    res = load_and_call(
        "maya-geometry/scripts/export_usd.py",
        cmds,
        "main",
        file_path=str(out_path),
        export_scope="selection",
    )
    assert res["success"] is True, res
    assert res["context"]["exported_roots"] == ["|pCube1", "|pSphere1"]
    assert res["context"]["exported_root_count"] == 2
    cmds.select.assert_not_called()
    assert len(seen_temp_names) == 1
    assert len(seen_temp_names[0]) < 80
    assert seen_temp_names[0].endswith(".usda")

    mod = _load_export_usd_module("export_usd_shortname_mod")
    short_name = mod._temp_export_name("a" * 240 + ".usda", ".usda")
    assert len(short_name) < 80
    assert short_name.endswith(".usda")


def test_export_usd_fails_closed_when_texture_rebase_fails(tmp_path, monkeypatch):
    import sys

    out_path = tmp_path / "legacy.usda"
    out_path.write_bytes(b"original-usd")

    def _make_cmds():
        c = MagicMock()
        c.pluginInfo.side_effect = [True, "0.13.0"]
        c.ls.side_effect = [["|cube"], ["|cube|cubeShape"]]
        c.help.return_value = "Flags:\n  -f -file String\n"
        c.mayaUSDExport.side_effect = lambda **kw: Path(kw["file"]).write_bytes(b"#usda 1.0\n")
        return c

    # 1. Layer.FindOrOpen returns None -> fail closed before commit.
    fake_sdf_none = MagicMock()
    fake_sdf_none.Layer.FindOrOpen.return_value = None
    fake_pxr = MagicMock()
    fake_pxr.Sdf = fake_sdf_none
    monkeypatch.setitem(sys.modules, "pxr", fake_pxr)
    monkeypatch.setitem(sys.modules, "pxr.Sdf", fake_sdf_none)

    res_none = load_and_call(
        "maya-geometry/scripts/export_usd.py",
        _make_cmds(),
        "main",
        file_path=str(out_path),
        overwrite=True,
    )
    assert res_none["success"] is False
    assert "rebase" in res_none["message"].lower()
    assert out_path.read_bytes() == b"original-usd"
    assert [p for p in tmp_path.iterdir() if p != out_path] == []

    # 2. Layer.Save returns False -> fail closed before commit.
    class _FakeAssetPath:
        def __init__(self, path):
            self.path = path

    class _FakeProp:
        default = _FakeAssetPath("../../sourceimages/albedo.png")

    class _FakePath:
        def IsPropertyPath(self):
            return True

    fake_layer = MagicMock()
    fake_layer.GetPropertyAtPath.return_value = _FakeProp()
    fake_layer.Traverse.side_effect = lambda _root, cb: cb(_FakePath())
    fake_layer.Save.return_value = False
    fake_sdf_save_fail = MagicMock()
    fake_sdf_save_fail.AssetPath = _FakeAssetPath
    fake_sdf_save_fail.Layer.FindOrOpen.return_value = fake_layer
    fake_pxr.Sdf = fake_sdf_save_fail
    monkeypatch.setitem(sys.modules, "pxr.Sdf", fake_sdf_save_fail)

    res_save = load_and_call(
        "maya-geometry/scripts/export_usd.py",
        _make_cmds(),
        "main",
        file_path=str(out_path),
        overwrite=True,
    )
    assert res_save["success"] is False
    assert "rebase" in res_save["message"].lower()
    assert out_path.read_bytes() == b"original-usd"
    assert [p for p in tmp_path.iterdir() if p != out_path] == []

    # 3. export_materials=True with pxr.Sdf missing -> fail closed; export_materials=False -> succeeds.
    monkeypatch.setitem(sys.modules, "pxr", None)
    monkeypatch.setitem(sys.modules, "pxr.Sdf", None)
    res_no_pxr = load_and_call(
        "maya-geometry/scripts/export_usd.py",
        _make_cmds(),
        "main",
        file_path=str(out_path),
        overwrite=True,
        export_materials=True,
    )
    assert res_no_pxr["success"] is False
    assert "rebase" in res_no_pxr["message"].lower()
    assert out_path.read_bytes() == b"original-usd"

    res_no_mat = load_and_call(
        "maya-geometry/scripts/export_usd.py",
        _make_cmds(),
        "main",
        file_path=str(out_path),
        overwrite=True,
        export_materials=False,
    )
    assert res_no_mat["success"] is True, res_no_mat

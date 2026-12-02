"""Bake ambient occlusion to a texture using an Arnold aiAmbientOcclusion shader."""

# Import future modules
from __future__ import annotations

# Import built-in modules
import os
from typing import List, Optional

# Import local modules
from dcc_mcp_core.skill import skill_entry, skill_error, skill_exception, skill_success


def _ensure_mtoa_loaded(cmds) -> bool:
    """Load Arnold (``mtoa``) when available and confirm it is loaded."""
    try:
        if not cmds.pluginInfo("mtoa", q=True, loaded=True):
            cmds.loadPlugin("mtoa", quiet=True)
        return bool(cmds.pluginInfo("mtoa", q=True, loaded=True))
    except Exception:
        return False


def bake_ambient_occlusion(
    objects: Optional[List[str]] = None,
    output_dir: str = "/tmp",
    resolution: int = 1024,
    samples: int = 64,
    max_distance: float = 0.0,
    file_format: str = "png",
) -> dict:
    """Bake ambient occlusion to a texture.

    Creates a temporary Arnold ``aiAmbientOcclusion`` shader, assigns it to the
    target objects, bakes via ``convertSolidTx``, then restores the original
    shading and cleans up temporary nodes.

    Args:
        objects: List of mesh or transform names to bake AO for.  If ``None``,
            uses the current selection.
        output_dir: Directory for output images.  Default: ``"/tmp"``.
        resolution: Texture resolution in pixels (square).  Default: ``1024``.
        samples: Number of AO ray samples.  Default: ``64``.
        max_distance: Maximum ray distance (0 = unlimited).  Default: ``0.0``.
        file_format: Image format.  Default: ``"png"``.

    Returns:
        ToolResult dict with ``baked_files``, ``objects``, ``resolution``.
    """

    try:
        import maya.cmds as cmds  # noqa: PLC0415

        targets = objects or (cmds.ls(selection=True) or [])
        if not targets:
            return skill_error(
                "No objects specified",
                "Provide 'objects' or select meshes",
            )

        if not _ensure_mtoa_loaded(cmds):
            return skill_error(
                "Arnold (mtoa) plugin is required for ambient occlusion baking",
                "Legacy mental-ray shaders were removed from Maya; load the mtoa plugin before baking AO.",
                error_code="ARNOLD_UNAVAILABLE",
                possible_solutions=[
                    "Load the Arnold plugin via maya_plugins__load_plugin or maya_scripting__load_plugin(plugin_name='mtoa').",
                    "Verify MtoA is installed for this Maya version.",
                ],
            )

        if not os.path.isdir(output_dir):
            os.makedirs(output_dir)

        ao_shader = None
        ao_sg = None
        original_assignments = {}
        baked_files = []

        try:
            ao_shader = cmds.shadingNode("aiAmbientOcclusion", asShader=True, name="_tmp_ao_shader")
            cmds.setAttr("{}.samples".format(ao_shader), samples)
            if max_distance and max_distance > 0.0:
                cmds.setAttr("{}.farClip".format(ao_shader), float(max_distance))
            ao_sg = cmds.sets(renderable=True, noSurfaceShader=True, empty=True, name="_tmp_ao_sg")
            cmds.connectAttr(
                "{}.outColor".format(ao_shader),
                "{}.surfaceShader".format(ao_sg),
                force=True,
            )

            for obj in targets:
                if not cmds.objExists(obj):
                    continue
                sgs = (
                    cmds.listConnections(
                        cmds.listHistory(obj, pruneDagObjects=True) or [],
                        type="shadingEngine",
                    )
                    or []
                )
                original_assignments[obj] = sgs[0] if sgs else "initialShadingGroup"

                out_file = os.path.join(output_dir, "{}_ao.{}".format(obj.replace(":", "_"), file_format))
                cmds.sets(obj, edit=True, forceElement=ao_sg)
                cmds.convertSolidTx(
                    ao_shader,
                    obj,
                    fileFormat=file_format,
                    fileImageName=out_file,
                    resolutionX=resolution,
                    resolutionY=resolution,
                    antiAlias=True,
                )
                if os.path.isfile(out_file) and os.path.getsize(out_file) > 0:
                    baked_files.append(out_file)
        finally:
            for obj, sg in original_assignments.items():
                try:
                    cmds.sets(obj, edit=True, forceElement=sg)
                except Exception:
                    pass
            temp_nodes = [node for node in (ao_sg, ao_shader) if node]
            if temp_nodes:
                try:
                    cmds.delete(*temp_nodes)
                except Exception:
                    pass

        if not baked_files:
            return skill_error(
                "Ambient occlusion bake produced no non-empty output files",
                "Verify target objects exist, have valid UVs, and convertSolidTx wrote non-empty files.",
                error_code="EMPTY_AO_BAKE",
                objects=targets,
                output_dir=output_dir,
            )

        return skill_success(
            "Baked AO for {} object(s)".format(len(baked_files)),
            prompt="Use bake_lighting to bake full lighting or transfer_maps for normals.",
            baked_files=baked_files,
            objects=targets,
            resolution=resolution,
            backend="maya.arnold.aiAmbientOcclusion",
        )
    except ImportError:
        return skill_error("Maya not available", "maya.cmds could not be imported")
    except Exception as exc:
        return skill_exception(exc, message="Failed to bake ambient occlusion")


@skill_entry
def main(**kwargs):
    return bake_ambient_occlusion(**kwargs)


if __name__ == "__main__":
    from dcc_mcp_core.skill import run_main

    run_main(main)

"""Capture one selected mesh and, by explicit request, the current viewport."""

from __future__ import annotations

import os
from typing import Optional

from dcc_mcp_core.skill import skill_entry, skill_error, skill_success

from dcc_mcp_maya._model_views_geometry import current_viewport, extract_mesh
from dcc_mcp_maya._scene_context_values import node_uuid, resolve_exact_node, validate_node_name


def get_model_views(node_name: Optional[str] = None, include_viewport: bool = False) -> dict:
    """Read geometry once for a background projection. No viewport pixels by default."""
    if type(include_viewport) is not bool:
        return skill_error("Invalid include_viewport", "Expected a boolean")
    if node_name is not None and validate_node_name(node_name):
        return skill_error("Invalid node", "Provide an exact mesh path or select one object.")
    try:
        import maya.cmds as cmds  # noqa: PLC0415

        if node_name is None:
            selected = cmds.ls(selection=True, long=True, head=2) or []
            if len(selected) != 1:
                return skill_error("No single selection", "Select exactly one mesh.")
            node_name = selected[0]
        resolved, error = resolve_exact_node(cmds, node_name)
        if error or not resolved:
            return skill_error("Unknown or ambiguous object", "Use one exact mesh path.")
        identity = node_uuid(cmds, resolved)
        path = cmds.file(query=True, sceneName=True) or ""
        frame = cmds.currentTime(query=True)
        scene = {
            "file_basename": os.path.basename(path.replace("\\", "/")) or "Untitled",
            "frame": frame,
            "modified": bool(cmds.file(query=True, modified=True)),
            "up_axis": cmds.upAxis(query=True, axis=True),
            "linear_unit": cmds.currentUnit(query=True, linear=True),
        }
        missing = []
        mesh = None
        try:
            mesh = extract_mesh(cmds, resolved)
        except ValueError as exc:
            if str(exc) not in ("mesh_size_limit", "triangle_limit"):
                return skill_error("No supported mesh", "Choose one unambiguous, non-intermediate mesh.")
            missing.append(str(exc))
        viewport = None
        if include_viewport:
            try:
                viewport = current_viewport(cmds)
            except (AttributeError, ImportError, OSError, RuntimeError, TypeError, ValueError):
                missing.append("viewport_unavailable")
        else:
            missing.append("viewport_not_requested")
        if (
            not identity
            or node_uuid(cmds, resolved) != identity
            or cmds.currentTime(query=True) != frame
            or (cmds.file(query=True, sceneName=True) or "") != path
        ):
            return skill_error("Stale object", "Scene, time or object changed during inspection.")
        return skill_success(
            "Bounded model evidence collected",
            schema="dcc-mesh-evidence-v1",
            node=resolved,
            node_uuid=identity,
            scene=scene,
            mesh=mesh,
            viewport=viewport,
            unavailable=missing,
        )
    except (ImportError, RuntimeError, TypeError, ValueError, OverflowError, IndexError):
        return skill_error("Cannot read the selected mesh", "No visual conclusion is available.")


@skill_entry
def main(**kwargs) -> dict:
    return get_model_views(**kwargs)


if __name__ == "__main__":
    from dcc_mcp_core.skill import run_main

    run_main(main)

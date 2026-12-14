"""Return bounded, read-only scene evidence for model judgement."""

from __future__ import annotations

import math
import os
from typing import Any, Dict, Optional

from dcc_mcp_core.skill import skill_entry, skill_error, skill_exception, skill_success

from dcc_mcp_maya._scene_context_values import (
    attribute_definitions,
    connections,
    node_uuid,
    resolve_exact_node,
    scalar_or_vector,
    validate_attribute,
    validate_node_name,
)

DEFAULT_MAX_NODES = 40
MAX_MAX_NODES = 80
MAX_ATTRIBUTE_DEFINITIONS = 32
MAX_CONNECTIONS = 32


def _safe_call(default: Any, function: Any, *args: Any, **kwargs: Any) -> Any:
    try:
        return function(*args, **kwargs)
    except Exception:
        return default


def _scene_basename(cmds: Any) -> str:
    path = _safe_call(None, cmds.file, query=True, sceneName=True)
    if not isinstance(path, str) or not path or path == "<unsaved>":
        return "Untitled"
    return os.path.basename(path.replace("\\", "/")) or "Untitled"


def _selection(cmds: Any, limit: int) -> Dict[str, Any]:
    raw = _safe_call([], cmds.ls, selection=True, long=True, head=limit + 1) or []
    selection = [str(node) for node in raw]
    return {
        "nodes": selection[:limit],
        "count": len(selection),
        "omitted": max(0, len(selection) - limit),
        "truncated": len(selection) > limit,
        "count_is_lower_bound": len(selection) > limit,
    }


def _outline(cmds: Any, limit: int) -> Dict[str, Any]:
    # Maya 2025 mayapy can return [] for ls(type=..., long=True, head=N) even
    # when transforms exist. Enumerate without ``head`` and bound the result in
    # Python instead; a failed enumeration is reported as unavailable, never as
    # a confirmed empty scene.
    unavailable = set()  # type: set
    try:
        transforms = cmds.ls(type="transform", long=True)
    except Exception:
        transforms = None
    if not isinstance(transforms, (list, tuple)):
        unavailable.add("outline_unavailable")
        return {
            "nodes": [],
            "omitted": None,
            "truncated": None,
            "omitted_is_lower_bound": None,
            "unavailable": sorted(unavailable),
        }

    nodes = []  # type: List[Dict[str, Any]]

    for long_name in [str(node) for node in transforms[:limit]]:
        parents = _safe_call([], cmds.listRelatives, long_name, parent=True, fullPath=True) or []
        item = {
            "node": long_name,
            "parent": str(parents[0]) if parents else None,
            "type": _safe_call(None, cmds.objectType, long_name),
        }  # type: Dict[str, Any]
        if _safe_call(False, cmds.attributeQuery, "visibility", node=long_name, exists=True):
            item["visibility"] = _safe_call(None, cmds.getAttr, long_name + ".visibility")
        else:
            unavailable.add("node_visibility")
        nodes.append(item)

    omitted = max(0, len(transforms) - len(nodes))
    return {
        "nodes": nodes,
        "omitted": omitted,
        "truncated": omitted > 0,
        "omitted_is_lower_bound": omitted > 0,
        "unavailable": sorted(unavailable),
    }


def _target(
    cmds: Any,
    node: str,
    attribute: Optional[str],
    unavailable: set,
) -> Dict[str, Any]:
    result = {"node": node}  # type: Dict[str, Any]
    result["type"] = _safe_call(None, cmds.objectType, node)
    result["node_uuid"] = node_uuid(cmds, node)
    parents = _safe_call([], cmds.listRelatives, node, parent=True, fullPath=True) or []
    result["parent"] = str(parents[0]) if parents else None
    result["visibility"] = _safe_call(None, cmds.getAttr, node + ".visibility")

    bounds = _safe_call(None, cmds.exactWorldBoundingBox, node)
    if isinstance(bounds, (list, tuple)) and len(bounds) == 6 and all(math.isfinite(v) for v in bounds):
        values = [float(value) for value in bounds[:6]]
        result["bounds"] = {
            "min": values[:3],
            "max": values[3:6],
            "size": [values[3] - values[0], values[4] - values[1], values[5] - values[2]],
        }
    else:
        unavailable.add("target_bounds")

    definitions, definition_unavailable, omitted = attribute_definitions(cmds, node, MAX_ATTRIBUTE_DEFINITIONS)
    result["user_defined_attributes"] = definitions
    result["user_defined_attributes_omitted"] = omitted
    unavailable.update(definition_unavailable)

    if attribute:
        result["attribute_name"] = attribute
        value, value_unavailable = scalar_or_vector(cmds, node, attribute)
        unavailable.update(value_unavailable)
        if value is not None:
            result["attribute"] = value
        topology, topology_unavailable = (
            connections(cmds, node + "." + attribute, MAX_CONNECTIONS)
            if "attribute_missing" not in value_unavailable
            else ({}, ["attribute_connections"])
        )
        result["attribute_connections"] = topology
        unavailable.update(topology_unavailable)
    return result


def get_scene_context(
    node_name: Optional[str] = None,
    attribute: Optional[str] = None,
    max_nodes: int = DEFAULT_MAX_NODES,
) -> dict:
    """Collect bounded scene structure and safe evidence for one exact node."""
    if node_name is not None and validate_node_name(node_name):
        return skill_error("Invalid node_name", "Use an exact object name or DAG path.")
    error = validate_attribute(attribute) if attribute is not None else None
    if error is not None:
        return skill_error("Invalid attribute", error)
    if isinstance(max_nodes, bool) or not isinstance(max_nodes, int) or not 1 <= max_nodes <= MAX_MAX_NODES:
        return skill_error("Invalid max_nodes", "max_nodes must be an integer from 1 to 80")

    try:
        import maya.cmds as cmds  # noqa: PLC0415
    except ImportError:
        return skill_error("Maya not available", "maya.cmds could not be imported")

    unavailable = set()  # type: set
    selection_limit = min(max_nodes, MAX_MAX_NODES)
    try:
        # A failed query is unknown, not "clean": keep ``None`` and mark it so
        # consumers cannot mistake an error for a confirmed unmodified scene.
        modified = _safe_call(None, cmds.file, query=True, modified=True)
        if modified is None:
            unavailable.add("scene_modified")
        else:
            modified = bool(modified)
        scene = {
            "file_basename": _scene_basename(cmds),
            "modified": modified,
            "up_axis": _safe_call(None, cmds.upAxis, query=True, axis=True),
            "linear_unit": _safe_call(None, cmds.currentUnit, query=True, linear=True),
            "frame": _safe_call(None, cmds.currentTime, query=True),
        }
        selection = _selection(cmds, selection_limit)
        outline = _outline(cmds, max_nodes)
        unavailable.update(outline.pop("unavailable"))

        target = None  # type: Optional[Dict[str, Any]]
        if node_name is not None:
            resolved, error = resolve_exact_node(cmds, node_name)
            if error is not None:
                return skill_error("Ambiguous node_name", error)
            target = _target(cmds, resolved, attribute, unavailable)
        elif selection["count"] == 1 and not selection["truncated"]:
            resolved, error = resolve_exact_node(cmds, selection["nodes"][0])
            if error is None:
                target = _target(cmds, resolved, attribute, unavailable)
            else:
                unavailable.add("selection_target_ambiguous")
        elif selection["count"] > 1 or attribute:
            unavailable.add("selection_target_ambiguous")

        if attribute and target is None:
            return skill_error("No unique target", "Select one node or provide node_name.")
        mesh_count = _safe_call(None, cmds.ls, type="mesh", head=4097)
        mesh_count = len(mesh_count) if isinstance(mesh_count, (list, tuple)) else None
        if mesh_count is not None and mesh_count > 4096:
            unavailable.add("mesh_count_limit")
            mesh_count = None
        if mesh_count is None:
            unavailable.add("mesh_count")

        context = {
            "scene": scene,
            "selection": selection,
            "outline": outline,
            "target": target,
            "mesh_count": mesh_count,
            "unavailable": sorted(unavailable),
        }
        return skill_success("Scene context collected", **context)
    except Exception as exc:
        return skill_exception(exc, message="Failed to collect scene context")


@skill_entry
def main(**kwargs) -> dict:
    """Entry point; delegates to :func:`get_scene_context`."""
    return get_scene_context(**kwargs)


if __name__ == "__main__":
    from dcc_mcp_core.skill import run_main

    run_main(main)

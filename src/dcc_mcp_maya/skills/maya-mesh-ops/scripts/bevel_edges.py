"""Bevel specified polygon edges on a Maya mesh."""

from __future__ import annotations

import math
from typing import List

from dcc_mcp_core.skill import skill_entry, skill_error, skill_exception, skill_success

from dcc_mcp_maya.api import validate_node_exists

_MAX_EDGES = 4096
_MAX_SEGMENTS = 32


def _validate_indices(indices: object, label: str) -> List[int]:
    if not isinstance(indices, (list, tuple)) or not 1 <= len(indices) <= _MAX_EDGES:
        raise ValueError("{} must contain 1 through {} integer indices".format(label, _MAX_EDGES))
    seen = set()
    cleaned: List[int] = []
    for idx in indices:
        if isinstance(idx, bool) or not isinstance(idx, int) or idx < 0:
            raise ValueError("{} must contain non-negative integer indices".format(label))
        if idx not in seen:
            seen.add(idx)
            cleaned.append(idx)
    return cleaned


def bevel_edges(
    object_name: str,
    edge_indices: List[int],
    fraction: float = 0.2,
    segments: int = 1,
    depth: float = 1.0,
    chamfer: bool = True,
) -> dict:
    """Bevel specified polygon edges on ``object_name``."""
    try:
        import maya.cmds as cmds  # noqa: PLC0415

        if not isinstance(object_name, str) or not object_name.strip():
            return skill_error("Invalid object_name", "object_name must be a non-empty Maya mesh name")
        try:
            indices = _validate_indices(edge_indices, "edge_indices")
        except ValueError as exc:
            return skill_error("Invalid edge_indices", str(exc))

        if isinstance(fraction, bool) or not isinstance(fraction, (int, float)) or not math.isfinite(float(fraction)):
            return skill_error("Invalid fraction", "fraction must be a finite number in (0, 1]")
        if not 0.0 < float(fraction) <= 1.0:
            return skill_error("Invalid fraction", "fraction must be > 0 and <= 1.0")
        if isinstance(segments, bool) or not isinstance(segments, int) or not 1 <= segments <= _MAX_SEGMENTS:
            return skill_error(
                "Invalid segments", "segments must be an integer from 1 through {}".format(_MAX_SEGMENTS)
            )
        if isinstance(depth, bool) or not isinstance(depth, (int, float)) or not math.isfinite(float(depth)):
            return skill_error("Invalid depth", "depth must be a finite number")

        err = validate_node_exists(cmds, object_name)
        if err:
            return err

        before_edges = cmds.polyEvaluate(object_name, edge=True)
        if isinstance(before_edges, int) and any(idx >= before_edges for idx in indices):
            return skill_error(
                "Edge index out of range",
                "All edge_indices must be < {}".format(before_edges),
                object_name=object_name,
                edge_count=before_edges,
            )

        components = ["{}.e[{}]".format(object_name, idx) for idx in indices]
        bevel_nodes = (
            cmds.polyBevel3(
                *components,
                fraction=float(fraction),
                offsetAsFraction=True,
                segments=segments,
                depth=float(depth),
                chamfer=bool(chamfer),
                constructionHistory=True,
            )
            or []
        )
        bevel_node = str(bevel_nodes[0]) if bevel_nodes else None
        after_edges = cmds.polyEvaluate(object_name, edge=True)
        after_faces = cmds.polyEvaluate(object_name, face=True)

        return skill_success(
            "Beveled {} edge(s) on '{}'".format(len(indices), object_name),
            prompt="Use cleanup_mesh or freeze_transforms before export.",
            object_name=object_name,
            bevel_node=bevel_node,
            beveled_edge_count=len(indices),
            previous_edge_count=before_edges if isinstance(before_edges, int) else None,
            edge_count=after_edges if isinstance(after_edges, int) else None,
            face_count=after_faces if isinstance(after_faces, int) else None,
            verified=True,
        )
    except ImportError:
        return skill_error("Maya not available", "maya.cmds could not be imported")
    except Exception as exc:
        return skill_exception(exc, message="Failed to bevel edges on '{}'".format(object_name))


@skill_entry
def main(**kwargs) -> dict:
    """Entry point; delegates to :func:`bevel_edges`."""
    return bevel_edges(**kwargs)


if __name__ == "__main__":
    from dcc_mcp_core.skill import run_main

    run_main(main)

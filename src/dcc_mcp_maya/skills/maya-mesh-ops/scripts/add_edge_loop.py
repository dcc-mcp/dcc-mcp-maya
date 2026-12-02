"""Insert an edge loop along a polygon edge ring using polySplitRing."""

from __future__ import annotations

import math

from dcc_mcp_core.skill import skill_entry, skill_error, skill_exception, skill_success

from dcc_mcp_maya.api import validate_node_exists


def add_edge_loop(
    object_name: str,
    edge_index: int,
    weight: float = 0.5,
) -> dict:
    """Insert one edge loop crossing ``object_name.e[edge_index]``."""
    try:
        import maya.cmds as cmds  # noqa: PLC0415

        if not isinstance(object_name, str) or not object_name.strip():
            return skill_error("Invalid object_name", "object_name must be a non-empty Maya mesh name")
        if isinstance(edge_index, bool) or not isinstance(edge_index, int) or edge_index < 0:
            return skill_error("Invalid edge_index", "edge_index must be a non-negative integer")
        if isinstance(weight, bool) or not isinstance(weight, (int, float)) or not math.isfinite(float(weight)):
            return skill_error("Invalid weight", "weight must be a finite number in (0, 1)")
        fweight = float(weight)
        if not 0.0 < fweight < 1.0:
            return skill_error("Invalid weight", "weight must be strictly between 0.0 and 1.0")

        err = validate_node_exists(cmds, object_name)
        if err:
            return err

        before_edges = cmds.polyEvaluate(object_name, edge=True)
        if isinstance(before_edges, int) and edge_index >= before_edges:
            return skill_error(
                "Edge index out of range",
                "edge_index must be < {}".format(before_edges),
                object_name=object_name,
                edge_count=before_edges,
            )

        edge_component = "{}.e[{}]".format(object_name, edge_index)
        split_nodes = (
            cmds.polySplitRing(
                edge_component,
                splitType=2,
                weight=fweight,
                smoothingAngle=30.0,
                fixQuads=True,
                insertWithEdgeFlow=False,
            )
            or []
        )
        split_node = str(split_nodes[0]) if split_nodes else None
        after_edges = cmds.polyEvaluate(object_name, edge=True)
        after_faces = cmds.polyEvaluate(object_name, face=True)

        return skill_success(
            "Inserted edge loop at '{}' (weight={})".format(edge_component, fweight),
            prompt="Use bevel_edges or extrude_faces to refine the new loop.",
            object_name=object_name,
            edge_index=edge_index,
            weight=fweight,
            split_node=split_node,
            previous_edge_count=before_edges if isinstance(before_edges, int) else None,
            edge_count=after_edges if isinstance(after_edges, int) else None,
            face_count=after_faces if isinstance(after_faces, int) else None,
            verified=True,
        )
    except ImportError:
        return skill_error("Maya not available", "maya.cmds could not be imported")
    except Exception as exc:
        return skill_exception(exc, message="Failed to insert edge loop on '{}'".format(object_name))


@skill_entry
def main(**kwargs) -> dict:
    """Entry point; delegates to :func:`add_edge_loop`."""
    return add_edge_loop(**kwargs)


if __name__ == "__main__":
    from dcc_mcp_core.skill import run_main

    run_main(main)

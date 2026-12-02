"""Perform a typed polygon boolean operation (union, difference, intersection)."""

from __future__ import annotations

from typing import Optional

from dcc_mcp_core.skill import skill_entry, skill_error, skill_exception, skill_success

from dcc_mcp_maya.api import validate_node_exists

_OPERATIONS = {
    "union": 1,
    "difference": 2,
    "intersection": 3,
}


def boolean_op(
    target: str,
    cutter: str,
    operation: str = "difference",
    name: Optional[str] = None,
    classification: int = 2,
) -> dict:
    """Apply a polygon boolean operation between ``target`` and ``cutter``."""
    try:
        import maya.cmds as cmds  # noqa: PLC0415

        if not isinstance(target, str) or not target.strip():
            return skill_error("Invalid target", "target must be a non-empty Maya mesh name")
        if not isinstance(cutter, str) or not cutter.strip():
            return skill_error("Invalid cutter", "cutter must be a non-empty Maya mesh name")
        if target == cutter:
            return skill_error("Invalid boolean operands", "target and cutter must be distinct meshes")
        if operation not in _OPERATIONS:
            return skill_error(
                "Unsupported boolean operation",
                "operation must be one of: {}".format(", ".join(sorted(_OPERATIONS))),
            )
        if isinstance(classification, bool) or classification not in (1, 2):
            return skill_error("Invalid classification", "classification must be 1 (normal) or 2 (edge)")

        for node in (target, cutter):
            err = validate_node_exists(cmds, node)
            if err:
                return err

        op_code = _OPERATIONS[operation]
        bool_fn = getattr(cmds, "polyCBoolOp", None) or getattr(cmds, "polyBoolOp")
        kwargs = {
            "op": op_code,
            "classification": classification,
            "constructionHistory": False,
        }
        if name:
            kwargs["name"] = name
        result = bool_fn(target, cutter, **kwargs) or []
        if not result:
            return skill_error(
                "Boolean operation produced no mesh",
                "Verify target and cutter are closed manifold polygon meshes.",
                target=target,
                cutter=cutter,
                operation=operation,
            )

        result_mesh = str(result[0])
        if not cmds.objExists(result_mesh):
            return skill_error(
                "Boolean result mesh missing on readback",
                "Maya did not retain the boolean output mesh.",
                result_mesh=result_mesh,
            )
        face_count = cmds.polyEvaluate(result_mesh, face=True)
        vertex_count = cmds.polyEvaluate(result_mesh, vertex=True)

        return skill_success(
            "Applied boolean '{}' on '{}' with '{}'".format(operation, target, cutter),
            prompt="Use cleanup_mesh to inspect and clean non-manifold geometry after boolean.",
            object_name=result_mesh,
            target=target,
            cutter=cutter,
            operation=operation,
            face_count=face_count if isinstance(face_count, int) else None,
            vertex_count=vertex_count if isinstance(vertex_count, int) else None,
            verified=True,
        )
    except ImportError:
        return skill_error("Maya not available", "maya.cmds could not be imported")
    except Exception as exc:
        return skill_exception(exc, message="Failed to perform boolean '{}' on '{}'".format(operation, target))


@skill_entry
def main(**kwargs) -> dict:
    """Entry point; delegates to :func:`boolean_op`."""
    return boolean_op(**kwargs)


if __name__ == "__main__":
    from dcc_mcp_core.skill import run_main

    run_main(main)

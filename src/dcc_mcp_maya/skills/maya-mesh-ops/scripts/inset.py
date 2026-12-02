"""Inset specified polygon faces on a Maya mesh."""

from __future__ import annotations

import math
from typing import List

from dcc_mcp_core.skill import skill_entry, skill_error, skill_exception, skill_success

from dcc_mcp_maya.api import validate_node_exists

_MAX_FACES = 4096


def _validate_indices(indices: object, label: str) -> List[int]:
    if not isinstance(indices, (list, tuple)) or not 1 <= len(indices) <= _MAX_FACES:
        raise ValueError("{} must contain 1 through {} integer indices".format(label, _MAX_FACES))
    seen = set()
    cleaned: List[int] = []
    for idx in indices:
        if isinstance(idx, bool) or not isinstance(idx, int) or idx < 0:
            raise ValueError("{} must contain non-negative integer indices".format(label))
        if idx not in seen:
            seen.add(idx)
            cleaned.append(idx)
    return cleaned


def inset(
    object_name: str,
    face_indices: List[int],
    offset: float = 0.1,
    thickness: float = 0.0,
    keep_faces_together: bool = True,
) -> dict:
    """Inset specified polygon faces on ``object_name`` using ``polyExtrudeFacet``."""
    try:
        import maya.cmds as cmds  # noqa: PLC0415

        if not isinstance(object_name, str) or not object_name.strip():
            return skill_error("Invalid object_name", "object_name must be a non-empty Maya mesh name")
        try:
            indices = _validate_indices(face_indices, "face_indices")
        except ValueError as exc:
            return skill_error("Invalid face_indices", str(exc))

        if isinstance(offset, bool) or not isinstance(offset, (int, float)) or not math.isfinite(float(offset)):
            return skill_error("Invalid offset", "offset must be a positive finite number")
        if float(offset) <= 0.0:
            return skill_error("Invalid offset", "offset must be greater than 0")
        if (
            isinstance(thickness, bool)
            or not isinstance(thickness, (int, float))
            or not math.isfinite(float(thickness))
        ):
            return skill_error("Invalid thickness", "thickness must be a finite number")

        err = validate_node_exists(cmds, object_name)
        if err:
            return err

        before_faces = cmds.polyEvaluate(object_name, face=True)
        if isinstance(before_faces, int) and any(idx >= before_faces for idx in indices):
            return skill_error(
                "Face index out of range",
                "All face_indices must be < {}".format(before_faces),
                object_name=object_name,
                face_count=before_faces,
            )

        components = ["{}.f[{}]".format(object_name, idx) for idx in indices]
        inset_nodes = (
            cmds.polyExtrudeFacet(
                *components,
                offset=float(offset),
                thickness=float(thickness),
                keepFacesTogether=bool(keep_faces_together),
                constructionHistory=True,
            )
            or []
        )
        inset_node = str(inset_nodes[0]) if inset_nodes else None
        after_faces = cmds.polyEvaluate(object_name, face=True)

        return skill_success(
            "Inset {} face(s) on '{}' (offset={})".format(len(indices), object_name, float(offset)),
            prompt="Use extrude_faces on the inner faces or bevel_edges on border edges.",
            object_name=object_name,
            inset_node=inset_node,
            offset=float(offset),
            inset_face_count=len(indices),
            previous_face_count=before_faces if isinstance(before_faces, int) else None,
            face_count=after_faces if isinstance(after_faces, int) else None,
            verified=True,
        )
    except ImportError:
        return skill_error("Maya not available", "maya.cmds could not be imported")
    except Exception as exc:
        return skill_exception(exc, message="Failed to inset faces on '{}'".format(object_name))


@skill_entry
def main(**kwargs) -> dict:
    """Entry point; delegates to :func:`inset`."""
    return inset(**kwargs)


if __name__ == "__main__":
    from dcc_mcp_core.skill import run_main

    run_main(main)

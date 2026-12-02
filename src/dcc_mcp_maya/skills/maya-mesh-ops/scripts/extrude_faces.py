"""Extrude specified polygon faces on a Maya mesh."""

from __future__ import annotations

import math
from typing import List

from dcc_mcp_core.skill import skill_entry, skill_error, skill_exception, skill_success

from dcc_mcp_maya.api import validate_node_exists

_MAX_FACES = 4096
_MAX_DIVISIONS = 32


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


def extrude_faces(
    object_name: str,
    face_indices: List[int],
    thickness: float = 0.0,
    offset: float = 0.0,
    local_translate_z: float = 0.0,
    divisions: int = 1,
    keep_faces_together: bool = True,
) -> dict:
    """Extrude specified polygon faces on ``object_name``."""
    try:
        import maya.cmds as cmds  # noqa: PLC0415

        if not isinstance(object_name, str) or not object_name.strip():
            return skill_error("Invalid object_name", "object_name must be a non-empty Maya mesh name")
        try:
            indices = _validate_indices(face_indices, "face_indices")
        except ValueError as exc:
            return skill_error("Invalid face_indices", str(exc))

        for fname, fval in (("thickness", thickness), ("offset", offset), ("local_translate_z", local_translate_z)):
            if isinstance(fval, bool) or not isinstance(fval, (int, float)) or not math.isfinite(float(fval)):
                return skill_error("Invalid {}".format(fname), "{} must be a finite number".format(fname))
        if isinstance(divisions, bool) or not isinstance(divisions, int) or not 1 <= divisions <= _MAX_DIVISIONS:
            return skill_error(
                "Invalid divisions", "divisions must be an integer from 1 through {}".format(_MAX_DIVISIONS)
            )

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
        extrude_nodes = (
            cmds.polyExtrudeFacet(
                *components,
                localTranslateZ=float(local_translate_z),
                thickness=float(thickness),
                offset=float(offset),
                divisions=divisions,
                keepFacesTogether=bool(keep_faces_together),
                constructionHistory=True,
            )
            or []
        )
        extrude_node = str(extrude_nodes[0]) if extrude_nodes else None
        after_faces = cmds.polyEvaluate(object_name, face=True)
        after_verts = cmds.polyEvaluate(object_name, vertex=True)

        return skill_success(
            "Extruded {} face(s) on '{}'".format(len(indices), object_name),
            prompt="Use bevel_edges or inset to refine topology.",
            object_name=object_name,
            extrude_node=extrude_node,
            extruded_face_count=len(indices),
            previous_face_count=before_faces if isinstance(before_faces, int) else None,
            face_count=after_faces if isinstance(after_faces, int) else None,
            vertex_count=after_verts if isinstance(after_verts, int) else None,
            verified=True,
        )
    except ImportError:
        return skill_error("Maya not available", "maya.cmds could not be imported")
    except Exception as exc:
        return skill_exception(exc, message="Failed to extrude faces on '{}'".format(object_name))


@skill_entry
def main(**kwargs) -> dict:
    """Entry point; delegates to :func:`extrude_faces`."""
    return extrude_faces(**kwargs)


if __name__ == "__main__":
    from dcc_mcp_core.skill import run_main

    run_main(main)

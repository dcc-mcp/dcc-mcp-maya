"""Create an oriented Maya joint chain from an ordered list of world positions."""

# Import future modules
from __future__ import annotations

# Import built-in modules
import math
from typing import List, Optional, Sequence

# Import local modules
from dcc_mcp_core.skill import skill_entry, skill_error, skill_exception, skill_success

_MIN_JOINTS = 2
_MAX_JOINTS = 128
_VALID_ORIENT_MODES = frozenset({"xyz", "yzx", "zxy", "zyx", "yxz", "xzy", "none"})
_VALID_SECONDARY_AXES = frozenset({"xup", "xdown", "yup", "ydown", "zup", "zdown", "none"})


def _validate_positions(positions: object) -> Optional[List[List[float]]]:
    if not isinstance(positions, (list, tuple)) or not _MIN_JOINTS <= len(positions) <= _MAX_JOINTS:
        return None
    normalized: List[List[float]] = []
    for item in positions:
        if not isinstance(item, (list, tuple)) or len(item) != 3:
            return None
        coords: List[float] = []
        for val in item:
            if isinstance(val, bool) or not isinstance(val, (int, float)):
                return None
            fval = float(val)
            if not math.isfinite(fval):
                return None
            coords.append(fval)
        normalized.append(coords)
    return normalized


def create_joint_chain(
    positions: Sequence[Sequence[float]],
    name_prefix: str = "joint",
    orient_joint: str = "xyz",
    secondary_axis_orient: str = "yup",
    parent: Optional[str] = None,
    radius: Optional[float] = None,
) -> dict:
    """Create a connected Maya joint chain from ``positions`` and orient it."""

    created_joints: List[str] = []
    cmds = None
    try:
        import maya.cmds as cmds  # noqa: PLC0415

        normalized_positions = _validate_positions(positions)
        if normalized_positions is None:
            return skill_error(
                "Invalid joint positions",
                "positions must contain {} through {} finite [x, y, z] coordinates".format(_MIN_JOINTS, _MAX_JOINTS),
            )
        if not isinstance(name_prefix, str) or not name_prefix.strip() or len(name_prefix) > 128:
            return skill_error(
                "Invalid name_prefix", "name_prefix must be a non-empty string of at most 128 characters"
            )
        if orient_joint not in _VALID_ORIENT_MODES:
            return skill_error(
                "Invalid orient_joint",
                "orient_joint must be one of: {}".format(", ".join(sorted(_VALID_ORIENT_MODES))),
            )
        if secondary_axis_orient not in _VALID_SECONDARY_AXES:
            return skill_error(
                "Invalid secondary_axis_orient",
                "secondary_axis_orient must be one of: {}".format(", ".join(sorted(_VALID_SECONDARY_AXES))),
            )
        if radius is not None:
            if isinstance(radius, bool) or not isinstance(radius, (int, float)) or not math.isfinite(float(radius)):
                return skill_error("Invalid joint radius", "radius must be a positive finite number")
            if float(radius) <= 0.0:
                return skill_error("Invalid joint radius", "radius must be greater than 0")
        if parent is not None:
            if not isinstance(parent, str) or not parent.strip() or not cmds.objExists(parent):
                return skill_error(
                    "Parent not found",
                    "'{}' does not exist in the scene".format(parent),
                    parent=parent,
                )

        if parent:
            cmds.select(parent, replace=True)
        else:
            cmds.select(clear=True)

        for idx, pos in enumerate(normalized_positions, start=1):
            joint_name = "{}_{}".format(name_prefix.strip(), idx)
            created = cmds.joint(position=(pos[0], pos[1], pos[2]), name=joint_name)
            long_matches = cmds.ls(created, long=True) or []
            canonical = str(long_matches[0]) if long_matches else str(created)
            created_joints.append(canonical)
            if radius is not None:
                cmds.setAttr("{}.radius".format(canonical), float(radius))

        if orient_joint != "none":
            cmds.joint(
                created_joints[0],
                edit=True,
                orientJoint=orient_joint,
                secondaryAxisOrient=secondary_axis_orient,
                children=True,
                zeroScaleOrient=True,
            )

        for joint in created_joints:
            if not cmds.objExists(joint):
                raise RuntimeError("Created joint '{}' missing on readback".format(joint))

        return skill_success(
            "Created {} joint chain starting at '{}'".format(len(created_joints), created_joints[0]),
            prompt="Use skin_cluster_bind or create_ik_handle to wire the chain.",
            joints=created_joints,
            root_joint=created_joints[0],
            end_joint=created_joints[-1],
            count=len(created_joints),
            orient_joint=orient_joint,
            secondary_axis_orient=secondary_axis_orient,
            parent=parent,
            verified=True,
        )
    except ImportError:
        return skill_error("Maya not available", "maya.cmds could not be imported")
    except Exception as exc:
        if cmds is not None and created_joints:
            for joint in reversed(created_joints):
                try:
                    if cmds.objExists(joint):
                        cmds.delete(joint)
                except Exception:
                    pass
        return skill_exception(exc, message="Failed to create joint chain")


@skill_entry
def main(**kwargs) -> dict:
    """Entry point; delegates to :func:`create_joint_chain`."""
    return create_joint_chain(**kwargs)


if __name__ == "__main__":
    from dcc_mcp_core.skill import run_main

    run_main(main)

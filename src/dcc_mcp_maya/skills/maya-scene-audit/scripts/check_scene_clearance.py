"""Read-only world-space clearance assertion between scene objects.

Computes the minimum distance between the axis-aligned world-space bounding
boxes of the named objects and reports pairs that fall below ``min_distance``.

Unit contract: Maya's ``exactWorldBoundingBox`` returns values in the scene's
*displayed* linear unit (verified against a real Maya host: switching
``currentUnit(linear='m')`` rescales the very same box from -0.5..0.5 to
-0.005..0.005). ``min_distance`` and all reported distances therefore use that
same displayed unit and are compared directly, so a caller reading a value in
the Maya UI can pass it straight through. The unit name is returned for
reference; never mutates the scene or writes files.
"""

from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Tuple

from dcc_mcp_core.skill import skill_entry, skill_error, skill_exception, skill_success

_MAX_OBJECTS = 256
_AXES = 3


def _query(cmds: Any, function_name: str, *args: Any, **kwargs: Any) -> Tuple[Any, bool]:
    function = getattr(cmds, function_name, None)
    if not callable(function):
        return None, False
    try:
        return function(*args, **kwargs), True
    except Exception:  # noqa: BLE001 - Maya queries fail in many unrelated ways
        return None, False


def _short_name(value: str) -> str:
    return str(value).rsplit("|", 1)[-1]


def _number(value: Any) -> Optional[float]:
    try:
        result = float(value)
    except (TypeError, ValueError):
        return None
    return result if math.isfinite(result) else None


def _vector(value: Any, length: int = 3) -> Optional[List[float]]:
    if value is None or isinstance(value, (str, bytes)):
        return None
    try:
        values = list(value)
    except TypeError:
        return None
    if len(values) < length:
        return None
    numbers = [_number(item) for item in values[:length]]
    return numbers if all(number is not None for number in numbers) else None


def _resolve_transform(cmds: Any, name: str) -> Optional[str]:
    matches, ok = _query(cmds, "ls", name, long=True)
    if not ok or not isinstance(matches, (list, tuple)) or len(matches) != 1:
        return None
    node = str(matches[0])
    # Normalize any DAG shape (mesh, curve, locator, ...) to its owning
    # transform. Callers often pass a transform and its shape together; both
    # must collapse to the same key or they become a false distinct pair.
    is_shape, shape_ok = _query(cmds, "nodeType", node, isShape=True)
    if not shape_ok:
        # Older mocks/hosts may not support isShape; fall back to the type name.
        node_type, type_ok = _query(cmds, "nodeType", node)
        is_shape = bool(type_ok and node_type and str(node_type).endswith("Shape"))
    if is_shape:
        parents, parents_ok = _query(cmds, "listRelatives", node, parent=True, fullPath=True)
        if not parents_ok or not isinstance(parents, (list, tuple)) or not parents:
            return None  # shape with no resolvable transform: reject the name
        node = str(parents[0])
    return node


def _world_bounds(cmds: Any, transform: str) -> Optional[Dict[str, List[float]]]:
    values, ok = _query(cmds, "exactWorldBoundingBox", transform)
    if not ok or not isinstance(values, (list, tuple)) or len(values) < 6:
        return None
    minimum = _vector(list(values)[:3])
    maximum = _vector(list(values)[3:6])
    if minimum is None or maximum is None:
        return None
    return {"min": minimum, "max": maximum}


def _box_distance(a: Dict[str, List[float]], b: Dict[str, List[float]]) -> float:
    """Minimum Euclidean distance between two axis-aligned boxes (0 if overlapping)."""
    squared = 0.0
    for axis in range(_AXES):
        gap = max(a["min"][axis] - b["max"][axis], b["min"][axis] - a["max"][axis], 0.0)
        squared += gap * gap
    return math.sqrt(squared)


def _scene_linear_unit(cmds: Any) -> str:
    unit, ok = _query(cmds, "currentUnit", query=True, linear=True)
    return str(unit).strip().lower() if ok and unit else "cm"


def check_scene_clearance(
    objects: List[str],
    min_distance: float,
    format: str = "json",
) -> dict:
    """Assert a minimum world-space clearance between distinct objects."""
    if not isinstance(objects, list) or len(objects) < 2 or len(objects) > _MAX_OBJECTS:
        return skill_error("Invalid objects", "objects must be a list of 2 to {} names".format(_MAX_OBJECTS))
    if any(not isinstance(name, str) or not name for name in objects):
        return skill_error("Invalid objects", "every object name must be a non-empty string")
    if isinstance(min_distance, bool) or not isinstance(min_distance, (int, float)):
        return skill_error("Invalid min_distance", "min_distance must be a finite number")
    distance = _number(min_distance)
    if distance is None or distance < 0:
        return skill_error("Invalid min_distance", "min_distance must be a finite, non-negative number")
    if format not in ("json", "summary"):
        return skill_error("Invalid format", "format must be 'json' or 'summary'")

    try:
        import maya.cmds as cmds
    except ImportError:
        return skill_error("Maya not available", "maya.cmds could not be imported")

    try:
        unit = _scene_linear_unit(cmds)

        # Deduplicate by resolved transform so shape+transform aliases, repeated
        # names, and long/short paths never create a self-comparison or a
        # vacuous zero-pair pass.
        resolved: Dict[str, str] = {}
        missing: List[str] = []
        for name in objects:
            transform = _resolve_transform(cmds, name)
            if transform is None:
                missing.append(name)
            else:
                resolved.setdefault(transform, name)
        if missing:
            return skill_error("Objects not found", "missing_objects", missing_objects=missing)
        if len(resolved) < 2:
            return skill_error(
                "Need distinct objects",
                "objects must resolve to at least two distinct transforms",
                resolved_count=len(resolved),
            )

        bounds: Dict[str, Dict[str, List[float]]] = {}
        unavailable_bounds: List[str] = []
        for transform, name in resolved.items():
            box = _world_bounds(cmds, transform)
            if box is None:
                unavailable_bounds.append(name)
            else:
                bounds[transform] = box
        if unavailable_bounds:
            return skill_error("Clearance unavailable", "bounds_unavailable", objects=unavailable_bounds)

        pairs: List[Dict[str, Any]] = []
        transforms = list(resolved)
        for i, first in enumerate(transforms):
            for second in transforms[i + 1 :]:
                measured = _box_distance(bounds[first], bounds[second])
                pairs.append(
                    {
                        "objects": [resolved[first], resolved[second]],
                        "transforms": [first, second],
                        "distance": measured,
                        "required": distance,
                        "passes": measured >= distance,
                    }
                )
        violating = [pair for pair in pairs if not pair["passes"]]
        minimum = min((pair["distance"] for pair in pairs), default=None)
        summary = "{} of {} pairs meet min_distance {} {} (minimum observed {} {})".format(
            len(pairs) - len(violating),
            len(pairs),
            distance,
            unit,
            "n/a" if minimum is None else round(minimum, 6),
            unit,
        )
        result: Dict[str, Any] = {
            "passed": not violating,
            "objects": [resolved[transform] for transform in transforms],
            "min_distance": distance,
            "linear_unit": unit,
            "distance_unit": unit,
            "pair_count": len(pairs),
            "violation_count": len(violating),
            "minimum_distance": minimum,
            "pairs": pairs,
            "violations": violating,
            "format": "json",
            "summary": summary,
        }
        if format == "summary":
            return skill_success(
                summary,
                clearance={
                    "passed": result["passed"],
                    "violation_count": result["violation_count"],
                    "minimum_distance": minimum,
                    "linear_unit": unit,
                    "format": "summary",
                },
            )
        return skill_success("Scene clearance check complete", clearance=result)
    except Exception as exc:  # noqa: BLE001
        return skill_exception(exc, message="Failed to check scene clearance")


@skill_entry
def main(**kwargs) -> dict:
    return check_scene_clearance(**kwargs)


if __name__ == "__main__":
    from dcc_mcp_core.skill import run_main

    run_main(main)

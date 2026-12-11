"""Read-only whole-scene health audit.

Surfaces reproducible, cross-object findings: default-named objects, meshes
with no material, and overlapping world-space bounding boxes (excluding
parent/child pairs).  Never mutates the scene or writes files.
"""

from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Tuple

from dcc_mcp_core.skill import skill_entry, skill_error, skill_exception, skill_success

DEFAULT_MAX_OBJECTS = 256
DEFAULT_MAX_FINDINGS = 128
_HARD_MAX_OBJECTS = 512
_HARD_MAX_FINDINGS = 512
_AXES = ((0, "x"), (1, "y"), (2, "z"))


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


def _is_default_name(short: str) -> bool:
    """Match Maya's auto-created pCube/pSphere/... default names."""
    lowered = short.lower()
    for prefix in (
        "pCube",
        "pSphere",
        "pCylinder",
        "pCone",
        "pPlane",
        "pTorus",
        "pPyramid",
        "pPipe",
        "pHelix",
        "polySurface",
    ):
        if lowered.startswith(prefix.lower()):
            rest = lowered[len(prefix) :]
            return rest.isdigit()
    return False


def _resolve_transforms(
    cmds: Any, object_names: Optional[List[str]], max_objects: int
) -> Tuple[List[str], List[str], bool]:
    """Return mesh transforms in scope, missing names, and truncation flag."""
    if object_names is not None:
        # An explicit scope is authoritative: the discovery cap applies only
        # to automatic scene-wide discovery, never to named objects.
        transforms: List[str] = []
        missing: List[str] = []
        for name in object_names:
            matches, ok = _query(cmds, "ls", name, long=True)
            if not ok or not isinstance(matches, (list, tuple)) or len(matches) != 1:
                missing.append(name)
                continue
            node = str(matches[0])
            node_type, type_ok = _query(cmds, "nodeType", node)
            if type_ok and node_type == "mesh":
                parents, parents_ok = _query(cmds, "listRelatives", node, parent=True, fullPath=True)
                if parents_ok and isinstance(parents, (list, tuple)) and parents:
                    node = str(parents[0])
            if node not in transforms:
                transforms.append(node)
        return transforms, missing, False

    meshes, ok = _query(cmds, "ls", type="mesh", long=True)
    if not ok or not isinstance(meshes, (list, tuple)):
        return [], ["Maya mesh inventory unavailable"], False
    transforms = []
    issues: List[str] = []
    truncated = False
    for shape in meshes:
        parents, parents_ok = _query(cmds, "listRelatives", shape, parent=True, fullPath=True)
        if not parents_ok or not isinstance(parents, (list, tuple)) or not parents:
            issues.append("Maya parent discovery unavailable for {}".format(shape))
            continue
        transform = str(parents[0])
        if transform not in transforms:
            if len(transforms) >= max_objects:
                truncated = True
                continue
            transforms.append(transform)
    return transforms, issues, truncated


def _child_transform_set(cmds: Any, transform: str) -> set:
    children, ok = _query(cmds, "listRelatives", transform, allDescendents=True, type="transform", fullPath=True)
    if not ok or not isinstance(children, (list, tuple)):
        return set()
    return {str(child) for child in children}


def _shading_engines(cmds: Any, shape: str) -> Optional[List[str]]:
    engines, ok = _query(cmds, "listConnections", shape + ".instObjGroups", type="shadingEngine")
    if not ok:
        return None
    if engines is None:
        return []
    if not isinstance(engines, (list, tuple)):
        return None
    return [str(engine) for engine in engines]


def _shading_engine_has_material(cmds: Any, engine: str) -> Optional[bool]:
    """Tri-state: True/False when known, None when the query is unavailable."""
    shaders, ok = _query(cmds, "listConnections", engine + ".surfaceShader")
    if not ok:
        return None  # unknown: never report a healthy or unhealthy verdict
    return bool(shaders)


def _world_bounds(cmds: Any, transform: str) -> Optional[Dict[str, List[float]]]:
    values, ok = _query(cmds, "exactWorldBoundingBox", transform)
    if not ok or not isinstance(values, (list, tuple)) or len(values) < 6:
        return None
    minimum = _vector(list(values)[:3])
    maximum = _vector(list(values)[3:6])
    if minimum is None or maximum is None:
        return None
    return {"min": minimum, "max": maximum}


def _boxes_overlap(a: Dict[str, List[float]], b: Dict[str, List[float]], tolerance: float) -> bool:
    for index, label in _AXES:
        if a["min"][index] > b["max"][index] + tolerance or b["min"][index] > a["max"][index] + tolerance:
            return False
    return True


def _finding(kind: str, **details: Any) -> Dict[str, Any]:
    result: Dict[str, Any] = {"type": kind}
    result.update(details)
    return result


def _append_bounded(findings: List[Dict[str, Any]], item: Dict[str, Any], max_findings: int) -> Tuple[bool, bool]:
    """Append a finding; return (added, limit_reached)."""
    if len(findings) >= max_findings:
        return False, True
    findings.append(item)
    return True, len(findings) >= max_findings


def _audit(cmds: Any, object_names: Optional[List[str]], max_objects: int, max_findings: int) -> Dict[str, Any]:
    transforms, scope_issues, scope_truncated = _resolve_transforms(cmds, object_names, max_objects)
    missing = scope_issues if object_names is not None else []
    unavailable: set = set()
    if scope_issues:
        unavailable.add("discovery")

    findings: List[Dict[str, Any]] = []
    truncated = scope_truncated
    default_names = 0
    missing_materials = 0
    overlap_pairs = 0

    # Parent/child pairs are excluded from overlap reporting.
    descendants = {transform: _child_transform_set(cmds, transform) for transform in transforms}
    bounds: Dict[str, Dict[str, List[float]]] = {}
    for transform in transforms:
        short = _short_name(transform)
        if _is_default_name(short):
            default_names += 1
            added, limit = _append_bounded(
                findings,
                _finding("default_name", object=short, transform=transform),
                max_findings,
            )
            if not added:
                truncated = True
            truncated = truncated or limit

        shapes, shapes_ok = _query(
            cmds, "listRelatives", transform, shapes=True, noIntermediate=True, type="mesh", fullPath=True
        )
        has_material = False
        material_query_ok = shapes_ok
        if shapes_ok and isinstance(shapes, (list, tuple)):
            for shape in shapes:
                engines = _shading_engines(cmds, str(shape))
                if engines is None:
                    material_query_ok = False
                    continue
                for engine in engines:
                    verdict = _shading_engine_has_material(cmds, engine)
                    if verdict is None:
                        material_query_ok = False
                    elif verdict:
                        has_material = True
                        break
                if has_material:
                    break
        else:
            material_query_ok = False
        if not material_query_ok:
            unavailable.add("materials")
        elif not has_material:
            missing_materials += 1
            added, limit = _append_bounded(
                findings,
                _finding("missing_material", object=short, transform=transform),
                max_findings,
            )
            if not added:
                truncated = True
            truncated = truncated or limit

        box = _world_bounds(cmds, transform)
        if box is not None:
            bounds[transform] = box
        else:
            unavailable.add("bounds")

    for i, first in enumerate(transforms):
        if first not in bounds:
            continue
        for second in transforms[i + 1 :]:
            if second not in bounds:
                continue
            if second in descendants.get(first, set()) or first in descendants.get(second, set()):
                continue
            if _boxes_overlap(bounds[first], bounds[second], 0.0):
                overlap_pairs += 1
                added, limit = _append_bounded(
                    findings,
                    _finding(
                        "overlap",
                        objects=[_short_name(first), _short_name(second)],
                        transforms=[first, second],
                    ),
                    max_findings,
                )
                if not added:
                    truncated = True
                truncated = truncated or limit

    return {
        "object_count": len(transforms),
        "default_name_count": default_names,
        "missing_material_count": missing_materials,
        "overlap_pair_count": overlap_pairs,
        "findings": findings,
        "truncated": truncated,
        "unavailable": sorted(unavailable),
        "scope_issues": scope_issues,
        "missing_objects": list(missing) if object_names is not None else [],
        "format": "json",
        "summary": "{} objects audited; {} default names, {} missing materials, {} overlapping pairs".format(
            len(transforms), default_names, missing_materials, overlap_pairs
        ),
    }


def audit_scene(
    object_names: Optional[List[str]] = None,
    max_objects: int = DEFAULT_MAX_OBJECTS,
    max_findings: int = DEFAULT_MAX_FINDINGS,
    format: str = "json",
) -> dict:
    """Audit whole-scene health. Read-only; never mutates the scene."""
    if isinstance(max_objects, bool) or not isinstance(max_objects, int) or not 1 <= max_objects <= _HARD_MAX_OBJECTS:
        return skill_error(
            "Invalid max_objects", "max_objects must be an integer from 1 to {}".format(_HARD_MAX_OBJECTS)
        )
    if (
        isinstance(max_findings, bool)
        or not isinstance(max_findings, int)
        or not 1 <= max_findings <= _HARD_MAX_FINDINGS
    ):
        return skill_error(
            "Invalid max_findings", "max_findings must be an integer from 1 to {}".format(_HARD_MAX_FINDINGS)
        )
    if format not in ("json", "summary"):
        return skill_error("Invalid format", "format must be 'json' or 'summary'")
    if object_names is not None and (
        not isinstance(object_names, list)
        or not object_names
        or any(not isinstance(name, str) or not name for name in object_names)
    ):
        return skill_error("Invalid object_names", "object_names must be a non-empty list of names")
    try:
        import maya.cmds as cmds
    except ImportError:
        return skill_error("Maya not available", "maya.cmds could not be imported")

    try:
        report = _audit(cmds, object_names, max_objects, max_findings)
    except Exception as exc:  # noqa: BLE001
        return skill_exception(exc, message="Failed to audit Maya scene")

    if format == "summary":
        return skill_success(
            report["summary"],
            audit={
                "object_count": report["object_count"],
                "default_name_count": report["default_name_count"],
                "missing_material_count": report["missing_material_count"],
                "overlap_pair_count": report["overlap_pair_count"],
                "truncated": report["truncated"],
                "unavailable": report["unavailable"],
                "format": "summary",
            },
        )
    return skill_success("Maya scene audit complete", audit=report)


@skill_entry
def main(**kwargs) -> dict:
    return audit_scene(**kwargs)


if __name__ == "__main__":
    from dcc_mcp_core.skill import run_main

    run_main(main)

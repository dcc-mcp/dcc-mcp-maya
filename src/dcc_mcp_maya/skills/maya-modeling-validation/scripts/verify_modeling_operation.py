"""Verify Maya modeling operation evidence without mutating the scene."""

from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Sequence, Tuple

from dcc_mcp_core.skill import skill_entry, skill_error, skill_exception, skill_success

_OPERATIONS = ("loft", "lathe", "extrude", "bevel", "array", "mirror", "pivot", "cleanup", "uv")
_HISTORY_TYPES = {
    "loft": ("loft",),
    "lathe": ("revolve",),
    "extrude": ("polyExtrudeFace", "polyExtrudeEdge", "extrude"),
    "bevel": ("polyBevel", "polyBevel2", "polyBevel3"),
    "mirror": ("polyMirrorFace",),
}
_PARAMETERS = {
    "loft": ("degree", "uniform", "close", "sectionSpans"),
    "lathe": ("sections", "startSweep", "endSweep", "axis"),
    "extrude": ("localTranslateX", "localTranslateY", "localTranslateZ", "thickness", "keepFacesTogether"),
    "bevel": ("offset", "segments", "autoFit", "mergeVertices"),
    "mirror": ("axis", "axisDirection", "cutMesh", "mergeMode", "mergeThreshold", "axisPos"),
}
_PARAMETER_ALIASES = {"lathe": {"segments": "sections"}}


def _compare(actual: Any, expected: Any) -> bool:
    if isinstance(actual, (int, float)) and isinstance(expected, (int, float)):
        return math.isclose(float(actual), float(expected), rel_tol=1e-5, abs_tol=1e-5)
    if isinstance(actual, (list, tuple)) and isinstance(expected, (list, tuple)):
        return len(actual) == len(expected) and all(
            _compare(actual_value, expected_value) for actual_value, expected_value in zip(actual, expected)
        )
    return actual == expected


def _read_history(
    cmds: Any, object_name: str, operation: str
) -> Tuple[List[Dict[str, Any]], Optional[str], List[Dict[str, str]]]:
    try:
        history = cmds.listHistory(object_name, pruneDagObjects=True)
    except Exception as exc:
        return [], str(exc), []
    if not isinstance(history, (list, tuple)):
        return [], "Maya returned an invalid history list", []
    evidence: List[Dict[str, Any]] = []
    unreadable_nodes: List[Dict[str, str]] = []
    for node in history:
        try:
            node_type_value = cmds.nodeType(node)
        except Exception as exc:
            unreadable_nodes.append({"node": str(node), "error": str(exc)})
            continue
        if not node_type_value:
            unreadable_nodes.append({"node": str(node), "error": "Maya returned no node type"})
            continue
        node_type = str(node_type_value)
        if node_type not in _HISTORY_TYPES.get(operation, ()):
            continue
        parameters: Dict[str, Any] = {}
        unavailable: Dict[str, str] = {}
        for parameter in _PARAMETERS.get(operation, ()):
            try:
                value = cmds.getAttr("{}.{}".format(node, parameter))
            except Exception as exc:
                unavailable[parameter] = str(exc)
                continue
            if isinstance(value, (list, tuple)) and len(value) == 1 and isinstance(value[0], (list, tuple)):
                value = value[0]
            parameters[parameter] = value
        for alias, native in _PARAMETER_ALIASES.get(operation, {}).items():
            if native in parameters:
                parameters[alias] = parameters[native]
            elif native in unavailable:
                unavailable[alias] = unavailable[native]
        evidence.append(
            {
                "node": str(node),
                "type": node_type,
                "parameters": parameters,
                "unavailable": unavailable,
            }
        )
    return evidence, None, unreadable_nodes


def _check_pivot(
    cmds: Any, object_name: str, expected: Dict[str, Any]
) -> Tuple[Optional[bool], Dict[str, Any], Optional[str]]:
    try:
        values = cmds.xform(object_name, query=True, worldSpace=True, pivots=True)
        if not isinstance(values, (list, tuple)) or len(values) < 6:
            return None, {}, "Maya did not return both pivots"
        actual = {
            "rotate_pivot": [float(value) for value in values[:3]],
            "scale_pivot": [float(value) for value in values[3:6]],
        }
        requested = expected.get("position")
        if requested is None:
            return True, actual, None
        passed = all(_compare(actual["rotate_pivot"][index], requested[index]) for index in range(3))
        passed = passed and all(_compare(actual["scale_pivot"][index], requested[index]) for index in range(3))
        return passed, actual, None
    except Exception as exc:
        return None, {}, str(exc)


def _check_uv(
    cmds: Any, object_name: str, expected: Dict[str, Any]
) -> Tuple[Optional[bool], Dict[str, Any], Optional[str]]:
    try:
        current = cmds.polyUVSet(object_name, query=True, currentUVSet=True) or []
        uv_count = int(cmds.polyEvaluate(object_name, uvcoord=True) or 0)
        actual = {"uv_set": str(current[0]) if current else None, "uv_count": uv_count}
        minimum = int(expected.get("min_uv_count", 1))
        return uv_count >= minimum, actual, None
    except Exception as exc:
        return None, {}, str(exc)


def _check_cleanup(
    cmds: Any, object_name: str, expected: Dict[str, Any]
) -> Tuple[Optional[bool], Dict[str, Any], Optional[str]]:
    try:
        findings = []
        for flag in ("nonManifoldVertices", "nonManifoldEdges"):
            result = cmds.polyInfo(object_name, **{flag: True})
            if result:
                findings.extend(result if isinstance(result, (list, tuple)) else [str(result)])
        return not findings, {"non_manifold_findings": findings}, None
    except Exception as exc:
        return None, {}, str(exc)


def _check_array(
    cmds: Any, object_name: str, instance_names: Optional[Sequence[str]], expected: Dict[str, Any]
) -> Tuple[Optional[bool], Dict[str, Any], Optional[str]]:
    names = list(instance_names or expected.get("instance_names") or [])
    if names:
        resolved_names: List[str] = []
        unresolved_names: Dict[str, str] = {}
        for name in names:
            try:
                matches = cmds.ls(name, long=True)
            except Exception as exc:
                unresolved_names[str(name)] = str(exc)
                continue
            if not isinstance(matches, (list, tuple)):
                unresolved_names[str(name)] = "query returned an invalid value"
                continue
            if len(matches) != 1:
                unresolved_names[str(name)] = "resolved to {} paths".format(len(matches))
                continue
            path = str(matches[0])
            if not path.startswith("|") or "." in path:
                unresolved_names[str(name)] = "resolved to a component, attribute, or non-DAG node"
                continue
            resolved_names.append(path)
        if unresolved_names:
            return (
                None,
                {"instance_names": names, "unresolved_names": unresolved_names},
                "instance_names must resolve to exactly one Maya DAG path",
            )
        seen = set()
        duplicate_names = set()
        for name in resolved_names:
            if name in seen:
                duplicate_names.add(name)
            seen.add(name)
        duplicates = sorted(duplicate_names)
        if duplicates:
            return (
                None,
                {
                    "instance_names": names,
                    "resolved_paths": resolved_names,
                    "duplicate_paths": duplicates,
                },
                "instance_names must identify distinct objects",
            )
        verified_count = len(resolved_names)
        count = expected.get("count")
        if count is None:
            passed = True
            expected_count = None
        else:
            if isinstance(count, bool) or not isinstance(count, int) or count < 0:
                return None, {}, "expected.count must be a nonnegative integer"
            expected_count = count
            passed = verified_count == expected_count
        return (
            passed,
            {
                "instance_names": names,
                "resolved_paths": resolved_names,
                "verified_count": verified_count,
                "expected_count": expected_count,
            },
            None,
        )
    count = expected.get("count")
    if count is None:
        return None, {}, "array verification needs instance_names or expected.count"
    return (
        None,
        {"expected_count": int(count), "source_object": object_name},
        "array count needs explicit instance_names readback",
    )


def _evaluate_history(
    history: List[Dict[str, Any]], expected: Dict[str, Any]
) -> Tuple[Optional[bool], List[Dict[str, Any]], Optional[str]]:
    evaluations: List[Dict[str, Any]] = []
    for item in history:
        parameters = item.get("parameters", {})
        unavailable = item.get("unavailable", {})
        missing = []
        read_errors = {}
        mismatches = []
        for key, expected_value in expected.items():
            if key in parameters:
                if not _compare(parameters[key], expected_value):
                    mismatches.append({"parameter": key, "expected": expected_value, "observed": parameters[key]})
            elif key in unavailable:
                read_errors[key] = unavailable[key]
            else:
                missing.append(key)
        evaluations.append(
            {
                "node": item.get("node"),
                "type": item.get("type"),
                "matched": bool(expected) and not missing and not read_errors and not mismatches,
                "missing": missing,
                "unavailable": read_errors,
                "mismatches": mismatches,
            }
        )

    if not expected:
        unavailable = {name: reason for item in history for name, reason in item.get("unavailable", {}).items()}
        if unavailable:
            return None, evaluations, "Maya native parameter readback was incomplete"
        return True, evaluations, None
    if any(item["matched"] for item in evaluations):
        return True, evaluations, None
    complete = [item for item in evaluations if not item["missing"] and not item["unavailable"]]
    if complete:
        return False, evaluations, None
    return None, evaluations, "Maya native parameter readback was incomplete"


def verify_modeling_operation(
    object_name: str,
    operation: str,
    expected: Optional[Dict[str, Any]] = None,
    instance_names: Optional[List[str]] = None,
) -> dict:
    """Return pass/fail/unknown native operation evidence."""
    if operation not in _OPERATIONS:
        return skill_error("Invalid modeling operation", "operation must be one of {}".format(", ".join(_OPERATIONS)))
    expected = dict(expected or {})
    try:
        import maya.cmds as cmds

        if not cmds.objExists(object_name):
            return skill_error("Modeling object not found", "Maya object does not exist: {}".format(object_name))
        if operation == "pivot":
            passed, evidence, error = _check_pivot(cmds, object_name, expected)
        elif operation == "uv":
            passed, evidence, error = _check_uv(cmds, object_name, expected)
        elif operation == "cleanup":
            passed, evidence, error = _check_cleanup(cmds, object_name, expected)
        elif operation == "array":
            passed, evidence, error = _check_array(cmds, object_name, instance_names, expected)
        else:
            supported_keys = set(_PARAMETERS.get(operation, ()))
            supported_keys.update(_PARAMETER_ALIASES.get(operation, {}))
            unsupported = sorted(set(expected) - supported_keys)
            if unsupported:
                return skill_error(
                    "Invalid expected parameters",
                    "{} does not support expected keys: {}".format(operation, ", ".join(unsupported)),
                    operation=operation,
                    unsupported=unsupported,
                )
            history, error, unreadable_nodes = _read_history(cmds, object_name, operation)
            evidence = {"native_history": history}
            if unreadable_nodes:
                evidence["unreadable_nodes"] = unreadable_nodes
            if error:
                passed = None
            elif not history:
                passed = None
                error = "Maya returned no matching native history node"
            else:
                passed, evaluations, history_error = _evaluate_history(history, expected)
                evidence["history_evaluations"] = evaluations
                evidence["mismatches"] = [
                    mismatch for evaluation in evaluations for mismatch in evaluation["mismatches"]
                ]
                if history_error is not None:
                    error = history_error
                    evidence["error"] = history_error
            if unreadable_nodes and passed is not True:
                passed = None
                error = "Maya native node type readback was incomplete: {}".format(
                    ", ".join(item["node"] for item in unreadable_nodes)
                )
        status = "unknown" if passed is None else ("pass" if passed else "fail")
        if error:
            evidence["error"] = error
        return skill_success(
            "Maya {} operation verification {}".format(operation, status),
            status=status,
            passed=status == "pass",
            operation=operation,
            object_name=object_name,
            evidence=evidence,
            expected=expected,
            actionable_error=error,
        )
    except ImportError:
        return skill_error("Maya not available", "maya.cmds could not be imported")
    except Exception as exc:
        return skill_exception(exc, message="Failed to verify Maya modeling operation")


@skill_entry
def main(**kwargs) -> dict:
    return verify_modeling_operation(**kwargs)


if __name__ == "__main__":
    from dcc_mcp_core.skill import run_main

    run_main(main)

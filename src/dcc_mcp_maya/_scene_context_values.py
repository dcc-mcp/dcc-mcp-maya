"""Strict native readers. Do not read script, string, matrix or arbitrary array values."""

from __future__ import annotations

import math
import re
from typing import Any, Dict, List, Optional, Tuple

_IDENTIFIER = re.compile(r"[^\W\d]\w*")
_SCALARS = frozenset(
    ("bool", "byte", "char", "double", "float", "long", "short", "enum", "doubleLinear", "doubleAngle", "time")
)
_VECTORS = {kind + str(n): n for kind in ("short", "long", "float", "double") for n in (2, 3)}


def validate_node_name(value: Any) -> Optional[str]:
    """A literal node, namespace-qualified name or one unambiguous DAG path."""
    error = "Expected an exact node name or DAG path"
    if not isinstance(value, str) or not value or len(value) > 512:
        return error
    path = value[1:] if value.startswith("|") else value
    if not all(_IDENTIFIER.fullmatch(token) for item in path.split("|") for token in item.split(":")):
        return error
    return None


def validate_attribute(value: Any) -> Optional[str]:
    if not isinstance(value, str) or len(value) > 512 or not _IDENTIFIER.fullmatch(value):
        return "Expected an exact attribute name"
    return None


def resolve_exact_node(cmds: Any, node_name: str) -> Tuple[Optional[str], Optional[str]]:
    error = validate_node_name(node_name)
    if error:
        return None, error
    # Maya 2022 has no ls(exact=True). Literal syntax above excludes patterns.
    matches = cmds.ls(node_name, long=True, objectsOnly=True, head=2) or []
    if len(matches) != 1:
        return None, "Choose one unambiguous object"
    full = str(matches[0])
    if validate_node_name(full) or (
        full != node_name and not (not node_name.startswith("|") and full.endswith("|" + node_name))
    ):
        return None, "The exact object was not found"
    return full, None


def node_uuid(cmds: Any, node: str) -> Optional[str]:
    values = cmds.ls(node, uuid=True, head=2) or []
    return values[0] if len(values) == 1 and isinstance(values[0], str) else None


def _number(raw: Any) -> Any:
    if isinstance(raw, (bool, int)):
        return raw
    if isinstance(raw, float) and math.isfinite(raw):
        return raw
    return None


def _enum_label(labels: str, value: int) -> Optional[str]:
    index = 0
    for entry in labels.split(":", 64)[:64]:
        label, sep, explicit = entry.partition("=")
        if sep:
            try:
                index = int(explicit)
            except ValueError:
                return None
        if index == value and 0 < len(label) <= 64 and label.isprintable():
            return label
        index += 1
    return None


def scalar_or_vector(cmds: Any, node: str, attribute: str) -> Tuple[Optional[Dict[str, Any]], List[str]]:
    plug = node + "." + attribute
    try:
        if not cmds.attributeQuery(attribute, node=node, exists=True):
            return None, ["attribute_missing"]
        if cmds.attributeQuery(attribute, node=node, multi=True):
            return None, ["attribute_array"]
        attr_type = cmds.getAttr(plug, type=True)
        if attr_type not in _SCALARS and attr_type not in _VECTORS:
            return None, ["attribute_value_type"]
        raw = cmds.getAttr(plug)
    except (RuntimeError, TypeError, ValueError):
        return None, ["attribute_value_unavailable"]
    if attr_type in _VECTORS:
        if isinstance(raw, (list, tuple)) and len(raw) == 1:
            raw = raw[0]
        if not isinstance(raw, (list, tuple)) or len(raw) != _VECTORS[attr_type]:
            return None, ["attribute_value_unavailable"]
        value = [_number(item) for item in raw]
        if None in value:
            return None, ["attribute_value_unavailable"]
    else:
        value = _number(raw)
        if value is None:
            return None, ["attribute_value_unavailable"]
    result = {"type": attr_type, "value": value}
    if attr_type == "enum":
        options = cmds.attributeQuery(attribute, node=node, listEnum=True) or []
        label = _enum_label(options[0], value) if options and type(value) is int else None
        if label is None:
            return result, ["attribute_enum_label"]
        result["label"] = label
    return result, []


def attribute_definitions(cmds: Any, node: str, limit: int) -> Tuple[List[Dict[str, Any]], List[str], int]:
    names = cmds.listAttr(node, userDefined=True) or []
    definitions = []
    unavailable = []
    for name in names[:limit]:
        if validate_attribute(name):
            continue
        plug = node + "." + name
        try:
            item = {
                "name": name,
                "type": cmds.getAttr(plug, type=True),
                "locked": bool(cmds.getAttr(plug, lock=True)),
                "keyable": bool(cmds.getAttr(plug, keyable=True)),
            }
            for bound, flag in (("minimum", "minExists"), ("maximum", "maxExists")):
                if cmds.attributeQuery(name, node=node, **{flag: True}):
                    values = cmds.attributeQuery(name, node=node, **{bound: True})
                    item[bound] = _number(values[0]) if values else None
            definitions.append(item)
        except (RuntimeError, TypeError, ValueError):
            unavailable.append("attribute_definition")
    omitted = len(names) - len(definitions)
    # Failed reads also widen ``omitted``; only the attribute count exceeding
    # the limit means the listing was actually truncated.
    if len(names) > limit:
        unavailable.append("attribute_definitions_truncated")
    return definitions, unavailable, omitted


def connections(cmds: Any, plug: str, limit: int) -> Tuple[Dict[str, Any], List[str]]:
    """With connections=True Maya returns the local plug before each peer."""
    result = {}
    unavailable = []
    for direction, incoming in (("upstream", True), ("downstream", False)):
        try:
            raw = (
                cmds.listConnections(plug, source=incoming, destination=not incoming, plugs=True, connections=True)
                or []
            )
        except (RuntimeError, TypeError):
            unavailable.append(direction + "_connections")
            continue
        pairs = []
        if len(raw) % 2:
            unavailable.append(direction + "_incomplete")
        for pos in range(0, min(len(raw) - 1, 2 * limit), 2):
            local, peer = raw[pos], raw[pos + 1]
            if not all(isinstance(v, str) and 0 < len(v) <= 1024 and v.isprintable() for v in (local, peer)):
                unavailable.append(direction + "_invalid")
                continue
            pairs.append({"plug": local, "connected_plug": peer})
        omitted = max(0, len(raw) // 2 - len(pairs))
        result[direction] = {"plugs": pairs, "omitted": omitted, "truncated": bool(omitted)}
    return result, unavailable

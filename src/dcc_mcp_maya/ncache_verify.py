"""Read-only verification for Maya nCache descriptors, attachment, and solver clocks.

All functions in this module accept a ``maya.cmds``-compatible object so they
can be unit tested without a live Maya host.  Nothing here mutates scene graph
topology, attaches a ``cacheFile`` node, edits solver attributes, or changes
Maya's global evaluation mode.  When ``advance_time`` is enabled to sample
across frames, ``currentTime`` is always restored in a ``finally`` block.
"""

from __future__ import annotations

# Import built-in modules
import math
import os
import re
import xml.etree.ElementTree as ET
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

from dcc_mcp_maya.nucleus import (
    CACHE_NODE_TYPE,
    CACHEABLE_NODE_TYPES,
    NCLOTH_NODE_TYPE,
    NUCLEUS_NODE_TYPE,
    _cloth_clocks,
    resolve_shape,
)

CACHE_DATA_EXTENSIONS: Tuple[str, ...] = (".mcc", ".mc", ".mcx")
FORMAT_DATA_EXTENSIONS: Dict[str, Tuple[str, ...]] = {
    "mcc": (".mc", ".mcc"),
    "mc": (".mc", ".mcc"),
    "mcx": (".mcx",),
}
VALID_CACHE_TYPES: Tuple[str, ...] = ("OneFile", "OneFilePerFrame")
_FRAME_SUFFIX_RE = re.compile(r"^(.+)frame(-?\d+)$", re.IGNORECASE)

REFUSAL_MISSING_DESCRIPTOR = "missing_descriptor"
REFUSAL_STALE = "stale"
REFUSAL_RANGE_MISMATCH = "range_mismatch"
REFUSAL_UNATTACHED = "unattached"
REFUSAL_STALLED_CLOCK = "stalled_clock"
REFUSAL_STATIC = "static"
REFUSAL_UNVERIFIED_CLOCK = "unverified_clock"
REFUSAL_UNVERIFIED_MOTION = "unverified_motion"
REFUSAL_TIME_NOT_RESTORED = "time_not_restored"

DEFAULT_TIME_EPSILON = 1e-6
DEFAULT_POSITION_EPSILON = 1e-6
MAX_SAMPLED_VERTICES = 64
DEFAULT_MAX_SAMPLE_FRAMES = 5
MAX_DECLARED_FRAME_SPAN = 100000


def _norm_dir(path: str) -> str:
    return os.path.normcase(os.path.normpath(str(path or "").strip()))


def _make_refusal(code: str, message: str, **details: Any) -> Dict[str, Any]:
    return {"code": code, "message": message, "details": details}


def _parse_time_range(value: Optional[str]) -> Optional[List[float]]:
    if not value:
        return None
    text = str(value).strip()
    if "-" not in text:
        return None
    # Handle negative start/end ticks (e.g. "-250-2500").
    match = re.match(r"^(-?\d+(?:\.\d+)?)\s*-\s*(-?\d+(?:\.\d+)?)$", text)
    if not match:
        return None
    return [float(match.group(1)), float(match.group(2))]


def parse_cache_descriptor(xml_path: str) -> Tuple[Optional[Dict[str, Any]], Optional[Dict[str, Any]]]:
    """Parse a Maya nCache ``<name>.xml`` descriptor without mutating anything.

    Returns ``(descriptor, refusal)``. Exactly one of the two is populated.
    """
    path = str(xml_path or "").strip()
    if not path or not os.path.isfile(path):
        return None, _make_refusal(
            REFUSAL_MISSING_DESCRIPTOR,
            "Cache descriptor file does not exist: {}".format(path or "<empty>"),
            path=path,
        )
    try:
        size = os.path.getsize(path)
    except OSError as exc:
        return None, _make_refusal(
            REFUSAL_MISSING_DESCRIPTOR,
            "Unable to stat cache descriptor {}: {}".format(path, exc),
            path=path,
        )
    if size <= 0:
        return None, _make_refusal(
            REFUSAL_MISSING_DESCRIPTOR,
            "Cache descriptor file is empty: {}".format(path),
            path=path,
            size_bytes=size,
        )
    try:
        with open(path, "rb") as handle:
            raw_bytes = handle.read()
    except OSError as exc:
        return None, _make_refusal(
            REFUSAL_MISSING_DESCRIPTOR,
            "Unable to read cache descriptor {}: {}".format(path, exc),
            path=path,
        )
    if not raw_bytes.strip():
        return None, _make_refusal(
            REFUSAL_MISSING_DESCRIPTOR,
            "Cache descriptor file contains only whitespace: {}".format(path),
            path=path,
            size_bytes=size,
        )
    try:
        root = ET.fromstring(raw_bytes)
    except (ET.ParseError, ValueError, UnicodeDecodeError, LookupError) as exc:
        return None, _make_refusal(
            REFUSAL_MISSING_DESCRIPTOR,
            "Cache descriptor XML is malformed ({}): {}".format(path, exc),
            path=path,
        )

    if root.tag != "Autodesk_Cache_File":
        return None, _make_refusal(
            REFUSAL_MISSING_DESCRIPTOR,
            "Cache descriptor root element must be 'Autodesk_Cache_File', got '{}'.".format(root.tag),
            path=path,
            root_tag=root.tag,
        )

    cache_type_el = root.find("cacheType")
    cache_type = cache_type_el.attrib.get("Type") if cache_type_el is not None else None
    if cache_type is not None:
        cache_type = cache_type.strip()
    data_format = cache_type_el.attrib.get("Format") if cache_type_el is not None else None
    if data_format:
        data_format = data_format.strip().lower()

    time_el = root.find("time")
    range_ticks = _parse_time_range(time_el.attrib.get("Range") if time_el is not None else None)

    tpf_el = root.find("cacheTimePerFrame")
    time_per_frame: Optional[float] = None
    if tpf_el is not None:
        raw_tpf = tpf_el.attrib.get("TimePerFrame")
        if raw_tpf is not None:
            try:
                parsed_tpf = float(raw_tpf)
                if math.isfinite(parsed_tpf) and parsed_tpf > 0:
                    time_per_frame = parsed_tpf
            except ValueError:
                time_per_frame = None

    frame_range: Optional[List[float]] = None
    if range_ticks is not None and time_per_frame is not None:
        frame_range = [range_ticks[0] / time_per_frame, range_ticks[1] / time_per_frame]

    missing_fields: List[str] = []
    if not cache_type or cache_type not in VALID_CACHE_TYPES:
        missing_fields.append("cacheType.Type")
    if range_ticks is None:
        missing_fields.append("time.Range")
    if time_per_frame is None:
        missing_fields.append("cacheTimePerFrame.TimePerFrame")
    if missing_fields:
        return None, _make_refusal(
            REFUSAL_MISSING_DESCRIPTOR,
            "Cache descriptor is missing required metadata: {}.".format(", ".join(missing_fields)),
            path=path,
            missing_fields=missing_fields,
            cache_type=cache_type,
        )

    version_el = root.find("cacheVersion")
    version = version_el.attrib.get("Version") if version_el is not None else None

    channels: List[Dict[str, Any]] = []
    channels_el = root.find("Channels")
    if channels_el is not None:
        for child in channels_el:
            attrib = child.attrib
            channels.append(
                {
                    "tag": child.tag,
                    "name": attrib.get("ChannelName"),
                    "type": attrib.get("ChannelType"),
                    "interpretation": attrib.get("ChannelInterpretation"),
                    "sampling_type": attrib.get("SamplingType"),
                    "sampling_rate": attrib.get("SamplingRate"),
                    "start_time": attrib.get("StartTime"),
                    "end_time": attrib.get("EndTime"),
                }
            )

    descriptor: Dict[str, Any] = {
        "path": path,
        "size_bytes": size,
        "cache_type": cache_type,
        "data_format": data_format,
        "version": version,
        "time_range_ticks": range_ticks,
        "time_per_frame": time_per_frame,
        "frame_range": frame_range,
        "channels": channels,
        "channel_names": [c["name"] for c in channels if c.get("name")],
    }
    return descriptor, None


def _is_case_sensitive_dir(directory: str, sample_names: Sequence[str] = ()) -> bool:
    """Detect whether ``directory`` treats differently cased names as distinct (read-only)."""
    for name in sample_names:
        swapped = name.swapcase()
        if swapped == name:
            continue
        orig_path = os.path.join(directory, name)
        swap_path = os.path.join(directory, swapped)
        if not os.path.exists(orig_path):
            continue
        if not os.path.exists(swap_path):
            return True
        try:
            if os.path.samefile(orig_path, swap_path):
                return False
        except OSError:
            continue
    return os.path.normcase("A") != os.path.normcase("a")


def discover_cache_files(
    cache_dir: str,
    cache_name: str,
    expected_format: Optional[str] = None,
    expected_layout: Optional[str] = None,
) -> Dict[str, Any]:
    """Locate exact descriptor and data files for ``cache_name`` in ``cache_dir``.

    Covers ``OneFile`` (``<name>.<ext>``) and ``OneFilePerFrame``
    (``<name>Frame<N>.<ext>``) across ``.mcc``, ``.mc``, and ``.mcx``.
    Avoids prefix collisions such as ``hero`` matching ``heroine`` and respects
    actual filesystem case sensitivity (including case-insensitive macOS APFS).
    """
    result: Dict[str, Any] = {
        "directory": cache_dir,
        "cache_name": cache_name,
        "descriptor_path": None,
        "data_files": [],
        "non_empty_data_files": [],
        "empty_data_files": [],
        "frame_numbers": [],
        "formats_present": [],
    }
    if not cache_dir or not cache_name or not os.path.isdir(cache_dir):
        return result

    allowed_exts = CACHE_DATA_EXTENSIONS
    if expected_format:
        fmt = expected_format.strip().lower().lstrip(".")
        allowed_exts = FORMAT_DATA_EXTENSIONS.get(fmt, allowed_exts)
    layout = str(expected_layout).strip() if expected_layout else None

    data_files: List[str] = []
    non_empty: List[str] = []
    empty: List[str] = []
    frame_numbers: List[int] = []
    formats_present: List[str] = []
    exact_descriptor_found = False

    with os.scandir(cache_dir) as entries:
        file_entries = [entry for entry in entries if entry.is_file()]

    case_sensitive = _is_case_sensitive_dir(cache_dir, [entry.name for entry in file_entries])

    def _name_key(val: str) -> str:
        return val if case_sensitive else val.casefold()

    target_key = _name_key(cache_name)

    for entry in file_entries:
        stem, ext = os.path.splitext(entry.name)
        ext_lower = ext.lower()
        stem_key = _name_key(stem)
        if ext_lower == ".xml" and stem_key == target_key:
            if stem == cache_name:
                result["descriptor_path"] = entry.path
                exact_descriptor_found = True
            elif not exact_descriptor_found:
                result["descriptor_path"] = entry.path
            continue
        if ext_lower not in allowed_exts:
            continue
        is_one_file = stem_key == target_key
        frame_match = _FRAME_SUFFIX_RE.match(stem)
        is_per_frame = bool(frame_match and _name_key(frame_match.group(1)) == target_key)
        if layout == "OneFile":
            is_per_frame = False
        elif layout == "OneFilePerFrame":
            is_one_file = False
        if not is_one_file and not is_per_frame:
            continue
        data_files.append(entry.path)
        fmt = ext_lower.lstrip(".")
        if fmt not in formats_present:
            formats_present.append(fmt)
        try:
            size = entry.stat().st_size
        except OSError:
            size = 0
        if size > 0:
            non_empty.append(entry.path)
        else:
            empty.append(entry.path)
        if is_per_frame and frame_match is not None:
            frame_numbers.append(int(frame_match.group(2)))

    result["data_files"] = sorted(data_files)
    result["non_empty_data_files"] = sorted(non_empty)
    result["empty_data_files"] = sorted(empty)
    result["frame_numbers"] = sorted(set(frame_numbers))
    result["formats_present"] = sorted(formats_present)
    return result


def inspect_attachment(
    cmds: Any,
    shape: str,
    expected_dir: Optional[str] = None,
    expected_name: Optional[str] = None,
) -> Dict[str, Any]:
    """Read-only check for ``cacheFile`` nodes connected in ``shape``'s history."""
    history = cmds.listHistory(shape) or []
    seen: List[str] = []
    attached_nodes: List[Dict[str, Any]] = []
    for node in history:
        node_str = str(node)
        if node_str in seen:
            continue
        seen.append(node_str)
        try:
            if str(cmds.nodeType(node_str)) != CACHE_NODE_TYPE:
                continue
        except Exception:  # noqa: BLE001 - history may contain stale nodes
            continue
        info: Dict[str, Any] = {
            "node": node_str,
            "cache_path": None,
            "cache_name": None,
            "enable": None,
        }
        for attr, key in (("cachePath", "cache_path"), ("cacheName", "cache_name"), ("enable", "enable")):
            try:
                val = cmds.getAttr("{}.{}".format(node_str, attr))
                if key == "enable":
                    info[key] = bool(val) if val is not None else None
                else:
                    info[key] = str(val).strip() if val is not None else None
            except Exception:  # noqa: BLE001 - optional/missing plug on mocks or nodes
                continue
        attached_nodes.append(info)

    exp_dir = str(expected_dir).strip() if expected_dir else None
    exp_name = str(expected_name).strip() if expected_name else None
    matched_node: Optional[Dict[str, Any]] = None

    if exp_dir or exp_name:
        for entry in attached_nodes:
            dir_ok = True if not exp_dir else (_norm_dir(entry.get("cache_path") or "") == _norm_dir(exp_dir))
            name_ok = True if not exp_name else ((entry.get("cache_name") or "") == exp_name)
            if dir_ok and name_ok:
                matched_node = entry
                break
    elif len(attached_nodes) == 1:
        matched_node = attached_nodes[0]

    attached = len(attached_nodes) > 0
    if not attached:
        matches_expected = False
        reason = "no_cache_node_in_history"
    elif matched_node is not None and matched_node.get("enable") is False:
        matches_expected = False
        reason = "cache_disabled"
    elif matched_node is not None:
        matches_expected = True
        reason = "matched"
    elif not exp_dir and not exp_name and len(attached_nodes) > 1:
        matches_expected = False
        reason = "multiple_cache_nodes_ambiguous"
    else:
        matches_expected = False
        reason = "cache_descriptor_mismatch"

    return {
        "attached": attached,
        "attached_nodes": attached_nodes,
        "matched_node": matched_node,
        "matches_expected": matches_expected,
        "reason": reason,
    }


def _resolve_clock_target(cmds: Any, shape: str) -> Optional[str]:
    """Return the ``nCloth`` node driving ``shape``, or ``None`` for standalone geometry."""
    try:
        if str(cmds.nodeType(shape)) == NCLOTH_NODE_TYPE:
            return shape
    except Exception:  # noqa: BLE001 - mock or unavailable nodeType
        return None
    try:
        history = cmds.listHistory(shape) or []
    except Exception:  # noqa: BLE001 - unavailable history
        return None
    for node in history:
        node_str = str(node)
        try:
            if str(cmds.nodeType(node_str)) == NCLOTH_NODE_TYPE:
                return node_str
        except Exception:  # noqa: BLE001 - history may contain stale nodes
            continue
    return None


def _scene_only_clocks(cmds: Any) -> Dict[str, Any]:
    """Read-only clock report for standalone geometry caches without an nCloth driver."""
    try:
        scene_time: Optional[float] = float(cmds.currentTime(query=True))
    except (RuntimeError, TypeError, ValueError):
        scene_time = None
    return {
        "scene": scene_time,
        "cloth": None,
        "solver": None,
        "solver_time": None,
        "solvers": [],
        "solver_count": 0,
        "solver_missing": False,
        "solver_ambiguous": False,
        "clocks_applicable": False,
    }


def inspect_clocks(cmds: Any, shape: str) -> Dict[str, Any]:
    """Read-only report of scene, cloth, and connected Nucleus solver clocks."""
    clocks = _cloth_clocks(cmds, shape)
    solvers: List[str] = []
    try:
        raw_solvers = cmds.listConnections(shape + ".nextState", source=True, destination=False, type=NUCLEUS_NODE_TYPE)
        for item in raw_solvers or []:
            name = str(item)
            if name not in solvers:
                solvers.append(name)
    except Exception:  # noqa: BLE001 - non-nCloth shape or missing plug
        clocks["incomplete"] = True

    solvers.sort()
    clocks["solvers"] = solvers
    clocks["solver_count"] = len(solvers)
    clocks["solver_missing"] = len(solvers) == 0
    clocks["solver_ambiguous"] = len(solvers) > 1
    if len(solvers) == 1 and clocks.get("solver") is None:
        clocks["solver"] = solvers[0]
        try:
            clocks["solver_time"] = float(cmds.getAttr(solvers[0] + ".currentTime"))
        except (RuntimeError, TypeError, ValueError):
            clocks["incomplete"] = True
    return clocks


def _default_position_reader(
    cmds: Any,
    shape: str,
    max_vertices: int = MAX_SAMPLED_VERTICES,
) -> Optional[List[Tuple[float, float, float]]]:
    """Best-effort read-only vertex position sampling for a shape."""
    target = shape
    try:
        if str(cmds.nodeType(shape)) == NCLOTH_NODE_TYPE:
            outputs = cmds.listConnections(shape + ".outputMesh", source=False, destination=True) or []
            if outputs:
                target = str(outputs[0])
    except Exception:  # noqa: BLE001 - fall back to the shape itself
        target = shape

    try:
        vertex_count = int(cmds.polyEvaluate(target, vertex=True))
    except Exception:  # noqa: BLE001 - polyEvaluate may not exist on mocks/non-mesh
        vertex_count = 0

    if vertex_count > 0:
        if vertex_count <= max_vertices:
            indices = list(range(vertex_count))
        else:
            step = (vertex_count - 1) / float(max_vertices - 1)
            indices = [int(round(i * step)) for i in range(max_vertices)]
        points: List[Tuple[float, float, float]] = []
        try:
            for idx in indices:
                pos = cmds.xform("{}.vtx[{}]".format(target, idx), query=True, worldSpace=True, translation=True)
                if pos is None or len(pos) < 3:
                    return None
                points.append((float(pos[0]), float(pos[1]), float(pos[2])))
            return points
        except Exception:  # noqa: BLE001 - xform may be unavailable
            return None

    try:
        raw = cmds.getAttr(target + ".positions")
    except Exception:  # noqa: BLE001 - positions attribute may not exist
        return None
    if not raw or not isinstance(raw, (list, tuple)):
        return None
    if isinstance(raw[0], (list, tuple)) and len(raw[0]) >= 3:
        return [(float(p[0]), float(p[1]), float(p[2])) for p in raw[:max_vertices]]
    return None


def _max_displacement(
    samples: Sequence[Optional[List[Tuple[float, float, float]]]],
) -> Optional[float]:
    valid = [s for s in samples if s is not None and len(s) > 0]
    if len(valid) < 2:
        return None
    baseline = valid[0]
    max_dist = 0.0
    for sample in valid[1:]:
        count = min(len(baseline), len(sample))
        for idx in range(count):
            dx = sample[idx][0] - baseline[idx][0]
            dy = sample[idx][1] - baseline[idx][1]
            dz = sample[idx][2] - baseline[idx][2]
            dist = math.sqrt(dx * dx + dy * dy + dz * dz)
            if dist > max_dist:
                max_dist = dist
    return max_dist


def _clock_span(values: Sequence[Optional[float]]) -> Optional[float]:
    numeric = [float(v) for v in values if v is not None]
    if len(numeric) < 2:
        return None
    return max(numeric) - min(numeric)


def _default_range_frames(
    start: float,
    end: float,
    max_samples: int = DEFAULT_MAX_SAMPLE_FRAMES,
) -> List[float]:
    """Return bounded frames across ``[start, end]``, including interior frames."""
    s_val = float(start)
    e_val = float(end)
    if s_val == e_val:
        return [s_val]
    cap = max(2, int(max_samples))
    span = abs(e_val - s_val)
    if s_val.is_integer() and e_val.is_integer() and int(span) + 1 <= cap:
        step = 1 if e_val >= s_val else -1
        return [float(f) for f in range(int(s_val), int(e_val) + step, step)]
    steps = cap - 1
    frames: List[float] = []
    for i in range(steps + 1):
        val = s_val + (e_val - s_val) * (i / float(steps))
        if s_val.is_integer() and e_val.is_integer():
            val = float(round(val))
        if val not in frames:
            frames.append(val)
    return frames


def _resolve_sample_frames(
    explicit_frames: Optional[Sequence[float]],
    descriptor: Optional[Dict[str, Any]],
    start_frame: Optional[float],
    end_frame: Optional[float],
    current_time: Optional[float],
) -> List[float]:
    if explicit_frames:
        frames: List[float] = []
        for val in explicit_frames:
            fval = float(val)
            if fval not in frames:
                frames.append(fval)
        return frames
    if start_frame is not None and end_frame is not None:
        return _default_range_frames(float(start_frame), float(end_frame))
    if descriptor and descriptor.get("frame_range"):
        d_start, d_end = descriptor["frame_range"]
        return _default_range_frames(float(d_start), float(d_end))
    if current_time is not None:
        return [float(current_time)]
    return []


def inspect_ncache_playback(
    cmds: Any,
    node: str,
    directory: Optional[str] = None,
    file_name: Optional[str] = None,
    start_frame: Optional[float] = None,
    end_frame: Optional[float] = None,
    data_format: Optional[str] = None,
    expected_channels: Optional[Sequence[str]] = None,
    sample_frames: Optional[Sequence[float]] = None,
    advance_time: bool = True,
    time_epsilon: float = DEFAULT_TIME_EPSILON,
    position_epsilon: float = DEFAULT_POSITION_EPSILON,
    position_reader: Optional[Callable[[Any, str], Optional[List[Tuple[float, float, float]]]]] = None,
) -> Dict[str, Any]:
    """Perform pure read-only verification of an nCache attachment and clocks.

    Never attaches ``cacheFile`` nodes, never modifies solver attributes, and
    never changes Maya's global ``evaluationManager`` mode.
    """
    shape = resolve_shape(cmds, node, CACHEABLE_NODE_TYPES)
    refusals: List[Dict[str, Any]] = []

    attachment = inspect_attachment(cmds, shape, expected_dir=directory, expected_name=file_name)

    resolved_dir = str(directory).strip() if directory else None
    resolved_name = str(file_name).strip() if file_name else None
    if (not resolved_dir or not resolved_name) and attachment["matched_node"] is not None:
        resolved_dir = resolved_dir or attachment["matched_node"].get("cache_path")
        resolved_name = resolved_name or attachment["matched_node"].get("cache_name")

    if not attachment["matches_expected"]:
        refusals.append(
            _make_refusal(
                REFUSAL_UNATTACHED,
                "Node '{}' is not explicitly attached to the expected cacheFile descriptor.".format(shape),
                reason=attachment["reason"],
                expected_directory=resolved_dir,
                expected_file_name=resolved_name,
                attached_nodes=attachment["attached_nodes"],
            )
        )

    data_files = discover_cache_files(resolved_dir or "", resolved_name or "", expected_format=data_format)
    descriptor: Optional[Dict[str, Any]] = None
    if resolved_dir and resolved_name:
        xml_path = data_files.get("descriptor_path") or os.path.join(resolved_dir, resolved_name + ".xml")
        descriptor, desc_refusal = parse_cache_descriptor(xml_path)
        if desc_refusal is not None:
            refusals.append(desc_refusal)
    else:
        refusals.append(
            _make_refusal(
                REFUSAL_MISSING_DESCRIPTOR,
                "No cache directory/file_name could be resolved from arguments or attached cacheFile node.",
                directory=resolved_dir,
                file_name=resolved_name,
            )
        )

    if descriptor is not None:
        # Check format mismatch if explicitly requested.
        if data_format and descriptor.get("data_format"):
            if descriptor["data_format"] != data_format.strip().lower():
                refusals.append(
                    _make_refusal(
                        REFUSAL_RANGE_MISMATCH,
                        "Descriptor data format '{}' does not match expected '{}'.".format(
                            descriptor["data_format"], data_format
                        ),
                        actual_format=descriptor["data_format"],
                        expected_format=data_format,
                    )
                )

        # Check frame range mismatch if explicitly requested.
        if start_frame is not None or end_frame is not None:
            actual_range = descriptor.get("frame_range")
            if actual_range is None:
                refusals.append(
                    _make_refusal(
                        REFUSAL_RANGE_MISMATCH,
                        "Descriptor does not expose a computable frame range.",
                        expected_start=start_frame,
                        expected_end=end_frame,
                    )
                )
            else:
                if start_frame is not None and abs(actual_range[0] - float(start_frame)) > time_epsilon:
                    refusals.append(
                        _make_refusal(
                            REFUSAL_RANGE_MISMATCH,
                            "Descriptor start frame {} does not match expected {}.".format(
                                actual_range[0], start_frame
                            ),
                            actual_range=actual_range,
                            expected_start=start_frame,
                            expected_end=end_frame,
                        )
                    )
                elif end_frame is not None and abs(actual_range[1] - float(end_frame)) > time_epsilon:
                    refusals.append(
                        _make_refusal(
                            REFUSAL_RANGE_MISMATCH,
                            "Descriptor end frame {} does not match expected {}.".format(actual_range[1], end_frame),
                            actual_range=actual_range,
                            expected_start=start_frame,
                            expected_end=end_frame,
                        )
                    )

        # Check expected channels if explicitly requested.
        if expected_channels:
            present = {c for c in descriptor.get("channel_names", [])}
            missing_channels = [c for c in expected_channels if c not in present]
            if missing_channels:
                refusals.append(
                    _make_refusal(
                        REFUSAL_RANGE_MISMATCH,
                        "Descriptor is missing expected channel(s): {}".format(", ".join(missing_channels)),
                        missing_channels=missing_channels,
                        present_channels=sorted(present),
                    )
                )

        # Check backing data files (stale / missing / empty) against the
        # descriptor's declared layout and format so unrelated files never mask
        # a missing cache.
        cache_type = (descriptor.get("cache_type") or "").strip()
        effective_format = descriptor.get("data_format") or data_format
        data_files = discover_cache_files(
            resolved_dir or "",
            resolved_name or "",
            expected_format=effective_format,
            expected_layout=cache_type or None,
        )
        expected_exts = FORMAT_DATA_EXTENSIONS.get(
            (effective_format or "").strip().lower().lstrip("."),
            CACHE_DATA_EXTENSIONS,
        )
        if not data_files["non_empty_data_files"]:
            refusals.append(
                _make_refusal(
                    REFUSAL_STALE,
                    "No non-empty nCache data files found for '{}' in '{}'.".format(resolved_name, resolved_dir),
                    empty_data_files=data_files["empty_data_files"],
                    formats_checked=list(expected_exts),
                    layout_checked=cache_type or None,
                )
            )
        elif data_files["empty_data_files"]:
            refusals.append(
                _make_refusal(
                    REFUSAL_STALE,
                    "One or more nCache data files are empty for '{}'.".format(resolved_name),
                    empty_data_files=data_files["empty_data_files"],
                )
            )
        elif cache_type == "OneFilePerFrame" and descriptor.get("frame_range"):
            d_start, d_end = descriptor["frame_range"]
            start_i = int(round(d_start))
            end_i = int(round(d_end))
            if end_i < start_i:
                refusals.append(
                    _make_refusal(
                        REFUSAL_RANGE_MISMATCH,
                        "Descriptor frame range [{}, {}] is inverted.".format(start_i, end_i),
                        frame_range=[start_i, end_i],
                    )
                )
            elif (end_i - start_i + 1) > MAX_DECLARED_FRAME_SPAN:
                refusals.append(
                    _make_refusal(
                        REFUSAL_RANGE_MISMATCH,
                        "Descriptor frame range [{}, {}] exceeds verification limit ({} frames).".format(
                            start_i, end_i, MAX_DECLARED_FRAME_SPAN
                        ),
                        frame_range=[start_i, end_i],
                        max_declared_frame_span=MAX_DECLARED_FRAME_SPAN,
                    )
                )
            else:
                total_expected = end_i - start_i + 1
                present_frames = {f for f in data_files["frame_numbers"] if start_i <= f <= end_i}
                missing_count = total_expected - len(present_frames)
                if missing_count > 0:
                    missing_preview: List[int] = []
                    for frame_num in range(start_i, end_i + 1):
                        if frame_num not in present_frames:
                            missing_preview.append(frame_num)
                            if len(missing_preview) >= 20:
                                break
                    refusals.append(
                        _make_refusal(
                            REFUSAL_STALE,
                            "OneFilePerFrame cache is missing {} frame file(s).".format(missing_count),
                            missing_frames=missing_preview,
                            missing_count=missing_count,
                        )
                    )

    clock_target = _resolve_clock_target(cmds, shape)
    clocks_applicable = clock_target is not None
    initial_clocks = inspect_clocks(cmds, clock_target) if clock_target is not None else _scene_only_clocks(cmds)
    original_time = initial_clocks.get("scene")
    frames = _resolve_sample_frames(sample_frames, descriptor, start_frame, end_frame, original_time)
    reader = position_reader or _default_position_reader

    sample_frames_out_of_range: List[float] = []
    if sample_frames and descriptor is not None and descriptor.get("frame_range"):
        d_start, d_end = descriptor["frame_range"]
        lo = min(float(d_start), float(d_end)) - time_epsilon
        hi = max(float(d_start), float(d_end)) + time_epsilon
        sample_frames_out_of_range = [f for f in frames if f < lo or f > hi]
        if sample_frames_out_of_range:
            refusals.append(
                _make_refusal(
                    REFUSAL_RANGE_MISMATCH,
                    "Requested sample_frames fall outside descriptor frame range [{}, {}].".format(d_start, d_end),
                    out_of_range_frames=sample_frames_out_of_range,
                    actual_range=descriptor["frame_range"],
                )
            )

    samples: List[Dict[str, Any]] = []
    position_samples: List[Optional[List[Tuple[float, float, float]]]] = []
    restored_time: Optional[float] = original_time
    time_restored = True
    did_advance = bool(
        advance_time and len(frames) >= 1 and original_time is not None and not sample_frames_out_of_range
    )

    if did_advance:
        try:
            for frame in frames:
                cmds.currentTime(frame, update=True)
                sample_clock = (
                    inspect_clocks(cmds, clock_target) if clock_target is not None else _scene_only_clocks(cmds)
                )
                sample_pos = reader(cmds, shape)
                samples.append(
                    {
                        "frame": frame,
                        "clocks": sample_clock,
                        "position_count": len(sample_pos) if sample_pos is not None else 0,
                    }
                )
                position_samples.append(sample_pos)
        finally:
            cmds.currentTime(original_time, update=True)
            try:
                restored_time = float(cmds.currentTime(query=True))
                time_restored = abs(restored_time - original_time) <= time_epsilon
            except (RuntimeError, TypeError, ValueError):
                restored_time = None
                time_restored = False
        if not time_restored:
            refusals.append(
                _make_refusal(
                    REFUSAL_TIME_NOT_RESTORED,
                    "Failed to restore scene currentTime to original frame {}.".format(original_time),
                    original_time=original_time,
                    restored_time=restored_time,
                )
            )
    else:
        sample_pos = reader(cmds, shape)
        samples.append(
            {
                "frame": original_time,
                "clocks": initial_clocks,
                "position_count": len(sample_pos) if sample_pos is not None else 0,
            }
        )
        position_samples.append(sample_pos)

    scene_span = _clock_span([s["clocks"].get("scene") for s in samples])
    cloth_span = _clock_span([s["clocks"].get("cloth") for s in samples])
    solver_span = _clock_span([s["clocks"].get("solver_time") for s in samples])
    max_disp = _max_displacement(position_samples)

    scene_advanced = scene_span is not None and scene_span > time_epsilon
    cloth_advanced = None if cloth_span is None else (cloth_span > time_epsilon)
    solver_advanced = None if solver_span is None else (solver_span > time_epsilon)
    positions_changed = None if max_disp is None else (max_disp > position_epsilon)

    if scene_advanced:
        if clocks_applicable:
            stalled_targets: List[str] = []
            if cloth_advanced is False:
                stalled_targets.append("nCloth.currentTime")
            if solver_advanced is False:
                stalled_targets.append("nucleus.currentTime")
            if stalled_targets:
                refusals.append(
                    _make_refusal(
                        REFUSAL_STALLED_CLOCK,
                        "Scene time advanced but {} did not advance.".format(", ".join(stalled_targets)),
                        stalled_targets=stalled_targets,
                        scene_span=scene_span,
                        cloth_span=cloth_span,
                        solver_span=solver_span,
                    )
                )
            unverified_targets: List[str] = []
            if cloth_advanced is None:
                unverified_targets.append("nCloth.currentTime")
            if solver_advanced is None:
                if any(s["clocks"].get("solver_ambiguous") for s in samples):
                    unverified_targets.append("nucleus.currentTime (ambiguous)")
                elif any(s["clocks"].get("solver_missing") for s in samples):
                    unverified_targets.append("nucleus.currentTime (missing)")
                else:
                    unverified_targets.append("nucleus.currentTime")
            if unverified_targets:
                refusals.append(
                    _make_refusal(
                        REFUSAL_UNVERIFIED_CLOCK,
                        "Scene time advanced but {} could not be verified.".format(", ".join(unverified_targets)),
                        unverified_targets=unverified_targets,
                        solver_missing=bool(initial_clocks.get("solver_missing")),
                        solver_ambiguous=bool(initial_clocks.get("solver_ambiguous")),
                    )
                )
        if positions_changed is False:
            refusals.append(
                _make_refusal(
                    REFUSAL_STATIC,
                    "Scene time advanced across sampled frames but sampled output positions did not change.",
                    max_displacement=max_disp,
                    position_epsilon=position_epsilon,
                    frames=frames,
                )
            )
        elif positions_changed is None:
            refusals.append(
                _make_refusal(
                    REFUSAL_UNVERIFIED_MOTION,
                    "Scene time advanced across sampled frames but comparable output positions were unavailable.",
                    frames=frames,
                )
            )

    sampling = {
        "frames": frames,
        "advance_time": did_advance,
        "original_time": original_time,
        "restored_time": restored_time,
        "time_restored": time_restored,
        "clocks_applicable": clocks_applicable,
        "clock_target": clock_target,
        "scene_advanced": scene_advanced,
        "cloth_advanced": cloth_advanced,
        "solver_advanced": solver_advanced,
        "positions_available": max_disp is not None,
        "max_displacement": max_disp,
        "positions_changed": positions_changed,
        "samples": samples,
    }

    return {
        "ok": len(refusals) == 0,
        "verdict": "pass" if not refusals else refusals[0]["code"],
        "refusals": refusals,
        "node": shape,
        "descriptor": descriptor,
        "data_files": data_files,
        "attachment": attachment,
        "clocks": initial_clocks,
        "sampling": sampling,
        "proves_collision": False,
        "read_only": True,
    }

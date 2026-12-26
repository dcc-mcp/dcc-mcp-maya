"""Export Maya scene geometry, transforms, and materials to USD.

Why this script exists
----------------------
``maya-geometry`` already supports USD *import* (via ``import_file``) and
``maya-asset-sync`` publishes pre-existing USD files into Content-Addressed
Asset Sync storage.  This script closes the missing export half using
Autodesk's official ``mayaUsdPlugin`` (``cmds.mayaUSDExport``).

Safety & contract invariants
----------------------------
1. **Explicit path & overwrite policy** — only ``.usd``, ``.usda``, ``.usdc``,
   and ``.usdz`` destinations are accepted.  When ``DCC_MCP_MAYA_EXPORT_ROOTS``
   is configured (``os.pathsep``-separated), the resolved path (after
   ``os.path.realpath``) must stay inside one of those roots.  Existing files
   are refused unless ``overwrite=True`` is passed explicitly.
2. **Atomic writes** — ``mayaUSDExport`` writes to a sibling temporary file
   with the same extension; only a non-empty output is moved into place via
   ``os.replace``.  Failures never leave partial files or clobber an existing
   destination.
3. **Zero scene mutation** — the script never calls ``cmds.select`` or edits
   scene nodes.  Missing ``mayaUsdPlugin`` or unsupported options return a
   structured error before writing to disk.
4. **Shared descriptor validation** — the returned ``asset_descriptor`` is
   built with ``dcc_mcp_core.asset_import.AssetDescriptor`` and validated via
   its built-in ``validate()`` method rather than inventing a parallel schema.
5. **Cross-Maya compatibility** — uses only ``mayaUSDExport`` flags verified
   on Maya 2022 (MayaUSD 0.13) through Maya 2026 (MayaUSD 0.34).  Newer flags
   such as ``defaultPrim`` are feature-detected against ``cmds.help``.
"""

# Import future modules
from __future__ import annotations

# Import built-in modules
import hashlib
import math
import os
import re
import shutil
import tempfile
import uuid
from typing import Any, Dict, List, Optional, Tuple

# Import third-party modules
from dcc_mcp_core.cancellation import CancelledError
from dcc_mcp_core.skill import skill_entry, skill_error, skill_exception, skill_success

ENV_EXPORT_ROOTS = "DCC_MCP_MAYA_EXPORT_ROOTS"

_SUPPORTED_EXTENSIONS = (".usd", ".usda", ".usdc", ".usdz")
_VALID_USD_FORMATS = ("usda", "usdc")
_VALID_EXPORT_SCOPES = ("all", "selection")
_DEFAULT_CAMERAS = ("persp", "top", "front", "side")
_MAX_REPORTED_ROOTS = 100
_MAX_FRAME_SAMPLES = 1000000
_HASH_CHUNK_BYTES = 65536
# CPython's os.supports_dir_fd registers os.rename rather than os.replace on
# POSIX, even though os.replace shares the rename dir_fd implementation.
_SUPPORTS_DIR_FD = (
    os.name != "nt"
    and os.open in os.supports_dir_fd
    and os.link in os.supports_dir_fd
    and os.rename in os.supports_dir_fd
    and os.unlink in os.supports_dir_fd
    and os.rmdir in os.supports_dir_fd
)

_USD_MIME_BY_EXTENSION = {
    ".usd": "model/vnd.usd",
    ".usda": "model/vnd.usd.usda+text",
    ".usdc": "model/vnd.usd.usdc",
    ".usdz": "model/vnd.usdz+zip",
}

_UNIT_MAP = {
    "mm": ("millimeter", 0.001),
    "cm": ("centimeter", 0.01),
    "m": ("meter", 1.0),
    "km": ("kilometer", 1000.0),
    "in": ("inch", 0.0254),
    "ft": ("foot", 0.3048),
    "yd": ("yard", 0.9144),
    "mi": ("mile", 1609.344),
}


def _normalize_display_path(path: str) -> str:
    """Expand ``~`` and env vars and normalize separators for Maya."""
    return os.path.expandvars(os.path.expanduser(path)).replace("\\", "/")


def _resolve_real_path(path: str) -> str:
    """Normalize separators, then resolve symlinks and ``..`` segments."""
    expanded = os.path.expandvars(os.path.expanduser(path)).replace("\\", "/")
    return os.path.realpath(os.path.abspath(expanded))


def _allowed_export_roots() -> List[str]:
    raw = os.environ.get(ENV_EXPORT_ROOTS, "")
    roots = []
    for entry in raw.split(os.pathsep):
        cleaned = entry.strip()
        if cleaned:
            roots.append(_resolve_real_path(cleaned))
    return roots


def _is_under_root(candidate_real: str, root_real: str) -> bool:
    try:
        return os.path.commonpath([os.path.normcase(candidate_real), os.path.normcase(root_real)]) == os.path.normcase(
            root_real
        )
    except (OSError, ValueError):
        return False


def _validate_allowed_root(candidate_real: str) -> Optional[Dict[str, Any]]:
    roots = _allowed_export_roots()
    if not roots:
        return None
    if any(_is_under_root(candidate_real, root) for root in roots):
        return None
    return skill_error(
        "Output path is outside allowed export roots",
        "{} is configured; destination must stay under one of the allowed roots.".format(ENV_EXPORT_ROOTS),
        file_path=candidate_real.replace("\\", "/"),
        env_var=ENV_EXPORT_ROOTS,
        allowed_root_count=len(roots),
        possible_solutions=[
            "Choose a destination path under an allowed export root",
            "Update {} if this output directory should be permitted".format(ENV_EXPORT_ROOTS),
        ],
    )


def _coerce_bool(value: Any, name: str) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, int) and value in (0, 1):
        return bool(value)
    if isinstance(value, str):
        lowered = value.strip().lower()
        if lowered in {"true", "1", "yes", "on"}:
            return True
        if lowered in {"false", "0", "no", "off"}:
            return False
    raise ValueError("Parameter '{}' must be a boolean, got {!r}".format(name, value))


def _ensure_plugin(cmds: Any, plugin_name: str) -> None:
    if not cmds.pluginInfo(plugin_name, query=True, loaded=True):
        cmds.loadPlugin(plugin_name)


def _command_supports_flag(cmds: Any, command_name: str, flag_name: str) -> bool:
    """Return True when ``cmds.help(command_name)`` advertises ``-flag_name``."""
    try:
        help_text = str(cmds.help(command_name) or "")
    except Exception:  # noqa: BLE001
        return False
    pattern = r"(?:^|\s)-{}(?:\s|$)".format(re.escape(flag_name))
    return re.search(pattern, help_text) is not None


def _check_cancelled() -> None:
    try:
        from dcc_mcp_maya import check_maya_cancelled  # noqa: PLC0415

        check_maya_cancelled()
    except ImportError:
        return


def _sha256_file(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while True:
            chunk = handle.read(_HASH_CHUNK_BYTES)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def _read_staged_metadata(
    temp_path: str,
    temp_name: str,
    temp_dir_fd: Optional[int],
) -> Tuple[int, str]:
    """Read byte size and SHA-256 from the staged file before commit."""
    digest = hashlib.sha256()
    size_bytes = 0
    if temp_dir_fd is not None and _SUPPORTS_DIR_FD:
        flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
        file_fd = os.open(temp_name, flags, dir_fd=temp_dir_fd)
        with os.fdopen(file_fd, "rb") as handle:
            while True:
                chunk = handle.read(_HASH_CHUNK_BYTES)
                if not chunk:
                    break
                size_bytes += len(chunk)
                digest.update(chunk)
        return size_bytes, digest.hexdigest()

    with open(temp_path, "rb") as handle:
        while True:
            chunk = handle.read(_HASH_CHUNK_BYTES)
            if not chunk:
                break
            size_bytes += len(chunk)
            digest.update(chunk)
    return size_bytes, digest.hexdigest()


def _fd_is_under_root(dir_fd: int, root_real: str) -> bool:
    """Verify an open directory fd descends from ``root_real`` via ``..``."""
    try:
        root_stat = os.stat(root_real)
    except OSError:
        return False
    target_key = (root_stat.st_dev, root_stat.st_ino)
    cur_fd = os.dup(dir_fd)
    try:
        while True:
            cur_stat = os.fstat(cur_fd)
            if (cur_stat.st_dev, cur_stat.st_ino) == target_key:
                return True
            parent_fd = os.open("..", os.O_RDONLY | getattr(os, "O_DIRECTORY", 0), dir_fd=cur_fd)
            parent_stat = os.fstat(parent_fd)
            if (parent_stat.st_dev, parent_stat.st_ino) == (cur_stat.st_dev, cur_stat.st_ino):
                os.close(parent_fd)
                return False
            os.close(cur_fd)
            cur_fd = parent_fd
    except OSError:
        return False
    finally:
        os.close(cur_fd)


def _open_dir_anchored(path: str) -> int:
    """Open ``path`` as a non-symlink directory descriptor on POSIX."""
    flags = os.O_RDONLY | getattr(os, "O_DIRECTORY", 0) | getattr(os, "O_NOFOLLOW", 0)
    return os.open(path, flags)


def _remove_staging(
    temp_dir: Optional[str],
    temp_path: Optional[str],
    temp_name: Optional[str],
    temp_dir_fd: Optional[int],
    parent_fd: Optional[int],
) -> None:
    """Best-effort cleanup of staged file and private staging directory."""
    if temp_dir_fd is not None and temp_name and _SUPPORTS_DIR_FD:
        try:
            os.unlink(temp_name, dir_fd=temp_dir_fd)
        except OSError:
            pass
    elif temp_path and os.path.exists(temp_path):
        try:
            os.remove(temp_path)
        except OSError:
            pass

    if temp_dir_fd is not None:
        try:
            os.close(temp_dir_fd)
        except OSError:
            pass

    if temp_dir:
        if parent_fd is not None and _SUPPORTS_DIR_FD:
            try:
                os.rmdir(os.path.basename(temp_dir), dir_fd=parent_fd)
            except OSError:
                shutil.rmtree(temp_dir, ignore_errors=True)
        else:
            shutil.rmtree(temp_dir, ignore_errors=True)

    if parent_fd is not None:
        try:
            os.close(parent_fd)
        except OSError:
            pass


_METERS_PER_UNIT_HINT = {
    0.001: "millimeter",
    0.01: "centimeter",
    1.0: "meter",
    1000.0: "kilometer",
    0.0254: "inch",
    0.3048: "foot",
    0.9144: "yard",
    1609.344: "mile",
}


def _parse_finite_float(value: Any, name: str) -> float:
    """Parse a finite float parameter, rejecting booleans, NaN, and Inf."""
    if isinstance(value, bool):
        raise ValueError("Parameter '{}' must be a finite number, got bool {!r}".format(name, value))
    try:
        parsed = float(value)
    except (TypeError, ValueError):
        raise ValueError("Parameter '{}' must be a finite number, got {!r}".format(name, value))
    if not math.isfinite(parsed):
        raise ValueError("Parameter '{}' must be finite, got {!r}".format(name, value))
    return parsed


def _hint_for_meters_per_unit(meters_per_unit: float) -> str:
    for known, hint in _METERS_PER_UNIT_HINT.items():
        if math.isclose(meters_per_unit, known, rel_tol=1e-6, abs_tol=1e-9):
            return hint
    return "unitless"


def _read_usd_stage_metrics(usd_path: str) -> Optional[Tuple[str, float, str]]:
    """Read authored ``metersPerUnit`` and ``upAxis`` from a staged USD file."""
    try:
        from pxr import Usd, UsdGeom  # noqa: PLC0415

        stage = Usd.Stage.Open(usd_path, load=Usd.Stage.LoadNone)
        if stage is None:
            return None
        meters_per_unit = float(UsdGeom.GetStageMetersPerUnit(stage))
        if not math.isfinite(meters_per_unit) or meters_per_unit <= 0:
            return None
        raw_axis = str(UsdGeom.GetStageUpAxis(stage) or "Y").lower()
        up_axis = raw_axis if raw_axis in ("y", "z") else "y"
        return _hint_for_meters_per_unit(meters_per_unit), meters_per_unit, up_axis
    except Exception:  # noqa: BLE001
        return None


def _rebase_relative_asset_paths(staged_path: str, final_dir: str) -> Tuple[bool, Optional[str]]:
    """Rebase relative ``Sdf.AssetPath`` defaults from staging dir to final dir.

    Returns ``(changed, error)``. Fails closed (returns a non-``None`` error)
    when ``pxr.Sdf`` is unavailable or opening/traversing/saving the staged
    layer fails, so callers never publish broken relative texture targets.
    """
    if not final_dir:
        return False, None
    try:
        from pxr import Sdf  # noqa: PLC0415
    except ImportError as exc:
        return (
            False,
            "pxr.Sdf is unavailable; cannot rebase relative texture paths for MayaUSD "
            "plugins without -exportRelativeTextures ({})".format(exc),
        )
    try:
        layer = Sdf.Layer.FindOrOpen(staged_path)
        if layer is None:
            return False, "Sdf.Layer.FindOrOpen returned None for staged layer"
        staging_dir = os.path.dirname(staged_path)
        changed = [False]

        def _visit(path: Any) -> None:
            if not path.IsPropertyPath():
                return
            prop = layer.GetPropertyAtPath(path)
            if prop is None:
                return
            default = prop.default
            if not isinstance(default, Sdf.AssetPath):
                return
            raw_asset = default.path
            if not raw_asset or "://" in raw_asset or os.path.isabs(raw_asset):
                return
            joined = os.path.normpath(os.path.join(staging_dir, raw_asset))
            try:
                rebased = os.path.relpath(joined, final_dir).replace("\\", "/")
            except ValueError:
                rebased = joined.replace("\\", "/")
            if rebased != raw_asset:
                prop.default = Sdf.AssetPath(rebased)
                changed[0] = True

        layer.Traverse(Sdf.Path.absoluteRootPath, _visit)
        if changed[0] and not layer.Save():
            return False, "Sdf.Layer.Save returned False while rebasing relative texture paths"
        return changed[0], None
    except Exception as exc:  # noqa: BLE001
        return False, str(exc)


def _resolve_unit_and_axis(cmds: Any, staged_path: Optional[str] = None) -> Tuple[str, float, str]:
    """Return ``(unit_hint, meters_per_unit, up_axis)`` preferring staged USD metadata."""
    if staged_path:
        stage_metrics = _read_usd_stage_metrics(staged_path)
        if stage_metrics is not None:
            return stage_metrics

    up_axis = "y"
    try:
        raw_axis = str(cmds.upAxis(query=True, axis=True) or "y").lower()
        if raw_axis in ("y", "z"):
            up_axis = raw_axis
    except Exception:  # noqa: BLE001
        pass

    unit_hint = "unitless"
    meters_per_unit = 1.0
    try:
        linear = str(cmds.currentUnit(query=True, linear=True) or "").lower()
        if linear in _UNIT_MAP:
            unit_hint, meters_per_unit = _UNIT_MAP[linear]
    except Exception:  # noqa: BLE001
        pass

    return unit_hint, meters_per_unit, up_axis


def _build_validated_descriptor(
    *,
    file_path: str,
    ext: str,
    unit_hint: str,
    meters_per_unit: float,
    up_axis: str,
    size_bytes: int,
    sha256: str,
    export_scope: str,
) -> Dict[str, Any]:
    """Build and validate an ``AssetDescriptor`` via ``dcc_mcp_core.asset_import``."""
    from dcc_mcp_core.asset_import import (  # noqa: PLC0415
        AssetDescriptor,
        AssetFileVariant,
        AssetFormat,
    )

    asset_format = AssetFormat.USDZ if ext == ".usdz" else AssetFormat.USD
    asset_id = os.path.splitext(os.path.basename(file_path))[0] or "maya-usd-export"
    descriptor = AssetDescriptor(
        asset_id=asset_id,
        variants=[
            AssetFileVariant(
                local_path=file_path,
                format=asset_format,
                preferred=True,
                mime=_USD_MIME_BY_EXTENSION.get(ext, "model/vnd.usd"),
            )
        ],
        unit_hint=unit_hint,
        meters_per_unit=meters_per_unit,
        up_axis=up_axis,
        extra={
            "source_dcc": "maya",
            "export_scope": export_scope,
            "size_bytes": size_bytes,
            "sha256": sha256,
        },
    )
    descriptor.validate()
    return descriptor.to_dict()


def _normalize_selected_roots(selected: List[str]) -> List[str]:
    """Normalize component selections (e.g. ``|pCube1.f[0]``) to unique DAG nodes."""
    normalized: List[str] = []
    seen = set()
    for item in selected:
        dag_path = str(item).split(".", 1)[0].strip()
        if not dag_path or dag_path in seen:
            continue
        seen.add(dag_path)
        normalized.append(dag_path)
    return normalized or list(selected)


def _resolve_export_targets(
    cmds: Any,
    export_scope: str,
    objects: Optional[List[str]],
) -> Tuple[Optional[str], List[str], Optional[Dict[str, Any]]]:
    """Resolve export mode and root DAG paths without changing Maya selection."""
    if objects is not None:
        if not isinstance(objects, (list, tuple)):
            return (
                None,
                [],
                skill_error(
                    "Invalid objects parameter",
                    "objects must be a list of Maya node names",
                ),
            )
        cleaned = [str(obj).strip() for obj in objects if str(obj).strip()]
        if not cleaned:
            return (
                None,
                [],
                skill_error(
                    "Nothing to export",
                    "objects list was empty",
                    possible_solutions=["Provide existing DAG node names or omit objects"],
                ),
            )
        missing = [name for name in cleaned if not cmds.objExists(name)]
        if missing:
            return (
                None,
                [],
                skill_error(
                    "Export target not found",
                    "One or more objects do not exist in the current scene: {}".format(", ".join(missing)),
                    missing_objects=missing,
                ),
            )
        resolved = []
        for name in cleaned:
            long_names = list(cmds.ls(name, long=True) or [])
            if not long_names:
                return (
                    None,
                    [],
                    skill_error(
                        "Export target not found",
                        "Object {!r} could not be resolved to a DAG node".format(name),
                        missing_objects=[name],
                    ),
                )
            if len(long_names) > 1:
                return (
                    None,
                    [],
                    skill_error(
                        "Ambiguous export target",
                        "Object {!r} matched multiple DAG nodes; supply a unique long DAG path".format(name),
                        ambiguous_object=name,
                        matches=long_names,
                        possible_solutions=["Pass the full DAG path (starting with '|') to disambiguate"],
                    ),
                )
            resolved.append(long_names[0])
        return "objects", resolved, None

    if export_scope == "selection":
        selected = list(cmds.ls(selection=True, long=True) or [])
        if not selected:
            return (
                None,
                [],
                skill_error(
                    "Nothing to export",
                    "Current Maya selection is empty",
                    possible_solutions=[
                        "Select nodes in Maya before calling export_usd(export_scope='selection')",
                        "Pass objects=[...] or set export_scope='all'",
                    ],
                ),
            )
        return "selection", _normalize_selected_roots(selected), None

    # export_scope == "all"
    assemblies = list(cmds.ls(assemblies=True, long=True) or [])
    user_roots = [node for node in assemblies if node.rsplit("|", 1)[-1] not in _DEFAULT_CAMERAS]
    meshes = list(cmds.ls(type="mesh", long=True) or [])
    if not user_roots and not meshes:
        return (
            None,
            [],
            skill_error(
                "Scene is empty",
                "No exportable user geometry or transform roots exist in the current scene",
                possible_solutions=["Create or import geometry before exporting USD"],
            ),
        )
    return "all", user_roots or assemblies, None


def _temp_export_name(_target_real: str, ext: str) -> str:
    return ".export.{}.tmp{}".format(uuid.uuid4().hex, ext)


def export_usd(  # noqa: PLR0913 — explicit typed USD export contract
    file_path: str,
    export_scope: str = "all",
    objects: Optional[List[str]] = None,
    *,
    overwrite: bool = False,
    usd_format: Optional[str] = None,
    export_uvs: bool = True,
    export_materials: bool = True,
    export_display_color: bool = True,
    export_visibility: bool = True,
    export_instances: bool = False,
    strip_namespaces: bool = False,
    start_frame: Optional[float] = None,
    end_frame: Optional[float] = None,
    frame_stride: Optional[float] = None,
    default_prim: Optional[str] = None,
    include_all_roots: bool = False,
) -> Dict[str, Any]:
    """Export Maya geometry, transforms, and materials to a USD file.

    Parameters
    ----------
    file_path
        Destination ``.usd``, ``.usda``, ``.usdc``, or ``.usdz`` path.
    export_scope
        ``"all"`` (default) or ``"selection"``.  Ignored when ``objects`` is provided.
    objects
        Optional explicit list of Maya DAG nodes to export as ``exportRoots``.
    overwrite
        Must be ``True`` to replace an existing file at ``file_path``.
    usd_format
        Optional ``"usda"`` or ``"usdc"`` override for ``defaultUSDFormat``.
    export_uvs
        Export UV sets.  Default: ``True``.
    export_materials
        When ``True``, uses ``shadingMode='useRegistry'`` with
        ``convertMaterialsTo='UsdPreviewSurface'``.  When ``False``, uses
        ``shadingMode='none'``.
    export_display_color
        Export displayColor primvar.  Default: ``True``.
    export_visibility
        Export DAG visibility state.  Default: ``True``.
    export_instances
        Export instanced DAG shapes as USD instances.  Default: ``False``.
    strip_namespaces
        Strip Maya namespaces from exported prim names.  Default: ``False``.
    start_frame, end_frame
        Optional animation frame range; must be provided together with
        ``end_frame >= start_frame``.
    frame_stride
        Optional frame sampling stride (> 0) when exporting a frame range.
    default_prim
        Optional USD defaultPrim name (only on MayaUSD versions advertising
        ``-defaultPrim``).
    include_all_roots
        Return every exported root name instead of truncating to the first 100.

    Returns
    -------
    dict
        ``skill_success`` envelope with ``file_path``, ``format``,
        ``size_bytes``, ``sha256``, ``export_scope``, ``exported_roots``,
        ``exported_root_count``, ``truncated``, ``plugin_version``,
        ``applied_options``, and validated ``asset_descriptor``.
    """
    temp_dir = None
    temp_path = None
    temp_name = None
    temp_dir_fd = None
    parent_fd = None
    try:
        import maya.cmds as cmds  # noqa: PLC0415

        if not file_path or not str(file_path).strip():
            return skill_error(
                "Missing file_path",
                "file_path is required",
                possible_solutions=["Provide an absolute .usda, .usdc, .usd, or .usdz path"],
            )

        raw_path = str(file_path).strip()
        target_real = _resolve_real_path(raw_path)
        display_path = target_real.replace("\\", "/")
        ext = os.path.splitext(target_real)[1].lower()
        if ext not in _SUPPORTED_EXTENSIONS:
            return skill_error(
                "Unsupported USD extension",
                "Expected one of {}, got {!r}".format(", ".join(_SUPPORTED_EXTENSIONS), ext or "<none>"),
                file_path=display_path,
                possible_solutions=["Use a .usda, .usdc, .usd, or .usdz destination path"],
            )

        allowed_roots = _allowed_export_roots()
        root_error = _validate_allowed_root(target_real)
        if root_error is not None:
            return root_error

        if os.path.isdir(target_real):
            return skill_error(
                "Output path is a directory",
                "{} is an existing directory, not a file".format(display_path),
                file_path=display_path,
            )

        overwrite_flag = _coerce_bool(overwrite, "overwrite")
        if os.path.exists(target_real) and not overwrite_flag:
            return skill_error(
                "Output file already exists",
                "{} already exists and overwrite is False".format(display_path),
                file_path=display_path,
                possible_solutions=[
                    "Set overwrite=True to replace the existing file",
                    "Choose a different destination path",
                ],
            )

        if export_scope not in _VALID_EXPORT_SCOPES:
            return skill_error(
                "Invalid export_scope",
                "Unsupported export_scope {!r}; expected one of {}".format(export_scope, _VALID_EXPORT_SCOPES),
                file_path=display_path,
            )

        resolved_format = usd_format.lower() if isinstance(usd_format, str) and usd_format.strip() else None
        if resolved_format is not None and resolved_format not in _VALID_USD_FORMATS:
            return skill_error(
                "Invalid usd_format",
                "Unsupported usd_format {!r}; expected one of {}".format(usd_format, _VALID_USD_FORMATS),
                file_path=display_path,
            )
        if resolved_format is None and ext in (".usda", ".usdc"):
            resolved_format = ext.lstrip(".")

        if (start_frame is None) != (end_frame is None):
            return skill_error(
                "Incomplete frame range",
                "start_frame and end_frame must be provided together",
                file_path=display_path,
            )
        start_f: Optional[float] = None
        end_f: Optional[float] = None
        stride_f: Optional[float] = None
        if start_frame is not None and end_frame is not None:
            start_f = _parse_finite_float(start_frame, "start_frame")
            end_f = _parse_finite_float(end_frame, "end_frame")
            if end_f < start_f:
                return skill_error(
                    "Invalid frame range",
                    "end_frame ({}) must be >= start_frame ({})".format(end_frame, start_frame),
                    file_path=display_path,
                )
        if frame_stride is not None:
            if start_f is None or end_f is None:
                return skill_error(
                    "frame_stride requires a frame range",
                    "frame_stride cannot be used without both start_frame and end_frame",
                    file_path=display_path,
                )
            stride_f = _parse_finite_float(frame_stride, "frame_stride")
            if stride_f <= 0:
                return skill_error(
                    "Invalid frame_stride",
                    "frame_stride must be > 0, got {!r}".format(frame_stride),
                    file_path=display_path,
                )
            span = end_f - start_f
            max_abs = max(abs(start_f), abs(end_f))
            if not math.isfinite(span) or max_abs + stride_f <= max_abs:
                return skill_error(
                    "Invalid frame_stride",
                    "frame_stride ({!r}) is too small to advance floating-point time across [{}, {}]".format(
                        frame_stride, start_frame, end_frame
                    ),
                    file_path=display_path,
                )
            if span / stride_f > _MAX_FRAME_SAMPLES:
                return skill_error(
                    "Invalid frame_stride",
                    "frame_stride ({!r}) exceeds the maximum sample count ({}) for range [{}, {}]".format(
                        frame_stride, _MAX_FRAME_SAMPLES, start_frame, end_frame
                    ),
                    file_path=display_path,
                )

        export_uvs_flag = _coerce_bool(export_uvs, "export_uvs")
        export_materials_flag = _coerce_bool(export_materials, "export_materials")
        export_display_color_flag = _coerce_bool(export_display_color, "export_display_color")
        export_visibility_flag = _coerce_bool(export_visibility, "export_visibility")
        export_instances_flag = _coerce_bool(export_instances, "export_instances")
        strip_namespaces_flag = _coerce_bool(strip_namespaces, "strip_namespaces")
        include_all_roots_flag = _coerce_bool(include_all_roots, "include_all_roots")

        try:
            _ensure_plugin(cmds, "mayaUsdPlugin")
        except Exception as exc:  # noqa: BLE001
            return skill_error(
                "Maya USD plugin unavailable",
                "loadPlugin('mayaUsdPlugin') failed: {}".format(exc),
                file_path=display_path,
                possible_solutions=[
                    "Install Autodesk maya-usd and enable mayaUsdPlugin in Maya's Plug-in Manager",
                ],
            )

        if not hasattr(cmds, "mayaUSDExport"):
            return skill_error(
                "mayaUSDExport command unavailable",
                "mayaUsdPlugin loaded, but cmds.mayaUSDExport is missing in this Maya version",
                file_path=display_path,
            )

        plugin_version = str(cmds.pluginInfo("mayaUsdPlugin", query=True, version=True) or "unknown")

        effective_scope, target_roots, target_error = _resolve_export_targets(cmds, export_scope, objects)
        if target_error is not None:
            return target_error

        if default_prim is not None and str(default_prim).strip():
            if not _command_supports_flag(cmds, "mayaUSDExport", "defaultPrim"):
                return skill_error(
                    "Unsupported USD export option",
                    "mayaUsdPlugin {} does not support defaultPrim on this Maya version".format(plugin_version),
                    file_path=display_path,
                    plugin_version=plugin_version,
                )

        parent_dir = os.path.dirname(target_real)
        dest_name = os.path.basename(target_real)
        if parent_dir and not os.path.isdir(parent_dir):
            try:
                os.makedirs(parent_dir, exist_ok=True)
            except OSError as exc:
                return skill_error(
                    "Cannot create output directory",
                    str(exc),
                    file_path=display_path,
                    possible_solutions=["Verify write permissions on the parent directory"],
                )

        if parent_dir:
            parent_real = _resolve_real_path(parent_dir)
            parent_root_error = _validate_allowed_root(os.path.join(parent_real, dest_name))
            if parent_root_error is not None:
                return parent_root_error
            if not os.access(parent_real, os.W_OK):
                return skill_error(
                    "Output directory is not writable",
                    "No write permission for {}".format(parent_real.replace("\\", "/")),
                    file_path=display_path,
                    possible_solutions=["Choose a writable directory or adjust permissions"],
                )
            parent_dir = parent_real

        if _SUPPORTS_DIR_FD and parent_dir:
            try:
                parent_fd = _open_dir_anchored(parent_dir)
            except OSError as exc:
                return skill_error(
                    "Cannot anchor output directory",
                    "Refusing to export into an unstable or symlinked directory: {}".format(exc),
                    file_path=display_path,
                )
            if allowed_roots and not any(_fd_is_under_root(parent_fd, root) for root in allowed_roots):
                return skill_error(
                    "Output path is outside allowed export roots",
                    "{} is configured; opened destination directory resolved outside allowed roots.".format(
                        ENV_EXPORT_ROOTS
                    ),
                    file_path=display_path,
                    env_var=ENV_EXPORT_ROOTS,
                    allowed_root_count=len(allowed_roots),
                )

        _check_cancelled()

        # Stage inside a private 0700 sibling directory so local principals cannot
        # replace the staging entry while Maya writes. Note: cmds.mayaUSDExport only
        # accepts a pathname string (no dir_fd API); all Python-side staging reads,
        # hashing, atomic publication, and cleanup are anchored to open fds on POSIX.
        temp_dir = tempfile.mkdtemp(prefix=".usd-export-", dir=parent_dir or None)
        if _SUPPORTS_DIR_FD:
            temp_dir_fd = _open_dir_anchored(temp_dir)
            if allowed_roots and not any(_fd_is_under_root(temp_dir_fd, root) for root in allowed_roots):
                return skill_error(
                    "Output path is outside allowed export roots",
                    "Staging directory escaped {}.".format(ENV_EXPORT_ROOTS),
                    file_path=display_path,
                    env_var=ENV_EXPORT_ROOTS,
                    allowed_root_count=len(allowed_roots),
                )
        temp_name = _temp_export_name(target_real, ext)
        temp_path = os.path.join(temp_dir, temp_name)
        temp_maya_path = temp_path.replace("\\", "/")

        export_kwargs: Dict[str, Any] = {
            "file": temp_maya_path,
            "exportUVs": export_uvs_flag,
            "exportDisplayColor": export_display_color_flag,
            "exportVisibility": export_visibility_flag,
            "exportInstances": export_instances_flag,
            "stripNamespaces": strip_namespaces_flag,
        }
        if effective_scope == "objects":
            export_kwargs["exportRoots"] = target_roots
        elif effective_scope == "selection":
            export_kwargs["selection"] = True

        if resolved_format is not None:
            export_kwargs["defaultUSDFormat"] = resolved_format

        if export_materials_flag:
            export_kwargs["shadingMode"] = "useRegistry"
            export_kwargs["convertMaterialsTo"] = "UsdPreviewSurface"
        else:
            export_kwargs["shadingMode"] = "none"

        supports_relative_textures = _command_supports_flag(cmds, "mayaUSDExport", "exportRelativeTextures")
        if supports_relative_textures:
            # Stage dir sits one level deeper than the destination; force absolute
            # texture paths so publishing does not shift relative '../' targets.
            export_kwargs["exportRelativeTextures"] = "absolute"

        if start_f is not None and end_f is not None:
            export_kwargs["frameRange"] = (start_f, end_f)
            if stride_f is not None:
                export_kwargs["frameStride"] = stride_f

        if default_prim is not None and str(default_prim).strip():
            export_kwargs["defaultPrim"] = str(default_prim).strip()

        applied_options = dict(export_kwargs)
        applied_options["file"] = display_path

        cmds.mayaUSDExport(**export_kwargs)

        try:
            size_bytes, sha256 = _read_staged_metadata(temp_path, temp_name, temp_dir_fd)
        except FileNotFoundError:
            return skill_error(
                "USD export reported success but the file is missing",
                "{} was not created by mayaUSDExport".format(display_path),
                file_path=display_path,
                plugin_version=plugin_version,
                applied_options=applied_options,
            )

        if size_bytes == 0:
            return skill_error(
                "USD export wrote a 0-byte file",
                "Exported file for {} has size 0".format(display_path),
                file_path=display_path,
                plugin_version=plugin_version,
                applied_options=applied_options,
                possible_solutions=[
                    "Check the Maya Script Editor for mayaUsdPlugin warnings",
                    "Verify the target selection contains exportable geometry",
                ],
            )

        # Older MayaUSD plugins without -exportRelativeTextures write texture
        # paths relative to the nested staging dir. Require pxr.Sdf rebasing
        # to succeed when exporting materials into non-usdz files (fail closed
        # so broken relative texture targets are never published silently).
        if not supports_relative_textures and export_materials_flag and ext != ".usdz" and parent_dir:
            rebased, rebase_error = _rebase_relative_asset_paths(temp_path, parent_dir)
            if rebase_error is not None:
                return skill_error(
                    "Failed to rebase relative texture paths",
                    rebase_error,
                    file_path=display_path,
                    plugin_version=plugin_version,
                    applied_options=applied_options,
                    possible_solutions=[
                        "Upgrade maya-usd to a version supporting -exportRelativeTextures",
                        "Ensure pxr.Sdf is importable in Maya's Python environment",
                        "Pass export_materials=False if texture references are not needed",
                    ],
                )
            if rebased:
                size_bytes, sha256 = _read_staged_metadata(temp_path, temp_name, temp_dir_fd)

        # Prepare and validate descriptor from staged bytes BEFORE committing so
        # any hashing or validation error preserves an existing destination.
        unit_hint, meters_per_unit, up_axis = _resolve_unit_and_axis(cmds, temp_path)
        descriptor = _build_validated_descriptor(
            file_path=display_path,
            ext=ext,
            unit_hint=unit_hint,
            meters_per_unit=meters_per_unit,
            up_axis=up_axis,
            size_bytes=size_bytes,
            sha256=sha256,
            export_scope=str(effective_scope),
        )

        # Re-check cooperative cancellation immediately before mutating the destination.
        _check_cancelled()

        # Commit atomically: use no-clobber hardlink when overwrite=False so a
        # competing writer creating the destination mid-export is never clobbered.
        if overwrite_flag:
            if _SUPPORTS_DIR_FD and temp_dir_fd is not None and parent_fd is not None:
                os.replace(temp_name, dest_name, src_dir_fd=temp_dir_fd, dst_dir_fd=parent_fd)
            else:
                os.replace(temp_path, target_real)
            temp_path = None
            temp_name = None
        else:
            try:
                if _SUPPORTS_DIR_FD and temp_dir_fd is not None and parent_fd is not None:
                    os.link(temp_name, dest_name, src_dir_fd=temp_dir_fd, dst_dir_fd=parent_fd)
                else:
                    os.link(temp_path, target_real)
            except FileExistsError:
                return skill_error(
                    "Output file already exists",
                    "{} already exists and overwrite is False".format(display_path),
                    file_path=display_path,
                    possible_solutions=[
                        "Set overwrite=True to replace the existing file",
                        "Choose a different destination path",
                    ],
                )
            except OSError as exc:
                return skill_error(
                    "Atomic no-clobber publish failed",
                    "Could not commit {} without overwrite: {}".format(display_path, exc),
                    file_path=display_path,
                    possible_solutions=[
                        "Ensure the destination filesystem supports atomic hard links",
                        "Pass overwrite=True if replacing the destination is intentional",
                    ],
                )

        returned_roots = target_roots if include_all_roots_flag else target_roots[:_MAX_REPORTED_ROOTS]
        return skill_success(
            "Exported USD ({}, {} bytes)".format(ext.lstrip("."), size_bytes),
            file_path=display_path,
            format=ext.lstrip("."),
            size_bytes=size_bytes,
            sha256=sha256,
            export_scope=effective_scope,
            exported_roots=returned_roots,
            exported_root_count=len(target_roots),
            truncated=len(returned_roots) < len(target_roots),
            plugin_version=plugin_version,
            applied_options=applied_options,
            asset_descriptor=descriptor,
            prompt="Verify the exported USD with usdchecker/usdcat or import_file into an isolated Maya scene.",
        )
    except ImportError:
        return skill_error(
            "Maya not available",
            "maya.cmds could not be imported",
            possible_solutions=["Run inside Maya or mayapy with mayaUsdPlugin available"],
        )
    except CancelledError:
        # Cooperative cancellation — propagate so the dispatcher marks the job
        # cancelled rather than reporting it as a generic skill exception.
        raise
    except ValueError as exc:
        return skill_error(
            "Invalid USD export parameter",
            str(exc),
            file_path=str(file_path) if file_path else "",
        )
    except Exception as exc:  # noqa: BLE001 — relay traceback to client
        return skill_exception(exc, message="Failed to export USD")
    finally:
        _remove_staging(temp_dir, temp_path, temp_name, temp_dir_fd, parent_fd)


@skill_entry
def main(**kwargs: Any) -> Dict[str, Any]:
    """Entry point; delegates to :func:`export_usd`."""
    return export_usd(**kwargs)


if __name__ == "__main__":
    from dcc_mcp_core.skill import run_main

    run_main(main)

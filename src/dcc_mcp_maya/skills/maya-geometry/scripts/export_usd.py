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
import os
import re
import uuid
from typing import Any, Dict, List, Optional, Tuple

# Import third-party modules
from dcc_mcp_core.skill import skill_entry, skill_error, skill_exception, skill_success

ENV_EXPORT_ROOTS = "DCC_MCP_MAYA_EXPORT_ROOTS"

_SUPPORTED_EXTENSIONS = (".usd", ".usda", ".usdc", ".usdz")
_VALID_USD_FORMATS = ("usda", "usdc")
_VALID_EXPORT_SCOPES = ("all", "selection")
_DEFAULT_CAMERAS = ("persp", "top", "front", "side")
_MAX_REPORTED_ROOTS = 100
_HASH_CHUNK_BYTES = 65536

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
    """Resolve symlinks and ``..`` segments to a canonical absolute path."""
    expanded = os.path.expandvars(os.path.expanduser(path))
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


def _resolve_unit_and_axis(cmds: Any) -> Tuple[str, float, str]:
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
            long_names = cmds.ls(name, long=True) or [name]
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
        return "selection", selected, None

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


def _temp_export_path(target_real: str, ext: str) -> str:
    parent_dir = os.path.dirname(target_real)
    stem = os.path.splitext(os.path.basename(target_real))[0] or "export"
    temp_name = ".{}.{}.{}.tmp{}".format(stem, os.getpid(), uuid.uuid4().hex[:8], ext)
    return os.path.join(parent_dir, temp_name)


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
    temp_path = None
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
        if start_frame is not None and end_frame is not None and float(end_frame) < float(start_frame):
            return skill_error(
                "Invalid frame range",
                "end_frame ({}) must be >= start_frame ({})".format(end_frame, start_frame),
                file_path=display_path,
            )
        if frame_stride is not None and float(frame_stride) <= 0:
            return skill_error(
                "Invalid frame_stride",
                "frame_stride must be > 0, got {!r}".format(frame_stride),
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

        if parent_dir and not os.access(parent_dir, os.W_OK):
            return skill_error(
                "Output directory is not writable",
                "No write permission for {}".format(parent_dir.replace("\\", "/")),
                file_path=display_path,
                possible_solutions=["Choose a writable directory or adjust permissions"],
            )

        _check_cancelled()

        temp_path = _temp_export_path(target_real, ext)
        temp_maya_path = _normalize_display_path(temp_path)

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

        if start_frame is not None and end_frame is not None:
            export_kwargs["frameRange"] = (float(start_frame), float(end_frame))
            if frame_stride is not None:
                export_kwargs["frameStride"] = float(frame_stride)

        if default_prim is not None and str(default_prim).strip():
            export_kwargs["defaultPrim"] = str(default_prim).strip()

        applied_options = dict(export_kwargs)
        applied_options["file"] = display_path

        cmds.mayaUSDExport(**export_kwargs)

        if not os.path.isfile(temp_path):
            return skill_error(
                "USD export reported success but the file is missing",
                "{} was not created by mayaUSDExport".format(display_path),
                file_path=display_path,
                plugin_version=plugin_version,
                applied_options=applied_options,
            )

        size_bytes = os.path.getsize(temp_path)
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

        os.replace(temp_path, target_real)
        temp_path = None

        sha256 = _sha256_file(target_real)
        unit_hint, meters_per_unit, up_axis = _resolve_unit_and_axis(cmds)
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
    except ValueError as exc:
        return skill_error(
            "Invalid USD export parameter",
            str(exc),
            file_path=str(file_path) if file_path else "",
        )
    except Exception as exc:  # noqa: BLE001 — relay traceback to client
        return skill_exception(exc, message="Failed to export USD")
    finally:
        if temp_path and os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except OSError:
                pass


@skill_entry
def main(**kwargs: Any) -> Dict[str, Any]:
    """Entry point; delegates to :func:`export_usd`."""
    return export_usd(**kwargs)


if __name__ == "__main__":
    from dcc_mcp_core.skill import run_main

    run_main(main)

"""Set the active Maya selection."""

# Import future modules
from __future__ import annotations

# Import built-in modules
import threading
from pathlib import PurePath, PurePosixPath, PureWindowsPath
from typing import Any, List, Optional

# Import local modules
from dcc_mcp_core.skill import skill_entry, skill_error, skill_exception, skill_success

from dcc_mcp_maya._scene_context_values import _IDENTIFIER, validate_node_name

# Explicit null must not silently opt the caller into unguarded selection.
_UNSET = object()


def _scene_path(value: Any) -> Optional[PurePath]:
    """Compare absolute scene names lexically, without accessing files or resolving links."""
    if not isinstance(value, str) or not value.isprintable() or value.endswith(("/", "\\")):
        return None
    path: PurePath = PureWindowsPath(value)
    if not path.drive:
        path = PurePosixPath(value)
    if not path.is_absolute() or not path.name or ".." in path.parts:
        return None
    return path


def _is_literal_dag_path(value: Any) -> bool:
    """Validate literal DAG path syntax without the caller input-length cap."""
    if not isinstance(value, str) or not value.startswith("|"):
        return False
    return all(_IDENTIFIER.fullmatch(token) for item in value[1:].split("|") for token in item.split(":"))


def _unique_transform(cmds, name: str) -> Optional[str]:
    # A short name must identify one DAG path, even for an instanced node.
    full = name.startswith("|")
    matches = cmds.ls(name, long=True, objectsOnly=True, allPaths=not full, head=2) or []
    if len(matches) != 1:
        return None
    path = matches[0]
    if not _is_literal_dag_path(path):
        return None
    if name != (path if full else path.rsplit("|", 1)[-1]):
        return None
    return path if cmds.nodeType(path) == "transform" else None


def _same_context(cmds, expected: PurePath) -> bool:
    scene = cmds.file(query=True, sceneName=True)
    return _scene_path(scene) == expected and not cmds.namespace(query=True, relativeNames=True)


def _failed_readback(cmds, previous: List[str], expected: PurePath) -> dict:
    """A selection callback can change scenes. Never replay old paths into another scene."""
    attempted = False
    restored = False
    try:
        if _same_context(cmds, expected):
            attempted = True
            if previous:
                cmds.select(previous, replace=True, noExpand=True)
            else:
                cmds.select(clear=True)
            restored = cmds.ls(selection=True, long=True) == previous and _same_context(cmds, expected)
    except Exception:
        restored = False
    return skill_error(
        "Could not verify the selected transform",
        "selection_unverified",
        prompt="Refresh the scene and selection before any further action.",
        rollback_attempted=attempted,
        rollback_verified=restored,
    )


def _guarded_selection(cmds, objects: List[str], expected_scene_file: Any) -> dict:
    expected = _scene_path(expected_scene_file)
    scene = cmds.file(query=True, sceneName=True)
    if expected is None or _scene_path(scene) != expected:
        return skill_error("Expected an absolute path matching the open scene", "scene_mismatch")
    if not isinstance(objects, list) or len(objects) != 1 or validate_node_name(objects[0]):
        return skill_error("Provide exactly one literal transform name or full DAG path", "invalid_selection")
    name = objects[0]
    if ("|" in name and not name.startswith("|")) or cmds.namespace(query=True, relativeNames=True):
        return skill_error("Use a root-relative namespace and a name or full DAG path", "invalid_selection")
    target = _unique_transform(cmds, name)
    if target is None:
        return skill_error("Could not resolve one exact transform", "target_not_unique")

    previous = cmds.ls(selection=True, long=True)
    if not isinstance(previous, list) or not all(isinstance(item, str) for item in previous):
        return skill_error("Cannot read the current selection", "selection_unavailable")
    if not _same_context(cmds, expected):
        return skill_error("Scene or namespace changed before selection", "scene_mismatch")
    try:
        cmds.select([target], replace=True, noExpand=True)
        selection = cmds.ls(selection=True, long=True)
        verified = selection == [target] and _same_context(cmds, expected)
    except Exception:
        verified = False
    if not verified:
        return _failed_readback(cmds, previous, expected)
    return skill_success(
        "Selected one transform",
        scene_file=scene,
        selection=selection,
        count=len(selection),
        verified=True,
        postcondition={"method": "selection_readback"},
    )


def set_selection(objects: List[str], expected_scene_file: Any = _UNSET) -> dict:
    """Set the active Maya selection.

    Args:
        objects: List of object names to select.
        expected_scene_file: Require the current absolute scene path and one exact transform.

    Returns:
        ToolResult dict.
    """

    if expected_scene_file is not _UNSET and threading.current_thread() is not threading.main_thread():
        return skill_error("Guarded selection requires the Maya main thread", "main_thread_required")

    try:
        import maya.cmds as cmds  # noqa: PLC0415

        if expected_scene_file is not _UNSET:
            return _guarded_selection(cmds, objects, expected_scene_file)

        cmds.select(objects, replace=True)
        return skill_success(
            f"Selected {len(objects)} objects",
            selection=objects,
            prompt="Check the result with list_scene or use related actions to continue.",
        )
    except ImportError:
        return skill_error("Maya not available", "maya.cmds could not be imported")
    except Exception as exc:
        if expected_scene_file is not _UNSET:
            return skill_error("Could not check the scene or target", "selection_unavailable")
        return skill_exception(exc, message="Failed to set selection")


@skill_entry
def main(**kwargs) -> dict:
    """Entry point; delegates to :func:`set_selection`."""
    return set_selection(**kwargs)


if __name__ == "__main__":
    from dcc_mcp_core.skill import run_main

    run_main(main)

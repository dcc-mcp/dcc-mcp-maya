"""Read-only inspection of nCache descriptors, attachments, and Nucleus/cloth clocks."""

from __future__ import annotations

from typing import List, Optional

from dcc_mcp_core.skill import skill_entry

from dcc_mcp_maya.api import maya_error, maya_from_exception, maya_success
from dcc_mcp_maya.ncache_verify import inspect_ncache_playback as _inspect_ncache_playback
from dcc_mcp_maya.nucleus import NucleusContractError


def inspect_ncache_playback(
    node: Optional[str] = None,
    directory: Optional[str] = None,
    file_name: Optional[str] = None,
    start_frame: Optional[float] = None,
    end_frame: Optional[float] = None,
    data_format: Optional[str] = None,
    expected_channels: Optional[List[str]] = None,
    sample_frames: Optional[List[float]] = None,
    advance_time: bool = True,
) -> dict:
    """Inspect nCache descriptor/range, explicit attachment, clocks, and output motion.

    This tool is strictly read-only: it never attaches a ``cacheFile`` node,
    never modifies solver attributes, and never changes Maya's global
    ``evaluationManager`` mode.
    """
    try:
        import maya.cmds as cmds  # noqa: PLC0415

        target = str(node or "").strip()
        if not target:
            selection = cmds.ls(selection=True) or []
            target = str(selection[0]).strip() if selection else ""
        if not target:
            return maya_error(
                "No target node specified",
                "Provide node or select an nCloth or cacheable geometry node.",
                possible_solutions=["Pass node='nClothShape1'."],
            )

        report = _inspect_ncache_playback(
            cmds,
            node=target,
            directory=directory,
            file_name=file_name,
            start_frame=start_frame,
            end_frame=end_frame,
            data_format=data_format,
            expected_channels=expected_channels,
            sample_frames=sample_frames,
            advance_time=advance_time,
        )
        if report["ok"]:
            return maya_success(
                "Verified nCache read-only checks for {}".format(report["node"]),
                **report,
            )
        codes = ", ".join(r["code"] for r in report["refusals"])
        return maya_error(
            "nCache verification refused ({})".format(report["verdict"]),
            "Typed refusal(s): {}".format(codes),
            **report,
        )
    except NucleusContractError as exc:
        return maya_error("Invalid nCache inspection target", str(exc))
    except ImportError:
        return maya_error("Maya not available", "maya.cmds could not be imported")
    except Exception as exc:
        return maya_from_exception(exc, message="Failed to inspect nCache playback")


@skill_entry
def main(**kwargs) -> dict:
    """Entry point; delegates to :func:`inspect_ncache_playback`."""
    return inspect_ncache_playback(**kwargs)


if __name__ == "__main__":
    from dcc_mcp_core.skill import run_main

    run_main(main)

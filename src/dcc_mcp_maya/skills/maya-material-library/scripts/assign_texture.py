"""Compatibility entry point for the original Arnold texture action."""

from __future__ import annotations

from dcc_mcp_core.skill import skill_entry

from dcc_mcp_maya._arnold_texture_binding import assign_arnold_texture as assign_texture


@skill_entry
def main(**kwargs) -> dict:
    return assign_texture(**kwargs)


if __name__ == "__main__":
    from dcc_mcp_core.skill import run_main

    run_main(main)

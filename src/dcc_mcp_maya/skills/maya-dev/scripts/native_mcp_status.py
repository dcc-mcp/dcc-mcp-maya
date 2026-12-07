"""Read-only snapshot of Maya 2027's native MCP services."""

from __future__ import annotations

from dcc_mcp_core.skill import skill_entry

from dcc_mcp_maya import _native_bridge
from dcc_mcp_maya.api import maya_success, maya_typed_success


@skill_entry
def main(**kwargs) -> dict:
    """Probe the Autodesk Assistant and third-party MCP bridge state.

    Zero side effects: never opens/closes the bridge, never writes an
    optionVar, and never reads the bridge token.
    """
    state = _native_bridge.probe_native_mcp_bridge()

    if not state.supported:
        return maya_success("Maya has no native MCP services (requires Maya 2027 or newer).", **state.to_dict())

    return maya_typed_success(_describe(state), state, **state.to_dict())


def _describe(state) -> str:
    """Return a one-line human summary for the result envelope."""
    if state.bridge == _native_bridge.BRIDGE_SERVING:
        return "Native MCP bridge is serving at {0}".format(state.bridge_url)
    if state.bridge == _native_bridge.BRIDGE_FORCED_OFF:
        return "Native MCP bridge is forced off by {0}".format(state.bridge_override)
    return "Native MCP bridge state: {0}".format(state.bridge)


if __name__ == "__main__":
    from dcc_mcp_core.skill import run_main

    run_main(main)

"""Run an owning-thread Maya MCP service with ``mayapy -m dcc_mcp_maya``."""

from __future__ import annotations

import argparse
import json
import logging
import os
import sys
from typing import Optional, Sequence


def _port(value: str) -> int:
    number = int(value)
    if not 0 <= number <= 65535:
        raise argparse.ArgumentTypeError("port must be between 0 and 65535")
    return number


def main(argv: Optional[Sequence[str]] = None) -> int:
    """Initialize standalone Maya and serve until interrupted."""
    argv = list(sys.argv[1:] if argv is None else argv)
    from dcc_mcp_maya import install  # noqa: PLC0415

    if argv and argv[0] in install.LIFECYCLE_COMMANDS:
        return install.main(argv)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=_port, default=None)
    parser.add_argument("--gateway-port", type=_port, default=None)
    parser.add_argument("--registry-dir")
    parser.add_argument("--skill-path", action="append", default=[])
    parser.add_argument("--json", action="store_true", dest="as_json")
    parser.add_argument("--debug", action="store_true")
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.DEBUG if args.debug else logging.INFO)

    import maya.standalone  # noqa: PLC0415

    prior_skip_autoload = os.environ.get("DCC_MCP_MAYA_SKIP_AUTOLOAD")
    if prior_skip_autoload is None:
        os.environ["DCC_MCP_MAYA_SKIP_AUTOLOAD"] = "1"
    try:
        maya.standalone.initialize(name="python")
    finally:
        if prior_skip_autoload is None:
            os.environ.pop("DCC_MCP_MAYA_SKIP_AUTOLOAD", None)
        else:
            os.environ["DCC_MCP_MAYA_SKIP_AUTOLOAD"] = prior_skip_autoload

    # Maya is initialized from here on, so every later step (including the
    # post-initialization imports) must run inside the cleanup scope.
    try:
        # Import adapter symbols AFTER maya.standalone.initialize() so
        # userSetup.py module-root sys.path resolution loads a single
        # consistent dcc_mcp_core._core.
        from dcc_mcp_maya.__version__ import __version__  # noqa: PLC0415
        from dcc_mcp_maya.headless import serve_headless  # noqa: PLC0415

        def announce(server):
            record = {
                "dcc_type": "maya",
                "host_pid": os.getpid(),
                "instance_type": "standalone",
                "adapter_version": __version__,
                "mcp_url": server.mcp_url,
            }
            print(json.dumps(record) if args.as_json else "Maya MCP server started: " + server.mcp_url, flush=True)

        try:
            serve_headless(
                port=args.port,
                gateway_port=args.gateway_port,
                registry_dir=args.registry_dir,
                extra_skill_paths=args.skill_path,
                on_started=announce,
            )
        except KeyboardInterrupt:
            pass
    finally:
        maya.standalone.uninitialize()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

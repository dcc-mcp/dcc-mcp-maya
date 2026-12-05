# Installation Guide

## Requirements

- **Maya**: 2020+ (CI-tested with Maya 2022 through 2025; Maya 2027.3 locally
  verified — unit tests and `mayapy` standalone E2E pass, GUI coexistence with
  the native MCP bridge not yet verified; see
  [Maya 2027 Native MCP](./maya-2027-native-mcp.md))
- **Python**: 3.7 – 3.12 (embedded in Maya)
- **dcc-mcp-core**: `dcc-mcp-core>=0.22.2,<0.23.0` (auto-installed as a dependency)
- **dcc-mcp-server**: ≥ 0.18.21 (auto-installed as dependency for the default sidecar gateway)

## Method 1 — pip into mayapy

The simplest approach. Use Maya's own Python interpreter:

```bash
# Generic
mayapy -m pip install dcc-mcp-maya

# Windows — Maya 2024
"C:\Program Files\Autodesk\Maya2024\bin\mayapy.exe" -m pip install dcc-mcp-maya

# macOS — Maya 2024
/Applications/Autodesk/maya2024/Maya.app/Contents/bin/mayapy -m pip install dcc-mcp-maya
```

Verify installation:

```bash
mayapy -c "import dcc_mcp_maya; print(dcc_mcp_maya.__version__)"
```

Release module ZIPs follow the same rule: they include the Maya plugin,
`dcc-mcp-maya`, the in-process bridge dependencies such as `dcc-mcp-core`, and
the `dcc-mcp-server` sidecar binary used by the default gateway path. Verify
clean module deployments with `mayapy -c "from dcc_mcp_maya.sidecar import resolve_sidecar_binary; print(resolve_sidecar_binary())"`.

## Method 2 — Maya Plugin

This is the recommended GUI path. Copy the plugin file to a directory on
`MAYA_PLUG_IN_PATH`, then load it through the Plug-in Manager.

1. Copy `maya/plugin/dcc_mcp_maya_plugin.py` to your Maya plugins folder, e.g.:
   - Windows: `%USERPROFILE%\Documents\maya\2024\plug-ins\`
   - macOS: `~/Library/Preferences/Autodesk/maya/2024/plug-ins/`

2. Open **Window → Settings/Preferences → Plug-in Manager**

3. Find `dcc_mcp_maya` and check **Loaded** (and optionally **Auto load**)

The plugin starts the server automatically on load. By default it uses an OS-assigned instance port and participates in the gateway on port `9765`.

In default sidecar mode, local MCP clients use `http://127.0.0.1:9765/mcp`. The LAN listener is disabled by default. Set a positive `DCC_MCP_GATEWAY_REMOTE_PORT` (for example `59765`) to enable LAN access, or override `DCC_MCP_GATEWAY_NAME`, `DCC_MCP_GATEWAY_REMOTE_HOST`, and `DCC_MCP_GATEWAY_REMOTE_PORT` before loading the plugin.

During plugin initialization, `dcc-mcp-maya` also closes Maya's legacy MEL commandPort on `127.0.0.1:50007`. The MCP server never uses that port, and closing it prevents accidental HTTP probes from opening Maya's security warning dialog. Studios that still depend on the legacy commandPort can opt out with `DCC_MCP_MAYA_CLOSE_DEFAULT_COMMANDPORT=0` before loading the plugin.

The plugin starts the Rust sidecar beside Maya by default while keeping the
embedded in-process MCP server as the host bridge. Set `DCC_MCP_MAYA_SIDECAR=0`
before loading the plugin to return to the legacy in-process gateway path.
Sidecar mode uses the in-Maya Qt event-loop dispatcher and does not require
opening Maya's legacy commandPort.

Configure MCP clients with:

```json
{
  "mcpServers": {
    "maya": {
      "url": "http://127.0.0.1:9765/mcp"
    }
  }
}
```

## Non-interactive GUI bootstrap diagnosis

For unattended Maya 2025 GUI startup, use the adapter's fixed launcher instead
of composing MEL, Python, or `-script` payloads. Run it with the same `mayapy`
where `dcc-mcp-maya` is installed:

```bash
# Windows
"C:\Program Files\Autodesk\Maya2025\bin\mayapy.exe" -m dcc_mcp_maya.gui_bootstrap launch --maya-executable "C:\Program Files\Autodesk\Maya2025\bin\maya.exe" --timeout 120

# macOS
/Applications/Autodesk/maya2025/Maya.app/Contents/bin/mayapy -m dcc_mcp_maya.gui_bootstrap launch --maya-executable /Applications/Autodesk/maya2025/Maya.app/Contents/MacOS/Maya --timeout 120

# Linux
/usr/autodesk/maya2025/bin/mayapy -m dcc_mcp_maya.gui_bootstrap launch --maya-executable /usr/autodesk/maya2025/bin/maya --timeout 120
```

The example uses Maya 2025; replace the versioned executable paths with any
supported Maya installation. The command and diagnostic contract are
version-independent.

The command launches Maya once, leaves the GUI running, and prints one JSON
diagnosis. Exit `0` means that the launched Maya PID has a matching registry
row; exit `10` means that the bounded probe diagnosed a startup stage; exit
`40` means the launch arguments or executable were invalid. The four bounded
failure reasons are `plugin_not_invoked`, `plugin_load_failed`,
`sidecar_failed`, and `registry_registration_failed`. `next_action` is the
machine-readable recovery step.

The JSONL path is returned as `bootstrap_log`. Its ordered stages cover plug-in
invocation/resolution/load, adapter import, registry registration, sidecar
spawn, and completion before readiness is declared. To inspect the same launch
again without starting another Maya process, use:

```bash
mayapy -m dcc_mcp_maya.gui_bootstrap probe --maya-pid <PID> --log-path <BOOTSTRAP_LOG> --timeout 30
```

Pass `--registry-dir` only when Maya uses the matching
`DCC_MCP_REGISTRY_DIR` base. This path does not change Plug-in Manager's
**Loaded** or **Auto load** settings, and it never evaluates caller-supplied
MEL/Python or falls back to UI automation. A live Maya installation and license
are still required for the GUI proof.

## Trusted UI runtime bootstrap (opt in)

`MayaServerOptions`, `MayaMcpServer`, and `start_server` accept an optional
Core `UiControlRuntimeOptions`. The adapter forwards the original frozen object;
omitting it preserves the existing Core contract and does not import the new
options class. Published Core 0.20.41 does not provide this opt-in API.

A trusted operator module can select the runtime before the packaged plugin
creates its server. Its fixed `bootstrap_in_maya()` entry point constructs the
Core object and calls `dcc_mcp_maya.gui_bootstrap.bootstrap_in_maya(ui_control=options)`.
Launch it explicitly with `gui_bootstrap launch --bootstrap-module studio.maya_owner`.
Only dotted Python module identifiers are accepted. Use a fresh `MAYA_APP_DIR`,
set Maya's `MAYA_SKIP_USERSETUP_PY=1`, and ensure the plugin is not already loaded.
The default launcher command is unchanged.

Select an absolute executable, its verified SHA256 and exact runtime version.
For foreground preparation without content input use `allowed_actions=()`,
`window_operations=("restore_activate",)`, `ttl_minutes=5`, and omit recording.
These are trusted bootstrap options, never agent-supplied snapshot parameters
or environment-serialized grants. Keep gateway disabled and registry output
private for an isolated acceptance run.

The current validation candidate uses Core Python source
[`c679c61c`](https://github.com/dcc-mcp/dcc-mcp-core/pull/2724) over base `2b864fa4`
with the separately published native Core 0.20.41. This is a source composition,
not a released wheel. DCC-CUA `1.9.4+unreal-capture.10` is built but has not passed
UI acceptance; recording is known broken and remains disabled.

`configure_bootstrap(ui_control=options)` is process-scoped and must precede any
singleton startup attempt. Identical pre-start configuration is idempotent;
conflicts, an already-loaded plugin, and changes after a failed or successful
startup are rejected. Stopping the server does not reset this selection. Finish
every UI task with the canonical `ui_control__stop_computer_use` acknowledgement,
then stop the owned server and process. Use a fresh process for another selection.

## Method 3 — mayapy bootstrap

For headless E2E or service-style runs, start Maya through the bundled bootstrap:

```bash
mayapy maya_bootstrap.py
```

The bootstrap creates a Maya host dispatcher in batch mode, exposes MCP at `/mcp`, and exposes the per-DCC REST skill API at `/v1/*` through the core host bridge.

Maya licensing is required for CI. Gate this command behind a self-hosted runner or a licensed Maya environment.

See [Standalone mayapy Services](./standalone.md) for MCP host configuration,
custom bootstrap code, and standalone-safe custom skill examples.

## Method 4 — userSetup.py (Auto-start)

To start MCP every time Maya opens, prefer copying or sourcing the bundled
`maya/userSetup.py`. It sets safe plugin defaults, finds module installs, and
defers plugin loading until Maya is idle.

Minimal custom `userSetup.py`:

```python
# userSetup.py
import maya.cmds as cmds

def _load_dcc_mcp_maya():
    if not cmds.pluginInfo("dcc_mcp_maya_plugin", query=True, loaded=True):
        cmds.loadPlugin("dcc_mcp_maya_plugin", quiet=True)

cmds.evalDeferred(_load_dcc_mcp_maya, lowestPriority=True)
```

**File location:**
- Windows: `%USERPROFILE%\Documents\maya\scripts\userSetup.py`
- macOS: `~/Library/Preferences/Autodesk/maya/scripts/userSetup.py`

Avoid calling plain `dcc_mcp_maya.start_server()` from Maya GUI startup code.
GUI sessions need a Maya UI dispatcher for `affinity: main` tools; the plugin
installs it for you.

### Auto-load troubleshooting

If the plugin does not load, look for these two signals before guessing:

- **Script Editor / status line warning** — a failed auto-load now reports
  through `cmds.warning`, so it shows up in Maya even when the Script Editor
  has never been opened.
- **Log file** — `<DCC_MCP_MAYA_BOOTSTRAP_ERROR_DIR>` (default
  `~/.dcc-mcp/receipts/bootstrap-errors/`) holds one JSON line per failed
  attempt in `userSetup-<YYYYMMDD>.jsonl`, alongside core's
  `dcc-mcp-maya.<pid>.host-errors.log`.

`DCC_MCP_LOG_DIR` is a different channel: it holds the plugin's Python
fatal-signal traces (`maya-faulthandler-<pid>.log`), not auto-load failures.

The most common cause is the wrong scheduling API:

```python
# WRONG — lowestPriority is forwarded to the callback (TypeError, silently
# swallowed by Maya's deferred dispatcher): no plugin, no server, no error.
maya.utils.executeDeferred(_load_dcc_mcp_maya, lowestPriority=True)

# RIGHT — lowestPriority is a scheduling flag of the evalDeferred command.
cmds.evalDeferred(_load_dcc_mcp_maya, lowestPriority=True)
```

## Method 5 — direct start_server for debugging

Direct server mode is useful for local debugging and `mayapy` scripts. In Maya
GUI, pass a dispatcher explicitly:

```python
from dcc_mcp_maya.dispatcher import MayaUiDispatcher, MayaUiPump
import dcc_mcp_maya

dispatcher = MayaUiDispatcher()
MayaUiPump(dispatcher).install()
handle = dcc_mcp_maya.start_server(host_dispatcher=dispatcher)
print(handle.mcp_url())  # exact OS-assigned direct URL
```

When using direct mode, configure the MCP host with the URL returned by
`handle.mcp_url()`. In plugin mode, use the stable gateway URL
`http://127.0.0.1:9765/mcp`; `dccmcp list` reports every registered
instance and its exact bound URL.

## Multiple Maya Versions

Each Maya version has its own Python interpreter. Install separately per version:

```bash
# Maya 2022 (Python 3.7)
"C:\Program Files\Autodesk\Maya2022\bin\mayapy.exe" -m pip install dcc-mcp-maya

# Maya 2024
"C:\Program Files\Autodesk\Maya2024\bin\mayapy.exe" -m pip install dcc-mcp-maya

# Maya 2025
"C:\Program Files\Autodesk\Maya2025\bin\mayapy.exe" -m pip install dcc-mcp-maya
```

If running multiple Maya instances simultaneously, plugin gateway mode is
simpler: every instance registers behind `http://127.0.0.1:9765/mcp`.

Direct servers also bind independent OS-assigned ports, so no manual port range
or pre-bind probe is needed:

```python
# Run this independently inside each Maya process.
handle = dcc_mcp_maya.start_server()
print(handle.mcp_url())
```

In normal multi-process use, let every process register with the gateway and
select the target instance through discovery metadata rather than copying
these transient direct URLs into a persistent client configuration.

## Upgrading

```bash
mayapy -m pip install --upgrade dcc-mcp-maya
```

## Uninstalling

```bash
mayapy -m pip uninstall dcc-mcp-maya
```

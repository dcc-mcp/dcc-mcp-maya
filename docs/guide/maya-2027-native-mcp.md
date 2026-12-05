# Maya 2027 Native MCP

Autodesk Maya 2027 (update 2027.3 and later) ships its own MCP services.
DCC-MCP runs alongside them without conflict and reports their state to the
gateway, so agents can find the native bridge from the same Maya instance.

Maya 2020–2026 have no native MCP. On those versions every probe in this
guide reports `unsupported` without warnings.

## The two native services

| Service | What it is | Started by |
|---------|------------|------------|
| **Autodesk Assistant** | MCP server used by Autodesk's built-in assistant panel. | `cmds.initializeMCP()` then `cmds.adpAssistant(aiAssistant=True)` when the assistant window opens. |
| **MCP bridge** | Streamable HTTP endpoint for third-party MCP clients. | The user, from **Preferences → MCP** or the status-line MCP button. |

### Assistant settings

Preferences category **Assistant**:

| optionVar | Default | Meaning |
|-----------|---------|---------|
| `mcpServerEnabled` | `true` | Assistant MCP server on/off. |
| `mcpAllowReadOnlyTools` | `true` | Allow read-only tools. |
| `mcpAllowTrustedScripting` | `false` | Allow script tools without review. |
| `mcpShowScriptPreview` | `true` | Scripts wait for the user to click **Run** in a preview card. |

`ADSK_MAYA_MCP_LEVEL_ASSISTANT` overrides these four when it matches
`^[0-3]$`. The mapping is Maya's own, from `prefsUpdateAssistant` in
`scripts/startup/updatePrefWndUI.mel` ("Levels: 0 off, 1 read-only, 2 and 3
read-only plus scripting", applied as `serverEnabled = (level >= 1)`):

| Level | Assistant server | Read-only tools | Trusted scripting |
|-------|------------------|-----------------|-------------------|
| 0 | off | — | — |
| 1 | on | yes | no |
| 2 | on | yes | yes |
| 3 | on | yes | yes |

The script preview stays on for every level. An invalid value is ignored,
and the probe reports the resulting server state as `native_mcp_assistant`.

### Bridge settings

Preferences category **MCP**:

| optionVar | Default | Meaning |
|-----------|---------|---------|
| `mcpBridgeEnabled` | `false`, **transient** | Every session starts with the bridge off; the user must turn it on. |
| `mcpBridgeToolLevel` | `1` | `1` read-only, `2` read-write. |
| `mcpBridgePortRangeStart` / `End` | `27210` / `27219` | Port range the bridge binds within. |
| `mcpBridgeTokenMode` | `1` | `1` new token on every open, `2` keep the token until regenerated. |

`ADSK_MAYA_MCP_LEVEL_BRIDGE` (`0`–`3`) overrides the enabled state and tool
level, per `prefsUpdateMcp` in the same file:

| Level | Bridge may open | Opt-in level |
|-------|-----------------|--------------|
| 0 | never (forced off) | — |
| 1 | yes, the user still opens it | read-only |
| 2 | yes, the user still opens it | read-write |
| 3 | yes, the user still opens it | read-write, no security check |

`createPrefWndUI.mel` documents level 3 as "read-write with no security
check", reachable only through the environment variable.

### Bridge protocol

- Binds `127.0.0.1` only, path `/mcp`.
- Requires `Authorization: Bearer <token>`; the token is shown only in the
  Preferences window and is deliberately not readable from scripts.
- Checks `Origin`, requires `Content-Type: application/json`.
- `MCP-Protocol-Version`: `2025-03-26`, `2025-06-18`, `2025-11-25`.
- Stateless: no session, no SSE.
- Script tool: `execute_mel_script_maya`, gated by a user consent step.

### Command flags (from `cmds.help`, Maya 2027.3)

```text
mcpBridge     -q -query, -o -open, -c -close,
              -apt -applyToken, -cje -copyJsonEntry, -ct -copyToken,
              -ht -holdToken, -pt -prepareToken, -rst -restoreToken,
              -rt -regenerateToken, -rtk -resetToken,
              -sje -showJsonEntry, -st -showToken,
              -tpb -techPreviewBadge <string>
initializeMCP (no flags)
adpAssistant  -ai -aiAssistant on|off, -mcp -updateMCPServer <string> <int>
```

`mcpBridge -query` returns the bound port, or `0` when the bridge is closed.

## Coexistence with DCC-MCP

| Concern | Native bridge | DCC-MCP | Conflict? |
|---------|---------------|---------|-----------|
| Ports | 27210–27219 | OS-assigned instance port, sidecar port, gateway 9765 | No |
| Registry | Does not write `.dcc-mcp` | FileRegistry rows | No |
| Process | Inside Maya | Inside Maya plus `dcc-mcp-server` sidecar | No |
| Main thread | Runs scene work on the main thread | Runs `affinity: main` tools on the main thread | Calls queue behind each other |

The only shared resource is Maya's main thread: a long native tool call
delays DCC-MCP calls and vice versa. Nothing breaks; keep long work async.

DCC-MCP also never touches the native services:

- It does not open, close, or reconfigure the bridge and writes no `mcp*`
  optionVar.
- It does not read the bridge token or call any token flag.
- It does not override Autodesk's MEL procs (`mcpSetBridgeEnabled`,
  `mcpUpdateStatusLineButton`) or Python modules.
- Its dialog firewall wraps only `cmds.file` prompts during MCP-dispatched
  jobs; it does not patch `confirmDialog`, so the Assistant's script preview
  and consent cards keep working.
- It closes Maya's legacy default `commandPort` (`:50007`) and suppresses
  commandPort security prompts. Neither native service uses `commandPort`.
- It disables AutoSave for the session (`DCC_MCP_MAYA_DISABLE_AUTOSAVE=0`
  opts out). This is unrelated to the native services.

## Checking native state

Typed tool (load `maya-dev` first):

```bash
dcc-mcp-cli call maya_dev__native_mcp_status --json '{}'
```

The result reports `supported`, the bridge state, URL, port range,
applied/configured tool level, token mode (never the token), any
`ADSK_MAYA_MCP_LEVEL_*` override, and the Assistant state. The tool is
`execution: sync`, `affinity: main`, read-only.

A port-range endpoint that exists but cannot be parsed is reported as
`null` instead of failing the call.

## Registry metadata contract

Each probe publishes these keys. They use a DCC-neutral `native_mcp_*`
prefix so other vendors' native MCP servers can reuse the contract.

| Key | Values |
|-----|--------|
| `native_mcp_bridge` | `serving` \| `stopped` \| `forced_off` \| `unsupported` \| `unknown` |
| `native_mcp_bridge_url` | `http://127.0.0.1:<port>/mcp`, only while `serving` |
| `native_mcp_bridge_tool_level` | `read_only` \| `read_write` |
| `native_mcp_bridge_token_mode` | `per_open` \| `persistent` |
| `native_mcp_bridge_probed_at_unix` | Probe time, seconds, as a string |
| `native_mcp_assistant` | `enabled` \| `disabled` \| `unsupported` |

No key carries the token or anything derived from it.

There is no event for bridge state changes, so the adapter samples at the
refresh points it already has (registration, capability snapshot, context
snapshot), at most once per 5 s, on the main thread. Off the main thread it
reuses the last sample.

Where the keys appear:

- **`maya_dev__native_mcp_status`** — under `context.metadata`, in every mode.
- **`scene://current`** — the in-process server's MCP resource carries the
  adapter's full context snapshot, including these keys.
- **FileRegistry row metadata** — only when the in-process server writes its
  own row. The adapter stages the keys into `instance_metadata` and pushes
  them with `update_gateway_metadata`, but in the default GUI setup the row
  is written by the Rust per-DCC sidecar. dcc-mcp-core 0.22.x has no
  adapter → sidecar metadata channel, so that row carries no `native_mcp_*`
  keys (confirmed on Maya 2027.3). Gateway linkage of the native bridge to a
  Maya instance needs that channel in dcc-mcp-core first.

`GET /v1/context` does not carry the keys: dcc-mcp-core serializes a fixed
schema (`scene`, `version`, `dcc`, `display_name`, `documents`, counts) and
drops adapter fields. A missing channel is not an error; the adapter logs at
debug level only.

Set `DCC_MCP_MAYA_NATIVE_MCP_REPORT=0` to stop probing and publishing.

## GUI coexistence results (Maya 2027.3)

Measured in an isolated interactive session running this adapter, with
calls through the gateway and the native bridge opened by the user flow:

- With the bridge serving on port 27210, 12 concurrent `affinity: main`
  gateway calls all succeeded (slowest 0.30 s).
- The bridge kept answering unauthenticated requests with `401` during those
  calls, and in about 2 ms while a DCC-MCP call held the main thread.
- The probe reported `serving` with the URL while the bridge was open, then
  `stopped` without a URL after it closed. DCC-MCP calls worked in both
  states.
- The bridge's open-confirmation dialog appeared normally with the plug-in
  loaded; the adapter's dialog guards do not intercept native dialogs.

Not exercised: authenticated bridge tool calls (only the user can copy the
token) and the Assistant chat UI.

## Known limitations

- **The bridge is unavailable in `mayapy`.** In a standalone or batch
  session `cmds.mcpBridge(open=True)` fails with
  `MCP is not available in this session.` (or
  `the MCP bridge is not enabled in this session.` before the optionVar is
  set). The native services require an interactive Maya GUI. In `mayapy`
  the probe reports `stopped`.
- **No automatic opening.** Autodesk designed the bridge to be enabled by
  the user each session; DCC-MCP does not offer a way to open it.
- **Registry row has no `native_mcp_*` keys in sidecar mode.** See
  [Registry metadata contract](#registry-metadata-contract); this needs an
  adapter → sidecar metadata channel in dcc-mcp-core.
- **The sidecar route runs `affinity: any` tools on the main thread.** In the
  default GUI setup, gateway calls reach Maya through the sidecar's
  `qtserver://` dispatcher, which dcc-mcp-core runs on Maya's main thread.
  An `affinity: any` tool therefore waits for a running main-thread call:
  5.0 s behind a 6 s call in the test above. Through the in-process route
  (the row's `discovery_mcp_url`), the same tool finished in 0.23 s while the
  main thread was blocked. The fix belongs in dcc-mcp-core.
- **Trust Center prompts for untrusted plug-in paths.** Maya 2027 asks before
  loading a plug-in from a location outside the Trust Center allow list. Add
  the adapter's plug-in directory under *Preferences → Security → Trusted
  locations* for unattended starts.
- **Instance version in sidecar mode.** dcc-mcp-core 0.22.x writes
  `version: null` for sidecar rows, so `dcc-mcp-cli list` shows
  `maya@unknown-…`. The adapter passes Maya's version to the sidecar as
  `--app-version` / `DCC_MCP_APP_VERSION`; the row shows it once the
  installed `dcc-mcp-server` supports that flag (core release after 0.22.2).

## Verification status

| Maya | Native MCP | DCC-MCP status |
|------|------------|----------------|
| 2020–2026 | none | CI (2022–2025, `tahv/mayapy`) |
| 2027.3 | Assistant + bridge | Locally verified: unit tests, `mayapy` standalone E2E, and GUI coexistence with the bridge in an isolated session. No public 2027 CI image. |

Run the local Maya 2027 checks with:

```bash
DCC_MCP_MAYA_2027_MAYAPY=/path/to/mayapy pytest tests/test_maya2027_local_e2e.py -m e2e
```

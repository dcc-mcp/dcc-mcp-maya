# Maya 2027 Native MCP

Autodesk Maya 2027 (update 2027.3 and later) ships its own MCP services.
DCC Buddy runs alongside them without conflict and reports their state to the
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

## Coexistence with DCC Buddy

| Concern | Native bridge | DCC Buddy | Conflict? |
|---------|---------------|---------|-----------|
| Ports | 27210–27219 | OS-assigned instance port, sidecar port, gateway 9765 | No |
| Registry | Does not write `.dcc-mcp` | FileRegistry rows | No |
| Process | Inside Maya | Inside Maya plus `dcc-mcp-server` sidecar | No |
| Main thread | Runs scene work on the main thread | Runs `affinity: main` tools on the main thread | Calls queue behind each other |

The only shared resource is Maya's main thread: a long native tool call
delays DCC Buddy calls and vice versa. Nothing breaks; keep long work async.

DCC Buddy also never touches the native services:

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

Maya has no bridge-state event, but Autodesk's own enable path writes `mcp*`
optionVars on every open, close and level change. The adapter watches those
writes with `scriptJob -optionVarChanged` (Maya 2027+ only; never the token
optionVar) and re-samples once, deferred, on the main thread. It also samples
at its existing refresh points (registration, capability snapshot, context
snapshot), at most once per 5 s. There is no polling and no Autodesk proc is
overridden. Off the main thread the adapter reuses the last sample.

Where the keys appear:

- **`maya_dev__native_mcp_status`** — under `context.metadata`, in every mode.
- **`scene://current`** — the in-process server's MCP resource carries the
  adapter's full context snapshot, including these keys.
- **FileRegistry row metadata.** When the in-process server owns the row, the
  adapter stages the keys into `instance_metadata` and pushes them with
  `update_gateway_metadata`. In the default GUI setup the row belongs to the
  per-DCC sidecar: when the installed `dcc-mcp-server sidecar --help` lists
  `--metadata-file`, the adapter passes a file unique to that sidecar launch.
  A background worker writes the latest pending sample atomically, so Maya's
  main thread does not wait for disk I/O. The sidecar validates the keys and
  merges them on its next heartbeat. Older cores skip the flag silently and the row carries
  no `native_mcp_*` keys. Files left by crashed Maya processes are removed
  the next time a sidecar starts.

`GET /v1/context` does not carry the keys: dcc-mcp-core serializes a fixed
schema (`scene`, `version`, `dcc`, `display_name`, `documents`, counts) and
drops adapter fields. A missing channel is not an error; the adapter logs at
debug level only.

Set `DCC_MCP_MAYA_NATIVE_MCP_REPORT=0` to stop probing and publishing.

## GUI results (Maya 2027.3)

Measured in an isolated interactive session running this adapter with a
dcc-mcp-core build that has the sidecar metadata channel and
affinity-aware sidecar routing. Calls went through the gateway; the native
bridge was opened through Autodesk's own confirmation dialog:

- The sidecar registry row reported `version: 2027` and the `native_mcp_*`
  keys from startup. It switched to `serving` with
  `http://127.0.0.1:27210/mcp` 2.5 s after the bridge opened and back to
  `stopped`, without the URL, 0.5 s after it closed. No key carried token
  material.
- With the bridge serving, 12 concurrent `affinity: main` gateway calls all
  succeeded (slowest 0.64 s) and ran on Maya's main thread.
- An `affinity: any` tool finished in 0.01 s while a 6 s main-thread call was
  running.
- The bridge kept answering unauthenticated requests with `401` during those
  calls, and in about 2 ms while a DCC Buddy call held the main thread.
- The bridge's open-confirmation dialog appeared normally with the plug-in
  loaded; the adapter's dialog guards do not intercept native dialogs.
- The adapter logged no warnings or errors.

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
  the user each session; DCC Buddy does not offer a way to open it.
- **Older dcc-mcp-core releases.** With dcc-mcp-core 0.22.x and earlier, the
  sidecar row carries no `native_mcp_*` keys and shows `version: null`
  (`maya@unknown-…`). Gateway calls to `affinity: any` tools also wait
  behind running main-thread work, because the sidecar's `qtserver://`
  route executes on Maya's main thread (5.0 s behind a 6 s call in testing).
  The core release that adds the sidecar metadata channel and
  affinity-aware sidecar routing fixes all three; the adapter needs no
  configuration change.
- **Trust Center prompts for untrusted plug-in paths.** Maya 2027 asks before
  loading a plug-in from a location outside the Trust Center allow list. Add
  the adapter's plug-in directory under *Preferences → Security → Trusted
  locations* for unattended starts.

## Verification status

| Maya | Native MCP | DCC Buddy status |
|------|------------|----------------|
| 2020–2026 | none | CI (2022–2025, `tahv/mayapy`) |
| 2027.3 | Assistant + bridge | Locally verified: unit tests, `mayapy` standalone E2E, and GUI E2E with the bridge in an isolated session (registry metadata and thread routing need the core release noted above). No public 2027 CI image. |

Run the local Maya 2027 checks with:

```bash
DCC_MCP_MAYA_2027_MAYAPY=/path/to/mayapy pytest tests/test_maya2027_local_e2e.py -m e2e
```

# DCC Buddy for Maya

<p align="center">
  <picture>
    <source media="(max-width: 540px) and (prefers-color-scheme: dark)" srcset="docs/assets/dcc-buddy-maya-compact-dark.svg">
    <source media="(max-width: 540px)" srcset="docs/assets/dcc-buddy-maya-compact.svg">
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/dcc-buddy-maya-dark.svg">
    <img src="docs/assets/dcc-mcp-maya.svg" alt="DCC Buddy for Maya — rigging a folded crane with joints and control rings" width="600">
  </picture>
</p>

Use `dcc-mcp-maya` to inspect a scene, set up a rig or key an animation through the Model Context Protocol (MCP). The default sidecar handles MCP requests while Maya runs scene operations on its main thread.

<!-- dcc-mcp-agent-quickstart:start -->

## Use Maya with AI agents

Install the official DCC Buddy Agent Skill. Codex users can use the native plugin
marketplace:

```powershell
codex plugin marketplace add dcc-mcp/dcc-mcp-agent-plugins
codex plugin add dcc-mcp@dcc-mcp
```

For Claude Code, CodeBuddy, Cursor, Gemini CLI, and other supported agents, use
the [official installation guide](https://github.com/dcc-mcp/dcc-mcp-agent-plugins#install). Start Maya,
enable this adapter, and verify that the running instance is registered:

```powershell
dccmcp list
```

Then ask your agent:

```text
Use dcc-mcp to inspect the current Maya scene.
```

The list must include `dcc_type=maya`. If it does not, follow the
[connection troubleshooting guide](https://github.com/dcc-mcp/dcc-mcp-agent-plugins#adapter-connection-troubleshooting).
<!-- dcc-mcp-agent-quickstart:end -->

<!-- dcc-mcp-coverage-pointer:start -->
<!-- Generated from dcc-mcp-catalog.yml by scripts/generate_adapter_pointer.py in dcc-mcp/dcc-mcp-core. Do not edit by hand. -->

## Why Use It

| What you get | Why it matters |
|---|---|
| **79+ discoverable typed Maya tools** across 29 bundled skill packages | Agents can call validated tools for scene, mesh, material, animation, rigging, Bifrost, dynamics, render, revisioned Asset Sync, pipeline work, and live tool-development diagnostics. |
| **Progressive loading** | Maya boots with a compact tool surface; agents discover unloaded capabilities and load only what they need. |
| **Sidecar isolation by default** | HTTP/gateway runtime is out of Maya's UI thread, with a Qt dispatcher bridge back into Maya. |
| **Multi-instance gateway** | Run several Maya sessions behind one local MCP URL, with optional LAN gateway exposure. |
| **Operational guardrails** | Readiness probes, project persistence, MCP resources, job persistence, crash cleanup, cancellation, and script-execution lockouts. |

## Part of the DCC Buddy host matrix

**dcc-mcp-maya** — Core Maya adapter for DCC Buddy — gateway-managed instance,
mayapy-based MCP server.

It is one of **49 host adapters** in the DCC Buddy catalog. Every adapter speaks the
same MCP protocol and builds on the same core runtime contract; each one exposes the
tools its own host needs on top of that.

- [All host adapters and install metadata](https://dcc-mcp.github.io/ecosystem)
- [Host matrix on the core README](https://github.com/dcc-mcp/dcc-mcp-core#readme)
- [Showcase](https://dcc-mcp.github.io/showcase)

This block is generated from the catalog entry in
[`dcc-mcp-catalog.yml`](https://github.com/dcc-mcp/dcc-mcp-core/blob/main/dcc-mcp-catalog.yml).
Re-run the generator after changing the catalog.
<!-- dcc-mcp-coverage-pointer:end -->

## Showcase

### Canonical 5-Stage Character Rigging (Recorded with StageCut)

[![Part-by-part Maya character rig showcase recorded with StageCut](docs/images/maya-voxy-rig-showcase-thumb.png)](docs/images/maya-voxy-rig-showcase.mp4)

[**▶ Watch Maya Rig Showcase MP4 (1280×720, 30 fps, 24 s)**](docs/images/maya-voxy-rig-showcase.mp4)

- **Pipeline:** Follows `maya-rigging`'s canonical 5-stage production order (*Archetype Classification → Clean Model Gate → Full Skeleton & LRA Orientation → Skinning & Joint-Only Deformation Verification → Skeleton-Driven Control Rig*) with zero `nonLinear` deformers, 6 color-coded Display Layers, and 5 Selection Sets.
- **Part-by-part verification:** Isolates every controllable subsystem in anatomical order — Global Master, Root/COG, Spine + volume-preserving Squash/Bend, Paws + `FollowBody` space switch, Feet Roll/Bank, Eye Aim + front-of-chain facial blendShapes, secondary accessories/FK cloth, and baked action clips.
- **Video production:** Recorded, highlighted, privacy-redacted, and rendered at 30 fps with **[StageCut](https://github.com/dcc-mcp/stagecut)** (`edit.chapters` non-overlapping top chapter strip + auto-clamped Channel Box callouts + frosted-glass redaction).

### Houdini → Maya AssetSync v2

![Houdini-authored honeybee model, groom, and animation synchronized into Maya with AssetSync v2 and rendered with Arnold](docs/images/maya-asset-sync-arnold-showcase.gif)

- **Source:** The honeybee model, rig, 96-frame body/wing animation, and groom curves were authored in Houdini. Maya receives the asset through AssetSync v2 `native` mode; `usd_proxy` remains available when USD composition fidelity is more important than native editing.
- **Editable transfer:** The Maya scene retains **61 native joints**, **946 editable animation curves**, and **31,306 native NURBS groom/vein curves**. Four additional tagged NURBS wing controls bring the scene total to **31,310 curves**; each exposes only keyable rotate XYZ channels and drives a native `orientConstraint` plus additive rotation node, preserving the original 96-frame joint curves instead of baking over them. Arnold curve collectors add editable root-to-tip width profiles without replacing the source curves with mesh tubes. Six project-relative 2K texture files drive sRGB Base Color plus Raw roughness/height through native UVs and editable `standardSurface`/`aiStandardHair` nodes. AssetSync inspection reports bounded texture/material connections and explicit controller/constraint editability evidence without guessing from names or counting groom curves as controls.
- **Wing-control proof:** With all four controls neutral, sampled joint world-matrix delta from the source animation is **0.0**. A 10-degree left-front control probe moves its joint, membrane, and vein rig together, then returns all three to **0.0** matrix delta when reset. The four control shapes use distinct viewport offsets while their transforms remain neutral at the wing pivots, and they are excluded from Arnold rendering.
- **Verified Arnold output:** Maya 2026 / Arnold 7.4.3.2 cold renders at **1280×720** on frames 1, 17, 33, 49, 65, and 81 produce six distinct joint-pose hashes. The scene uses ACEScg rendering with the ACES 1.0 SDR-video view, a camera-hidden CC0 [Cloudy Vondelpark HDRI](https://polyhaven.com/a/cloudy_vondelpark), and neutral softboxes. The technical chart changes by at most **1/255** across light variants while all three physical reference spheres respond to the rig. The decoded GIF uses one palette with 24 chart and three reference entries reserved, no dithering, **0/255** temporal chart drift, and at most **1/255** source error.

### ZBrush → Maya round trip

![ZRemeshed Fantasy Dragon imported from ZBrush into Maya with wireframe-on-shaded topology](docs/images/zbrush-maya-fantasy-dragon-showcase.png)

- **Source:** [Artec 3D Fantasy Dragon](https://www.artec3d.com/3d-models/fantasy-dragon), used under CC BY 4.0; the source model is not included in this repository.
- **Processing:** A typed ZBrush-to-Maya round trip verifies the **2,499,970-vertex / 5,000,000-face** source, imports its ZRemesh into an isolated namespace, and enables wireframe-on-shaded inspection.
- **Verified output:** Real Maya 2026 evidence contains the **115,336-vertex / 115,364-face** ZRemesh and a saved scene. See the [full workflow and copyable prompt](https://dcc-mcp.github.io/showcase#zbrush-maya-roundtrip).

## Install and enable with the official CLI

The standard way to install and enable this adapter is the `dccmcp` CLI from
[dcc-mcp/dcc-mcp-cli](https://github.com/dcc-mcp/dcc-mcp-cli). The `dcc-mcp-cli`
executable remains a compatibility alias for existing automation. The CLI is
the control plane for every shell-capable agent; IDE users can keep using the
MCP endpoint described in the [Quick Start](#quick-start) section.

### Install or update the CLI

Install the latest official CLI release with the published installer. Review
the script before running it; set `DCC_MCP_VERSION` to pin a specific release.

```bash
# Linux/macOS
curl -fL https://raw.githubusercontent.com/dcc-mcp/dcc-mcp-cli/main/scripts/install-cli.sh -o install-cli.sh
cat install-cli.sh
sh ./install-cli.sh
```

```powershell
# Windows PowerShell
Invoke-WebRequest https://raw.githubusercontent.com/dcc-mcp/dcc-mcp-cli/main/scripts/install-cli.ps1 -OutFile .\install-cli.ps1
Get-Content -Raw .\install-cli.ps1
& .\install-cli.ps1
```

Windows users can also use `winget install --id DccMcp.DccMcpCli --exact`, and
macOS users can use `brew tap dcc-mcp/tap && brew install dccmcp`. Keep the CLI
current with `dccmcp update` (or the explicit `dccmcp update check` and
`dccmcp update apply` forms). Updating the CLI does not update a running
`dcc-mcp-server`; update that server in its own environment.

### Install and enable Maya

Browse the release catalog and install this adapter. `install` stages files
only — it does **not** start Maya, load the plugin, or register a live session.
Read the plan's `next_steps` (or the [Install SOP](install.md)), perform those
host-side steps, and only then check readiness:

```bash
dccmcp dcc-types
dccmcp install --dcc-type maya --json          # review the plan and its next_steps
dccmcp install --dcc-type maya --execute --json  # apply after consent gating
```

Complete the `next_steps` from the install report: start Maya, wait for the
deferred `userSetup.py` / plugin load, and launch the instance if the report
asks for it. Then confirm the running session before tool calls:

```bash
dccmcp wait-ready --dcc-type maya
dccmcp list
```

`dcc-types` reports release-catalog support, and `list` reports live sessions.
A filesystem plugin link alone is not live readiness — `wait-ready` and `list`
must report the running instance before calls route to it.

If a tool belongs to an inactive progressive skill, load it before retrying:

```bash
dccmcp load-skill <skill-name> --dcc-type maya
```

Use typed tools for scene work:

```bash
dccmcp search --query "<task>" --dcc-type maya
dccmcp describe <tool-slug>
dccmcp call <tool-slug> --json '{"key":"value"}'
```

For post-task improvement, attach a stable session id with `--agent-session-id
<task-id>` (via `--require-gateway`), then query `dccmcp stats --range 24h
--session-id <task-id>`. Direct local MCP calls are not included in gateway
statistics. Pass the bounded evidence to the `review_skill_improvement` prompt
from `dcc-mcp-skills-creator`.

## Agent workflow

AI agents can use `dccmcp` for discovery and calls (the `dcc-mcp-cli` alias also
works); the default local profile may call an instance directly, while gateway
routing is available. IDE users may use the MCP endpoint. Prefer typed skills
and tools over raw scripts.

Bring Autodesk Maya to MCP-native AI agents.

`dcc-mcp-maya` turns Maya into a standards-compliant **MCP Streamable HTTP** backend. Agents can inspect scenes, create geometry, edit materials, run animation and render workflows, export assets, and recover project state through typed tools instead of brittle ad-hoc scripts.

The Maya plugin starts a Rust `dcc-mcp-server` sidecar by default, so HTTP and gateway traffic stay isolated from Maya's UI thread while actual Maya API work is routed through Maya-safe dispatchers.

[![CI](https://github.com/dcc-mcp/dcc-mcp-maya/actions/workflows/ci.yml/badge.svg)](https://github.com/dcc-mcp/dcc-mcp-maya/actions/workflows/ci.yml)
[![codecov](https://codecov.io/gh/dcc-mcp/dcc-mcp-maya/graph/badge.svg)](https://codecov.io/gh/dcc-mcp/dcc-mcp-maya)
[![GitHub release](https://img.shields.io/github/v/release/dcc-mcp/dcc-mcp-maya?label=release)](https://github.com/dcc-mcp/dcc-mcp-maya/releases)
[![GitHub release date](https://img.shields.io/github/release-date/dcc-mcp/dcc-mcp-maya?label=released)](https://github.com/dcc-mcp/dcc-mcp-maya/releases)
[![Last commit](https://img.shields.io/github/last-commit/dcc-mcp/dcc-mcp-maya?label=last%20commit)](https://github.com/dcc-mcp/dcc-mcp-maya/commits/main/)
[![Issues](https://img.shields.io/github/issues/dcc-mcp/dcc-mcp-maya?label=issues)](https://github.com/dcc-mcp/dcc-mcp-maya/issues)
[![Pull requests](https://img.shields.io/github/issues-pr/dcc-mcp/dcc-mcp-maya?label=PRs)](https://github.com/dcc-mcp/dcc-mcp-maya/pulls)
[![PyPI](https://img.shields.io/pypi/v/dcc-mcp-maya?label=PyPI)](https://pypi.org/project/dcc-mcp-maya/)
[![PyPI downloads](https://img.shields.io/pypi/dm/dcc-mcp-maya?label=downloads%2Fmonth)](https://pypistats.org/packages/dcc-mcp-maya)
[![Downloads](https://static.pepy.tech/badge/dcc-mcp-maya)](https://pepy.tech/project/dcc-mcp-maya)
[![Python](https://img.shields.io/pypi/pyversions/dcc-mcp-maya?label=Python)](https://pypi.org/project/dcc-mcp-maya/)
[![Maya](https://img.shields.io/badge/Maya-2020%2B-37A5CC)](https://www.autodesk.com/products/maya/overview)
[![MCP](https://img.shields.io/badge/MCP-Streamable%20HTTP-6f42c1)](https://modelcontextprotocol.io/)
[![dcc-mcp-core](https://img.shields.io/badge/dcc--mcp--core-%3E%3D0.22.2%2C%3C0.23.0-blue)](https://github.com/dcc-mcp/dcc-mcp-core)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

## Quick Start

Install Maya through the official CLI (see
[Install and enable with the official CLI](#install-and-enable-with-the-official-cli)):

```bash
dccmcp dcc-types
dccmcp install --dcc-type maya --json            # review the plan and its next_steps
dccmcp install --dcc-type maya --execute --json  # apply after consent gating
```

Complete the plan's `next_steps` (start Maya, wait for the deferred plugin load,
and launch the instance if requested). `install` does not start a host or
create a live registration. Then verify readiness:

```bash
dccmcp wait-ready --dcc-type maya
dccmcp list
```

`dccmcp list` must include `dcc_type=maya` before tool calls will route to the
running session. Smoke test from your MCP host or shell:

```text
Search for Maya tools, load the maya-primitives skill, and create a cube.
```

IDE users can also point an MCP client at the stable gateway URL:

```json
{
  "mcpServers": {
    "maya": {
      "url": "http://127.0.0.1:9765/mcp"
    }
  }
}
```

Agent-assisted setup is available if you want an AI agent to walk through the
host-side steps:

```text
Help me install dcc-mcp-maya using https://github.com/dcc-mcp/dcc-mcp-maya/blob/main/install.md.
```

The agent should follow
[`install.md`](https://github.com/dcc-mcp/dcc-mcp-maya/blob/main/install.md),
which delegates the setup workflow to
[`skills/dcc-mcp-maya-setup`](https://github.com/dcc-mcp/dcc-mcp-maya/tree/main/skills/dcc-mcp-maya-setup).

### Host-side and manual installation (supplementary)

These paths only apply when the official CLI cannot own the host lifecycle,
for example a studio-managed Maya deployment or a source checkout. They are
not the standard path.

Install into Maya's Python. The normal install includes the standard
`dcc-mcp-server` runtime used by the default gateway path:

```bash
mayapy -m pip install dcc-mcp-maya
```

Load the Maya plugin from `maya/plugin/dcc_mcp_maya_plugin.py` with
**Window > Settings/Preferences > Plug-in Manager**. The plugin starts the
Maya bridge, starts or joins the local gateway, and installs the Qt dispatcher
needed by `affinity: main` tools.

For auto-start, copy or source the bundled `maya/userSetup.py`. It defers
plugin loading until Maya is idle and uses the same gateway path as the
Plug-in Manager.

Direct `start_server()` uses an OS-assigned instance port. In Maya GUI, pass a
UI dispatcher explicitly:

```python
from dcc_mcp_maya.dispatcher import MayaUiDispatcher, MayaUiPump
import dcc_mcp_maya

dispatcher = MayaUiDispatcher()
MayaUiPump(dispatcher).install()
handle = dcc_mcp_maya.start_server(host_dispatcher=dispatcher)
print(handle.mcp_url())  # Exact direct endpoint selected by the OS
```

Connect through the stable gateway on `9765`, or use the printed URL for an
explicit direct debugging connection.

### Headless Mayapy

Start a new standalone instance through Maya's official Python executable:

```bash
mayapy -m dcc_mcp_maya --port 0 --gateway-port 9765 --json
```

The CLI requires Core 0.22.2 or newer, initializes Maya, pumps Core's dispatcher on the owning main thread,
and uninitializes Maya on shutdown. The startup JSON reports the actual host
PID and direct MCP endpoint; the gateway discovers this standalone instance.
Use repeated `--skill-path` arguments to load project skills and
`--registry-dir` to select an isolated registry. The existing `dcc-mcp-maya`
console command continues to manage installation.

For an already initialized batch interpreter, call
`dcc_mcp_maya.serve_headless(stop_event=...)` from the main thread. The caller
owns Maya initialization and the stop event; the function owns its server and
dispatcher. GUI sessions use the plugin or `start_server()` with a UI dispatcher.

For Windows standalone services, drive cooperative shutdown with the stop event
passed to `serve_headless(stop_event=...)` through a custom Python wrapper;
the module CLI does not expose a stop event. Console signals (Ctrl+C / Ctrl+Break)
are not a guaranteed graceful-shutdown mechanism, and force
termination can leave a stale registry entry and an orphan lock file. See
**Graceful Shutdown on Windows** in the
[standalone guide](docs/guide/standalone.md).

## Architecture

<p align="center">
  <img src="docs/assets/readme-architecture.svg" alt="dcc-mcp-maya architecture: MCP clients, sidecar gateway, Maya Qt dispatcher, typed skills, resources, readiness, and project state" width="100%">
</p>

The default plugin path is:

1. MCP host connects to the standalone gateway at `http://127.0.0.1:9765/mcp`.
2. Each Maya plugin starts a per-DCC `dcc-mcp-server sidecar`; the sidecar ensures the machine-wide gateway is running and registers this Maya as a backend.
3. The sidecar calls back into Maya through the Qt event-loop dispatcher.
4. `MayaMcpServer` routes work to typed skills, resources, project tools, readiness, metrics, and the Maya API.

Set `DCC_MCP_MAYA_SIDECAR=0` before loading the plugin to use the legacy in-process gateway path. The standalone gateway is loopback-only by default. To opt into LAN access, set a positive `DCC_MCP_GATEWAY_REMOTE_PORT` (for example `59765`) before loading the plugin. Maya passes explicit sidecar labels (`Maya <version> pid <pid>`), stable `instance_id`, and a machine-level gateway name (`DCC_MCP_GATEWAY_NAME` or `dcc-mcp-gateway@<hostname>`) so `/admin`, `/health`, and CLI `list` can separate gateway ownership from Maya sessions.

## Tool Surface

Default startup is intentionally small: `maya-scripting` and the core `maya-scene` group are available immediately, while other skills stay discoverable through `dcc_capability_manifest`, `search_skills`, and `search_tools`.

| Stage | Purpose | Skills |
|---|---|---|
| `bootstrap` | Escape hatch when no typed skill fits | `maya-scripting` |
| `scene` | Scene lifecycle, DAG, attributes, node graph, viewport display | `maya-scene`, `maya-scene-assembly`, `maya-display`, `maya-attributes`, `maya-node-graph` |
| `authoring` | Meshes, UVs, materials, rigs, animation, Bifrost, dynamics, expressions, lighting | `maya-primitives`, `maya-mesh-ops`, `maya-uv-ops`, `maya-materials`, `maya-material-library`, `maya-texture-bake`, `maya-rigging`, `maya-animation`, `maya-dynamics`, `maya-bifrost`, `maya-pose-library`, `maya-expressions`, `maya-light-rig` |
| `interchange` | Geometry, scene I/O, and revisioned cross-DCC sync | `maya-geometry`, `maya-asset-sync`, `maya-export-preset` |
| `pipeline` | Project, publish, shot export, render, render farm, development diagnostics | `maya-dev`, `maya-pipeline`, `maya-shot-export`, `maya-render`, `maya-render-farm` |

Typical agent flow:

```text
search_skills / dcc_capability_manifest
  -> load_skill("maya-primitives")
  -> maya_primitives__create_sphere(...)
  -> activate_group("extended") only when optional tools are needed
```

`execute_python` and `execute_mel` remain available as escape hatches, while common plug-in lifecycle work should use `maya_scripting__list_plugins`, `maya_scripting__load_plugin`, and `maya_scripting__unload_plugin`. Operators can refuse the named raw-execution tools with `DCC_MCP_MAYA_DISABLE_EXECUTE_PYTHON=1` / `DCC_MCP_MAYA_DISABLE_EXECUTE_MEL=1`, or refuse **all code-bearing tools** with `DCC_MCP_MAYA_DISABLE_ARBITRARY_SCRIPT=1` — see [Restricted mode](#restricted-mode-code-bearing-tools) below.

See [`src/dcc_mcp_maya/skills/SKILLS_INDEX.md`](src/dcc_mcp_maya/skills/SKILLS_INDEX.md) for task-to-skill routing examples and [`docs/guide/mcp-tools.md`](docs/guide/mcp-tools.md) for a user-facing tool map.

### Restricted mode (code-bearing tools)

`DCC_MCP_MAYA_DISABLE_ARBITRARY_SCRIPT=1` means **"disallow arbitrary code evaluation across this adapter's code-bearing tool surface"**. A tool is code-bearing when a caller-supplied string is passed, unmodified, to a Maya code-evaluation API. A MEL expression can embed `python(...)`, so `create_expression` / `edit_expression` are code-bearing; string filtering is **not** a substitute for a policy check.

The canonical inventory lives in `dcc_mcp_maya._code_policy.CODE_BEARING_TOOLS` and is pinned against the shipped `tools.yaml` catalog by `tests/test_arbitrary_script_policy.py`:

| Code-bearing tool | Entry point |
|---|---|
| `execute_python`, `execute_mel`, `write_module` | `maya-scripting` |
| `introspect_eval` | `maya-scripting` (Python expression evaluator) |
| `create_expression`, `edit_expression` | `maya-expressions` |
| `get_script_node` (`action="create"` only) | `maya-scripting` (`scriptNode` body) |
| `run_script`, `run_entrypoint`, `run_check`, `reload_modules`, `start_debugpy` | `maya-dev` (development code execution / import / debugger) |
| `load_plugin` | `maya-scripting` / `maya-plugins` (loads new native code) |

Development entry points are a separate policy surface, not an exception: `maya-dev` is `default_active: false` and gated by `DCC_MCP_MAYA_DEV_ROOTS`, but a caller can still `load_skill("maya-dev")`, so every tool that actually runs or imports code from an attached root is gated. `attach_project` (root registration only), `unload_plugin` and `list_plugins` remain available.

Read-only and typed tools stay available in restricted mode, including `list_expressions`, `delete_expression`, the `get` / `delete` actions of `get_script_node`, and the animation / rigging vocabulary. Tools that build a fixed MEL command from validated typed parameters (for example FBX export options) are typed tools, not code-bearing entry points. A reverse contract test scans every shipped `tools.yaml` for code-evaluation primitives and fails if an entry is neither gated nor explicitly reviewed.

**This is not a sandbox and not a cross-DCC guarantee.** It refuses the enumerated tool entry points before they reach the host; it does not restrict Python or MEL inside Maya.

| Surface | Behaviour |
|---|---|
| `dcc-mcp-maya` tool calls | Code-bearing tools refused; typed / read-only tools still work. |
| Other `dcc-mcp-*` adapters (Blender, 3ds Max, Houdini, Photoshop, …) | Unaffected. Each adapter owns its execution policy; do not assume this flag applies there. |
| `dcc-mcp-core` / gateway dispatch | No global sandbox switch is added. No Core change is required for this adapter-local policy. |
| Code already inside a session (scene-file script nodes, plug-ins, `userSetup.py`, scene callbacks, gateway-side calls) | Out of scope. The flag cannot retroactively audit or block it. |

Set the flag before Maya starts. It is read per call, and the regression suite covers the SDK functions, the `main(**kwargs)` dispatch entry points, and a full MCP `tools/list` → `load_skill` → `tools/call` round trip with a harmless in-memory marker.

## Runtime Features

| Feature | Surface |
|---|---|
| Capability manifest | `dcc_capability_manifest({"loaded_only": false})` returns a compact index of loaded and unloaded Maya actions without full schemas. |
| MCP resources | `scene://current`, `maya-cmds://help/<command>`, `maya-cmds://flags/<command>`, `maya-api://signatures/<class>`, `maya-project://current`. |
| Readiness | `/v1/readyz` reports `process`, `dispatcher`, and `dcc` readiness before orchestration routes work to Maya. |
| Project state | `project_save`, `project_load`, `project_resume`, and `project_status` persist state under `<scene_dir>/.dcc-mcp/project.json`. |
| Job persistence | Optional SQLite-backed job storage with `DCC_MCP_MAYA_JOB_STORAGE` and `DCC_MCP_MAYA_JOB_RECOVERY=requeue`. |
| Shutdown hardening | Maya exiting hook, `atexit`, process sentinel, and optional defensive finalizer reduce stale registry rows. |
| Safe sessions | MCP-dispatched Maya jobs suppress blocking modal dialogs and snooze AutoSave unless opted out. |
| Metrics | Optional Prometheus `/metrics` endpoint via `DCC_MCP_MAYA_METRICS=1`. |
| Dev workflow | `maya-dev` can attach a local Python tool project, hot-reload modules, run entrypoints/scripts, start debugpy, and capture Maya UI evidence. |

## Installation

The standard install path is the `dccmcp` CLI described in
[Install and enable with the official CLI](#install-and-enable-with-the-official-cli).
The paths below are host-side supplements for studio-managed deployments and
source checkouts; use them only when the CLI cannot own the Maya lifecycle.

### PyPI

```bash
mayapy -m pip install dcc-mcp-maya
```

### Maya Module ZIPs

Release module archives bundle the Maya plugin, `dcc-mcp-maya`, and the
in-process Python bridge dependencies such as `dcc-mcp-core`, plus the
`dcc-mcp-server` sidecar binary used by the default plugin gateway mode.
Each archive includes `module-info.json` with `adapter_version`,
`embedded_core_version`, and `bundled_server_version` so release smoke reports
can distinguish the Maya adapter, embedded core runtime, sidecar server, and
external CLI/gateway versions. The module assembler resolves
`dcc-mcp-core` from the declared PyPI dependency range (latest compatible
release, falling back to the declared minimum if PyPI is unreachable);
`embedded_core_version` records the exact version verified in the archive,
not a fixed pin. On Windows and Linux, the Maya 2022 / Python 3.7 module
keeps Python 3.7-compatible wheels through 2026-12-31, provided a matching
cp37 wheel is available; macOS packages exclude Maya 2022.
Clean-machine verification:

```bash
mayapy -c "from dcc_mcp_maya.sidecar import resolve_sidecar_binary; print(resolve_sidecar_binary())"
```

Set `DCC_MCP_SERVER_BIN` only when you want to override the bundled sidecar
executable. Set `DCC_MCP_MAYA_SIDECAR=0` before loading the plugin to use the
legacy in-process gateway path.

### Maya Plugin

1. Put `maya/plugin/dcc_mcp_maya_plugin.py` on `MAYA_PLUG_IN_PATH`.
2. Load it from **Window > Settings/Preferences > Plug-in Manager**.
3. Point your MCP host at `http://127.0.0.1:9765/mcp`.

For auto-start, copy or source the bundled `maya/userSetup.py`. If you maintain
your own `userSetup.py`, queue the load on Maya's deferred command queue:

```python
import maya.cmds as cmds

cmds.evalDeferred(
    lambda: cmds.loadPlugin("dcc_mcp_maya_plugin", quiet=True),
    lowestPriority=True,
)
```

Prefer `cmds.evalDeferred` to `maya.utils.executeDeferred` for start-up
auto-load. `maya.utils.executeDeferred` runs on Maya's **idle event loop**,
which only fires once the main thread actually goes idle; during a GUI
start-up that may never happen, and the plug-in silently never loads.

Never pass `lowestPriority` to `maya.utils.executeDeferred` either: it forwards
extra keyword arguments to the callable, so the load callback raises
`TypeError` inside Maya's deferred dispatcher and fails with no visible error.
`cmds.evalDeferred` treats `lowestPriority` as the scheduling flag it is.

When you copy or source the bundled `maya/userSetup.py`, a failed auto-load is
written to the Script Editor, Maya's status line, and
`<DCC_MCP_MAYA_BOOTSTRAP_ERROR_DIR>` (default
`~/.dcc-mcp/receipts/bootstrap-errors/`). A hand-written `userSetup.py` like
the snippet above only gets the plug-in's own Script Editor / status-line
report, because the JSONL record is written by the bundled file.

Useful plugin defaults:

| Mode | URL |
|---|---|
| Plugin standalone gateway | `http://127.0.0.1:9765/mcp` |
| Optional LAN gateway | `http://<this-machine-lan-ip>:59765/mcp` |
| Direct `start_server()` | OS-assigned; inspect `handle.mcp_url()` |

## Configuration

| Environment variable | Default | Description |
|---|---|---|
| `DCC_MCP_MAYA_PORT` | `0` | TCP instance port; `0` lets the OS choose. |
| `DCC_MCP_MAYA_SERVER_NAME` | `maya-mcp` | Name shown in MCP `initialize`. |
| `DCC_MCP_MAYA_SKILL_PATHS` | none | Maya-specific skill search roots (`;` on Windows, `:` on Unix); each root can be a single skill package or contain child skill packages. |
| `DCC_MCP_SKILL_PATHS` | none | Global fallback skill search roots for all DCC adapters. |
| `DCC_MCP_MINIMAL` | `1` | `0` loads the full tool surface at startup. |
| `DCC_MCP_DEFAULT_TOOLS` | none | Comma-separated skill names to load at startup. |
| `DCC_MCP_MAYA_EXCLUDE_STUBS_FROM_TOOLS_LIST` | `0` | Hide `__skill__*` / `__group__*` stubs from large `tools/list` syncs. |
| `DCC_MCP_MAYA_SIDECAR` | `1` | `0` disables the default plugin sidecar process. |
| `DCC_MCP_SERVER_BIN` | auto | Override the `dcc-mcp-server` binary path. |
| `DCC_MCP_GATEWAY_PORT` | `9765` plugin | Local standalone gateway port; `0` disables gateway mode. |
| `DCC_MCP_GATEWAY_NAME` | `dcc-mcp-gateway@<hostname>` sidecar | Human-readable gateway label shown in admin and CLI diagnostics. |
| `DCC_MCP_GATEWAY_REMOTE_PORT` | `0` | LAN gateway listener port; disabled by default. Set a positive port to opt in. |
| `DCC_MCP_GATEWAY_REMOTE_HOST` | `0.0.0.0` | Bind address for the LAN gateway listener. |
| `DCC_MCP_REGISTRY_DIR` | OS temp dir | Shared FileRegistry directory for service discovery. |
| `DCC_MCP_MAYA_ENABLE_GATEWAY_FAILOVER` | `1` | Allow non-gateway instances to promote themselves on gateway loss. |
| `DCC_MCP_MAYA_ENABLE_WORKFLOWS` | `0` | Enable core workflow tools. |
| `DCC_MCP_MAYA_PROJECT_TOOLS` | `1` | `0` disables `project.*` MCP tools. |
| `DCC_MCP_MAYA_RESOURCES` | `1` | `0` disables MCP resource publishing. |
| `DCC_MCP_MAYA_READINESS_TIMEOUT_SECS` | none | Advisory timeout value for readiness consumers. |
| `DCC_MCP_MAYA_METRICS` | `0` | `1` enables Prometheus `/metrics`. |
| `DCC_MCP_MAYA_JOB_STORAGE` | `<data_dir>/jobs.db` | SQLite job persistence path; set `""` to disable. |
| `DCC_MCP_MAYA_JOB_RECOVERY` | `drop` | `requeue` resumes idempotent interrupted jobs. |
| `DCC_MCP_MAYA_HOT_RELOAD` | `0` | `1` watches skills for disk changes. |
| `DCC_MCP_MAYA_DEV_ROOTS` | none | Optional path-list of trusted roots that `maya-dev` projects must live under. |
| `DCC_MCP_MAYA_FAULTHANDLER` | `1` | `0` disables fatal-signal traceback logging from the Maya plugin. |
| `DCC_MCP_MAYA_SUPPRESS_CRASH_REPORTER` | `0` | `1` suppresses Maya crash reporter dialogs during unattended startup. |
| `DCC_MCP_MAYA_AUTO_DISMISS_CRASH_DIALOG` | `0` | `1` auto-dismisses detected Maya Qt recovery dialogs after main-thread tool calls and surfaces `maya_recovered` in results/context. |
| `DCC_MCP_MAYA_NATIVE_MCP_REPORT` | `1` | `0` stops probing Maya 2027's native MCP bridge and publishing the `native_mcp_*` keys. |
| `DCC_MCP_MAYA_DISABLE_AUTOSAVE` | `1` | `0` opts out of the plugin's AutoSave suppression during MCP jobs. |
| `DCC_MCP_MAYA_SAFE_SESSION` | `1` | `0` disables the modal-dialog firewall around MCP-dispatched jobs. |
| `DCC_MCP_MAYA_DISABLE_EXECUTE_PYTHON` | `0` | Refuse `execute_python`. |
| `DCC_MCP_MAYA_DISABLE_EXECUTE_MEL` | `0` | Refuse `execute_mel`. |
| `DCC_MCP_MAYA_DISABLE_ARBITRARY_SCRIPT` | `0` | Refuse **all code-bearing tools** (expressions, script nodes, raw Python/MEL, runtime module injection, expression evaluator, `maya-dev` run/import/debug entry points, `load_plugin`). Adapter-local policy, not a sandbox — see [Restricted mode](#restricted-mode-code-bearing-tools). |

### Studio Skill Paths and Rez

`DCC_MCP_MAYA_SKILL_PATHS` is read during server registration/startup and is
split with the platform path separator (`;` on Windows, `:` on Linux/macOS).
Each entry is a skill search root. The scanner accepts either a single skill
package directly or a directory whose immediate children are skill packages:

```text
studio_maya_skills/
└── skills/
    ├── lightbox-maya-dev/
    │   ├── SKILL.md
    │   ├── tools.yaml
    │   └── scripts/
    └── shot-publish/
        ├── SKILL.md
        └── scripts/
```

Rez packages should append the `skills` root in `package.py`:

```python
def commands():
    env.DCC_MCP_MAYA_SKILL_PATHS.append("{root}/skills")
```

`load_skill("lightbox-maya-dev")`, `search_skills`, the gateway `/v1/search`,
and `dcc_capability_manifest` operate on the skills discovered at registration
time. If a Rez context or environment variable changes after Maya has started,
restart/reload the plugin or start the server again so the adapter rescans the
new roots; `load_skill` activates an already discovered skill, but it does not
rescan newly added environment paths.

## Authoring Skills

Skill scripts should lazy-import `maya.cmds` inside the callable so packages can be discovered without a running Maya:

```python
from dcc_mcp_maya.api import maya_success, with_maya


@with_maya
def create_sphere(radius: float = 1.0) -> dict:
    import maya.cmds as cmds

    result = cmds.polySphere(radius=radius)
    return maya_success("Created sphere", object_name=result[0])
```

Every `tools.yaml` entry must declare execution mode and thread affinity:

```yaml
tools:
  - name: playblast
    description: Capture a viewport playblast
    execution: async
    affinity: main
    timeout_hint_secs: 600

  - name: list_export_presets
    execution: sync
    affinity: any
```

Use `affinity: main` for anything touching `maya.*` or scene state. Use `affinity: any` only for pure Python or filesystem work. CI enforces this with `tools/lint_skill_affinity.py`.

Long-running loops should poll cancellation:

```python
from dcc_mcp_maya import check_maya_cancelled, maya_success


def render_frames(frames):
    for frame in frames:
        check_maya_cancelled()
        cmds.currentTime(frame)
        cmds.render()
    return maya_success("Rendered frames", frames=len(frames))
```

## Documentation

- [Getting started](docs/guide/getting-started.md)
- [Installation](docs/guide/installation.md)
- [Standalone mayapy services](docs/guide/standalone.md)
- [Local MCP + debug](docs/guide/local-mcp-debug.md)
- [Multi-instance deployment](docs/guide/multi-instance.md)
- [MCP resources](docs/guide/mcp-resources.md)
- [Tool inventory](docs/guide/mcp-tools.md)
- [Shutdown matrix](docs/guide/shutdown-matrix.md)
- [Maya 2027 native MCP](docs/guide/maya-2027-native-mcp.md)
- [API reference](docs/api/server.md)

## Development

```bash
git clone https://github.com/dcc-mcp/dcc-mcp-maya
cd dcc-mcp-maya
pip install -e ".[dev]"
pytest tests/
```

Common development commands:

```bash
just verify-deps
just test-quick
just maya-link
just maya-install-core maya-py=/path/to/mayapy
```

Windows PowerShell helpers:

```powershell
just maya-link-win
just maya-install-core-win maya-version=2025
just maya-status-win
just maya-unlink-win
```

Windows symlinks require Developer Mode or an elevated shell. If symlinks are unavailable, the helper scripts fall back to copying files.

## Requirements

- Autodesk Maya 2020+
- Python 3.7+
- `dcc-mcp-core>=0.22.2,<0.23.0` (Asset Sync tools feature-detect `dcc_mcp_core.asset_sync` at call time)
- Standard sidecar binary for plugin mode: `dcc-mcp-server>=0.18.21`

## License

MIT - see [LICENSE](LICENSE).

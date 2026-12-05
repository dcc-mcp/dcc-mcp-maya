# Maya 2027 原生 MCP

Autodesk Maya 2027（2027.3 及以后）自带 MCP 服务。DCC-MCP 与之并行运行、
互不冲突，并把原生服务状态上报给 gateway，让 agent 能从同一个 Maya 实例
找到原生 bridge。

Maya 2020–2026 没有原生 MCP，本文中的探测在这些版本上一律报告
`unsupported`，不产生警告。

## 两套原生服务

| 服务 | 作用 | 启动方式 |
|------|------|----------|
| **Autodesk Assistant** | Autodesk 内置助手面板使用的 MCP 服务。 | 打开助手窗口时调用 `cmds.initializeMCP()`，再调用 `cmds.adpAssistant(aiAssistant=True)`。 |
| **MCP bridge** | 给第三方 MCP 客户端用的 Streamable HTTP 端点。 | 用户在 **首选项 → MCP** 或状态栏 MCP 按钮手动开启。 |

### Assistant 设置

首选项类别 **Assistant**：

| optionVar | 默认值 | 含义 |
|-----------|--------|------|
| `mcpServerEnabled` | `true` | Assistant MCP 服务开关。 |
| `mcpAllowReadOnlyTools` | `true` | 允许只读工具。 |
| `mcpAllowTrustedScripting` | `false` | 允许脚本工具免审执行。 |
| `mcpShowScriptPreview` | `true` | 脚本需用户在预览卡片中点 **Run** 才执行。 |

`ADSK_MAYA_MCP_LEVEL_ASSISTANT` 匹配 `^[0-3]$` 时覆盖以上四项。映射来自
Maya 自身的 `prefsUpdateAssistant`（`scripts/startup/updatePrefWndUI.mel`：
"Levels: 0 off, 1 read-only, 2 and 3 read-only plus scripting"，实现为
`serverEnabled = (level >= 1)`）：

| Level | Assistant 服务 | 只读工具 | 可信脚本 |
|-------|----------------|----------|----------|
| 0 | 关闭 | — | — |
| 1 | 开启 | 是 | 否 |
| 2 | 开启 | 是 | 是 |
| 3 | 开启 | 是 | 是 |

脚本预览在所有 level 下都保持开启；非法值被忽略。探测结果以最终的服务器状态
写入 `native_mcp_assistant`。

### Bridge 设置

首选项类别 **MCP**：

| optionVar | 默认值 | 含义 |
|-----------|--------|------|
| `mcpBridgeEnabled` | `false`，**transient** | 每次会话都从关闭开始，必须由用户主动开启。 |
| `mcpBridgeToolLevel` | `1` | `1` 只读，`2` 读写。 |
| `mcpBridgePortRangeStart` / `End` | `27210` / `27219` | bridge 监听的端口范围。 |
| `mcpBridgeTokenMode` | `1` | `1` 每次打开换新 token，`2` 保留到重新生成。 |

`ADSK_MAYA_MCP_LEVEL_BRIDGE`（`0`–`3`）覆盖开关与工具级别，语义来自同一文件
中的 `prefsUpdateMcp`：

| Level | 是否允许打开 bridge | Opt-in 级别 |
|-------|---------------------|-------------|
| 0 | 永不（强制关闭） | — |
| 1 | 允许，仍由用户打开 | 只读 |
| 2 | 允许，仍由用户打开 | 读写 |
| 3 | 允许，仍由用户打开 | 读写，无安全检查 |

`createPrefWndUI.mel` 注明 level 3 是"read-write with no security check"，
只能通过环境变量触发。

### Bridge 协议

- 只绑定 `127.0.0.1`，路径 `/mcp`。
- 需要 `Authorization: Bearer <token>`；token 只在首选项窗口显示，刻意设计为
  脚本不可读。
- 校验 `Origin`，要求 `Content-Type: application/json`。
- `MCP-Protocol-Version`：`2025-03-26`、`2025-06-18`、`2025-11-25`。
- 无状态：无 session、无 SSE。
- 脚本工具 `execute_mel_script_maya`，需要用户批准。

### 命令 flag（来自 `cmds.help`，Maya 2027.3）

```text
mcpBridge     -q -query, -o -open, -c -close,
              -apt -applyToken, -cje -copyJsonEntry, -ct -copyToken,
              -ht -holdToken, -pt -prepareToken, -rst -restoreToken,
              -rt -regenerateToken, -rtk -resetToken,
              -sje -showJsonEntry, -st -showToken,
              -tpb -techPreviewBadge <string>
initializeMCP （无 flag）
adpAssistant  -ai -aiAssistant on|off, -mcp -updateMCPServer <string> <int>
```

`mcpBridge -query` 返回监听端口，bridge 关闭时返回 `0`。

## 与 DCC-MCP 共存

| 方面 | 原生 bridge | DCC-MCP | 是否冲突 |
|------|-------------|---------|----------|
| 端口 | 27210–27219 | 系统分配的实例端口、sidecar 端口、gateway 9765 | 否 |
| 注册表 | 不写 `.dcc-mcp` | FileRegistry 行 | 否 |
| 进程 | Maya 内 | Maya 内 + `dcc-mcp-server` sidecar | 否 |
| 主线程 | 场景操作在主线程执行 | `affinity: main` 工具在主线程执行 | 互相排队 |

唯一的共享资源是 Maya 主线程：原生工具的长调用会推迟 DCC-MCP 调用，反之
亦然。不会出错；耗时操作请用 async。

DCC-MCP 也不会触碰原生服务：

- 不打开、关闭或重新配置 bridge，不写任何 `mcp*` optionVar。
- 不读取 bridge token，不调用任何 token 相关 flag。
- 不覆盖 Autodesk 的 MEL proc（`mcpSetBridgeEnabled`、
  `mcpUpdateStatusLineButton`）或 Python 模块。
- 对话框防护只在 MCP 派发的任务中拦截 `cmds.file` 提示，不 patch
  `confirmDialog`，Assistant 的脚本预览和批准卡片照常工作。
- 会关闭 Maya 旧的默认 `commandPort`（`:50007`）并抑制 commandPort 安全
  提示；两套原生服务都不使用 `commandPort`。
- 会在会话内关闭 AutoSave（`DCC_MCP_MAYA_DISABLE_AUTOSAVE=0` 可关闭此行为），
  与原生服务无关。

## 查看原生状态

typed 工具（先加载 `maya-dev`）：

```bash
dcc-mcp-cli call maya_dev__native_mcp_status --json '{}'
```

返回 `supported`、bridge 状态、URL、端口范围、已应用/已配置的工具级别、
token 模式（不含 token 本身）、`ADSK_MAYA_MCP_LEVEL_*` 覆盖情况以及
Assistant 状态。该工具为 `execution: sync`、`affinity: main`、只读。

端口范围中已存在但无法解析的端点报告为 `null`，不会让调用失败。

## 注册表 metadata 契约

每次探测发布以下键。前缀 `native_mcp_*` 与具体 DCC 无关，便于其他厂商的
原生 MCP 复用。

| 键 | 取值 |
|----|------|
| `native_mcp_bridge` | `serving` \| `stopped` \| `forced_off` \| `unsupported` \| `unknown` |
| `native_mcp_bridge_url` | `http://127.0.0.1:<port>/mcp`，仅 `serving` 时出现 |
| `native_mcp_bridge_tool_level` | `read_only` \| `read_write` |
| `native_mcp_bridge_token_mode` | `per_open` \| `persistent` |
| `native_mcp_bridge_probed_at_unix` | 探测时间（秒，字符串） |
| `native_mcp_assistant` | `enabled` \| `disabled` \| `unsupported` |

任何键都不包含 token 或由 token 派生的信息。

bridge 状态变化没有事件可订阅，适配器只在已有刷新点（注册、capability
snapshot、context snapshot）按需探测，最多每 5 秒一次，且在主线程执行；
非主线程复用上次结果。

键出现的位置：

- **进程内 Maya 服务的 `GET /v1/context`**：所有模式都有。sidecar 模式下即
  该行的 `discovery_mcp_url`。
- **FileRegistry 行 metadata**：进程内服务拥有该行时（禁用 sidecar，
  `DCC_MCP_MAYA_SIDECAR=0`）。dcc-mcp-core 0.22.x 中 per-DCC sidecar 行由
  Rust sidecar 写入，没有适配器 metadata 输入，因此 sidecar 行暂不携带这些键。

设置 `DCC_MCP_MAYA_NATIVE_MCP_REPORT=0` 可停止探测与发布。

## 已知限制

- **`mayapy` 中 bridge 不可用。** 在 standalone / batch 会话里，
  `cmds.mcpBridge(open=True)` 报 `MCP is not available in this session.`
  （设置 optionVar 之前报 `the MCP bridge is not enabled in this session.`）。
  原生服务需要交互式 Maya GUI。`mayapy` 中探测结果为 `stopped`。
- **不提供自动开启。** Autodesk 设计为每次会话由用户主动开启，DCC-MCP 不提供
  开启方式。
- **sidecar 模式下的实例版本。** dcc-mcp-core 0.22.x 写入的 sidecar 行
  `version` 为 null，`dcc-mcp-cli list` 显示 `maya@unknown-…`。适配器会通过
  `--app-version` / `DCC_MCP_APP_VERSION` 把 Maya 版本传给 sidecar，待安装的
  `dcc-mcp-server` 支持该参数（0.22.2 之后的 core 版本）后即可显示。
- **GUI 共存尚未端到端验证。** 探测、typed 工具和 standalone E2E 已在
  Maya 2027.3 上通过；在同一交互式会话中同时运行原生 bridge 与 DCC-MCP 尚未验证。

## 验证状态

| Maya | 原生 MCP | DCC-MCP 状态 |
|------|----------|--------------|
| 2020–2026 | 无 | CI（2022–2025，`tahv/mayapy`） |
| 2027.3 | Assistant + bridge | 本地已验证：单测与 `mayapy` standalone E2E 通过；GUI 共存未验证。暂无公开的 2027 CI 镜像。 |

本地运行 Maya 2027 检查：

```bash
DCC_MCP_MAYA_2027_MAYAPY=/path/to/mayapy pytest tests/test_maya2027_local_e2e.py -m e2e
```

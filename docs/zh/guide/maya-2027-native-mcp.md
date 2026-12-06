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

Maya 没有 bridge 状态事件，但 Autodesk 自己的开关流程在每次打开、关闭和级别变更
时都会写 `mcp*` optionVar。适配器用 `scriptJob -optionVarChanged` 监听这些写入
（仅 Maya 2027+，从不监听 token 的 optionVar），然后在主线程延迟重新探测一次。
此外在已有刷新点（注册、capability snapshot、context snapshot）按需探测，最多
每 5 秒一次。没有轮询，也不覆盖任何 Autodesk proc。非主线程复用上次结果。

键出现的位置：

- **`maya_dev__native_mcp_status`**：结果的 `context.metadata`，所有模式都有。
- **`scene://current`**：进程内服务的 MCP 资源携带适配器完整的 context
  snapshot，其中包含这些键。
- **FileRegistry 行 metadata**：进程内服务拥有注册行时，适配器把键写入
  `instance_metadata` 并通过 `update_gateway_metadata` 推送。默认 GUI 配置下
  注册行属于 per-DCC sidecar：当已安装的 `dcc-mcp-server sidecar --help` 列出
  `--metadata-file` 时，适配器传入按进程区分的文件
  （`<temp>/dcc-mcp/sidecar-metadata/maya-<pid>.json`），每有新样本就原子重写；
  sidecar 校验后在下一次 heartbeat 合并。旧版 core 会静默跳过该参数，注册行
  不含 `native_mcp_*` 键。崩溃的 Maya 留下的文件会在下次启动 sidecar 时清理。

`GET /v1/context` 不携带这些键：dcc-mcp-core 按固定 schema（`scene`、
`version`、`dcc`、`display_name`、`documents` 和计数）序列化，丢弃适配器字段。
通道缺失不算错误，适配器只记录 debug 日志。

设置 `DCC_MCP_MAYA_NATIVE_MCP_REPORT=0` 可停止探测与发布。

## GUI 实测（Maya 2027.3）

在隔离的交互式会话中运行本适配器，搭配带有 sidecar metadata 通道和按 affinity
路由的 dcc-mcp-core 构建。调用经 gateway 发起，原生 bridge 通过 Autodesk 自己的
确认对话框打开：

- sidecar 注册行从启动起就带 `version: 2027` 和 `native_mcp_*` 键。bridge 打开
  后 2.5 s 变为 `serving` 并带 `http://127.0.0.1:27210/mcp`；关闭后 0.5 s 变回
  `stopped` 且不带 URL。没有任何键包含 token 信息。
- bridge 服务期间，12 个并发的 `affinity: main` gateway 调用全部成功（最慢
  0.64 s），且都在 Maya 主线程执行。
- 一个 6 s 的主线程调用执行期间，`affinity: any` 工具 0.01 s 完成。
- 这些调用期间 bridge 对未鉴权请求持续返回 `401`；DCC-MCP 调用占住主线程时，
  bridge 约 2 ms 返回。
- 加载插件后 bridge 的打开确认对话框正常出现；适配器的对话框防护不会拦截原生
  对话框。
- 适配器没有输出任何警告或错误。

未覆盖：带鉴权的 bridge 工具调用（token 只能由用户复制）和 Assistant 聊天界面。

## 已知限制

- **`mayapy` 中 bridge 不可用。** 在 standalone / batch 会话里，
  `cmds.mcpBridge(open=True)` 报 `MCP is not available in this session.`
  （设置 optionVar 之前报 `the MCP bridge is not enabled in this session.`）。
  原生服务需要交互式 Maya GUI。`mayapy` 中探测结果为 `stopped`。
- **不提供自动开启。** Autodesk 设计为每次会话由用户主动开启，DCC-MCP 不提供
  开启方式。
- **旧版 dcc-mcp-core。** dcc-mcp-core 0.22.x 及更早版本下，sidecar 注册行不含
  `native_mcp_*` 键，`version` 为 null（显示为 `maya@unknown-…`）。gateway 调用
  `affinity: any` 工具时也要排在正在执行的主线程调用之后，因为 sidecar 的
  `qtserver://` 路由在 Maya 主线程执行（测试中排在 6 s 调用之后耗时 5.0 s）。
  加入 sidecar metadata 通道和按 affinity 路由的 core 版本修复了这三点，适配器
  无需改配置。
- **Trust Center 会拦截不受信任路径的插件。** Maya 2027 从 Trust Center 允许列表
  以外的位置加载插件前会弹窗确认。无人值守启动时，请在
  *首选项 → 安全 → 受信任位置* 中加入适配器的插件目录。

## 验证状态

| Maya | 原生 MCP | DCC-MCP 状态 |
|------|----------|--------------|
| 2020–2026 | 无 | CI（2022–2025，`tahv/mayapy`） |
| 2027.3 | Assistant + bridge | 本地已验证：单测、`mayapy` standalone E2E，以及隔离会话中与 bridge 的 GUI E2E（注册行 metadata 与线程路由需要上文所述的 core 版本）。暂无公开的 2027 CI 镜像。 |

本地运行 Maya 2027 检查：

```bash
DCC_MCP_MAYA_2027_MAYAPY=/path/to/mayapy pytest tests/test_maya2027_local_e2e.py -m e2e
```

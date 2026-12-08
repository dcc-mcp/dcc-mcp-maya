# 单机多 Maya 实例部署

在影视/游戏工作室，工作站上同时运行多个 Maya 实例是常态 —— 动画师
按镜头开多个会话，Lookdev 单独开一个实例，后台再跑一个批量渲染
Maya 等等。本文说明 `dcc-mcp-maya` 在同一台机器跑 N 个 Maya 进程时
的行为，并给出一份可直接使用的 `userSetup.py`，让每个实例都能被单
一的 MCP 网关发现。

跨机器高可用部署见
[`dcc-mcp-core` 生产部署指南](https://github.com/dcc-mcp/dcc-mcp-core)
(core #330)。本文只覆盖单机场景。

## 在 Maya 内只读查询当前实例

`dcc_mcp_maya.get_current_embedded_instance_id()` 读取本进程**内嵌**模块级 MCP 服务的注册 UUID。
启动尚未完成、正在停止、生命周期锁被占用或没有有效 ID 时，返回 `None`。
如果已安装的 Core 不提供 `dcc_mcp_core.factory.snapshot_instance_id`，
适配器仍可正常导入，该查询返回 `None`。

默认的 sidecar 模式下，插件将内嵌网关端口设为 `0`；请改用
`dcc_mcp_maya.get_current_instance_id()` 获取已确认的 **sidecar** 注册身份，
即使独立 sidecar 已注册，`get_current_embedded_instance_id()` 仍返回 `None`。
两个查询都不会启动服务、等待启动完成，也不会从注册表中寻找其他 Maya 进程。
遇到 `None` 应显示未绑定，不能改用第一个或当前焦点所在的 Maya 实例。
该值不是授权凭据，也不能证明实例就绪；执行工具前仍应验证实例注册与授权。

### 确认插件自身启动的 sidecar

交互式面板可以在 Maya 主线程调用 `dcc_mcp_maya.request_current_sidecar_instance_id(on_result)`。
先显示「未绑定」；该函数仅提交一次后台注册检查。返回 `False` 表示没有安排检查（没有归属实例、线程错误，或已有请求）；`True` 也不代表已绑定。
稍后，Maya 在主线程调用 `on_result(uuid_or_none)`（该回调应简短，不要等待网络或其他线程）：旧版 Core、注册信息不匹配、子进程退出或样本超过两秒时返回 `None`。
插件卸载、实例被替换或事件循环关闭时，回调可能不再执行。面板关闭或切换交互后也应忽略过期结果。

启动命令中的 UUID 仅是本次请求值，只有 Core 将注册行与插件启动的子进程和宿主核对后才能使用。
本 API 不缓存 UUID，也不按 PID、焦点或网关健康提示寻找实例。这是一次观察，并非授权；执行时仍须校验目标、注册状态和本次调用的权限。无界面客户端不需要此 API。

## 不变量

1. **每个 Maya 实例必须声明一个独立的 `dcc_pid`**，这样 `diagnostics__*`
   工具才能路由到正确的进程。默认值 `os.getpid()` 在 99% 的情况下都
   是对的；只有当你用 launcher 代理了真实 PID 时才需要覆盖。
2. **所有实例必须共用同一个 `FileRegistry` 目录**。Sidecar 模式下，
   第一个发现网关缺失的 Maya sidecar 会确保单机 gateway 启动；所有 Maya
   进程都作为普通 backend 注册。不同的 `DCC_MCP_REGISTRY_DIR` 会让它们
   互相不可见，除非你是有意为之（例如多用户隔离）。
3. **`DCC_MCP_MINIMAL` 是进程级的**。一个实例可以跑 minimal
   模式（只加载 `maya-scripting` + `maya-scene`），另一个跑 full
   模式 —— 网关会独立报告每个 backend 的 skill 列表。
4. **网关独立于任何一个 Maya 进程**。某个 Maya 退出后，其 sidecar
   同步退出，gateway 会清理该 backend；其他 DCC 实例继续可用。

## 启动 N 个实例

仓库里的 `examples/multi-instance/userSetup.py` 把实例端口交给 core/OS
分配，并用 `dcc_pid=os.getpid()` 注册。把它放到 Maya `scripts/` 目录，
每个 Maya 下次启动时都会自动注册，且没有“先探测、再绑定”的端口竞争：

```python
# examples/multi-instance/userSetup.py  （节选）
import os


def _apply_multi_instance_env():
    os.environ.setdefault("DCC_MCP_GATEWAY_PORT", "9765")
    os.environ.setdefault("DCC_MCP_MAYA_DCC_PID", str(os.getpid()))
```

完整带注释的源码在
[`examples/multi-instance/userSetup.py`](https://github.com/dcc-mcp/dcc-mcp-maya/tree/main/examples/multi-instance)。

## 环境变量速查表

| 变量 | 作用域 | 默认值 | 用途 |
|---|---|---|---|
| `DCC_MCP_MAYA_PORT` | 进程级 | `0`（OS 分配） | 当前 Maya MCP 服务器的 HTTP 端口 |
| `DCC_MCP_GATEWAY_PORT` | 主机级 | 未设置（无网关） | 选举出的网关监听的端口 |
| `DCC_MCP_REGISTRY_DIR` | 用户级 | 平台默认 | 所有 backend 共享的注册表目录 |
| `DCC_MCP_MINIMAL` | 进程级 | `1` | minimal mode 只加载 `maya-scripting` + `maya-scene` |
| `DCC_MCP_DEFAULT_TOOLS` | 进程级 | 未设置 | 逗号分隔的 skill 列表，覆盖默认 minimal 集 |
| `DCC_MCP_MAYA_HOT_RELOAD` | 进程级 | `0` | 监听 skill 目录变化并热重载 |
| `DCC_MCP_MAYA_DCC_PID` | 进程级 | `os.getpid()` | 注册到网关的 PID，用于 `diagnostics__*` 路由 |

进程级变量可以在 Maya 启动前放心设置；用户/主机级变量必须在同一
用户下的所有实例间保持一致，否则会形成互相隔离的注册表。

## 典型拓扑

```
┌────────────────────────────────────────────────────────────────┐
│  workstation-01                                                │
│                                                                │
│  Maya 2025.0（动画）    port=<OS A>  dcc_pid=1234  minimal=1  │
│  Maya 2025.1（Lookdev） port=<OS B>  dcc_pid=5678  minimal=0  │
│  Maya 2025.2（批量）    port=<OS C>  dcc_pid=9012  minimal=1  │
│                              │                                 │
│                              ▼                                 │
│  共享 FileRegistry ──► 稳定网关 :9765                         │
└────────────────────────────────┬───────────────────────────────┘
                                 │
                                 ▼
                           MCP 客户端
```

每个 backend 都把自己的 `(port, pid, dcc_version, skill_list)` 写进
共享注册表。网关维护路由表，并对外暴露一个统一的 `tools/list`，清楚
地标注每个工具归属哪个 backend。

## 故障排查

### 「网关只看到一个实例」

检查所有实例读到的 `DCC_MCP_REGISTRY_DIR` 是不是同一个路径。如果
某个进程跑在不同用户下，就会写到不同的注册表根目录去。用
`dcc_mcp_core.FileRegistry.list()` 可以查看当前存活的条目。

### 「我这个实例永远当不上网关」

Sidecar 模式下 Maya 实例本来就不承担 gateway 角色；它们确保独立 gateway
运行后作为 backend 注册。这是设计预期。若需要单独的路由域，请为 launcher
配置独立的 `DCC_MCP_GATEWAY_PORT` 和匹配的 `DCC_MCP_REGISTRY_DIR`。

### 「Maya 崩溃后注册表里有僵尸条目」

检查受影响实例实际使用的 `DCC_MCP_REGISTRY_DIR`，确定过期条目。Gateway 的存活检查可以清除失效条目，但任意读取注册表并不保证完成清理。如果条目仍然存在，请保留诊断证据。不要删除共享注册表目录或其他实例的记录和锁文件。清理细节见[独立模式](standalone.md)。

### 「一个实例跑 full 模式，另一个跑 minimal」

按 launcher 粒度设置 `DCC_MCP_MINIMAL`，不要设成全局变量。
Lookdev 会话的 Windows 快捷方式可以这么写：

```
set DCC_MCP_MINIMAL=0
"C:\Program Files\Autodesk\Maya2025\bin\maya.exe"
```

而动画池的启动器保持默认（`=1`）即可。

## 相关资源

- [高级用法](./advanced) — 自定义 Skill、主线程调度。
- [`examples/multi-instance/`](https://github.com/dcc-mcp/dcc-mcp-maya/tree/main/examples/multi-instance) — 可运行的 `userSetup.py`。
- Issue [#88](https://github.com/dcc-mcp/dcc-mcp-maya/issues/88) —
  本文的验收标准源头。

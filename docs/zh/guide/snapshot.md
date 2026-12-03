# 视口截图

捕获 Maya 视口图像，用于 AI 视觉反馈、审阅工作流或自动化流水线。

## MCP 工具

`maya_render__playblast` 工具将活动视口捕获为 **base64 编码的 PNG**。

```python
# 由 MCP 宿主内部调用 — 无需 Python 代码
# 只需告诉 AI："截取当前视口截图"
```

## 参数

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `width` | integer | `1920` | Requested width, 1–8192 pixels |
| `height` | integer | `1080` | Requested height, 1–8192 pixels |
| `frame` | number | current frame | Frame to capture |
| `percent` | integer | `100` | Resolution percentage, 1–100 |

The tool selects the focused model panel, falling back to a visible panel or the first model panel. Focus the desired model panel before capture. It does not accept a camera or display mode parameter.

## 使用示例

Ask the agent to capture the current viewport, or pass the parameters above to `maya_render__playblast` through the MCP tool interface.

## 返回值

On success, `result["context"]["image"]` contains the base64-encoded PNG. The context also contains `frame`, `width`, `height`, `off_screen`, `model_panel`, `viewport_renderer`, and `visible_model_panels`. Width and height are the clamped requested dimensions; `percent` affects capture resolution. Capture preflight or image validation can return an error instead.

## 硬件截图 vs 完整渲染

| 特性 | `maya_render__playblast` | 完整渲染 |
|------|--------------------------|---------|
| 速度 | 即时（视口截图） | 慢（完整渲染） |
| 质量 | 硬件视口效果 | 生产级质量 |
| 需要 Arnold 等 | 否 | 取决于渲染器 |
| 适用场景 | AI 反馈、预览 | 最终输出 |

## 实用 AI 工作流

```
你：创建一个红色球体，放到 (0, 1, 0)，然后给我看看效果

Claude：
  1. 调用 maya_primitives__create_sphere
  2. 调用 maya_primitives__set_transform（位移到 0,1,0）
  3. 调用 maya_materials__create_material（红色 Lambert）
  4. 调用 maya_materials__assign_material
  5. 调用 maya_render__playblast
  → 显示结果图像
```

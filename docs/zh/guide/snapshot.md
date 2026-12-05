# 视口截图

捕获 Maya 视口图像，用于 AI 视觉反馈、审阅工作流或自动化流水线。

## MCP 工具

`maya_render__playblast` 工具将活动视口捕获为 **base64 编码的 PNG**。

```python
# 由 MCP 宿主内部调用 — 无需 Python 代码
# 只需告诉 AI："截取当前视口截图"
```

## 参数

| 参数 | 类型 | 默认值 | 说明 |
|-----------|------|---------|-------------|
| `width` | integer | `1920` | 请求宽度，1–8192 像素 |
| `height` | integer | `1080` | 请求高度，1–8192 像素 |
| `frame` | number | 当前帧 | 要捕获的帧 |
| `percent` | integer | `100` | 分辨率百分比，1–100 |

工具优先选择获得焦点的模型面板；否则选择可见面板或第一个模型面板。捕获前请聚焦目标模型面板。工具不接受摄像机或显示模式参数。

## 使用示例

请 Agent 捕获当前视口，或通过 MCP 工具接口将上述参数传给 `maya_render__playblast`。

## 返回值

成功时，`result["context"]["image"]` 包含 base64 编码的 PNG。`context` 还包含 `frame`、`width`、`height`、`off_screen`、`model_panel`、`viewport_renderer` 和 `visible_model_panels`。宽高是限制在允许范围内的请求值；`percent` 会影响捕获分辨率。捕获前检查或图像验证失败时可能返回错误。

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

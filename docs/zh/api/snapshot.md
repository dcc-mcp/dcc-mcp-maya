# 截图 API

通过 `maya-render` Skill 进行视口截图。

## 工具：`maya_render__playblast`

将选定的 Maya 模型面板捕获为 base64 编码的 PNG。工具优先选择获得焦点的模型面板；否则选择可见面板或第一个模型面板。它不接受摄像机或显示模式参数。

### 参数

| 名称 | 类型 | 默认值 | 说明 |
|------|------|---------|-------------|
| `width` | integer | `1920` | 请求宽度，1–8192 像素 |
| `height` | integer | `1080` | 请求高度，1–8192 像素 |
| `frame` | number | 当前帧 | 要捕获的帧 |
| `percent` | integer | `100` | 分辨率百分比，1–100 |

### 返回值

成功时，工具结果的 `context` 包含 `image`（base64 PNG）、`frame`、`width`、`height`、`off_screen`、`model_panel`、`viewport_renderer` 和 `visible_model_panels`。宽高是限制在允许范围内的请求值；`percent` 会影响捕获分辨率。捕获前检查或图像验证失败时可能返回错误。

### 解码图像

```python
import base64

image_bytes = base64.b64decode(result["context"]["image"])
with open("snapshot.png", "wb") as f:
    f.write(image_bytes)
```

## 工具：`maya_render__get_render_settings`

查询当前渲染设置。

### 返回值

以下是成功结果的节选：

```json
{
  "context": {
    "renderer": "arnold",
    "width": 1920,
    "height": 1080,
    "start_frame": 1,
    "end_frame": 120,
    "image_format": "exr",
    "output_path": "/renders/my_scene"
  }
}
```

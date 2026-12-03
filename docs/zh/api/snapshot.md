# 截图 API

通过 `maya-render` Skill 进行视口截图。

## 工具：`maya_render__playblast`

Capture the selected Maya model panel as a base64-encoded PNG. The tool selects the focused model panel, falling back to a visible panel or the first model panel. It does not accept a camera or display mode parameter.

### 参数

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `width` | integer | `1920` | Requested width, 1–8192 pixels |
| `height` | integer | `1080` | Requested height, 1–8192 pixels |
| `frame` | number | current frame | Frame to capture |
| `percent` | integer | `100` | Resolution percentage, 1–100 |

### 返回值

On success, the tool result's `context` contains `image` (base64 PNG), `frame`, `width`, `height`, `off_screen`, `model_panel`, `viewport_renderer`, and `visible_model_panels`. The width and height are the clamped requested dimensions; `percent` affects capture resolution. Capture preflight or image validation can return an error instead.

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

The following is an excerpt of the successful tool result:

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

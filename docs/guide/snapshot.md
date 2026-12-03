# Viewport Snapshot

Capture Maya viewport images for AI visual feedback, review workflows, or automation pipelines.

## MCP Tool

The `maya_render__playblast` tool captures the active viewport as a **base64-encoded PNG**.

```python
# Called by an MCP host internally — no Python code needed
# Just ask your AI: "Take a screenshot of the current viewport"
```

## Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `width` | integer | `1920` | Requested width, 1–8192 pixels |
| `height` | integer | `1080` | Requested height, 1–8192 pixels |
| `frame` | number | current frame | Frame to capture |
| `percent` | integer | `100` | Resolution percentage, 1–100 |

The tool selects the focused model panel, falling back to a visible panel or the first model panel. It does not accept a camera or display mode parameter.

## Usage Examples

Ask the agent to capture the current viewport, or pass the parameters above to `maya_render__playblast` through the MCP tool interface.

## Return Value

On success, `result["context"]["image"]` contains the base64-encoded PNG. The context also contains `frame`, `width`, `height`, `off_screen`, `model_panel`, `viewport_renderer`, and `visible_model_panels`. Width and height are the clamped requested dimensions; `percent` affects capture resolution. Capture preflight or image validation can return an error instead.

## Playblast vs Full Render

| Feature | `maya_render__playblast` | `maya_render__set_render_settings` + render |
|---------|--------------------------|---------------------------------------------|
| Speed | Instant (viewport grab) | Slow (full render) |
| Quality | Hardware viewport | Production quality |
| Requires Arnold/etc. | No | Depends on renderer |
| Use case | AI feedback, previews | Final output |

## Multi-Viewport Capture

The tool chooses a model panel automatically. Focus the desired model panel before capture and adjust its view as needed; the tool does not accept a panel or camera argument.

## Practical AI Workflow

```
You: "Create a red sphere, place it at (0, 1, 0), then show me what it looks like"

Claude:
  1. calls maya_primitives__create_sphere
  2. calls maya_primitives__set_transform (translate to 0,1,0)
  3. calls maya_materials__create_material (red Lambert)
  4. calls maya_materials__assign_material
  5. calls maya_render__playblast
  → shows you the resulting image
```

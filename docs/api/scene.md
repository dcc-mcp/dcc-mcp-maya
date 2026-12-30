# Scene API Reference

Scene inspection and management tools from the `maya-scene` skill.

## `maya_scene__get_session_info`

Return high-level Maya session information.

### Return Value

```typescript
{
  maya_version: string      // e.g. "2024.1"
  scene_path: string        // current file path, or "" if unsaved
  fps: number               // playback frame rate
  start_frame: number       // animation start frame
  end_frame: number         // animation end frame
  object_count: number      // total DAG node count
  selection_count: number   // currently selected objects
}
```

---

## `maya_scene__get_scene_info`

Return a hierarchical DAG description of the scene.

### Parameters

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `detail_mode` | enum string | `"full"` | Payload/cost profile: `lightweight`, `standard`, or `full`. `lightweight` omits `node_ref` and transforms for frequent polling; `standard` includes `node_ref`; `full` preserves the historical transform-rich payload. |
| `include_transforms` | bool | `true` | Include translate/rotate/scale fields in `full` mode. |

### Return Value

```typescript
{
  nodes: Array<{
    name: string
    long_name: string
    object_type: string | null
    parent: string | null
    visible: boolean
    children: string[]
    node_ref?: object
    translate?: number[]
    rotate?: number[]
    scale?: number[]
  }>
  count: number
  detail_mode: "lightweight" | "standard" | "full"
}
```

---

## `maya_scene__list_objects`

List objects in the scene with optional type filtering.

### Parameters

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `type_filter` | str | `""` | Maya node type (e.g. `"mesh"`, `"camera"`, `"joint"`) |
| `long_names` | bool | `false` | Return full DAG paths |

### Return Value

```json
{
  "objects": ["pSphere1", "pCube1"],
  "count": 2,
  "type_filter": "mesh"
}
```

---

## `maya_scene__get_bounding_box`

Query the world-space bounding box of an object.

### Parameters

| Name | Type | Description |
|------|------|-------------|
| `object_name` | str | Maya object name |

### Return Value

```json
{
  "object": "pSphere1",
  "min": [-1.0, -1.0, -1.0],
  "max": [1.0, 1.0, 1.0],
  "center": [0.0, 0.0, 0.0],
  "size": [2.0, 2.0, 2.0]
}
```

---

## `maya_scene__get_selection`

Return the current selection.

### Return Value

```json
{
  "selection": ["pSphere1", "pCube2"],
  "count": 2
}
```

---

## `maya_scene__set_selection`

Replace the active selection. Omitting `expected_scene_file` keeps the original
multi-object behavior and returns the requested names without verification.

### Parameters

| Name | Type | Description |
|------|------|-------------|
| `objects` | list[str] | Object names to select |
| `expected_scene_file` | string, optional | Absolute path of the saved scene associated with the target. Supplying it requires one exact transform. |

### Selecting a linked object

```json
{
  "objects": ["|actor|rig:face:eye"],
  "expected_scene_file": "C:/show/shot.ma"
}
```

The guard compares Maya's current scene name with the supplied path on the
main thread. Windows drive and UNC paths allow slash and case differences.
POSIX paths are case sensitive. The check does not read files or resolve
links. An unnamed scene, a relative path or an explicit null fails.

Use one unique transform name (including its namespaces) or a full DAG path
beginning with `|`. Partial paths, patterns, escapes, attributes, components,
sets and relative namespace lookup are rejected before selection changes.
Use the full path to disambiguate repeated leaf names.

### Guarded result

The same invocation selects without set expansion and reads back the active
selection. A verified result has `success: true`, `postcondition.verified: true`,
`context.scene_file`, `context.count: 1` and the full DAG path in
`context.selection[0]`. A failed write or readback returns
`error: "selection_unverified"` with `context.rollback_attempted` and
`context.rollback_verified`. Restoration is attempted only while the original
scene path and namespace mode still match.

For Gateway clients, use search to locate the exact action and describe that
slug with `include_schema: true` for the same instance. Require an enabled
tool whose input schema declares `properties.expected_scene_file.type` as
`string`. Repeat discovery on instance or catalog changes. A missing schema,
a matching name alone or a legacy success response gives no verified selection.

---

## `maya_scene__group_objects`

Group objects under a new group node.

### Parameters

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `objects` | list[str] | — | Objects to group |
| `group_name` | str | `"group1"` | Name for the new group |
| `world` | bool | `false` | Create the group at world level |

### Return Value

```json
{ "success": true, "group": "group1" }
```

---

## `maya_scene__set_visibility`

Show or hide an object.

### Parameters

| Name | Type | Description |
|------|------|-------------|
| `object_name` | str | Target object |
| `visible` | bool | `true` to show, `false` to hide |

---

## `maya_scene__freeze_transforms`

Freeze the transforms of an object (reset to identity while preserving visual position).

### Parameters

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `object_name` | str | — | Target object |
| `translate` | bool | `true` | Freeze translation |
| `rotate` | bool | `true` | Freeze rotation |
| `scale` | bool | `true` | Freeze scale |

---

## `maya_scene__duplicate_object`

Duplicate an object.

### Parameters

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `object_name` | str | — | Object to duplicate |
| `new_name` | str | `null` | Name for the duplicate |
| `upstream_nodes` | bool | `false` | Duplicate upstream nodes |

### Return Value

```json
{ "success": true, "duplicate": "pSphere2" }
```

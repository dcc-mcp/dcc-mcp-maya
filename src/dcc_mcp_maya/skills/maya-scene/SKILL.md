---
name: maya-scene
description: |-
  Scene stage — scene file lifecycle and DAG navigation. Use for new / open /
  save scenes, hierarchy queries, selection management, and top-level
  organisation. Not for mesh editing or interchange (FBX/OBJ): use
  maya-mesh-ops or maya-geometry instead.
license: MIT
allowed-tools: Bash Read
metadata:
  dcc-mcp:
    dcc: maya
    recall-context:
      app_type: maya
      domain: scene
      workflow_stage: scene
      task_category: mutate
    layer: domain
    stage: scene
    version: 1.1.0
    tags:
    - maya
    - scene
    - hierarchy
    - selection
    - dag
    search-hint: |-
      manage scene file, open save scene, hierarchy query, selection,
      camera list, frame rate, locator, group parent, freeze pivot, bounding box
    tools: tools.yaml
    groups: groups.yaml
---
# maya-scene (Scene stage)

Scene file lifecycle (new / open / save) plus DAG navigation: list,
select, group, parent, freeze, lock, query bounding boxes, list
cameras, create/edit cameras, set frame rate, etc.

## Groups

- **core** (`default_active: true`) — Read-only scene queries (`get_scene_info`,
  `get_scene_context`, `get_model_views`, `get_selection`, `get_session_info`). Active in minimal mode.
- **scene-management** (deactivated in minimal mode) — write-side tools:
  open / save / group / parent / camera / set selection, etc. Activate with
  `activate_group("scene-management")` when the agent needs to mutate the
  scene.

## Scripts

- `new_scene` — Create a new empty Maya scene
- `save_scene` — Canonical native .ma/.mb scene save; use maya-geometry for FBX/OBJ interchange
- `open_scene` — Open a Maya scene file
- `list_objects` — List objects in the current Maya scene
- `get_selection` — Return the current Maya selection
- `get_scene_info` — Return a hierarchical DAG description of the current scene
- `get_scene_context` — Return bounded scene evidence for one exact node or a single selection
- `get_model_views` — Read one bounded mesh for off-thread geometry projections. Only an explicit include_viewport request also captures the current model panel
- `get_session_info` — Return Maya version, scene path, and basic stats
- `set_selection` — Replace the selection. Pass `expected_scene_file` to verify the scene and select a single exact transform.
- `group_objects` — Group a list of objects under a new group node
- `parent_object` — Set or clear the parent of an object
- `select_by_type` — Select all objects of a given Maya type
- `duplicate_object` — Duplicate an object in the Maya scene
- `freeze_transforms` — Freeze transforms and verify identity translate/rotate/scale readback
- `center_pivot` — Center the pivot point of an object to its bounding box center
- `get_bounding_box` — Query the world-space bounding box of an object
- `set_visibility` — Show or hide an object
- `lock_object` — Lock or unlock the transform attributes of an object
- `set_frame_rate` — Change the scene's playback frame rate
- `list_cameras` — List all cameras in the scene
- `create_camera` — Create a camera transform and shape
- `set_camera` — Edit camera transform and common shape attributes
- `look_through_camera` — Switch a model panel to a camera
- `create_locator` — Create a Maya locator node
- `find_by_pattern` — Find nodes by Maya wildcard pattern

## Guarded selection

For a Desktop object link, keep the original absolute scene path and Maya
instance. Use `maya_scene__set_selection` with both `expected_scene_file` and
one literal name such as `rig:eye` or a full path such as `|actor|rig:eye`.
Omitting the guard preserves the existing multi-object selection behavior.

Find the exact action on the intended instance. Search results can omit
schemas. Describe the returned slug with `include_schema: true` and require
a string `expected_scene_file` property in its input schema. If the group
is inactive, activate `scene-management` on that instance and describe it
again. If the instance, schema or activation cannot be confirmed, stop.
Never retry an object link with the guard omitted.

Require `success` and `postcondition.verified` to be true. Check
`context.scene_file` and the single full path in `context.selection`.
On a failed readback, inspect `context.rollback_verified` before assuming
the original selection survived.

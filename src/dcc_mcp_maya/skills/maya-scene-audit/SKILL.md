---
name: maya-scene-audit
description: |-
  Read-only whole-scene health audit and spatial constraint assertion. Use
  after authoring or before delivery to find default-named objects, meshes
  with no material, and overlapping world-space bounding boxes (excluding
  parent/child pairs), or to assert a minimum clearance between objects.
  Never mutates the scene or writes files.
license: MIT
compatibility: "dcc-mcp-maya 0.9+, Maya 2022+"
allowed-tools: Bash Read
metadata:
  dcc-mcp:
    dcc: maya
    recall-context:
      app_type: maya
      domain: verification
      workflow_stage: validation
      task_category: verify
    layer: domain
    stage: validation
    version: "1.0.0"
    tags: [maya, scene, audit, health-check, clearance, spatial-constraint, read-only, qa]
    search-hint: |-
      scene health audit, scene review, default names, missing material, overlapping
      bounding boxes, object clearance, minimum distance, spatial constraint assertion,
      scene qa, delivery check, read-only scene inspection
    intent: "Audit whole-scene health and assert spatial constraints on Maya scenes with reproducible, read-only tools."
    side-effects:
      modifies: "none"
      creates: "none"
      targets: [scene_health_report, clearance_assertion]
    produces: [audit_report, clearance_result]
    requires: []
    tools: tools.yaml
    groups: groups.yaml
---

# maya-scene-audit (validation stage)

Scene-level, cross-object health checks that complement the per-operation
readback in `maya-modeling-validation`. Both tools are strictly read-only:
they only query `maya.cmds` and never mutate the scene or write files.

## Groups

- **audit** (`default_active: true`) — read-only `audit_scene` and
  `check_scene_clearance`. Active by default once the skill is loaded; the
  skill itself is not in `MINIMAL_SKILLS`, so load it first with
  `load_skill("maya-scene-audit")` before calling either tool.

## Tools

- `audit_scene` — structured health report. At minimum it reports default
  Maya names (e.g. `pCube3`), meshes whose shading group has no surface
  shader, and overlapping world-space bounding-box pairs (parent/child
  pairs excluded). Returns explicit zero counts when the scene is clean.
- `check_scene_clearance` — minimum world-space bounding-box distance
  between distinct named objects, with a pass/fail verdict against
  `min_distance`. **Both `min_distance` and all reported distances use the
  scene's displayed linear unit** (queried via `currentUnit(linear=True)`,
  defaulting to `cm`); Maya's `exactWorldBoundingBox` already returns values
  in that unit, so values are compared directly without conversion. Object
  aliases that resolve to the same transform are deduplicated and at least
  two distinct transforms are required. Missing objects or unavailable bounds
  produce an explicit error rather than a silent pass.

Both tools accept `format="json"` (complete structured result) and
`format="summary"` (compact human-readable counts). Findings and pair
lists are bounded by `max_findings` / the object count to keep output small;
`truncated: true` signals when a cap was reached.

## Workflow

1. `load_skill("maya-scene-audit")`.
2. `audit_scene()` for a whole-scene sweep; pass `object_names` to scope it.
3. `check_scene_clearance(objects=[...], min_distance=...)` for a specific
   spatial constraint assertion.
4. Use `format="summary"` for a quick human digest, `format="json"` for
   machine-consumable evidence.

## Scripts

- `audit_scene.py` — bounded, read-only scene health audit.
- `check_scene_clearance.py` — bounded, read-only clearance assertion.

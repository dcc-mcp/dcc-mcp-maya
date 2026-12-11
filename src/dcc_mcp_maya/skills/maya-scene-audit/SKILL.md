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
  `check_scene_clearance`. Active in minimal mode so scene QA is available
  without loading a write-capable skill.

## Tools

- `audit_scene` — structured health report. At minimum it reports default
  Maya names (e.g. `pCube3`), meshes whose shading group has no surface
  shader, and overlapping world-space bounding-box pairs (parent/child
  pairs excluded). Returns explicit zero counts when the scene is clean.
- `check_scene_clearance` — minimum world-space bounding-box distance
  between named objects, with a pass/fail verdict against `min_distance`.
  Distances use Maya's internal linear unit (centimetres); the scene's
  displayed linear unit is returned for reference. Missing objects or
  unavailable bounds produce an explicit error rather than a silent pass.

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

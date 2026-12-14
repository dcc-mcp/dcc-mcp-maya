# Maya Character & Prop Rigging Standards (`maya-rigging`)

Production conventions for building clean, animator-friendly, pipeline-portable
Maya rigs (biped, quadruped, stylized mascot, and prop rigs).

---

## 0. Canonical 5-Stage Rigging Pipeline (Cross-DCC)

Always build rigs in dependency order — **never build animation controls before
the skeleton is verified and skin deformation is proven on joints**:

```text
Stage 0: Classify Archetype  (biped / quadruped / stylized_mascot / prop / secondary)
    ↓
Stage 1: Model Publish Gate  (clean geo, Y=0, +Z forward, frozen TRS, zero history/rig nodes)
    ↓
Stage 2: Skeleton Generation & Orientation Gate  (pivots -> hierarchy -> LRAs -> bend planes)
    ↓
Stage 3: Skinning & Skeleton-Only Deformation Test  (bind + weights + joint-level stress test)
    ↓
Stage 4: Control Rig Synthesis  (choose controls from verified skeleton + archetype -> connect -> layers/sets -> QC)
```

Why this order matters (production rigging rule):
1. **Categorize early (Stage 0)**: Knowing whether an asset is a `biped`,
   `quadruped`, `stylized_mascot`, `prop_mechanical`, or `secondary_chain`
   immediately determines joint topology, bend planes, IK/FK needs, and space
   switches *before* a single node is created.
2. **Skeleton before skin (Stage 2 → 3)**: Accurate pivot placement and clean
   local rotation axes (LRAs) are prerequisites for good skinning. Fixing a
   pivot after skinning or control hookup is expensive and error-prone.
3. **Skin + joint test before controls (Stage 3 → 4)**: Once you have
   `skeleton + geometry`, bind skin, assign/normalize weights, and stress-test
   deformation **directly on the joints** (rotate/scale/translate joints, then
   return to bind pose). Catch pinching, sliding, or bad pivots while the graph
   is still simple.
4. **Controls derived from the verified skeleton (Stage 4)**: With a proven
   skeleton in place, it is straightforward to choose the exact control types
   (IK/FK limbs, spine ribbon/FK, ground-pivot squash, foot roll, face
   blendShape sliders, space switches) and wire them cleanly onto the joints.

### Early Archetype Matrix

| Archetype | Typical Skeleton | Typical Deformation | Control Rig Strategy |
|---|---|---|---|
| `biped` | Pelvis/root → spine/neck/head, clavicle + 3-joint arms/legs, hand/foot roll pivots | Smooth skin + corrective blendShapes (shoulders/hips/elbows) | IK/FK switchable limbs, reverse-foot roll, spine FK+IK/ribbon, head/eye space switches |
| `quadruped` | Pelvis → spine/neck/head/tail, scapula + 4-joint hindlegs (hock) & forelegs | Smooth skin + muscle/sliding correctives | Quadruped IK (spring/RP+hock), paw roll, spine/chest independent controls, tail FK/IK |
| `stylized_mascot` | Root → hip/mid/top spine, floating/compact limbs, rigid acc joints, FK cloth chain | Shared body+face spine weights + front-of-chain face blendShapes (zero nonLinear) | Ground-pivot squash/bend, squash-compensated rigid spaces, paw/foot `FollowBody`, eye-aim & expression sliders |
| `prop_mechanical` | Hinge/slider/turret pivot joints aligned to mechanical axes | Rigid skin (1.0 weight per part) or direct matrix-driven transforms | Axis-locked single-DOF controls, driven keys for linkages/pistons, global scale root |
| `secondary_chain` (cloth / hair / tail / wing) | 3–8 joint FK chain rooted on parent attachment edge | Smooth segment weights along chain length | FK chain controls (optional spring/pendulum bake for deterministic engine export) |

### Cross-DCC Stage Mapping

The exact same 5-stage contract applies across DCC hosts:

| Stage | Maya | Blender | 3ds Max | Houdini (KineFX) |
|---|---|---|---|---|
| **0. Archetype** | Spec / ADV FitSkeleton / mGear Guide | Built-in **Rigify** metarig / CloudRig / Auto-Rig Pro | CAT / Biped / spec | KineFX / APEX rig template |
| **1. Model Gate** | `_model.ma`, frozen TRS, no history | Applied Scale/Rot, clean meshes | Reset XForm, collapsed stack | Clean rest geo (`rest` attrib) |
| **2. Skeleton** | `joint` / FitSkeleton + `jointOrient` LRA check | `Armature` / Metarig Edit Mode + Bone Roll check | Bones / Helpers + Axis alignment | `Skeleton` SOP + `Rig Doctor` orient |
| **3. Skin + Joint Test** | `skinCluster` (+ ngSkinTools2) + `blendShape -foc` + joint pose test | `Armature` modifier with `use_deform_preserve_volume=True` + Weight Paint + Pose Mode bone test | `Skin` modifier + Bone pose test | `biharmonic` / `Bone Capture` + `Rig Pose` test |
| **4. Control Rig** | ADV / mGear Build or NURBS `_ctrl`/`_off` + `offsetParentMatrix` + Display Layers | Rigify / Auto-Rig Pro Generate or Custom Bone Shapes (`use_custom_shape_bone_size=False`) + Bone Collections | Spline controllers + Wire/Constraints + Layers | APEX / HDA control rig + parameter interface |

> **Framework Selection Rule**: Always run `detect_rig_frameworks` before relying on optional rigging packages. Built-in tooling (native joint-driven builder in Maya, stock Armature in Blender) is the **default** for complex character rigs. Use optional frameworks such as **AdvancedSkeleton (ADV)**, **mGear** (plus **ngSkinTools2** for layered weights), **Rigify** / **CloudRig**, or **Auto-Rig Pro** only when detection reports `available=true` and the task benefits from their generated control sets. This matches the detector guidance in [SKILL.md](../SKILL.md); do not prefer a framework merely because it is installed.

> **Framework Build Order (Stage 2 → 3 → 4)**: Frameworks such as mGear, AdvancedSkeleton, and Rigify generate the deformation joints and a baseline control set in a single build step, so the Stage 3 joints do not yet exist when a strict stage-by-stage build would test them. Use this framework-specific order instead: (1) create the framework guide/metarig and run its build once to produce the deformation skeleton plus a baseline control set; (2) validate pivots/LRAs (Stage 2) and run the skin bind + joint-only deformation stress test (Stage 3) **on the generated joints, before adding or customizing any animation-facing controls**; (3) refine/extend the control rig (Stage 4) on that verified skeleton. Preserve the tested skeleton: if the framework must be rebuilt after skinning, re-run the Stage 2/3 gates on the newly generated joints before continuing. The dependency rule is unchanged — controls are only derived from a skeleton that has already passed the deformation test.

---

## 1. Model vs. Rig File Separation

Never ship geometry authoring and rigging in one tangled file. Separate them cleanly:

```text
<asset>/
├── model/
│   ├── <asset>_model.blend      # Optional upstream source (e.g. Blender)
│   ├── <asset>_model.fbx        # Interchange mesh (Y-up, cm scale, smooth normals)
│   └── <asset>_model.ma         # Published Maya model (ZERO joints, constraints, deformers, or history)
├── rig/
│   └── <asset>_rig.ma           # Published Maya rig (Maya ASCII for VCS/diffability & cross-version safety)
└── previews/
    ├── <asset>_maya_model.png   # Neutral model viewport check
    └── <asset>_maya_rig.png     # Posed rig + NURBS controls check
```

### Model Publish Contract (Before Rigging)
- **Units & Orientation**: `cm`, Y-up, facing `+Z`, standing flush on `Y = 0` (`bbox.ymin ≈ 0.0`).
- **Clean Transforms & History**: `Freeze Transformations` (`T=0, R=0, S=1`) and `Delete Non-Deformer/All History` on every mesh.
- **No FBX Locator Pollution**: Remove empty `locatorShape` nodes left behind by FBX import so `*_grp` nodes are pure transform groups.
- **Topology & UVs**: Manifold quad-dominant meshes, outward normals, valid UV set on every mesh.
- **Zero Rig Nodes**: `ls(type='joint') == []` and `ls(type='constraint') == []`.

---

## 2. Naming Convention

Use deterministic, collision-free names with zero auto-numbered `group1` / `joint1` / `pCube1` leftovers:

```text
<asset>_<side>_<part>_<type>
```

| Token | Allowed Values | Notes |
|---|---|---|
| `<asset>` | `snake_case` short ID (e.g. `voxy_classic`, `voxy_fold`) | Prevents short-name clashes when multiple characters are referenced into one shot. |
| `<side>` | `C` (center), `L` (character's left, `+X`), `R` (character's right, `-X`) | Always anatomical/character-relative when facing `+Z`. |
| `<part>` | `camelCase` semantic part (`main`, `root`, `hip`, `bodyMid`, `bodyTop`, `eyeAim`, `paw`, `foot`, `crown`, `tab01`) | Match across model, skeleton, and controls. |
| `<type>` | `_geo`, `_grp`, `_jnt`, `_ctrl`, `_off`, `_drv`, `_bs`, `_def`, `_skinCluster`, `_mat`, `_lyr`, `_set`, `_md`, `_rev`, `_expr` | Makes DAG filtering and automated QC deterministic. |

---

## 3. Canonical Outliner / DAG Hierarchy

Every published rig has a single top-level root `<asset>_rig_grp` with four always-present buckets plus an optional deformer bucket:

```text
<asset>_rig_grp
├── <asset>_geo_grp           # All renderable geometry (body, face, limbs, acc sub-groups)
├── <asset>_ctrl_grp          # All animator-facing NURBS control curves under <asset>_C_main_off -> _ctrl
├── <asset>_jnt_grp           # Clean deformation skeleton only (no stray geo or controls)
├── <asset>_deformer_grp      # Optional: only when the rig uses deformer handles, blendShape targets, or lattices
└── <asset>_misc_grp          # World-space helpers / IK handles / distance nodes (inheritsTransform = 0)
```

`<asset>_deformer_grp` is optional. Rigs whose deformation is joint-driven and that
use no non-linear handles, blendShape targets, or lattices (for example the compact
stylized mascots in Section 6) omit this bucket entirely; rigid mechanical props
may also omit it. The other four buckets (`_geo_grp`, `_ctrl_grp`, `_jnt_grp`,
`_misc_grp`) are always present. This matches the released rig builders, which
create `_deformer_grp` only for rigs that actually have deformer handles.

### Zero-Out Offset Pattern
Every animator control MUST live inside a rest-pose offset group:
```text
<asset>_<side>_<part>_off   (holds world/parent rest T/R)
└── <asset>_<side>_<part>_ctrl  (rest T=0, R=0, S=1 -> animator can zero-out to return to bind pose!)
```
Never wire expressions directly onto a transform that holds a non-zero rest translation; insert an `_off` parent and drive the zeroed `_drv` child instead.

---

## 4. Display Layers & Animator Selection Sets

Always ship standard Maya **Display Layers** (`displayLayer`) and **Selection Sets** (`objectSet`) so animators can toggle geometry, body curves, facial curves, joints, and deformers in one click:

| Display Layer | Contents | Default Visibility | Display Type | Color Index |
|---|---|---|---|---|
| `<asset>_geo_lyr` | `<asset>_geo_grp` | Visible (`1`) | Reference (`2`) | Blue (`6`) |
| `<asset>_ctrl_lyr` | Body / limb / accessory NURBS controls | Visible (`1`) | Normal (`0`) | Yellow (`17`) |
| `<asset>_faceCtrl_lyr` | Facial & eye-aim NURBS controls | Visible (`1`) | Normal (`0`) | Pink (`20`) |
| `<asset>_fx_lyr` | Decorative VFX (`stars`, `halo`, `sweat`) under `<asset>_fx_grp` | Hidden (`0`) when `main_ctrl.FxVis = 0` | Normal (`0`) | Magenta (`9`) |
| `<asset>_jnt_lyr` | `<asset>_jnt_grp` | Hidden (`0`) | Reference (`2`) | Green (`14`) |
| `<asset>_rigMisc_lyr` | `<asset>_deformer_grp`, `<asset>_misc_grp` | Hidden (`0`) | Normal (`0`) | Red (`13`) |

> Keep Display Layers **unlocked and unconnected** so animators can freely toggle `V` (visibility) and `R/T` (Reference/Template) in the Channel Box Layer Editor.

### Selection Sets (`objectSet`)
- `<asset>_allCtrls_set` — All animatable controls (1-click key-all / reset-all).
- `<asset>_bodyCtrls_set` — Body, spine, limb, and accessory controls.
- `<asset>_faceCtrls_set` — Eye, eye-aim, and mouth controls.

---

## 5. Controller Visual Language (Viewport Color & Shapes)

| Role | Maya `overrideColor` | Recommended Curve Shape |
|---|---|---|
| Global Master (`main_ctrl`) | Cyan (`18`) | Ground circle on `Y = 0` |
| Center / Spine (`root`, `hip`, `bodyMid`, `bodyTop`) | Yellow (`17`) | Square (COG/root), horizontal circles (spine) |
| Left (`+X`) | Blue (`6`) | Cube (paws/IK), ground square (feet), circle (eye) |
| Right (`-X`) | Red (`13`) | Mirror of Left |
| Facial / Aim (`eyeAim`, `mouth`) | Pink (`20`) | Framed rectangle (`eyeAim`), small bar (`mouth`) |
| Accessories / Secondary (`crown`, `tab01/02`) | Green (`14`) | Diamond / pin |

---

## 6. Stylized Character & Mascot Rig Pattern

For compact stylized characters (rounded cubes, mochi blobs, desktop mascots). This is the
v2 pattern; v1 (nonLinear squash/bend on body+face only) failed the stress test because
rigid props, paws and cloth did not follow the deformed body.

1. **Global Master (`main_ctrl`)** hosts channel-box dividers (`DEFORM`, `PARTS`) for
   `SquashStretch`, `BodyBendFB`, `BodyBendLR` and visibility toggles. Global scale works
   because every deform joint follows its control through an exact matrix connection.
2. **Matrix-driven skeleton (no constraints on joints)**: each joint gets
   `offsetParentMatrix = restOffset * ctrl.worldMatrix * parent.worldInverseMatrix`
   (`multMatrix`), `segmentScaleCompensate = 0`, zero `jointOrient`/TRS. This is exact
   under non-uniform squash + rotation (no shear loss, no double transforms) and keeps a
   clean hierarchy for engine export.
3. **Ground-pivot squash in the control hierarchy**: a `squash_drv` group under `root_ctrl`
   at the body base scales `sy = 1 + 0.75*S`, `sx = sz = 1/sqrt(sy)` (volume preserving).
   Spine controls live under it, so body, face, cape and accessories all inherit it.
   Never move `root` below 0 at a contact — the pivot already keeps the base on the ground.
4. **Joint-distributed bend**: `BodyBendFB/LR` drive `rx/rz` on `bodyMid_bend_drv` and
   `bodyTop_bend_drv` (e.g. 16° + 14° per unit) instead of a `bend` deformer.
5. **One weight field for body and face**: skin the body *and every face mesh* (eyes,
   pupils, catchlights, mouth, blush) to `hip/mid/top` with the same weight function of
   rest height (smoothstep plateaus: hip `h<0.16`, mid `0.42-0.58`, top `h>0.84`). The face
   then deforms exactly like the surface under it — no sliding when the body bends/twists.
6. **Face expressions as front-of-chain blendShapes**: author targets in rest space (blink,
   happy arc, angry/sad tilt, wide, look ±x/±y, mouth open/wide/smile), `blendShape -foc`,
   then skin. Drive weights directly from control attributes / clamped eye-aim nodes.
   BlendShapes export to engines as morph targets. Name targets with the same
   `<asset>_<side>_<part>_<type>` convention as everything else, using the `_bs` type token
   (for example `voxy_classic_C_eyeBlink_bs`, `voxy_classic_C_mouthSmile_bs`). Legacy
   `BS_Eye_*` / `BS_Mouth_*` names are treated as an exception only when matching an
   already-published rig; do not introduce them on new rigs.
7. **Squash-compensated rigid spaces**: props and paws that must stay rigid but ride the
   squashed surface use `anchor (on surface, inherits squash) -> comp (scale = inverse
   squash) -> space (unscaled offset)`. Crown / fold tab / sweat FX stay undistorted and
   paws keep hugging the widened body sides.
8. **Space switches**: paws `FollowBody` (main vs. squash-compensated body space, default
   1); feet `FollowBody` (main vs. `root` space, default 0) keyed *stepped* at take-off /
   landing frames where root ty = 0 and rotation ≡ 0 to avoid pops.
9. **Ground-pivoted feet** with `Roll`/`Bank` on a `footRoll_drv` under the foot control.
10. **Cloth**: generate the strip by ray-casting the body back (conforms to the surface),
    pivot `cloth01` exactly on the attachment edge, segment weights blended around each
    joint (`0.30-0.50`, `0.65-0.85` of length), FK controls parented under `bodyTop`.
11. **Control pivots at joint pivots**; offset only the curve CVs for readability.

---

## 7. Rig QC Acceptance Checklist

Before publishing `<asset>_rig.ma`, verify all of the following in a freshly reopened Maya session:

- [ ] **Zero-out test**: Setting all controls to `T=0, R=0, S=1` and custom attrs to defaults returns the exact neutral bind pose.
- [ ] **Global scale test**: Scaling `main_ctrl` to `0.5` and `2.0` produces zero double-transforms or detached face/deformers.
- [ ] **Pose stress test**: Test squash `-0.78` / stretch `+0.6`, bend FB/LR, top twist, expressions, eye look, paw space-switch, foot roll and accessory chain; render a labelled grid (`previews/<asset>_skin_stress.png`) and inspect props, paws, face and cloth for floating, sinking or sliding.
- [ ] **No nonLinear deformers** in a game-facing rig (`ls -type nonLinear` is empty); squash and bend come from joints.
- [ ] **Display layers check**: Confirm all Display Layers (`_geo_lyr`, `_ctrl_lyr`, `_faceCtrl_lyr`, `_fx_lyr`, `_jnt_lyr`, `_rigMisc_lyr`) exist, have the right members, and toggle cleanly.
- [ ] **Outliner hygiene**: Zero duplicate short names, zero stray `group1`/`joint1`, zero construction history on rig-input meshes, and `<asset>_rig_grp` is the sole top-level assembly.

---

## 8. Game-Style Animation Clip Verification & Cloth/FX Layering

Validate skinning, deformers, secondary cloth, and VFX props by saving separate, reusable per-action sequence files under `<asset>/anim/` (24 fps, one clip per scene):

| Clip File | Frames | Loop | What It Validates |
|---|---|---|---|
| `<asset>_anim_idle.ma` | 1–48 | Yes | Subtle breathing S&S, blink, eye-aim gaze, idle cloth wave |
| `<asset>_anim_work.ma` | 1–32 | Yes | Forward bend, rapid paw/hand motion, focused brows, status halo FX |
| `<asset>_anim_happy_celebrate.ma` | 1–60 | No | Extreme anticipation (`-0.58`) → jump + 360° spin + cloth whip + star burst FX |
| `<asset>_anim_warn_shock.ma` | 1–48 | No | Startle stretch → extreme pancake splat (`-0.78`) + face lock + sweat-drop FX |
| `<asset>_anim_run_hop.ma` | 1–24 | Yes | Ground-pivoted foot `Roll`/`Bank`, torso lean, paw counter-swing, flowing cloth |

- Keep secondary cloth (`cape`/`scarf`) on a dedicated 3-joint FK chain under `<asset>_cloth_grp` (toggleable on `main_ctrl`) so clips scrub deterministically in real time and export cleanly to game engines.
- **Bake secondary motion from physics, not by hand**: sample the anchor's world matrix per frame, convert acceleration and gravity into the anchor's local frame, and integrate damped pendulums per cloth link (`G_local = g_local - a_local - wind`; longer effective length further down the chain, body-collision limit on the first link). Crowns and tabs use damped springs driven by local acceleration. For loop clips simulate three cycles and key the last so the loop is seamless. Keys stay plain keyframes (deterministic scrubbing, engine export).
- Keep decorative VFX (`stars`, `halo`, `sweat`) under `<asset>_fx_grp` + `<asset>_fx_lyr` with `main_ctrl.FxVis = 0` in neutral bind pose and `1` in expressive clips.
- Render a labeled multi-clip contact sheet (`previews/<asset>_anim_sheet.png`) to visually prove zero face detachment, pinching, or cloth interpenetration at extreme deformations.

---

## 9. Standard Part-by-Part Rig Demo Beat Sheet & StageCut Recording

For a studio-standard rig showcase, isolate and demonstrate **every controllable key part and subsystem in anatomical order**, returning cleanly to neutral after each part before showing full animation clips. The rows below are written for the stylized mascot archetype and are **applicable examples, not universal requirements**. For every other archetype, demonstrate the equivalent subsystems that actually exist on that rig: a mechanical prop substitutes hinge/slider/turret axis locks for the paw/face/cloth beats, a biped adds IK/FK and space-switch demonstrations on both arms and legs, and a quadruped covers hock/paw roll and spine independence. Keep the anatomical top-to-bottom order, the return-to-neutral after each part, and the closing stress clips regardless of archetype; skip any row whose subsystem is absent:

| Order | Control Group (mascot example) | What Must Be Shown |
|---|---|---|
| 1 | **Global Master (`main_ctrl`)** | Translate, 360° turntable rotation, and **Global Scale** (`0.6× → 1.4× → 1.0×`) proving zero double-transforms. |
| 2 | **Root / COG (`root_ctrl`)** | Translate X/Y/Z + tilt/spin, proving planted feet (`FollowBody=0`) vs. riding paws (`FollowBody=1`). |
| 3 | **Spine & Deformers (`hip`, `bodyMid`, `bodyTop`, `SquashStretch`, `BodyBendFB/LR`)** | Independent hip/mid/top rotation, volume-preserving squash (`-0.75`) & stretch (`+0.55`), and forward/side bends. |
| 4 | **Limbs / Paws (`L/R_paw_ctrl`)** | Translation/rotation + **`FollowBody` space switch** (`1 → 0`) proving world-space vs. body-space holding. |
| 5 | **Feet (`L/R_foot_ctrl`)** | Lift/step + ground-pivot **`Roll`** (`-35°..+50°`) & **`Bank`** (`-35°..+35°`). |
| 6 | **Face & Eye Aim (`eyeAim_ctrl`, `L/R_eye_ctrl`, `mouth_ctrl`)** | Eye-aim gaze sweep (`±X/±Y`) + every front-of-chain blendShape (`Blink`, `Happy`, `Angry`, `Sad`, `Wide`, `Open`, `Wide`, `Smile`). |
| 7 | **Accessories, Cloth & Layers** | Signature accessory wag (`crown` / `tab01-02`), FK cloth wave (`cape` / `scarf`), visibility toggles (`FxVis`, `CrownVis`/`FoldTabVis`), and Display Layer toggles (`_jnt_lyr`, `_ctrl_lyr`). |
| 8 | **Stress Animation Clips** | Close with 2–4 short gameplay/action clips (`happy_celebrate`, `warn_shock`, `run_hop`) proving all systems together. |

Rig and animation work is recorded as a reviewable StageCut video (`stagecut/<topic>_process.mp4`, H.264 for sharing; render an explicit `.webm` only when a PR needs VP9 evidence). Keep the StageCut CLI and skills on upstream `main` (not only the last tagged release) so MP4 output, frosted-white redactions, labeled highlights, and fades are available.
When the agent shell cannot capture the interactive desktop, let Maya capture its *own* main window:

1. Start the recorder session first with `stage_rec.start(session_dir)` — `snap` and `beat` are no-ops until a session is open. Then `stage_rec.snap(hold_ms)` grabs the Maya main window (`QScreen.grabWindow`) after each step on a virtual timeline and writes frames to the capture manifest; `stage_rec.beat(text)` marks caption beats. To drop frames from a failed attempt, capture the return value of `stage_rec.checkpoint()` and pass it to `stage_rec.rollback(cp)` (calling `rollback()` without that checkpoint raises `TypeError`). Before encoding, call `stage_rec.finish()` to flush the manifest to disk — without it, captures remain in memory and the on-disk manifest has no frames.
2. Record before/after: v1 problem playback, each rebuild stage (model, skeleton, weights heat map, blendShapes, cloth), live attribute sweeps with the control selected, and every animation clip.
3. Open scenes in one call and capture in the next so the Outliner and Layer Editor repaint while Maya idles. Check for black frames (minimized window) before encoding.
4. `stagecut encode-capture manifest.json -o raw.webm` (frames need `timeMs` + `epochSeconds`, manifest needs `startEpochSeconds` / `stopEpochSeconds`), generate a screenplay with short English captions (the bundled font has no CJK glyphs, keep captions under ~40 characters), a redaction over the account name, a 0.5 s RGBA fade-in/out PNG sequence in `edit.graphics` with captions kept clear of the fades, and `cover.at_ms = 0`. Preview 3–4 frames with `stagecut frame`, `stagecut render ... -o <topic>_process.mp4`, and export a separate thumbnail with `stagecut frame` at the clearest result.

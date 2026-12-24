---
name: gui-verify-offline-trajectories
description: Verify recorded GUI predictions for frame alignment, coordinate transforms and action-specific scorer semantics.
---

# Verify Offline GUI Trajectories

The offline GUI trajectory verifier certifies offline grounding and action prediction benchmarks by validating image transformations, coordinate round-trips, strict prediction parsing, and structural shortcut resistances.

- **References**: [source-evidence](../../references/source-evidence.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Builder offline trajectory packages ([build-offline-trajectories](../../../builder/sub-skills/build-offline-trajectories/SKILL.md)), domain verifier entry ([domain entry](../../SKILL.md)), candidate action prediction files, raw image frames, coordinate transformation metadata, and ground truth annotations.

### Output Artifacts
- **Output Artifacts**: Coordinate transformation verification audits, prediction parser verification reports, structural shortcut sensitivity analyses, and benchmark admission verdicts.

### Role Boundary
- **Role Boundary**: Certifies precision, coordinate projection fidelity, and shortcut resistance of offline GUI benchmarks.
  - *Mandatory Duties*: Verify invertible round-trip projection between normalized model coordinates and original image pixels; test prediction parsers against malformed and boundary inputs; evaluate action-specific distance metrics independently for start and end coordinates; execute baseline probes (index-only, fixed-position) to detect structural shortcuts.
  - *Strict Prohibitions*: Prohibited from snapping out-of-bounds predicted points to element edges. Prohibited from using training partition data to evaluate offline benchmark splits. Prohibited from building datasets (reserved for Builder).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Measure visual element comprehension and offline GUI action prediction — the capability admitted trajectory packages must genuinely exercise rather than positional heuristics or dataset artifacts.

### Observable Evidence
- **Observable Evidence**: Mathematical round-trip consistency across image affine scaling, zero coordinate leakage across splits, verified failure on perturbed coordinates, and non-trivial performance margins between semantic models and positional baseline probes.

### Construct Smells
- **Construct Smells**:
  - *Uninverted Downsampling*: Scoring coordinate distance errors on resized images without projecting coordinates back to native display pixel space.
  - *Permissive Endpoint Averaging*: Blending drag start and end point errors into a single average distance that allows an inaccurate end coordinate to pass.
  - *Structural Position Exploitation*: Tasks where target elements consistently occupy the first position in an accessibility list or a fixed screen quadrant.
  - *Silent Fallback Parsing*: Falling back to pre-parsed labels when raw response strings fail to parse, hiding model syntax generation failures.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Load offline trajectory packages, image manifests, bounding box ground truth files, and candidate prediction logs.
- Verify image asset checksums and confirm that display resolution metadata matches source recording dimensions.

### Step 2: Declared Interface & Package Surface Audit
- Verify affine transformation matrices: apply forward transformation from original image dimensions to model input dimensions, then apply inverse projection back to original space.
- Confirm coordinate inversion error is strictly bounded (< 0.01 normalized units).

### Step 3: Oracle & Boundary Controls Audit
- Validate the evaluation oracle on calibrated reference fixtures:
  - Reference drag fixture: Native image resolution 1000x500 pixels. Gold drag from `(200, 175)` to `(800, 200)` (normalized: `[0.20, 0.35] -> [0.80, 0.40]`). Tolerance radius: 24 pixels.
  - Case 1 (Valid Match): Predicted normalized `[0.20, 0.35] -> [0.79, 0.41]` projects to `(200, 175) -> (790, 205)`. Start error = 0.0 px, end error = 11.18 px. Both within 24 px tolerance -> verifier score = 1.0.
  - Case 2 (Endpoint Failure): Predicted normalized `[0.20, 0.35] -> [0.60, 0.41]`. End error = 200 px > 24 px -> verifier score = 0.0.
  - Case 3 (Start Point Failure): Predicted normalized `[0.80, 0.40] -> [0.80, 0.40]`. Start error = 600 px -> verifier score = 0.0.
- Execute structural shortcut probes:
  - Run fixed-position probe: emits constant center coordinate `(0.50, 0.50)`.
  - Run index-only probe: selects the first item from the public element list.
  - Confirm benchmark tasks cannot be solved at high accuracy (> 15%) by heuristic baseline probes without visual processing.

### Step 4: Package Validation & Downstream Handoff
- Re-run complete evaluation pipeline across counterbalanced permutations to verify stability.
- Archive verification logs and certify dataset readiness for public benchmarking.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Invertible Coordinate Projection)*: Coordinate metrics must be calculated against native display coordinates via mathematically verified inverse affine transformations.
- *Invariant 2 (Strict Dual-Endpoint Drag Matching)*: Drag actions require independent validation of both start and end locations; never average them into a single metric.
- *Invariant 3 (Structural Shortcut Detection)*: Benchmarks must be probed with fixed-coordinate and list-index baselines to prove tasks cannot be solved via positional exploitation.
- *Invariant 4 (Strict Parser Non-Coercion)*: Parse raw prediction strings directly; malformed syntax or out-of-bounds coordinates must fail without heuristic repair.

## 5. Decision Heuristics & Trade-offs

| Verification Mechanism | Target Metric | Strengths | Operational Risks | Optimal Context |
|:---|:---|:---|:---|:---|
| **Point Distance Matching** | Euclidean pixel distance to target center | Simple, intuitive thresholding; fast computation | Does not account for varying element aspect ratios | Small icon and button targeting evaluations |
| **Bounding Box IOU / Containment** | Intersection over Union with target bounding box | Flexible across large and irregularly shaped UI elements | Requires accurate ground truth element bounding boxes | Form field and paragraph selection tasks |
| **Dual-Endpoint Radius Validation** | Independent Euclidean distance checks at start & end | Accurately tests multi-point manipulation (drag, swipe) | Requires two distinct spatial tolerance calibrations | Drag-and-drop, slider adjustments, and gestures |

## 6. Self-Verification Checklist

- [ ] Affine coordinate transformations project accurately back to original image pixel coordinates.
- [ ] Prediction parsers score malformed syntax, NaN, and out-of-bounds coordinates as errors without coercion.
- [ ] Drag actions validate start and end coordinates independently against declared Euclidean radii.
- [ ] Fixed-position and list-index baseline probes demonstrate low baseline task completion.
- [ ] Dataset splits are verified disjoint across recording sessions and user workflows.

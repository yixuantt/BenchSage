---
name: design-offline-gui-trajectories
description: Design recorded GUI action, grounding, or state-transition tasks with aligned targets, explicit coordinate semantics, and offline metrics.
---

# Design Offline Trajectory and Grounding Tasks

The offline trajectory and grounding designer specifies benchmarks measuring an agent's capability to ground clicks, localize drag endpoints, classify action types, and predict state transitions from static GUI screenshots or recorded interaction traces.

- **References**: [method-comparisons](../../references/method-comparisons.md), [source-provenance](../../references/source-provenance.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Recorded desktop and mobile screenshots, session interaction traces, target UI element bounding boxes, drag endpoint pairs, and normalization resolutions.

### Output Artifacts
- **Output Artifacts**: Structured action prediction specifications (`drag-demo-test-0001`), normalized coordinate target mappings, Euclidean tolerance disks, structural-shortcut contrast baselines, and builder handoffs ([build-offline-trajectories](../../../builder/sub-skills/build-offline-trajectories/SKILL.md)).

### Role Boundary
- **Role Boundary**: Defines offline grounding tasks, coordinate tolerance schemas, and evaluation metrics.
  - *Mandatory Duties*: Specify exact image dimensions and coordinate normalization formulas (`x_norm = x / W`); define Euclidean tolerance radii for click and drag endpoints; author index-only and position-only structural shortcut baselines; partition splits across sessions and apps.
  - *Strict Prohibitions*: Prohibited from packaging raw image archives or writing evaluation scripts (reserved for Builder). Prohibited from certifying verification admission passes (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate agent visual UI perception, target element grounding, drag-and-drop endpoint localization, and operation type prediction on crowded interfaces.

### Observable Evidence
- **Observable Evidence**: Predicted click or drag coordinates landing within declared Euclidean tolerance disks (e.g. radius 24px), correct action type classifications, and normalized coordinate distance errors.

### Construct Smells
- **Construct Smells**:
  - *Single-Point Drag Oversimplification*: Scoring drag actions by their start point alone while ignoring whether the drag termination lands in the correct destination.
  - *Unscaled Pixel Metrics*: Evaluating raw pixel coordinates without explicit normalization, introducing errors across varying screen densities.
  - *Structural Shortcut Vulnerability*: Tasks where fixed-coordinate clicking (e.g. always screen center) or fixed-index selection scores artificially high without semantic perception.
  - *Session Overlap Contamination*: Placing adjacent frames from the same recorded user session across both train and test splits.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Curate recorded interaction trajectories across mobile and desktop applications (e.g., AITW, ScreenAgent, ScreenDrag, GUIOdyssey).
- Preserve raw screenshots, original pixel dimensions (e.g., 1000x500 in `drag-demo-test-0001`), and dual-reviewer reconciled bounding boxes.

### Step 2: Observation & Interface Surface Mapping
- Define agent observation: screenshot image file and task instruction (e.g., "Move the blue card into the Done column").
- Mask target bounding boxes (`box_px: [100, 100, 300, 250]`) and gold drag endpoints (`start_px: [200, 175]`, `end_px: [800, 200]`).

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Define tolerance oracles: map predicted normalized points back to source resolution and verify Euclidean distance to expected endpoints is within 24px radius.
- Author negative controls: predictions with correct start points but missed drag destinations (e.g. `(0.20, 0.35) -> (0.60, 0.41)`) must score 0.0 for drag completion.
- Execute structural-shortcut baselines (always center, always third element) to confirm semantic grounding necessity.

### Step 4: Package Validation & Downstream Handoff
- Stratify dataset splits across application family, screen clutter density, and trajectory length.
- Assemble builder handoff with image manifests, coordinate normalization rules, tolerance thresholds, and acceptance fixtures.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Dual-Endpoint Drag Validation)*: For drag operations, both start and end coordinates must land within their respective tolerance disks; a valid start with a missed end must score 0.0.
- *Invariant 2 (Deterministic Dimension Normalization)*: Coordinate predictions must normalize against original screen dimensions: `x_norm = x / W`, `y_norm = y / H`.
- *Invariant 3 (Structural Shortcut Contrast)*: Run position-only and index-only baselines through the evaluation harness to verify that tasks require genuine semantic grounding.
- *Invariant 4 (Disjoint Session Splitting)*: All frames belonging to a session episode must remain within the same split to prevent visual memorization across turns.

## 5. Decision Heuristics & Trade-offs

| Grounding Paradigm | Input Scope & Annotation | Key Strengths | Limitations & Risks | Recommended Context |
|:---|:---|:---|:---|:---|
| **Single-Frame Element Localization (AITW)** | Static screenshot + instruction + target bounding box | Fast offline evaluation; isolates visual perception from control | Does not test state transitions or multi-step execution | Icon clicking, widget grounding, and UI element selection |
| **Dual-Endpoint Drag Grounding (ScreenDrag)** | Static screenshot + start/end coordinate pairs | Evaluates complex manipulation (drag-and-drop, sliders, reordering) | Requires strict spatial tolerance definition for both endpoints | Mobile UI organization, kanban board manipulation, and sliders |
| **Sequential Trajectory Imitation (VideoCAD)** | Multi-frame screen video + sequential action log | Tests temporal visual reasoning and step-by-step action tracking | Penalizes valid alternate action sequences reaching the same goal | Workflow imitation and demonstration-based agent learning |

## 6. Self-Verification Checklist

- [ ] Task specification records raw screenshot dimensions and explicit normalization formulas.
- [ ] Drag actions require both start and end coordinates to fall within declared tolerance radii.
- [ ] Structural-shortcut baselines (center click, fixed index) are executed as contrasts.
- [ ] Dataset splits are grouped by session and application to prevent visual frame leakage.
- [ ] Scoring script evaluates normalized distance errors and discrete action-type accuracy.

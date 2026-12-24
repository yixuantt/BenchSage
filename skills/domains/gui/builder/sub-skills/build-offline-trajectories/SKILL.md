---
name: build-offline-gui-trajectories
description: Converts screenshots, frames, and interaction recordings into aligned GUI prediction examples and deterministic step/episode evaluation outputs.
---

# Build Offline GUI Trajectories

The offline GUI trajectory builder transforms multi-modal desktop and mobile interaction recordings into aligned prediction datasets, coordinate normalization pipelines, and deterministic offline evaluation oracles.

- **References**: [source-provenance](../../references/source-provenance.md), [upstream-adaptation](../../references/upstream-adaptation.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Raw GUI interaction logs, screen recordings, desktop video captures, mobile session traces (e.g. AITW, GUIOdyssey, MONDAY), bounding box annotations, and target action sequences.

### Output Artifacts
- **Output Artifacts**: Canonical offline trajectory datasets (`episodes.jsonl`), normalized coordinate transformation manifests, split definitions partitioned by user/application lineage, and builder-to-verifier handoffs ([verify-offline-trajectories](../../../verifier/sub-skills/verify-offline-trajectories/SKILL.md)).

### Role Boundary
- **Role Boundary**: Ingests, normalizes, and packages offline trajectory datasets and scoring functions.
  - *Mandatory Duties*: Ingest raw interaction media with verifiable provenance; persist invertible affine coordinate transforms; enforce lineage-based train/test splits; evaluate predicted actions and point coordinates against declared pixel/bounding-box tolerances; assemble counterbalanced index and positional controls.
  - *Strict Prohibitions*: Prohibited from clipping out-of-bounds agent predictions into screen boundaries. Prohibited from splitting consecutive steps of an episode across train and test partitions. Prohibited from certifying verification admission (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate autonomous agent capabilities in visual grounding, UI element localization, and multi-step offline GUI action prediction without live environment execution.

### Observable Evidence
- **Observable Evidence**: Normalized coordinate accuracy, bounding box intersection-over-union, discrete action classification accuracy, dual-endpoint drag matching, and reproducible offline evaluation metrics.

### Construct Smells
- **Construct Smells**:
  - *Silent Coordinate Snapping*: Clamping agent coordinate predictions that fall outside the screen back onto the nearest UI element boundary.
  - *Temporal Split Leakage*: Placing adjacent video frames or consecutive steps of a single user workflow session across both training and test splits.
  - *Structural Index Shortcuts*: Presenting UI element candidate lists in fixed spatial or alphabetical orders that allow agents to predict target elements without visual grounding.
  - *Uncalibrated Affine Scaling*: Resizing screenshots for model input without recording and mathematically inverting the exact scale factor before scoring coordinate errors.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Ingest raw interaction recordings and session traces from documented repository releases.
- Verify asset provenance: record source repository commit, media format, screen resolution, license terms, and sha256 checksums.
- Isolate immutable raw media files in read-only storage and assign stable identifiers (`episode_id`, `step_id`).

### Step 2: Observation & Interface Surface Mapping
- Construct canonical data records linking visual frames to normalized action representations:
  ```json
  {
    "episode_id": "ep-desk-0042",
    "step_id": 3,
    "instruction": "Click on the Save Draft button",
    "image_path": "frames/ep-desk-0042_step-03.png",
    "original_resolution": [1920, 1080],
    "target_action": {
      "type": "CLICK",
      "norm_coords": [0.425, 0.612],
      "bounding_box": [0.410, 0.600, 0.440, 0.624]
    }
  }
  ```
- Persist exact affine transformation matrices for all resizing, padding, or crop operations to ensure rigorous inverse projection during evaluation.
- Partition datasets strictly by application, user session, and workflow template lineage to eliminate temporal data leakage.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Implement strict prediction parsers: map raw agent output tokens to structured action predictions. Score malformed syntax or non-finite numbers as evaluation failures.
- In the reference drag interaction workflow:
  - Input: Canvas resolution 1000x500 pixels. Gold action: drag from `(200, 175)` to `(800, 200)` (normalized: `[0.20, 0.35] -> [0.80, 0.40]`).
  - Tolerance: 24-pixel Euclidean radius at both start and end locations.
  - Test case 1 (Success): Agent predicts normalized `[0.20, 0.35] -> [0.79, 0.41]`. Mapped pixel end is `(790, 205)` (distance ~11.18 px <= 24 px). Start hit = True, End hit = True; score = 1.
  - Test case 2 (Failure): Agent predicts normalized end `[0.60, 0.41]`. Pixel distance error = 200 px > 24 px; score = 0.
- Construct counterbalanced structural controls: permute candidate element list ordering and shift element coordinates to verify that agent predictions depend on visual semantics rather than list index shortcuts.

### Step 4: Package Validation & Downstream Handoff
- Execute offline verification tests: verify coordinate round-trip transformations across scale factors, verify handling of out-of-bounds coordinates, and confirm split disjointness.
- Export finalized trajectory bundles with evaluation schemas and scoring scripts.
- Handoff package to offline trajectory verifier ([verify-offline-trajectories](../../../verifier/sub-skills/verify-offline-trajectories/SKILL.md)).

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Lineage-Disjoint Partitioning)*: Partition splits strictly by user session, application domain, and recording session; never place consecutive steps of an episode across train and test sets.
- *Invariant 2 (Invertible Coordinate Projection)*: Retain exact affine transformation parameters for all preprocessed images, and project model predictions back to original coordinates before computing pixel distance metrics.
- *Invariant 3 (No Silent Coordinate Clamping)*: Evaluate raw coordinate predictions directly; predictions falling outside display boundaries must be penalized as coordinate errors rather than snapped to edges.
- *Invariant 4 (Counterbalanced Structural Probes)*: Validate visual grounding benchmarks against candidate list permutations and coordinate translation baselines to detect positional shortcuts.

## 5. Decision Heuristics & Trade-offs

| Trajectory Paradigm | Data Structure | Grounding Advantages | Operational Trade-offs | Target Application |
|:---|:---|:---|:---|:---|
| **Single-Step Static Grounding** | Individual screenshot + target bounding box | Clean isolated evaluation; straightforward IOU metrics | Lacks temporal context; cannot evaluate multi-step task completion | Element localization and visual referring expression benchmarks |
| **Multi-Step Sequential Traces** | Ordered frame sequences with timestamped action logs | Captures full workflow trajectory and cumulative state transitions | Requires lineage-disjoint splitting; sensitive to timing jitter | End-to-end task prediction and action cloning evaluations |
| **Counterbalanced Synthetic Probes** | Permuted UI candidate lists and randomized element positions | Disentangles visual comprehension from positional index biases | Requires synthetic layout rendering or modified UI trees | Diagnostic testing of visual perception vs shortcut exploitation |

## 6. Self-Verification Checklist

- [ ] Train, validation, and test splits are strictly partitioned by recording session and workflow lineage.
- [ ] Image preprocessing pipelines record and invert exact affine transformation matrices.
- [ ] Drag actions evaluate both start and end coordinates against independent tolerance radii.
- [ ] Coordinate predictions outside screen boundaries are penalized rather than silently clamped.
- [ ] Synthetic candidate element list permutations confirm models do not rely on fixed index shortcuts.

---
name: build-spatial-perception-dataset
description: Builds a reproducible static spatial/perception evaluation set with sensor-frame metadata, protected geometry labels, strict prediction parsing, and task-appropriate metrics.
---

# Build a spatial perception dataset benchmark

## 1. Scope & Contracts
### Input Context
- **Input Context**: Designer handoff specifications, raw sensor captures (RGB-D, LiDAR point clouds), 3D bounding geometry, camera calibration matrices, and spatial query schemas.

### Output Artifacts
- **Output Artifacts**: Normalized dataset manifests, geometry-grounded gold annotations, submission parsers, and spatial evaluation engines.

### Role Boundary
- **Role Boundary**: Implement and package spatial perception datasets, coordinate normalization pipelines, and scoring engines; do not alter sensor contracts or geometry evaluation rubrics without designer alignment.

## 2. Construct Validity Criteria
### Target Capability
- **Target Capability**: The benchmark measures embodied 3D perception, spatial relational reasoning, 3D bounding box detection, and coordinate frame transformations without privileged state access.

### Observable Evidence
- **Observable Evidence**: Deterministic projection check passes, geometry-derived gold recalculation, rejection of coordinate-mismatched or malformed predictions, and scene-level split isolation.

### Construct Smells
- **Construct Smells**:
  - *Pixel-Space Metric Collapsing*: Evaluating 3D spatial properties solely through 2D bounding boxes without evaluating depth or 3D bounding volume IoU.
  - *Leaking World Coordinates in Filenames*: Embedding ground-truth spatial relations or target positions in public image or sample file names.
  - *Frame-Level Leakage Across Splits*: Splitting sequential camera frames from the same drive or scene between train and test sets.
  - *Ambiguous Camera Intrinsics*: Distributing sensor images without explicit intrinsic calibration matrices, focal lengths, or distortion coefficients.

## 3. Operational Procedure
### Step 1: Preserve Source Sensor Data and Normalize Coordinate Frames
- Ingest raw sensor files, sample IDs, scene IDs, and timestamps into normalized record schemas.
- Validate camera geometry: confirm positive focal lengths, valid calibration matrix shapes, image resolutions, and rigid sensor-to-base transforms.
- Standardize 3D bounding boxes: specify centers, dimensions $(w, l, h)$, orientation quaternions, heading conventions, and class taxonomies.

### Step 2: Generate and Protect Geometry Ground-Truth Labels
- Compute ground-truth labels deterministically from geometric oracles and verified 3D bounding boxes.
- Store gold annotations evaluator-side in protected files keyed by `sample_id`; prevent exposure through public directory trees or sample metadata.
- For language queries derived from spatial scenes, verify that entity bindings and relations resolve unambiguously.

### Step 3: Enforce Scene-Level Split Partitioning
- Partition datasets along scene, vehicle drive, or capture session boundaries prior to image cropping or point sampling.
- Confirm that derivative samples inherit parent split memberships; verify zero cross-split scene leakage.
- Generate `dataset_manifest.json` recording sample counts, class distributions, file digests, and license terms.

### Step 4: Implement Submission Parser and Multi-Metric Scoring Engine
- Formulate strict prediction parsers validating JSON schemas, numeric types, and bounding coordinates.
- Compute domain metrics: class-aware $AP_{3D}$ at declared IoU thresholds (0.25, 0.50), translation/orientation error, and macro-F1 scores.
- Handle malformed or out-of-range predictions as failed evaluations rather than unhandled exceptions.
- Ground implementation in [static relation dataset](references/worked-implementation.md).

## 4. Critical Invariants & Pitfalls
- **Explicit Camera Coordinate Systems**: Explicitly document axis conventions (+X right, +Y down, +Z forward vs +X forward, +Y left, +Z up) and units.
- **Scene-Level Split Separation**: Never divide sequential frames from a continuous capture drive between train and test partitions.
- **3D Geometry Grounding**: Evaluate true 3D spatial metrics (volumetric IoU, Euclidean translation error) rather than collapsing onto 2D image projections.

## 5. Decision Heuristics & Trade-offs
| Implementation Paradigm | Best Suited For | Strengths | Trade-offs & Limitations |
| --- | --- | --- | --- |
| **Embedded Physics-Engine Harness (MuJoCo/PyBullet API)** | Closed-loop manipulation and locomotion suites | Direct solver control, deterministic seeding, precise contact instrumentation | Tight simulator version coupling; solver parameter drift across platform upgrades |
| **Gym-Style Adapter over Simulator Backend** | Multi-task suites with mixed embodiments | Standard reset/step surface, reusable agent tooling, easy budget enforcement | Adapter layer can leak privileged state if `info` payloads are left unsanitized |
| **Recorded Trajectory with Offline Predicate Scoring** | Spatial perception and open-loop replay tasks | Cheap deterministic replay at scale, no runtime simulator dependency | Cannot exercise closed-loop correction; predicates limited to logged states |

## 6. Self-Verification Checklist
- [ ] Camera intrinsics, extrinsics, and axis conventions validate cleanly and project 3D geometry consistently.
- [ ] Gold spatial labels recompute deterministically from protected 3D geometry annotations and visibility thresholds.
- [ ] Public sample records, filenames, and metadata contain no target centroids, poses, or gold labels.
- [ ] Malformed, duplicate, or out-of-range predictions classify as invalid submissions without unhandled exceptions.
- [ ] Train/dev/test splits are partitioned strictly by scene, capture session, or drive with zero cross-split frame leakage.

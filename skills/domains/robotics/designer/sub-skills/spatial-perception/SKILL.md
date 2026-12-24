---
name: spatial-perception-benchmark-design
description: Designs static or open-loop spatial perception benchmarks from scenes, images, point clouds or maps with geometry-backed labels and task-specific prediction metrics.
---

# Design a spatial perception benchmark

## 1. Scope & Contracts
### Input Context
- **Input Context**: Sensor feeds (RGB-D images, LiDAR point clouds), 3D scene meshes, camera calibration matrices, and spatial query specifications.

### Output Artifacts
- **Output Artifacts**: Dataset schemas, 3D bounding box and pose annotation standards, split definitions, spatial evaluation metrics, and builder handoffs.

### Role Boundary
- **Role Boundary**: Design spatial perception benchmarks, sensor contracts, and geometry evaluation rubrics; do not write sensor capture drivers or evaluation pipelines directly.

## 2. Construct Validity Criteria
### Target Capability
- **Target Capability**: Evaluate embodied 3D perception, spatial relational reasoning, 3D bounding box detection, and coordinate frame transformations without privileged state cheats.

### Observable Evidence
- **Observable Evidence**: Deterministic 3D bounding box overlap ($AP_{3D}$ at specified IoU), accurate relative orientation/distance estimation, and camera projection consistency.

### Construct Smells
- **Construct Smells**:
  - *Privileged Oracle Shortcuts*: Supplying global world-frame coordinates directly to perception models instead of requiring estimation from sensor observations.
  - *Coarse 2D Overlap Proxies*: Evaluating 3D spatial reasoning using 2D pixel bounding boxes that ignore depth ambiguities and 3D spatial occlusion.
  - *Data Leakage Across Adjacent Frames*: Splitting adjacent time frames of the same sensor recording across train and test sets.
  - *Undefined Coordinate Frame Conventions*: Failing to document camera intrinsic matrices, world coordinate frames, or axis handedness.

## 3. Operational Procedure
### Step 1: Formulate Target Task and Modality Contract
- Select target perception task: 3D bounding box detection, cooperative LiDAR perception, spatial relation QA, or map understanding.
- Specify exact sensor formats: point cloud density, RGB-D resolutions, camera intrinsics/extrinsics, coordinate frames, and axis handedness.
- Define visibility contracts: specify whether multi-sensor observations are fused in advance or delivered per-sensor to test fusion capabilities.

### Step 2: Acquire Sensor Substrates and Geometry Labels
- Extract sensor captures from validated simulators (e.g. CARLA, Isaac Sim) or annotated real-world drive logs.
- Formulate ground-truth labels derived directly from verified 3D bounding geometries and entity poses rather than heuristic text annotations.
- Verify camera projection consistency and point cloud registration across frames.

### Step 3: Enforce Scene-Level Split Isolation
- Partition train and test splits at the scene, vehicle drive, or asset-family level rather than by random frame subsampling.
- Ensure test splits feature novel object geometries, varying illumination, or distinct camera trajectories.
- Reserve challenge perturbations and novel asset geometries strictly for the held-out evaluation splits.

### Step 4: Define Evaluation Metrics and Builder Handoff
- Formulate standard 3D perception metrics: class-aware $AP_{3D}$ at specified IoU thresholds (0.25, 0.50), translation error, and orientation error.
- Ground the specification in [worked design](references/worked-design.md).
- Route to builder counterpart: [spatial dataset pipeline](../../../builder/sub-skills/build-spatial-dataset/SKILL.md).

## 4. Critical Invariants & Pitfalls
- **Explicit Coordinate Conventions**: Always document reference frames (sensor-local vs vehicle base vs global world) and matrix transformation standards.
- **Frame-Level Leakage Prevention**: Never split adjacent sequential sensor frames across train and test partitions.
- **3D Geometry Grounding**: Evaluate true 3D spatial metrics (volumetric IoU, Euclidean distance) rather than collapsing onto 2D image projections.

## 5. Decision Heuristics & Trade-offs
| Architectural Paradigm | Best Suited For | Strengths | Trade-offs & Limitations |
| --- | --- | --- | --- |
| **Headless Continuous Physics Simulator (Isaac/PyBullet)** | Dynamic manipulation, locomotion, physical contact | Full rigid-body physics, contact dynamics, friction | Higher compute requirements; potential simulation non-determinism across platforms |
| **Kinematic Geometric Coordinate Environment** | High-level path planning, topological navigation | Fast evaluation, deterministic geometry, minimal GPU load | Ignores actuator dynamics, motor torques, and contact slip |
| **Replay-Based Sensor Trajectory Evaluation** | Spatial perception, trajectory forecasting, imitation | Grounded in authentic real-world robot sensor feeds | Open-loop evaluation; cannot measure closed-loop corrective actions |

## 6. Self-Verification Checklist
- [ ] Splits are partitioned by scene geometry, drive session, and object instances rather than random frame sampling.
- [ ] Every task specification pins sensor modalities, camera intrinsics/extrinsics, coordinate frames, and visibility cutoffs.
- [ ] Geometry-derived oracle labels are verified unambiguously on 100% of designed instances before builder handoff.
- [ ] Baseline contrasts (chance/prior predictor vs geometry-grounded reference) are specified with expected metric bounds.
- [ ] Occlusion policies (`not_visible` thresholds), tolerance epsilons, and evaluation metrics are fully specified in the handoff.

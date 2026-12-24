---
name: robotics-verify-spatial-perception
description: Verify static spatial predictions against projected geometry, coordinate conventions, visibility rules and task-specific metric routing.
---

# Geometry-backed open-loop labels

## 1. Scope & Contracts
### Input Context
- **Input Context**: Spatial perception benchmark packages, raw sensor images and point clouds, camera projection matrices, 3D ground-truth geometry, and prediction schemas.

### Output Artifacts
- **Output Artifacts**: Verification reports, independent geometric label recomputations, coordinate transform audit logs, and admission decisions.

### Role Boundary
- **Role Boundary**: Execute independent verification on spatial perception benchmarks; do not alter dataset annotations or sensor projection matrices directly.

## 2. Construct Validity Criteria
### Target Capability
- **Target Capability**: The benchmark measures embodied 3D perception, spatial relational reasoning, 3D bounding box detection, and coordinate frame transformations without privileged state access.

### Observable Evidence
- **Observable Evidence**: Deterministic projection check passes, geometry-derived gold recalculation, rejection of coordinate-mismatched or malformed predictions, and scene-level split isolation.

### Construct Smells
- **Construct Smells**:
  - *Frame-Confounded Directions*: Confusing camera-frame relative direction (e.g. camera-left) with global world-frame coordinates.
  - *Leaking Ground-Truth Centroids in Metadata*: Exposing object centroids or gold relations in image metadata or filenames.
  - *Ignoring Occlusion Fractions*: Expecting agents to localize objects that are 100% occluded without declaring a `not_visible` policy.
  - *Unchecked 2D-to-3D Label Drift*: Cropping or resizing images without adjusting camera intrinsic matrices and bounding boxes accordingly.

## 3. Operational Procedure
### Step 1: Input and Projection Contract Verification
- Verify sensor transform parameters, camera intrinsics/extrinsics, image resolutions, and target entity IDs.
- Ensure that candidate inputs do not contain precomputed spatial relation labels or hidden target bounding boxes.
- Align verification with shared oracle mechanics: [execution-metric](../../../../../verifier/references/oracles/execution-metric-oracle.md).

### Step 2: Independent Geometry Reprojection and Label Recomputation
- Reproject 3D world geometry into the camera image frame; independently recompute gold spatial relations and 3D bounding boxes.
- Verify coordinate frame conventions: differentiate camera-relative directions (+X right, +Z forward) from global world orientations.

### Step 3: Boundary Mutation and Visibility Testing
- Probe with edge-case mutants: object coordinates at boundary epsilon thresholds, and objects whose visible fraction falls below the visibility cutoff (verifying `not_visible` label handling).
- Submit malformed predictions (e.g. negative bounding box dimensions, missing keys); verify classification as `invalid_submission` with zero score.
- Ensure that empty nop submissions receive strictly 0.0 reward.

### Step 4: Split Isolation and Metadata Sanitization Auditing
- Verify that all derivative crops and query variations inherit their parent scene's split assignment.
- Audit public image files, point cloud headers, and prompt strings to ensure private target centroids and labels are completely stripped.

## 4. Critical Invariants & Pitfalls
- **Explicit Camera Coordinate Conventions**: Always document reference frames and matrix transformation standards to prevent frame confusion.
- **Reprojection Consistency Across Resizes**: Any image cropping or resizing must apply corresponding transformations to camera intrinsic matrices.
- **Scene-Level Split Separation**: Never divide sequential frames from a single drive or scene across train and test partitions.

## 5. Decision Heuristics & Trade-offs
| Audit Scope | Best Suited For | Strengths | Trade-offs & Limitations |
| --- | --- | --- | --- |
| **Live Reference Rollout Audit** | Gold and nop gates of closed-loop suites | Exercises the production action interface end-to-end | Expensive per trial; simulator nondeterminism demands repeated runs |
| **Boundary Mutant Probing** | Adequacy of spatial margins and temporal predicates | Directly falsifies acceptance of near-miss solutions | Coverage limited to the declared mutant classes |
| **Reset and Isolation Inspection** | Determinism and leakage gates | Cheap digest comparison over double reset/rebuild cycles | Cannot detect slow within-episode state drift |

## 6. Self-Verification Checklist
- [ ] Camera intrinsics, extrinsics, and image-resize adjustments reproject 3D world geometry accurately.
- [ ] Independently recomputed 3D bounding boxes and spatial relation labels match packaged gold annotations.
- [ ] Boundary-epsilon and low-visibility (`not_visible`) mutants fail or classify as declared by the task contract.
- [ ] Empty nop and malformed predictions receive 0.0 reward without crashing the evaluation harness.
- [ ] All crops and query variants inherit parent scene splits, and public files strip all private centroids and poses.

---
name: build-navigation-grounding-benchmark
description: Builds aligned navigation and grounding task records, closed-loop agent interaction, protected goal grading and path-aware scores from routes, scenes or annotations.
---

# Build navigation and grounding evaluations

- **References**: [worked-implementation](references/worked-implementation.md); manifest leak and split validator: [validate_episode_manifest.py](../../scripts/validate_episode_manifest.py) ([manifest-valid.jsonl](../../assets/manifest-valid.jsonl), [manifest-invalid-leak.jsonl](../../assets/manifest-invalid-leak.jsonl)).

## 1. Scope & Contracts
### Input Context
- **Input Context**: Designer handoff specifications, navigation route definitions, 3D scene meshes, instruction alignments, and sensory rendering configurations.

### Output Artifacts
- **Output Artifacts**: Normalized navigation task records, Gym-compatible navigation adapters, path-aware evaluation harnesses (SPL and geodesic distance), and run logs.

### Role Boundary
- **Role Boundary**: Implement and package navigation task datasets, simulation adapters, and path-scoring harnesses; do not redefine navigation task contracts or success criteria without designer sign-off.

## 2. Construct Validity Criteria
### Target Capability
- **Target Capability**: The benchmark measures embodied multi-modal instruction following, topological and metric route planning, landmark grounding, and explicit stopping decisions under continuous sensor observations.

### Observable Evidence
- **Observable Evidence**: Deterministic navmesh trajectory tracing, explicit `STOP` action evaluation, exact SPL computation with bounded path denominators, and zero target coordinate leakage.

### Construct Smells
- **Construct Smells**:
  - *Leaking Geodesic Distance in Step Info*: Exposing distance-to-goal or target coordinates inside the public `info` dictionary of `step()`.
  - *Treating Step Exhaustion as Implicit Arrival*: Scoring agent position at max step count without requiring an explicit `STOP` invocation.
  - *Omitting Shortest Path Weighting*: Grading navigation purely by binary reachability, allowing arbitrary looping trajectories to achieve perfect scores.
  - *Frame-Level Split Contamination*: Splitting adjacent frames or sub-paths of the same route across train and test partitions.

## 3. Operational Procedure
### Step 1: Parse and Normalize Route Records
- Ingest raw route annotations, instruction chunk alignments, and scene identifiers into standardized records.
- Require monotonic, gap-free sub-instruction alignments; reject corrupted coordinate frames, duplicate IDs, or missing endpoints.
- Ensure audio or multi-modal cues are resampled to declared sampling rates under versioned transforms.

### Step 2: Enforce Split Grouping Prior to Augmentation
- Assign scenes, buildings, and route templates to train/dev/test splits before generating language paraphrases or visual perturbations.
- Ensure public episode records strictly omit private target coordinates, shortest path lengths, and reference action traces.
- Maintain cryptographic digests of split manifests to prevent partition drift.

### Step 3: Implement Environment and Action Adapter
- Implement standard Gym-style navigation lifecycle:
  ```python
  reset(episode_id, seed) -> observation
  step(action) -> (observation, reward, done, info)
  ```
- Map discrete movements (`MOVE_FORWARD`, `TURN_LEFT`, `TURN_RIGHT`, `STOP`) or continuous velocities to simulator physics APIs.
- Strip all evaluator ground truth (e.g. `distance_to_goal`, `target_pos`, `spl`) from returned observation and info dictionaries.

### Step 4: Construct Path-Aware Evaluation Engine and Package
- Compute geodesic shortest path length ($L^*$) and executed path distance ($L$) along the navigation mesh.
- Calculate SPL: $\text{Success} \cdot \frac{L^*}{\max(L, L^*)}$, where success requires issuing an explicit `STOP` within $1.0\text{ m}$ of the target.
- Export full trajectory traces, stop reasons, and error metrics.
- Ground implementation in [habit search implementation](references/worked-implementation.md).

## 4. Critical Invariants & Pitfalls
- **Geodesic Shortest Path Computation**: Shortest path lengths must be computed along traversable navmesh geometry, never straight-line Euclidean distance through walls.
- **Explicit Stop Requirement**: Episodes that terminate due to step timeouts without an explicit `STOP` action must be scored as failures.
- **Public Info Sanitization**: Never leak target coordinates, remaining distances, or step counts through debug dictionaries.

## 5. Decision Heuristics & Trade-offs
| Implementation Paradigm | Best Suited For | Strengths | Trade-offs & Limitations |
| --- | --- | --- | --- |
| **Embedded Physics-Engine Harness (MuJoCo/PyBullet API)** | Closed-loop manipulation and locomotion suites | Direct solver control, deterministic seeding, precise contact instrumentation | Tight simulator version coupling; solver parameter drift across platform upgrades |
| **Gym-Style Adapter over Simulator Backend** | Multi-task suites with mixed embodiments | Standard reset/step surface, reusable agent tooling, easy budget enforcement | Adapter layer can leak privileged state if `info` payloads are left unsanitized |
| **Recorded Trajectory with Offline Predicate Scoring** | Spatial perception and open-loop replay tasks | Cheap deterministic replay at scale, no runtime simulator dependency | Cannot exercise closed-loop correction; predicates limited to logged states |

## 6. Self-Verification Checklist
- [ ] Episode resets with identical seeds reproduce identical initial physical states with zero residual momentum.
- [ ] Reference policies pass all goal predicates and stationary zero-action policies score 0.0 in internal trial runs.
- [ ] Observation payloads contain no privileged target coordinates, vendor debug attributes, or grader state.
- [ ] Out-of-bounds actions are rejected or logged without silent clipping, consuming step budget as declared.
- [ ] Packaged manifests pin simulator versions, asset digests, split keys, and reset seeds.

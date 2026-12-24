---
name: navigation-grounding-design
description: Designs navigation, instruction grounding, memory and interactive stopping benchmarks with time-aligned episodes, held-out scenes, and path-aware grading.
---

# Design a navigation and grounding benchmark

## 1. Scope & Contracts
### Input Context
- **Input Context**: Robot navigation requirements, instruction texts, topological maps and meshes, sensory modalities (RGB-D, audio), and target object predicates.

### Output Artifacts
- **Output Artifacts**: Navigation episode schemas, observation and action interfaces, path-aware evaluation formulas (SPL), split specifications, and builder handoffs.

### Role Boundary
- **Role Boundary**: Design navigation tasks, instruction grounding contracts, and trajectory evaluation metrics; do not implement simulator navigation harnesses directly.

## 2. Construct Validity Criteria
### Target Capability
- **Target Capability**: Evaluate embodied agents on multi-modal instruction following, topological and metric route planning, landmark grounding, and explicit stopping decisions under continuous sensor observations.

### Observable Evidence
- **Observable Evidence**: Spatial trajectory convergence within stopping distance ($< 1.0\text{ m}$) of the target, high Success weighted by Path Length (SPL), explicit `STOP` actions, and collision-free movement.

### Construct Smells
- **Construct Smells**:
  - *Teleporting Nav-Mesh Mocks*: Agents instantaneously moving between distant topological nodes without traversing continuous paths or colliding with obstacles.
  - *Leaking Target Coordinates*: Supplying global $(x, y, z)$ coordinates of the target landmark in agent observation streams instead of requiring sensory discovery.
  - *Premature Stop Awards*: Crediting agents with success when calling `STOP` prematurely far from the designated target goal.
  - *Ignoring Path Efficiency*: Evaluating navigation strictly on raw success rate without weighting by execution path length relative to geodesics (SPL).

## 3. Operational Procedure
### Step 1: Formulate Navigation Contrast and Modality Setup
- Formulate explicit experimental contrasts (e.g. aligned sub-instructions vs unaligned text; habit knowledge vs raw search).
- Standardize sensory modalities (RGB-D cameras, audio sensors, bump detectors) and coordinate reference frames.
- Ensure public observation streams do not expose private target coordinates or ground-truth global paths.

### Step 2: Sample Verified Routes and Target Locations
- Sample start and target pose pairs from validated 3D scene meshes (Matterport3D, Gibson, AI2-THOR).
- Verify route reachability and compute shortest geodesic path lengths using navmesh path planners before admitting scenes.
- Filter out ambiguous or unreachable targets where obstacles permanently occlude goal objects.

### Step 3: Specify Action Semantics, Timing, and Stop Mechanism
- Standardize discrete or continuous action interfaces: `MOVE_FORWARD`, `TURN_LEFT`, `TURN_RIGHT`, `LOOK_UP`, `LOOK_DOWN`, `STOP`.
- Specify physical displacement parameters (e.g., 0.25m per move, 30° turn angle) and step budget caps (e.g., 300 steps).
- Require explicit invocation of the `STOP` action to signal goal arrival, triggering immediate episode termination and evaluation.

### Step 4: Construct Path-Aware Metrics and Builder Handoff
- Formulate primary evaluation metrics:
  - Success Rate: Goal reached within threshold radius ($d \le 1.0\text{ m}$) upon `STOP`.
  - SPL: $\text{Success} \cdot \frac{L_{\text{shortest}}}{\max(L_{\text{shortest}}, L_{\text{executed}})}$.
  - Final Navigation Error in meters.
- Ground the specification in [worked design: habit-informed object navigation](references/worked-design.md).
- Route to builder counterpart: [navigation data and rollout](../../../builder/sub-skills/build-navigation-data/SKILL.md).

## 4. Critical Invariants & Pitfalls
- **Navmesh Reachability Verification**: All admitted route pairs must possess verifiable collision-free paths computed by geodesic path solvers.
- **Path Efficiency Accounting (SPL)**: Never evaluate navigation policies solely on raw binary success; SPL must be reported to penalize circular roaming.
- **Explicit Stop Requirement**: An agent that exhausts its step limit without issuing `STOP` must be evaluated as a task failure.

## 5. Decision Heuristics & Trade-offs
| Architectural Paradigm | Best Suited For | Strengths | Trade-offs & Limitations |
| --- | --- | --- | --- |
| **Headless Continuous Physics Simulator (Isaac/PyBullet)** | Dynamic manipulation, locomotion, physical contact | Full rigid-body physics, contact dynamics, friction | Higher compute requirements; potential simulation non-determinism across platforms |
| **Kinematic Geometric Coordinate Environment** | High-level path planning, topological navigation | Fast evaluation, deterministic geometry, minimal GPU load | Ignores actuator dynamics, motor torques, and contact slip |
| **Replay-Based Sensor Trajectory Evaluation** | Spatial perception, trajectory forecasting, imitation | Grounded in authentic real-world robot sensor feeds | Open-loop evaluation; cannot measure closed-loop corrective actions |

## 6. Self-Verification Checklist
- [ ] Splits are partitioned by scene geometry, object instances, and lighting conditions rather than random trajectory cuts.
- [ ] Every task specification pins observation/action contracts, physical constraints, and deterministic success predicates with temporal persistence.
- [ ] Scripted oracle solvability is confirmed for 100% of designed instances before builder handoff.
- [ ] Baseline contrasts (stationary zero-action policy vs reference policy) are specified with expected 0.0/1.0 rewards.
- [ ] Safety metrics, evaluation budgets, and stopping rules are fully specified in the design handoff.

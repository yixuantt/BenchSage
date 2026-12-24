---
name: robotics-benchmark-builder
description: Implements an explicit robotics benchmark handoff as task data, a resettable agent interface, protected grading, reproducible results, and concrete offline checks.
---

# Build robotics benchmarks

- **Scripts & fixtures**: [validate_episode_manifest.py](scripts/validate_episode_manifest.py) ([manifest-valid.jsonl](assets/manifest-valid.jsonl), [manifest-invalid-leak.jsonl](assets/manifest-invalid-leak.jsonl)).

## 1. Scope & Contracts
### Input Context
- **Input Context**: Designer handoff specifications, robot URDF/MJCF models, 3D simulation scene assets, and observation/action contracts.

### Output Artifacts
- **Output Artifacts**: Executable simulation task harnesses, sensor observation pipelines, physics evaluation oracles, and reproducible benchmark suites.

### Role Boundary
- **Role Boundary**: Implement and package executable robotics benchmarks and simulation environments; do not alter high-level experimental designs or evaluation metrics without designer alignment.

## 2. Construct Validity Criteria
### Target Capability
- **Target Capability**: The benchmark measures physical reasoning, closed-loop manipulation, navigation grounding, safety abstention, and multi-agent coordination under continuous physics constraints.

### Observable Evidence
- **Observable Evidence**: Deterministic physics initialization, collision-free trajectory execution, spatial tolerance satisfaction, and clean environment resets.

### Construct Smells
- **Construct Smells**:
  - *2D Gridworld Discretizations*: Reducing robotics to simple discrete matrix grids where an agent steps through `(x, y)` cells without physics, mass, or velocity limits.
  - *Kinematic Teleportation Cheats*: Instantaneously updating end-effector or object coordinates without verifying kinematic feasibility, joint trajectories, or collisions.
  - *Accumulating Physics Caches*: Simulators that fail to reset internal ODE/bullet solvers cleanly, carrying residual contact forces into subsequent runs.
  - *Privileged Oracle Info Leakage*: Exposing target spatial coordinates or optimal joint trajectories inside the agent observation stream.

## 3. Operational Procedure
### Step 1: Ingest Design Specification and Sub-Skill Routing
- Receive design handoff from the [designer track](../designer/SKILL.md).
- Route to the matching builder sub-skill based on the design method:
  - `closed-loop-task-suites` -> [build-sim-task-harness](sub-skills/build-sim-task-harness/SKILL.md)
  - `navigation-grounding` -> [build-navigation-data](sub-skills/build-navigation-data/SKILL.md)
  - `safety-robustness` -> [build-safety-harness](sub-skills/build-safety-harness/SKILL.md)
  - `multi-agent-cooperation` -> [build-multi-agent-harness](sub-skills/build-multi-agent-harness/SKILL.md)
  - `artifact-engineering` -> [build-artifact-verifier](sub-skills/build-artifact-verifier/SKILL.md)
  - `spatial-perception` -> [build-spatial-dataset](sub-skills/build-spatial-dataset/SKILL.md)
- Verify dependencies and simulator prerequisites prior to environment instantiation.

### Step 2: Provision Physics Substrate and Scene Assets
- Instantiate continuous physics simulation engines (e.g. MuJoCo, PyBullet, Isaac Sim, Habitat).
- Load robot meshes (URDF/MJCF), collision geometry, object assets, and camera sensors.
- Lock random seeds and physics solver parameters (timestep, integrator type, friction coefficients).

### Step 3: Implement Observation/Action Interface and Step Hooks
- Expose Gym-standard interface (`reset`, `step`, `render`) with continuous control frequencies.
- Implement sensor rendering pipelines (RGB-D images, point clouds, joint encoders) with calibrated noise models.
- Validate action primitive bounds and enforce joint velocity/torque limits.

### Step 4: Construct Physical Grading Oracles and Metric Exporters
- Implement evaluator-instrumented predicates: contact forces, object containment, spatial proximity, and collision counts.
- Verify baseline control: confirm that stationary zero-action policies receive 0.0 reward and reference controllers pass target criteria.
- Package benchmark suite with reproducible configuration scripts and metadata logs.

## 4. Critical Invariants & Pitfalls
- **Continuous Physics Simulation**: Always use rigid-body physical simulators with collision meshes and friction rather than discrete coordinate mocks.
- **Deterministic Engine Resets**: Reset calls must fully re-initialize solver velocity vectors, contact point caches, and object poses.
- **Zero Stationary Credit**: Stationary zero-action policies must strictly receive 0.0 reward across all test rollouts.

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

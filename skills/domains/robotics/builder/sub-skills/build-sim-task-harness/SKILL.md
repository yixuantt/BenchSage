---
name: build-simulator-robot-task-harness
description: Builds a simulator-backed robotics episode suite from a designer contract, with reproducible task records, a narrow agent adapter, protected grading, and deterministic replay.
---

# Build a simulator-backed task harness

## 1. Scope & Contracts
### Input Context
- **Input Context**: Designer specifications, robot kinematics and meshes, scene configuration files, goal predicates, and Gym-style observation and action contracts.

### Output Artifacts
- **Output Artifacts**: Resettable episode adapter classes, physics-backed evaluation harnesses, deterministic trajectory recorders, and episode performance logs.

### Role Boundary
- **Role Boundary**: Implement and package physics simulation environments and episode adapters; do not alter task goals, partition splits, or metric definitions without designer coordination.

## 2. Construct Validity Criteria
### Target Capability
- **Target Capability**: The benchmark measures closed-loop robotic policy capabilities in manipulation, locomotion, and assembly across unseen object arrangements, novel scene templates, and initial state perturbations.

### Observable Evidence
- **Observable Evidence**: Deterministic episode resets with zero residual forces, successful reference policy rollouts meeting goal tolerances, zero credit on stationary baselines, and temporal persistence of target states.

### Construct Smells
- **Construct Smells**:
  - *Privileged Oracle Info Leakage*: Exposing target coordinates or optimal joint trajectories inside public observation dictionaries or step info payloads.
  - *Single-Substep Contact Glitches*: Crediting goal success upon instantaneous single-timestep contact without verifying multi-step temporal stability.
  - *Silent Action Clipping*: Silently modifying out-of-bounds agent actions without logging schema violations or debiting step budgets.
  - *Persistent Physics Simulator State*: Failing to clear contact caches, joint velocities, or dynamic object states across consecutive episode resets.

## 3. Operational Procedure
### Step 1: Freeze Configuration and Scene Asset Manifest
- Create versioned configuration manifests specifying simulator versions, mesh asset digests, task IDs, partition split keys, and reset seeds.
- Validate that all required 3D meshes, URDF/MJCF files, and textures exist with matching cryptographic digests.
- Enforce strict split separation, ensuring test scene meshes and layouts are not accessible during agent training or development.

### Step 2: Implement Thin Episode Adapter
- Encapsulate simulator interactions behind an explicit, narrow adapter interface:
  ```python
  class EpisodeAdapter:
      def reset_episode(self, task_id: str, seed: int) -> tuple[dict, dict]: ...
      def step_agent(self, action: object) -> tuple[dict, bool, bool, dict]: ...
      def privileged_snapshot(self) -> dict: ...
      def close(self) -> None: ...
  ```
- Project only declared public observation fields; validate tensor shapes, data types, and numerical bounds.
- Sanitize public `info` dictionaries to strip vendor debug attributes (e.g. `success`, `target_pos`, `reward`).

### Step 3: Implement Protected Grader and Telemetry Logging
- Execute physical goal evaluation exclusively on the evaluator side using trusted simulator ground-truth states.
- Require physical goal predicates (e.g. object containment, joint angle limits) to persist stably across multiple consecutive simulation steps (e.g. 10 steps) before declaring episode success.
- Log complete timestamped action sequences, joint velocities, contact forces, and termination classifications.

### Step 4: Run Offline Contract Checks and Reference Rollouts
- Run baseline verification: confirm that a stationary zero-action baseline policy achieves 0.0 reward across all episodes.
- Execute scripted oracle policies to verify that every admitted task instance is physically solvable within the step budget.
- Ground implementation in [worked task harness](references/worked-implementation.md).

## 4. Critical Invariants & Pitfalls
- **Temporal Persistence of Goal States**: Transient or single-substep contacts must never trigger premature success; physical goals must remain stable.
- **Privileged State Isolation**: Private target coordinates, optimal trajectories, and grader logic must remain strictly evaluator-side.
- **Deterministic Simulation Reset**: Resetting an episode with identical seeds must yield identical starting physical states and zero residual momentum.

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

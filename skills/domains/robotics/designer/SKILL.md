---
name: robotics-benchmark-designer
description: Turns a robotics research question into a task, interaction contract, split, grader, metrics, comparisons, and implementable builder handoff.
---

# Design robotics benchmarks

## 1. Scope & Contracts
### Input Context
- **Input Context**: Robotics research questions, target robot morphologies (manipulators, mobile bases, humanoids), simulation environments, and task specifications.

### Output Artifacts
- **Output Artifacts**: Complete benchmark design specifications, observation/action space contracts, split strategies, evaluation metrics, and builder handoffs.

### Role Boundary
- **Role Boundary**: Design evaluation tasks, kinematic contracts, and evaluation rubrics; do not implement simulation code or verification harnesses directly.

## 2. Construct Validity Criteria
### Target Capability
- **Target Capability**: Design benchmarks evaluating physical reasoning, closed-loop manipulation, navigation grounding, safety abstention, and multi-agent coordination under continuous physics constraints.

### Observable Evidence
- **Observable Evidence**: Measurable physical interaction trajectories, collision-free waypoint tracking, goal pose convergence within spatial tolerances, and explicit safety intervention counts.

### Construct Smells
- **Construct Smells**:
  - *Teleportation and Gridworld Mocks*: Discrete 2D grid worlds or point-to-point instantaneous teleportation without continuous physics, inertia, or collision geometry.
  - *Ungrounded Perception Shortcuts*: State-based oracle coordinates provided to agents when visual perception or noisy sensor reading is the claimed capability.
  - *Stationary Reward Accumulation*: Reward formulations that award positive scores to stationary or zero-action agent policies.
  - *Open-Loop Success Gaps*: Tasks solvable by blind replay of recorded motor commands without sensory feedback or closed-loop correction.

## 3. Operational Procedure
### Step 1: Research Question Formulation & Method Selection
- Select target method based on core behavior:
  - Resettable policy/control episodes: [closed-loop task suites](sub-skills/closed-loop-task-suites/SKILL.md)
  - Route finding, instruction grounding, memory: [navigation and grounding](sub-skills/navigation-grounding/SKILL.md)
  - Disturbance, hazard, or abstention: [safety and robustness](sub-skills/safety-robustness/SKILL.md)
  - Coordination or partner behavior: [multi-agent cooperation](sub-skills/multi-agent-cooperation/SKILL.md)
  - Submitted engineering artifacts under budgets: [artifact engineering](sub-skills/artifact-engineering/SKILL.md)
  - Static spatial perception: [spatial perception](sub-skills/spatial-perception/SKILL.md)
- Preserve method-specific evaluation units and report separate sub-scores rather than blending uncalibrated composite metrics.

### Step 2: Environment and Physics Contract Definition
- Specify continuous physical simulation substrates (e.g. MuJoCo, PyBullet, Isaac Sim).
- Formulate explicit observation spaces (RGB-D cameras, joint encoders, IMU) and action spaces (joint velocities, end-effector poses, torques).
- Define physical constraints including mass distribution, joint limits, contact friction, and collision geometry.

### Step 3: Split Strategy and Contamination Prevention
- Define train, dev, and test splits by scene geometry, object instances, or lighting conditions rather than random trajectory cuts.
- Ensure test environments feature unseen object meshes, dynamic obstacle trajectories, or novel physical properties.
- Guard against data leakage by isolating test scene configurations from training distributions.

### Step 4: Metric Formulation and Builder Handoff Generation
- Formulate primary task success metrics (Success Rate, Success weighted by Path Length, Mean Trajectory Error) and secondary safety metrics.
- Package design document for the [builder track](../builder/SKILL.md) containing contracts, evaluation predicates, and baseline specifications.
- Document provenance and external assets in accordance with [domain provenance](references/source-provenance.md).

## 4. Critical Invariants & Pitfalls
- **Continuous Physics Grounding**: Physical tasks must simulate realistic dynamics, inertia, and contact forces rather than kinematic teleportation.
- **Stationary Policy Control**: Always verify that a zero-action stationary baseline receives 0.0 reward across all evaluation episodes.
- **Sensor Calibration**: Realistic sensor noise, latency, and occlusion must be modeled to prevent agents from relying on perfect state coordinates.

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

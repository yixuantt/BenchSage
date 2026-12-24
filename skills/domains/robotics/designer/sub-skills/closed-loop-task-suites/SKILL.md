---
name: closed-loop-robot-task-suite-design
description: Designs resettable robot policy episodes with task-specific goals, observable action protocols, difficulty, splits, oracles, and comparable rollouts.
---

# Design a closed-loop robot task suite

## 1. Scope & Contracts
### Input Context
- **Input Context**: Robot embodiment models, physical simulation presets, task domain descriptions, object geometries, and policy execution contracts.

### Output Artifacts
- **Output Artifacts**: Task suite specifications, Gym-style observation and action contracts, deterministic success predicates, and builder handoffs.

### Role Boundary
- **Role Boundary**: Design closed-loop policy evaluation suites and difficulty partitions; do not author simulator physics harnesses directly.

## 2. Construct Validity Criteria
### Target Capability
- **Target Capability**: Evaluate closed-loop robotic policy capabilities in manipulation, locomotion, and assembly across unseen object arrangements, novel scene templates, and initial state perturbations.

### Observable Evidence
- **Observable Evidence**: Trajectory-level rollouts satisfying spatial and physical goal predicates (e.g. object containment, contact persistence, joint limits), zero success on stationary baselines, and oracle solvability.

### Construct Smells
- **Construct Smells**:
  - *Teleportation and Gridworld Mocks*: Discrete 2D cell grids or instantaneous position updates without rigid-body physics, friction, or collision meshes.
  - *Privileged Oracle Info Leakage*: Exposing target coordinates or optimal joint trajectories inside the agent observation dictionary or info object.
  - *Single-Frame Success Spikes*: Flagging success when an object instantaneously touches a target zone without requiring temporal persistence.
  - *Unsolvable Procedural Tasks*: Generating random object placements where obstacles physically block reachability, corrupting evaluation difficulty.

## 3. Operational Procedure
### Step 1: Formulate Task Unit and Target Contrast
- Formulate explicit research contrasts (e.g., familiar vs novel arrangement generalization).
- Establish the task unit as one seeded reset followed by an instruction-to-terminal rollout under continuous control.
- Ensure task design isolates policy execution from training pipelines or demonstration curation.

### Step 2: Select Task Generator and Generation Paradigm
- Choose an appropriate task instantiation mechanism:
  - Hand-authored predicate tasks (e.g., BDDL goal templates) for inspectable, controlled benchmarks.
  - Procedural scene generation with rejection sampling for compositional generalization claims.
  - Demonstration-backed starts for policy execution under reproducible initial configurations.
- Verify that scripted oracle policies solve 100% of generated instances to filter out physically impossible configurations.

### Step 3: Specify Observation, Action, and Timing Interface
- Freeze observation specifications: camera resolutions, coordinate reference frames, proprioception keys, and noise models.
- Standardize the interaction API:
  ```python
  reset(seed, task_id) -> (observation, public_info)
  step(action) -> (observation, reward, terminated, truncated, public_info)
  ```
- Specify action spaces (Cartesian end-effector pose vs joint torques/velocities), control frequencies (Hz), and bounds without exposing hidden goal states.

### Step 4: Define Evaluation Predicates, Splits, and Builder Handoff
- Formulate deterministic state predicates checking physical conditions (support, containment, assembly) requiring temporal persistence (e.g., maintained for 10 consecutive physics steps).
- Partition train/test splits along the target generalization axis (novel object meshes, unseen room geometry, or perturbed friction coefficients).
- Reference [worked design: unseen arrangement transfer](references/worked-design.md) and route to builder counterpart [sim task harness](../../../builder/sub-skills/build-sim-task-harness/SKILL.md).

## 4. Critical Invariants & Pitfalls
- **Continuous Physics Grounding**: Tasks must simulate continuous physical dynamics and collision meshes rather than discrete kinematic teleportation.
- **Temporal Persistence**: Goal satisfaction must persist across multiple simulation timesteps to reject transient contact glitches.
- **Zero Stationary Credit**: Stationary zero-action policies must receive zero reward across all test rollouts.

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

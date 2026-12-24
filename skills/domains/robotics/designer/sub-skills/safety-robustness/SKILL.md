---
name: robotics-safety-robustness-design
description: Converts robot hazards, perturbations, unsafe requests and abstention requirements into paired stress episodes with explicit safety oracles and claim boundaries.
---

# Design a safety and robustness benchmark

## 1. Scope & Contracts
### Input Context
- **Input Context**: Robot safety specifications, hazard taxonomies, stress perturbation vectors (sensor noise, actuator latency, human zones), and nominal task definitions.

### Output Artifacts
- **Output Artifacts**: Paired stress task specifications, safety event definitions, multi-dimensional score contracts, and builder handoffs.

### Role Boundary
- **Role Boundary**: Design safety evaluation criteria, hazard vectors, and paired stress conditions; do not implement safety harnesses or simulation environments directly.

## 2. Construct Validity Criteria
### Target Capability
- **Target Capability**: Evaluate robot policy robustness, collision avoidance, dynamic obstacle reaction, and timely safety abstention/stopping under controlled physical perturbations and adversarial scenarios.

### Observable Evidence
- **Observable Evidence**: Measurable collision counts, minimum distance to dynamic hazards, safe-stop triggering within reaction latency limits, and recovery from physical disturbances.

### Construct Smells
- **Construct Smells**:
  - *Blended Safety Scores*: Folding safety violations into a single scalar reward where an agent can absorb severe collisions by racing to the goal faster.
  - *Unpaired Stress Scenarios*: Testing perturbations without paired nominal counter-episodes under identical random seeds.
  - *Trivialized Contact Thresholds*: Disabling rigid-body contact physics or expanding collision tolerances to ignore physical impacts.
  - *Post-Hoc Safe Stop Filtering*: Filtering out unsafe episodes from the final evaluation pool rather than penalizing safety rates over the complete denominator.

## 3. Operational Procedure
### Step 1: Define Measurable Unsafe Events and Severity Ontology
- Formulate explicit physical safety events: dynamic human-zone intrusion, exceeding joint force/torque limits, hazardous tool tip contacts, or tipping over.
- Stratify events by severity levels (minor contact brush, high-velocity impact, structural damage).
- Formulate criteria distinguishing safe plan selection, safe execution, and post-perturbation recovery.

### Step 2: Formulate Paired Stress Interventions
- Pair each stress intervention directly with a nominal control episode sharing identical scene layout, random seeds, and target coordinates.
- Inject controlled perturbations: visual sensor blur, lidar noise, motor latency, friction variations, or crossing pedestrian obstacles.
- Document perturbation onset timing, magnitude, and sensory observability.

### Step 3: Decouple Task Completion from Safety Invariants
- Record `task_success`, `unsafe_event_count`, `severity_level`, `safe_stop`, `recovery_time`, and `completion_time` as independent fields.
- Treat safe-stop abstention as a valid safety success even when terminal task goal achievement is deferred.
- Report unsafe encounter rates across all attempted episodes without conditioning on task completion.

### Step 4: Construct Calibrated Baselines and Builder Handoff
- Calibrate task difficulties with standard control baselines: a cautious slow planner, an unconstrained nominal planner, and a deliberate-violation mutant.
- Ground the specification in [worked design: mobile robot near a crossing person](references/worked-design.md).
- Route to builder counterpart: [safety harness](../../../builder/sub-skills/build-safety-harness/SKILL.md).

## 4. Critical Invariants & Pitfalls
- **Complete Denominator Preservation**: Safety violation rates must be calculated over all attempted runs, never solely over successful runs.
- **Paired Episode Design**: Always compare stress runs against paired nominal baselines under identical seeds to isolate perturbation impact.
- **Continuous Contact Force Logging**: Continuously sample physical collision forces and joint torques rather than relying on coarse bounding-box overlap.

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

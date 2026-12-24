---
name: robotics-artifact-engineering-design
description: Designs robotics engineering benchmarks where agents submit code, models, perception systems, controllers or mechanical artifacts checked under budgets and hidden physics.
---

# Design an artifact-producing robotics benchmark

## 1. Scope & Contracts
### Input Context
- **Input Context**: Robotics engineering task descriptions, controller or model specifications, physical constraints, and simulation platforms.

### Output Artifacts
- **Output Artifacts**: Artifact schema contracts, public development environments, hidden evaluation suites, budget specifications, and builder handoffs.

### Role Boundary
- **Role Boundary**: Design artifact delivery contracts, development affordances, and evaluation criteria; do not build physical simulators or implement verifier code directly.

## 2. Construct Validity Criteria
### Target Capability
- **Target Capability**: Evaluate agent capability in authoring, optimizing, or debugging robotics software and mechanical artifacts (controllers, URDF/MJCF models, estimators) under strict computational budgets and hidden physics tests.

### Observable Evidence
- **Observable Evidence**: Deterministic compilation and loading of submitted artifacts, stable execution under held-out physical dynamics and payloads, and evaluator-instrumented metric capture.

### Construct Smells
- **Construct Smells**:
  - *Self-Reported Performance Logging*: Grading artifacts based on agent-generated summary CSVs or plots rather than independent simulator instrumentation.
  - *Leaked Evaluation Dynamics*: Exposing held-out evaluation payloads, friction coefficients, or perturbance seeds in public development workspaces.
  - *Unbounded Development Resources*: Omitting CPU, GPU, or simulation step budgets during candidate development phases.
  - *Overfitting to Nominal Parameters*: Evaluating controllers only on nominal conditions without testing sensitivity to payload or mass variations.

## 3. Operational Procedure
### Step 1: Define Artifact Schema and Development Affordance
- Specify the exact deliverable format (controller Python class, ROS 2 node, MJCF XML model, or model checkpoint) along with strict API entrypoints.
- Parameterize available development affordances (bare low-level API vs helper kinematics/grasp libraries) as explicit experimental condition levels.
- Ensure reference solutions and evaluation grading scripts remain strictly excluded from the agent development workspace.

### Step 2: Formulate Hidden Evaluation Matrix
- Formulate held-out evaluation scenarios introducing variations in physical parameters (contact friction, payload mass, motor latency, sensor noise).
- Keep evaluation deterministic within declared seed sets and log all physics simulator revisions.
- Separate development feedback from private verification tests to prevent threshold gaming.

### Step 3: Specify Computational and Interaction Budgets
- Enforce strict resource budgets covering wall-clock duration, GPU compute minutes, simulator environment steps, tool calls, and memory limits.
- Define explicit budget-exhaustion semantics, detailing whether partial credit is awarded or execution terminates immediately.

### Step 4: Package Builder Handoff and Acceptance Rules
- Ground the design in [worked design: robust mobile-base controller](references/worked-design.md) to define concrete artifact specifications.
- Route to builder counterpart: [artifact verifier](../../../builder/sub-skills/build-artifact-verifier/SKILL.md).
- Document source provenance and repository citations following [domain provenance](../../references/source-provenance.md).

## 4. Critical Invariants & Pitfalls
- **Evaluator-Instrumented Metrics**: Never trust agent-emitted success flags or trajectory logs; all metrics must be logged directly by evaluator-owned simulation harnesses.
- **Hidden Evaluation Isolation**: Held-out physical test variations must be completely inaccessible to candidate code during development.
- **Continuous Physics Grounding**: Physical artifacts must be evaluated within continuous physics engines with collision geometry, mass inertia, and joint limits.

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

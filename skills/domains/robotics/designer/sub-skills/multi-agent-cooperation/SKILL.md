---
name: multi-agent-robot-cooperation-design
description: Designs cooperative robotics tasks with explicit agent roles, communication, partner variation, synchronized episodes, and joint versus individual scores.
---

# Design a multi-agent cooperation benchmark

## 1. Scope & Contracts
### Input Context
- **Input Context**: Multi-robot team specifications, agent embodiment profiles, communication channel properties, and collaborative manipulation or transport tasks.

### Output Artifacts
- **Output Artifacts**: Multi-agent interaction protocols, synchronized step APIs, dependency proofs, partner evaluation splits, and builder handoffs.

### Role Boundary
- **Role Boundary**: Design multi-agent task structures, role allocations, and collaborative metrics; do not implement multi-robot simulation harnesses directly.

## 2. Construct Validity Criteria
### Target Capability
- **Target Capability**: Evaluate multi-agent robotic coordination, decentralized role assignment, bounded message passing, and complementary physical actions under continuous kinematics.

### Observable Evidence
- **Observable Evidence**: Measurable collaborative trajectory completion requiring joint contributions, score drops when communication or partners are ablated, and zero deadlock occurrence.

### Construct Smells
- **Construct Smells**:
  - *Decorative Secondary Agents*: Designing tasks where a single primary robot can achieve full task success while partner robots remain passive.
  - *Infinite Communication Bandwidth*: Allowing unlimited, instantaneous broadcast of full simulator state across agents without modeling channel bounds or latency.
  - *Sole Aggregate Team Rewards*: Reporting single composite team rewards that mask severe work imbalance or passenger behavior by one agent.
  - *Synchronous Teleportation Coordination*: Allowing coordination via teleportation or instantaneous position adjustments without collision checks between robots.

## 3. Operational Procedure
### Step 1: Define Joint Capability and Role Complementarity
- Establish specific joint capabilities requiring distributed sensing or dual-arm/multi-robot physical forces.
- Formulate explicit physical or information dependencies ensuring neither robot can complete the task independently.
- Include negative control baselines (single agent alone, ablated communication channel) to prove collaborative necessity.

### Step 2: Specify Synchronized Interaction and Communication APIs
- Standardize multi-agent Gym-like APIs:
  ```python
  reset(seed, task_id) -> {agent_id: observation}
  step({agent_id: action}) -> ({agent_id: observation}, {agent_id: reward}, terminated, truncated, info)
  ```
- Specify communication channel physics: packet message schemas, bandwidth caps, transmission latency, and packet drop rates.
- Enforce rigid-body collision meshes between cooperative robots to prevent physical inter-penetration.

### Step 3: Partition Partner Population and Evaluation Splits
- Define standard partner populations (scripted partners, heuristic controllers, learned policy checkpoints).
- Formulate cross-play evaluation matrices testing submitted policies against held-out partner policies.
- Separate partner policy seeds from physical layout configurations to avoid confounding coordination with spatial overfitting.

### Step 4: Construct Multi-Level Grading and Builder Handoff
- Formulate dual-tier evaluation metrics: team-level completion rate and task time alongside agent-level workload distribution and collision counts.
- Reference [worked design: carrier and scout](references/worked-design.md) for concrete collaborative contract templates.
- Route to builder counterpart: [multi-agent harness](../../../builder/sub-skills/build-multi-agent-harness/SKILL.md).

## 4. Critical Invariants & Pitfalls
- **Mandatory Agent Dependency**: If an ablated single-robot baseline can solve the objective, the task construct fails the collaboration requirement.
- **Physical Collision Modeling**: Inter-robot collisions must be continuously computed and registered as safety violations.
- **Continuous Physics Grounding**: Multi-robot interactions must resolve contact forces, payload inertia, and friction rather than kinematic attachments.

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

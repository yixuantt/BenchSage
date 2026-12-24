---
name: build-multi-agent-robotics-harness
description: Implements synchronized team episodes with per-agent observations, bounded communication, partner cross-play and team/role-aware scoring.
---

# Build a multi-agent robotics harness

## 1. Scope & Contracts
### Input Context
- **Input Context**: Designer specifications, multi-agent team roles, synchronized episode requirements, communication bandwidth constraints, and partner zoo manifests.

### Output Artifacts
- **Output Artifacts**: Multi-agent simulation environments, synchronized step adapters, message router engines, cross-play evaluation matrices, and team score logs.

### Role Boundary
- **Role Boundary**: Implement and package multi-agent simulation harnesses and partner cross-play engines; do not alter collaborative task definitions or metric formulas without designer alignment.

## 2. Construct Validity Criteria
### Target Capability
- **Target Capability**: The benchmark measures multi-agent robotic coordination, decentralized role assignment, bounded message passing, and complementary physical actions under continuous kinematics.

### Observable Evidence
- **Observable Evidence**: Deterministic synchronized simulator stepping across all agents, message payload truncation on bandwidth limit, cross-play performance variance across partner zoos, and zero inter-agent state leakage.

### Construct Smells
- **Construct Smells**:
  - *Out-of-Band State Broadcasting*: Passing full global environment states between agents behind the scenes instead of routing messages through bounded network channels.
  - *Desynchronized Physics Stepping*: Stepping individual robot agents at differing simulation clock frequencies without maintaining lockstep physics integration.
  - *Single Fixed Partner Memorization*: Evaluating team coordination exclusively with one fixed scripted teammate, masking lack of general coordination skills.
  - *Swallowing Agent Crashes*: Silently rebooting crashed partner agents mid-episode instead of recording declared team terminations.

## 3. Operational Procedure
### Step 1: Ingest Team Specification and Agent Profiles
- Register each team member with tuple: `(agent_id, role, embodiment, observation_profile, action_profile, partner_id)`.
- Separate individual agent observation channels, ensuring private sensor observations remain strictly partitioned across team members.
- Protect overall team goals and evaluation metrics evaluator-side.

### Step 2: Implement Synchronized Simulation Lifecycle
- Implement atomic multi-agent reset: initialize all robots, sensors, and objects from a single master episode seed.
- Enforce lockstep physics progression: verify that all active agents submit action commands for tick $T$ before stepping the physics engine to $T+1$.
- Handle agent exceptions and timeouts as declared team failure conditions rather than silently reviving failed agents.

### Step 3: Instantiate Bounded Communication Channel Router
- Route inter-agent messages through an explicit channel router enforcing schema constraints, byte size limits, packet latency, and drop rates.
- Maintain an immutable communications ledger capturing timestamps, sender IDs, recipient IDs, message lengths, and payload digests.
- Guarantee that agents cannot communicate out-of-band or inspect peer internal states.

### Step 4: Run Cross-Play Matrix Evaluation and Score Reporting
- Execute candidate policies across pre-compiled partner zoo populations under paired random seeds.
- Compute team-level goal achievement, individual task contributions, collision counts, and communication overhead.
- Export full cross-play evaluation matrices along with statistical confidence intervals.
- Ground implementation in [worked harness](references/worked-implementation.md).

## 4. Critical Invariants & Pitfalls
- **Synchronized Physics Stepping**: All agents must be evaluated at identical physics simulation frequencies; partial updates or desynchronized stepping invalidate dynamics.
- **Bounded Communication Routing**: Enforce message size and bandwidth ceilings to prevent agents from transmitting full state vectors.
- **Partner Zoo Generalization**: Report performance across multiple distinct partner policies to prevent gaming fixed teammate quirks.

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

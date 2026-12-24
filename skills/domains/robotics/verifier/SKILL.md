---
name: robotics-benchmark-verifier
description: Verify robotics benchmark packages using task-specific execution, counterexamples and reset evidence; route by the declared task mechanism.
---

# Verify robotics packages

- **References**: [source-evidence](references/source-evidence.md).

## 1. Scope & Contracts
### Input Context
- **Input Context**: Built robotics benchmark packages, simulator environments, reference solutions, and verification oracles.

### Output Artifacts
- **Output Artifacts**: Comprehensive verification reports, admission decisions, gate test logs, and discrepancy analyses.

### Role Boundary
- **Role Boundary**: Execute independent verification and admission gating on built robotics task packages; do not alter task packages or create reference solutions directly.

## 2. Construct Validity Criteria
### Target Capability
- **Target Capability**: The benchmark measures physical reasoning, closed-loop manipulation, navigation grounding, safety abstention, and multi-agent coordination under continuous physics constraints.

### Observable Evidence
- **Observable Evidence**: Full execution logs confirming reference pass, zero reward on stationary nop, boundary mutant rejection, clean physics reset without residual forces, and zero target leakage.

### Construct Smells
- **Construct Smells**:
  - *Precomputed Reference Trajectories*: Claiming gold verification by inspecting pre-recorded trajectory files rather than executing the reference policy live in the simulator.
  - *Stationary Policy Pass Anomaly*: Awarding non-zero credit to a stationary agent that takes no actions.
  - *Unsettled Initial Physics States*: Commencing episode rollouts before initial objects have settled to zero velocity, causing physics instability.
  - *Leaking Ground-Truth Centroids*: Exposing target coordinates or object bounding centroids in debug tool metadata or observation streams.

## 3. Operational Procedure
### Step 1: Package Routing and Contract Audit
- Inspect task package declarations against contract requirements.
- Route verification to domain sub-skills according to the declared task mechanism:
  - Closed-loop physical success: [verify-closed-loop-task-suites](sub-skills/verify-closed-loop-task-suites/SKILL.md)
  - Navigation stopping and path metrics: [verify-navigation-grounding](sub-skills/verify-navigation-grounding/SKILL.md)
  - Geometry-backed open-loop labels: [verify-spatial-perception](sub-skills/verify-spatial-perception/SKILL.md)
  - Robot and controller artifact rollouts: [verify-artifact-engineering](sub-skills/verify-artifact-engineering/SKILL.md)
  - Safety event and task success: [verify-safety-robustness](sub-skills/verify-safety-robustness/SKILL.md)
  - Joint robot roles and synchronized outcomes: [verify-multi-agent-cooperation](sub-skills/verify-multi-agent-cooperation/SKILL.md)
- Incorporate shared oracle checks: [state-check](../../../verifier/references/oracles/state-check-oracle.md) and [execution-metric](../../../verifier/references/oracles/execution-metric-oracle.md).

### Step 2: Reference and Baseline Verification (Gold and Nop Gates)
- Replay reference policies end-to-end through the bounded action interface; verify that final simulator state independently satisfies goal predicates.
- Execute stationary no-motion controls (nop) through the identical step/stop interface; confirm that unchanged initial scenes score strictly 0.0 reward.

### Step 3: Boundary and Robustness Mutation Testing
- Execute boundary edge cases: object placements meeting frame count but missing margin predicates, waypoints reached while tipping past stability thresholds, and NaN action commands.
- Verify that invalid commands and boundary failures terminate with appropriate failure classifications (`invalid_submission`, `agent_failure`) rather than unhandled exceptions.

### Step 4: Reset Determinism and Environment Isolation Auditing
- Reset scene, robot controllers, RNG seeds, and task components twice; verify settled initial physics before rollout.
- In multi-agent tasks, confirm that both agents' controllers, message queues, and shared environments reset cleanly without stale messages.
- Audit candidate observation logs and tool responses to verify that private target centroids and grader states are completely inaccessible.

## 4. Critical Invariants & Pitfalls
- **End-to-End Reference Replay**: Always execute the reference policy live in the simulation harness; never rely on static precomputed trajectory logs.
- **Stationary Nop Zero Baseline**: A stationary policy executing zero actions must receive 0.0 reward across all test rollouts.
- **Settled Object Initial Physics**: Ensure physical objects in the simulation have settled to zero velocity before starting the evaluation clock.
- **Harness Error Attribution**: Simulator crashes, launcher faults, timeouts, and infrastructure failures must produce `harness_error` and no reward, never reward 0.0; reward 0.0 is reserved for genuine agent failure demonstrated through the public action interface.

## 5. Decision Heuristics & Trade-offs
| Audit Scope | Best Suited For | Strengths | Trade-offs & Limitations |
| --- | --- | --- | --- |
| **Live Reference Rollout Audit** | Gold and nop gates of closed-loop suites | Exercises the production action interface end-to-end | Expensive per trial; simulator nondeterminism demands repeated runs |
| **Boundary Mutant Probing** | Adequacy of spatial margins and temporal predicates | Directly falsifies acceptance of near-miss solutions | Coverage limited to the declared mutant classes |
| **Reset and Isolation Inspection** | Determinism and leakage gates | Cheap digest comparison over double reset/rebuild cycles | Cannot detect slow within-episode state drift |

## 6. Self-Verification Checklist
- [ ] Physics simulation environment initializes deterministically with zero residual forces.
- [ ] Reference trajectory reaches goal pose within spatial tolerance without collisions.
- [ ] Open-loop / uncalibrated command sequence triggers collision or fails goal gate.
- [ ] Zero-action stationary agent scores 0.0 reward.
- [ ] Physics engine processes and sensor rendering loops reset cleanly between trials.

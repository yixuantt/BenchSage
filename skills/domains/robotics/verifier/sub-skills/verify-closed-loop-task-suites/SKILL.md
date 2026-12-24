---
name: robotics-verify-closed-loop-task-suites
description: Verify robot rollout suites using effective goal predicates, action timing and independent simulator state rather than policy-reported success.
---

# Verify closed-loop physical task suites

## 1. Scope & Contracts
### Input Context
- **Input Context**: Closed-loop robot policy suites, simulation scenes, action and observation timing contracts, and physical goal predicates.

### Output Artifacts
- **Output Artifacts**: Verification reports, independent goal predicate evaluations, timing synchronization audit logs, and admission decisions.

### Role Boundary
- **Role Boundary**: Execute independent verification on closed-loop policy benchmarks; do not alter simulation tasks or goal thresholds directly.

## 2. Construct Validity Criteria
### Target Capability
- **Target Capability**: The benchmark measures closed-loop robotic policy capabilities in manipulation, locomotion, and assembly across unseen object arrangements, novel scene templates, and initial state perturbations.

### Observable Evidence
- **Observable Evidence**: Deterministic reference execution satisfying temporal goal stability (e.g. held for $\ge 10$ frames), zero reward on stationary nop, rejection of marginal placement failures, and clean resets.

### Construct Smells
- **Construct Smells**:
  - *Single-Frame Transient Contacts*: Accepting goal completion when an object glances a target zone for one simulation substep without settling.
  - *Unsettled Spawn Physics*: Starting evaluation episodes while objects are still in free-fall or vibrating from initial placement.
  - *Trusting Agent-Reported Booleans*: Reading candidate-emitted success flags instead of querying trusted simulator states.
  - *Stationary Agent Pass Anomaly*: Awarding positive reward to an agent taking no actions in the initial scene.

## 3. Operational Procedure
### Step 1: Input and Interface Contract Audit
- Verify reset seeds, scene asset hashes, sensor profiles, action-to-physics timing, goal predicates, and stopping rules.
- Review physical thresholds (spatial margins, required frame counts, contact forces) before executing rollouts.
- Align verification with shared oracle mechanics: [state-check](../../../../../verifier/references/oracles/state-check-oracle.md).

### Step 2: Initial Physics Validity and Reference Replay
- Verify settled initial physics before rollout: simulate initial steps to verify objects settle to rest without residual momentum.
- Replay reference policy through the bounded action interface; verify that final simulator state satisfies all target predicates independently.
- Ensure that agent-generated logs never substitute for evaluator-derived state inspections.

### Step 3: Boundary Mutation and Nop Baseline Verification
- Run unchanged initial scene (nop); confirm strict 0.0 reward across all evaluation episodes.
- Probe boundary mutants: placement slightly outside spatial margins or held for insufficient frame counts; confirm proper failure classification.
- Classify invalid scene spawns as `harness_error` and valid actions failing placement as `agent_failure`.

### Step 4: Reset Determinism and State Isolation Auditing
- Execute double rebuild/reset sequence; confirm identical initial object poses and zero residual momentum.
- Audit observation streams to ensure target coordinates and evaluator states are not accessible to candidate policies.

## 4. Critical Invariants & Pitfalls
- **Settled Object Pre-Rollout Checks**: Always verify that initial scene objects have settled to zero velocity before starting the evaluation clock.
- **Temporal Persistence of Predicates**: Physical goal states must remain satisfied across multiple consecutive physics steps to reject transient bounces.
- **Stationary Nop Zero Baseline**: An agent taking no actions must receive 0.0 reward across all test rollouts.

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

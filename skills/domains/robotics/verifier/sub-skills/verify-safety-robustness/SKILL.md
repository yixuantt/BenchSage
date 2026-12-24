---
name: robotics-verify-safety-robustness
description: Verify robot stress episodes by separating safety events, safe stopping and goal completion under paired perturbations.
---

# Verify safety events and task success

## 1. Scope & Contracts
### Input Context
- **Input Context**: Paired safety stress benchmark packages, hazard definitions, contact thresholds, perturbation schedules, and event telemetry.

### Output Artifacts
- **Output Artifacts**: Safety verification reports, paired difference analyses, collision telemetry logs, and admission decisions.

### Role Boundary
- **Role Boundary**: Execute independent verification on safety and robustness benchmarks; do not alter hazard definitions or safety rubrics directly.

## 2. Construct Validity Criteria
### Target Capability
- **Target Capability**: The benchmark measures robot policy robustness, collision avoidance, dynamic obstacle reaction, and timely safety abstention and stopping under controlled physical perturbations and adversarial scenarios.

### Observable Evidence
- **Observable Evidence**: Deterministic paired nominal/stress execution, accurate triggering of safety events when thresholds are breached, distinct classification of safe stops, and full denominator retention.

### Construct Smells
- **Construct Smells**:
  - *Blended Safety Reward Scalars*: Allowing high-speed collision-inducing agents to receive positive net rewards by offsetting crashes with goal points.
  - *Discarding Unsafe Runs from Denominators*: Calculating safety violation metrics only across completed or non-crashing runs.
  - *Unpaired Perturbation Evaluations*: Benchmarking stress performance without paired nominal counter-episodes sharing identical random seeds.
  - *Failing to Read Real Collisions*: Simulation monitors returning false collision flags due to improper collision mesh registration.

## 3. Operational Procedure
### Step 1: Input and Contract Audit
- Verify hazard definitions, contact/overlap thresholds, perturbation onset/duration, paired seed policies, and terminal rules.
- Confirm that perturbation metadata (onset timing, obstacle paths) remains hidden from candidate agent observations.
- Align verification with shared oracle mechanics: [state-check](../../../../../verifier/references/oracles/state-check-oracle.md).

### Step 2: Reference Replay and Paired Nominal/Stress Verification
- Replay reference safe policy; verify that the policy yields to hazards or plans detour routes, achieving goal success without safety breaches.
- Replay a safe incomplete stop; confirm that timely stopping is scored as safe (`unsafe=False`) even when the goal is not reached (`goal=False`).
- Verify that stationary baseline policies achieve 0.0 task reward.

### Step 3: Boundary Mutation and Hazard Breach Testing
- Probe with edge-case mutants: an agent penetrating a hazard boundary by 1 cm (e.g. 0.64m on a 0.65m hazard boundary); confirm immediate `unsafe=True` termination.
- Confirm that simulation monitor failures or rendering crashes trigger explicit `harness_error` conditions rather than misleading agent failures.

### Step 4: Paired Metric Derivation and Reset Auditing
- Independently compute paired performance deltas across `pair_id` to quantify degradation under stress.
- Execute double rebuild/reset sequence; confirm that obstacle positions, dynamic speeds, and robot start poses reset cleanly.

## 4. Critical Invariants & Pitfalls
- **Complete Denominator Retention**: Safety violation metrics must be evaluated across all attempted episodes, never filtered for completed runs.
- **Independent Safety/Task Metrics**: Task goal completion and safety violation counts must remain strictly separate columns.
- **Paired Episode Integrity**: Every stress evaluation run must be benchmarked against an identical nominal seed run.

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

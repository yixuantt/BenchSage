---
name: robotics-verify-navigation-grounding
description: Verify navigation datasets and rollouts for grounded routes, stopping predicates and source-specific distance/orientation metrics.
---

# Navigation stopping and path metrics

## 1. Scope & Contracts
### Input Context
- **Input Context**: Navigation datasets, instruction alignments, shortest-path references, pose telemetry, and goal stopping predicates.

### Output Artifacts
- **Output Artifacts**: Verification reports, independent SPL recalculations, stop pose verification logs, and admission decisions.

### Role Boundary
- **Role Boundary**: Execute independent verification on navigation benchmarks; do not alter route definitions or goal metrics directly.

## 2. Construct Validity Criteria
### Target Capability
- **Target Capability**: The benchmark measures embodied multi-modal instruction following, topological and metric route planning, landmark grounding, and explicit stopping decisions under continuous sensor observations.

### Observable Evidence
- **Observable Evidence**: Deterministic reference trajectory reaching target with high SPL, zero reward on stationary nop, failure on premature stop or out-of-bounds pose, and clean resets.

### Construct Smells
- **Construct Smells**:
  - *Accepting Premature Stops as Success*: Crediting agents when calling `STOP` beyond the goal tolerance radius ($d > 1.0\text{ m}$).
  - *Euclidean Distance Shortcuts in SPL*: Calculating shortest path using straight-line Euclidean distance through obstacles instead of navmesh geodesics.
  - *Silent Drop of Incomplete Trajectory Logs*: Discarding crashed or timeout episodes from SPL denominators.
  - *Leaking Hidden Target Locations in Context*: Exposing target coordinates or optimal landmark IDs in prompt contexts.

## 3. Operational Procedure
### Step 1: Input Route and Contract Verification
- Verify instruction-to-route alignments, coordinate reference frames, stop predicates, shortest-path references, and executed path distance logs.
- Verify that agent observation contexts omit private target coordinates or gold answer references.
- Align verification with shared oracle mechanics: [execution-metric](../../../../../verifier/references/oracles/execution-metric-oracle.md).

### Step 2: Reference Replay and Baseline Control (Gold and Nop Gates)
- Replay reference navigation trajectory through the production step/stop interface; verify that final pose is within threshold distance and yields high SPL.
- Execute stationary no-motion control (nop); verify that an unchanged start position receives 0.0 reward across all metrics.

### Step 3: Boundary Mutation and Premature Stop Testing
- Probe with edge-case mutants: an agent issuing `STOP` slightly short of goal tolerance (must fail success), or reaching goal vicinity without issuing `STOP` before timeout (must fail completion).
- Test degenerate zero-distance paths, aborted runs, and invalid actions; confirm that all attempted episodes remain in final score denominators.

### Step 4: Independent SPL Recomputation and Reset Verification
- Independently recompute Success and SPL ($\text{Success} \cdot \frac{L^*}{\max(L, L^*)}$) directly from raw recorded coordinate traces.
- Execute double rebuild/reset sequence; verify that start poses, camera orientations, and physics parameters reset cleanly.

## 4. Critical Invariants & Pitfalls
- **Geodesic Shortest Path Integrity**: Ensure shortest path lengths ($L^*$) are computed along navigability meshes rather than straight-line Euclidean shortcuts.
- **Explicit Stop Requirement**: Calling `STOP` outside threshold distance or exhausting step limits without `STOP` must fail terminal evaluation.
- **Complete Denominator Preservation**: SPL and success rates must be computed across all attempted trials.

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

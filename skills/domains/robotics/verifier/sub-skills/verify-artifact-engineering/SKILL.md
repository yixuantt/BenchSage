---
name: robotics-verify-artifact-engineering
description: Verify submitted robot/controller artifacts through trusted staging, analytic gates and hidden physical rollouts.
---

# Verify robot and controller artifact rollouts

## 1. Scope & Contracts
### Input Context
- **Input Context**: Submitted robotics code artifacts (controllers, URDF/MJCF models), canonical asset libraries, evaluation seeds, and physics verification harnesses.

### Output Artifacts
- **Output Artifacts**: Verification reports, static API audit logs, physical stability rollout traces, and admission decisions.

### Role Boundary
- **Role Boundary**: Execute independent verification on submitted robotics engineering artifacts; do not modify artifact code or alter physical constraints directly.

## 2. Construct Validity Criteria
### Target Capability
- **Target Capability**: The benchmark measures authoring, optimizing, and debugging robotics software and mechanical artifacts (controllers, URDF/MJCF models, estimators) under strict computational budgets and hidden physics tests.

### Observable Evidence
- **Observable Evidence**: Deterministic compilation and import without exceptions, physical tracking within tolerances across held-out seeds, rejection of tipping or unstable controllers, and zero influence from submitted reward files.

### Construct Smells
- **Construct Smells**:
  - *Accepting Submitted Reward Files*: Reading agent-provided `reward.json` or self-reported performance CSVs instead of evaluating physical simulation states.
  - *Symlink Mount Escapes*: Following symbolic links in candidate submissions that point outside the sandbox to access host or grader files.
  - *Ignoring Physical Stability Invariants*: Passing controllers that track trajectory waypoints while tipping over or exceeding dynamic tilt thresholds.
  - *Monkeypatching Simulator State*: Allowing candidate artifacts to overwrite internal simulator attributes or physics friction parameters at runtime.

## 3. Operational Procedure
### Step 1: Staging and Static Contract Verification
- Stage allowed artifact files strictly without following symlinks; enforce file size and type bounds.
- Overlay canonical meshes and component descriptions over submitted assets to prevent collision model tampering.
- Parse and import candidate modules in isolated workers; classify syntax errors and non-finite actions as invalid submissions.

### Step 2: Reference Implementation and Baseline Verification
- Execute a genuine task reference implementation through the identical artifact staging and rollout path.
- Verify that the reference passes all analytic gates and achieves expected rewards under held-out physical parameters.
- Verify baseline control: confirm that an empty or missing artifact scores 0.0 reward.

### Step 3: Boundary Mutation and Anti-Cheating Testing
- Probe with edge-case test vectors: NaN actions (must terminate as `invalid_submission`), controllers tracking waypoints while exceeding tilt limits (must fail upright stability predicate), and hanging loops (must time out).
- Run anti-monkeypatching audits: confirm that candidate code cannot mutate evaluator variables, override simulator reward functions, or write to protected grader directories.

### Step 4: Environment Reset and Isolation Auditing
- Execute double rebuild/reset sequence; verify that internal simulator state caches and dynamic objects reset cleanly across runs.
- Verify that evaluator-side telemetry is logged exclusively to harness-owned destinations (`/logs/verifier/reward.json`).
- Align verification with shared oracle mechanics: [execution-metric](../../../../../verifier/references/oracles/execution-metric-oracle.md).

## 4. Critical Invariants & Pitfalls
- **Evaluator-Instrumented Physics Scoring**: Never trust agent-emitted reward files; all metrics must originate from private simulator instrumentation.
- **Canonical Mesh Overlays**: Always overwrite submitted CAD/mesh files with canonical geometry to prevent collision penetration tricks.
- **Tilt and Tipping Stability Gating**: Controllers that reach goals while tipping past stability thresholds must fail stability gates.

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

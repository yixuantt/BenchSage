---
name: scientific-computing-benchmark-verifier
description: Verify scientific computing task packages by routing declared mechanisms to production-path probes and identifying invalid references, leakage, scoring errors and reset gaps.
---

# Verify scientific computing task packages

## 1. Scope & Contracts
### Input Context
- **Input Context**: Built scientific computing benchmark packages, test suites, reference solutions, and verification oracles.

### Output Artifacts
- **Output Artifacts**: Comprehensive verification reports, admission decisions, gate test logs, and discrepancy analyses.

### Role Boundary
- **Role Boundary**: Execute independent verification and admission gating on built task packages; do not alter task packages or create reference solutions directly.

## 2. Construct Validity Criteria
### Target Capability
- **Target Capability**: Evaluate mathematical reasoning, numerical algorithm implementation, floating-point stability management, simulation convergence, and scientific data pipeline construction.

### Observable Evidence
- **Observable Evidence**: Full execution logs confirming reference pass, zero or calibrated control failure on nop, boundary mutant rejection, deterministic reset state invariance, and zero gold leakage.

### Construct Smells
- **Construct Smells**:
  - *Precomputed Golden Lookups*: Asserting verification success by checking pre-calculated table values rather than executing the end-to-end reference solver.
  - *Flaky Floating-Point Assertions*: Testing solvers with uncalibrated absolute thresholds that fail across CPU or BLAS implementations.
  - *Zero-Action Pass Anomaly*: Baseline or empty nop submissions receiving non-zero credit on terminal objectives.
  - *Persistent State Contamination*: Incomplete cleanup between test runs allowing state or cache leakage between solver executions.

## 3. Operational Procedure
### Step 1: Package Routing and Contract Audit
- Inspect task package declarations against contract requirements.
- Route verification to domain sub-skills according to the task mechanism:
  - Held-out optimization and competitions: [protected experiments](sub-skills/verify-protected-experiments/SKILL.md)
  - Executable claim reproduction and formal proof: [research reproduction](sub-skills/verify-research-reproduction/SKILL.md)
  - Statistics, tables and data-quality answers: [data discovery](sub-skills/verify-data-discovery/SKILL.md)
  - Measurement, simulator, and desktop action loops: [interactive science](sub-skills/verify-interactive-science/SKILL.md)
  - Multi-stage intervention and evidence-grounded research: [open ended research](sub-skills/verify-open-ended-research/SKILL.md)
- Incorporate shared oracle checks: [execution-metric](../../../verifier/references/oracles/execution-metric-oracle.md), [exact-test](../../../verifier/references/oracles/exact-test-oracle.md), [state-check](../../../verifier/references/oracles/state-check-oracle.md), [llm-judge](../../../verifier/references/oracles/llm-judge-oracle.md), [hybrid](../../../verifier/references/oracles/hybrid-oracle.md).

### Step 2: Reference and Baseline Verification (Gold and Nop Gates)
- Execute the reference implementation end-to-end through the production collector and parser under declared compute budgets.
- Run baseline controls (empty submission or weak starter) through the production evaluation path; verify that unassisted zero-action scripts receive zero reward.
- Distinguish legitimate weak starters from true empty nops, ensuring baselines reflect unassisted performance without arbitrary score truncation.

### Step 3: Boundary and Robustness Mutation Testing
- Probe edge cases and perturbations: truncated rows, parameter estimates just outside tolerance boundaries, missing required keys, and ungrounded qualitative claims.
- Verify that grading harnesses reject invalid or out-of-bounds submissions gracefully with distinct failure classifications (`invalid_submission`) rather than unhandled exceptions.

### Step 4: Reset Determinism and Environment Isolation Auditing
- Execute double rebuild/reset sequence and compare cryptographic digests across public and private assets.
- Verify that lingering worker processes, temporary files, notebook checkpoints, and judge caches are fully cleared.
- Audit container and process boundaries to guarantee candidate agents have zero read access to private test splits or gold evaluation references.

### Step 5: Construct Validity Audit
- Re-run the designer's construct checks against the built package: confirm tasks demand genuine numerical depth (conditioning, tolerances, convergence criteria) rather than trivial arithmetic, that floating-point checks use explicit `rtol`/`atol` bounds, and that stochastic components are seed-pinned; record pass/fail per check.

## 4. Critical Invariants & Pitfalls
- **End-to-End Reference Execution**: Never admit a task based on static golden file inspection; the reference solver must run and converge within the declared time budget.
- **Nop Baseline Calibration**: An empty submission must strictly fail terminal objectives with zero score.
- **Reset Invariance**: Multiple consecutive runs must execute without state leakage or resource starvation.
- **Harness Error Attribution**: Infrastructure failures (solver runtime crashes, container OOM kills, dataset mount errors, grader exceptions, timeouts in the execution harness itself) must be recorded as `harness_error` with no reward; reward 0.0 is reserved for genuine agent failure demonstrated through the public task interface.

## 5. Decision Heuristics & Trade-offs
| Audit Scope Decision | Verify Statically | Verify by Execution | Trade-offs & Limitations |
| --- | --- | --- | --- |
| **Depth vs Coverage** | Tolerance declarations, seed pinning, package metadata | Full gate battery on sampled episodes per sub-skill | Deep single-task audits catch conditioning and reset bugs; sampling catches cross-task defects |
| **Isolated Gate Reruns vs End-to-End** | — | Rerun gold/nop/boundary mutants in isolation, then one end-to-end run under declared budgets | Isolated reruns are cheap and localize failures; end-to-end exposes budget and interaction defects |
| **Reference Execution vs Golden-File Inspection** | — | Execute the reference solver through the production collector/parser | Golden-file inspection is fast but admits precomputed-lookup packages; only execution proves the reference converges |
| **Numerical Tolerance Audit Depth** | Declared `rtol`/`atol` values vs problem conditioning | Cross-platform spot reruns for flaky float assertions | Declared tolerances review quickly; executed reruns detect BLAS/architecture false failures at compute cost |

## 6. Self-Verification Checklist
- [ ] Gold gate executed the reference solver end-to-end through the production parser and it converged within budget.
- [ ] Nop gate executed an empty submission through the production path and observed reward 0.0.
- [ ] Every declared boundary mutant executed and scored within [0, 1).
- [ ] Reset audit executed back-to-back runs and compared digests with zero residual state.
- [ ] Visibility audit executed probes confirming gold references and private splits are unreadable by candidate agents.

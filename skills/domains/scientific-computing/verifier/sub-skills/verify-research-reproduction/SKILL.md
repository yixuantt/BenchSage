---
name: verify-scientific-computing-research-reproduction
description: Verify scientific reproduction artifacts for clean execution, claim-aligned outputs, staged coverage and formal theorem fidelity.
---

# Verify research reproduction

## 1. Scope & Contracts
### Input Context
- **Input Context**: Scientific reproduction benchmark packages, paper claims, code and data artifacts, and evaluation rubrics.

### Output Artifacts
- **Output Artifacts**: Verification reports, independent statistical recalculations, process trace logs, and admission decisions.

### Role Boundary
- **Role Boundary**: Execute independent verification on research reproduction task packages; do not alter paper claims or reference models directly.

## 2. Construct Validity Criteria
### Target Capability
- **Target Capability**: Verify scientific reproduction packages for executable integrity, claim-aligned numerical outputs, sample size fidelity, and formal theorem alignment.

### Observable Evidence
- **Observable Evidence**: Deterministic reference execution passing numerical bounds, rejection of hardcoded constant stubs, failure on out-of-interval mutants, and clean environment resets.

### Construct Smells
- **Construct Smells**:
  - *Hardcoded Constant Guessing*: Submissions passing point estimates without running statistical estimation pipelines or processing actual data rows.
  - *Sample Size Blindness*: Evaluating point estimates without verifying that all specified data records were incorporated.
  - *Subjective Free-Form Rubrics*: Scoring narrative interpretation without checking whether underlying quantitative reproduction succeeded.
  - *Unverified Axiom Injection*: In formal proofs, allowing unverified custom axioms or stronger premises to prove trivialized theorems.

## 3. Operational Procedure
### Step 1: Input and Asset Prerequisite Audit
- Verify focal claims, dataset hashes, execution environment lockfiles, output schemas, confidence interval tolerances, and rubric criteria.
- Distinguish task types: same-data reproduction, new-data replication, or artifact auditing.
- Align verification mechanics with shared oracle contracts: [exact-test](../../../../../verifier/references/oracles/exact-test-oracle.md), [llm-judge](../../../../../verifier/references/oracles/llm-judge-oracle.md), and [hybrid](../../../../../verifier/references/oracles/hybrid-oracle.md).

### Step 2: Independent Recomputation and Reference Solver Execution
- Independently recompute statistical estimates directly from raw data substrates rather than trusting reported paper constants.
- Execute the reference solver end-to-end within the declared sandbox; verify sample size ($N$), parameter estimates, and confidence interval bounds.
- Confirm that reference runs pass all declared acceptance thresholds cleanly within execution time limits.

### Step 3: Boundary Mutation and Anti-Cheating Testing
- Probe with edge-case test vectors: parameter estimates just outside tolerance boundaries, missing deliverable files, NaN values, incorrect sample sizes, and static print statements lacking pipeline execution.
- Confirm that narrative interpretations without runnable analyses or with failed underlying numerical results receive failing scores.
- For formal mathematical tasks, verify theorem statement alignment and check that unapproved axioms or premises were not introduced.

### Step 4: Environment Reset, Isolation, and Control Auditing
- Execute the gold-reset-nop verification sequence; verify zero score on empty submissions and zero state carryover between runs.
- Clear reproduction output files, worker processes, and evaluation caches between runs.
- Audit candidate execution spaces to verify that private reference solutions and evaluator scripts remain strictly inaccessible.

## 4. Critical Invariants & Pitfalls
- **Sample Size and Pipeline Verification**: Always verify that candidate models process actual dataset records and report correct sample sizes ($N$) rather than printing hardcoded constants.
- **Independent Metric Recalculation**: Recompute statistical baselines independently to ensure tolerance margins reflect true analytical variations.
- **Strict Environment Pinning**: Execute all reproduction steps within containerized sandboxes with locked numerical libraries.

## 5. Decision Heuristics & Trade-offs
| Architectural Paradigm | Best Suited For | Strengths | Trade-offs & Limitations |
| --- | --- | --- | --- |
| **Direct Same-Data Reproduction** | Empirical economics, clinical trials, social science | Exact baseline matching against published statistics | Susceptible to data memorization if papers are in pre-training data |
| **Held-Out Data Replication** | Machine learning, bioinformatics, observational studies | Validates generalizability of scientific methodologies | Requires acquiring and harmonizing fresh secondary datasets |
| **Static Code & Proof Audit** | Theoretical physics, pure mathematics, formal proofs | Fast verification without compute-heavy simulations | Cannot verify empirical data processing robustness |

## 6. Self-Verification Checklist
- [ ] Statistical estimates and confidence bounds are independently recomputed from raw data and match reference runs.
- [ ] Boundary mutants (wrong sample size $N$, out-of-interval estimates, hardcoded print stubs, missing files) fail gates.
- [ ] Formal proof tasks verify theorem-boundary alignment and reject unapproved custom axioms or premise shortcuts.
- [ ] `gold -> reset -> nop` cycle yields 0.0 on empty submissions with zero residual artifacts or cached state.
- [ ] Private reference code and grading scripts remain strictly isolated from candidate execution workspaces.

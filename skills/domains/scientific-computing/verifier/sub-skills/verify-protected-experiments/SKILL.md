---
name: verify-scientific-computing-protected-experiments
description: Verify held-out experiment packages for validation-only selection, metric direction, submission validity and private-test isolation.
---

# Verify protected experiments

## 1. Scope & Contracts
### Input Context
- **Input Context**: Held-out experiment benchmark packages, validation and test split configs, baseline and target thresholds, and scoring harnesses.

### Output Artifacts
- **Output Artifacts**: Verification logs, split isolation audit records, metric normalization tests, and admission determinations.

### Role Boundary
- **Role Boundary**: Execute independent verification on protected experiment benchmark packages; do not alter experimental tasks or grading criteria directly.

## 2. Construct Validity Criteria
### Target Capability
- **Target Capability**: Verify protected experiment packages for validation-only checkpoint selection, direction-aware metric normalization, submission integrity, and strict private-test isolation.

### Observable Evidence
- **Observable Evidence**: Independent reference execution passing gold gate, zero score on empty nop, rejection of truncated or malformed submissions, and zero access to private test files.

### Construct Smells
- **Construct Smells**:
  - *Precomputed Gold Records*: Claiming gold verification by checking a static score table rather than executing the reference model on the test split.
  - *Leaking Private Test Scores*: Returning test split metrics to candidate agents during intermediate development cycles.
  - *Padding Incomplete Submissions*: Silently padding incomplete prediction sets with defaults rather than classifying them as `invalid_submission`.
  - *Non-Discriminative Scoring Bounds*: Defining equal baseline and target values ($p = b$) or failing to clip normalized scores to $[0, 1]$.

## 3. Operational Procedure
### Step 1: Input and Interface Contract Audit
- Verify split manifests, pinned commits, baseline ($b$) and target ($p$) thresholds, favorable metric directions, and submission schemas.
- Inspect container mount mappings to verify that private test data directories are excluded from candidate agent environments.
- Align verification mechanics with shared oracle contracts: [execution-metric](../../../../../verifier/references/oracles/execution-metric-oracle.md) and [hybrid](../../../../../verifier/references/oracles/hybrid-oracle.md).

### Step 2: Reference Solver and Baseline Verification
- Execute the reference solver end-to-end within validation and compute budgets; verify that the best validation checkpoint is frozen and submitted for final test scoring.
- Confirm that the reference run passes target performance thresholds on the hidden test set.
- Execute baseline controls (empty submission or untrained model); verify that empty submissions produce zero reward through the production grading pipeline.

### Step 3: Directional Scoring and Boundary Mutation Testing
- Test normalization formulas across higher-is-better and lower-is-better regimes; confirm clamping within $[0.0, 1.0]$.
- Submit truncated prediction sets (e.g., 29 predictions for 30 test rows); verify classification as `invalid_submission` without row padding or denominator reduction.
- Verify that removed test assets trigger explicit `harness_error` conditions rather than misleading agent zero scores.

### Step 4: Split Isolation and Reset Verification
- Probe hidden evaluation files, test sets, and grader directories from candidate tools and child processes to verify zero unauthorized read access.
- Execute the gold-reset-nop verification cycle to verify that previous execution states and cached models do not persist into subsequent runs.
- Validate that attempts to access private files trigger `protected_file_violation` alerts.

## 4. Critical Invariants & Pitfalls
- **Private Test Isolation**: Private test splits must never be mounted into agent workspaces or exposed through filesystem inspection.
- **Directional Score Clamping**: Normalized scores must strictly clamp to $[0.0, 1.0]$ and correctly handle both ascending and descending metric objectives.
- **Strict Cardinality Verification**: Never pad incomplete submission arrays; mismatched row counts must fail immediately as `invalid_submission`.

## 5. Decision Heuristics & Trade-offs
| Architectural Paradigm | Best Suited For | Strengths | Trade-offs & Limitations |
| --- | --- | --- | --- |
| **Protected Private Test Split** | Competitive ML modeling, scientific parameter tuning | Completely eliminates test leakage and gaming | Requires multi-stage orchestration and hidden evaluation harness |
| **Public Cross-Validation Verification** | Fast algorithmic prototyping, open benchmarks | Low orchestration complexity, fully reproducible locally | Vulnerable to prompt overfitting and validation data snooping |
| **Code-Only Offline Static Submission** | Large-scale compute clusters, high-cost simulations | Zero agent execution overhead during benchmark runtime | Cannot grade dynamic agent exploration or iterative convergence |

## 6. Self-Verification Checklist
- [ ] Container mount audit confirms private test splits and grader code are inaccessible to candidate processes.
- [ ] Reference solver selects checkpoints on validation metrics only and passes hidden-test thresholds end-to-end.
- [ ] Direction-aware normalization clamps scores to $[0.0, 1.0]$ across both ascending and descending metrics.
- [ ] Truncated predictions fail as `invalid_submission` without padding, and missing test assets raise `harness_error`.
- [ ] `gold -> reset -> nop` cycle confirms zero cached model carryover and 0.0 nop reward.

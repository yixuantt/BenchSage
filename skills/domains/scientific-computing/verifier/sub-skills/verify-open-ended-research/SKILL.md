---
name: verify-scientific-computing-open-ended-research
description: Verify open-ended research packages for atomic experiment budgets, evidence-backed claims and visible component aggregation.
---

# Verify open-ended research

## 1. Scope & Contracts
### Input Context
- **Input Context**: Staged research workflows, experimental query budgets, evaluation rubrics, reference discovery trajectories, and calibration datasets.

### Output Artifacts
- **Output Artifacts**: Verification logs, atomic budget audit records, rubric agreement evaluations, and admission determinations.

### Role Boundary
- **Role Boundary**: Execute independent verification on open-ended research benchmark packages; do not alter stage schemas or research objectives directly.

## 2. Construct Validity Criteria
### Target Capability
- **Target Capability**: Verify open-ended research packages for atomic budget debiting, evidence-grounded claim judging, independent metric derivation, and clean state resets.

### Observable Evidence
- **Observable Evidence**: Deterministic reference trajectory completion within query budget, rejection of partially failing batches with zero budget loss, failure of unsupported claims, and independent score recomputations.

### Construct Smells
- **Construct Smells**:
  - *Non-Atomic Batch Processing*: Leaking paid experiment results from a partially failing batch while debiting user budget.
  - *Uncited Qualitative Praise*: Evaluators scoring qualitative claims without verifiable citations into generated data tables or plots.
  - *Averaging Out Harness Errors*: Blending API or infrastructure failures into agent accuracy metrics rather than raising explicit harness alerts.
  - *Static Mock Reference Check*: Checking a hardcoded static result table rather than executing the end-to-end reference discovery pipeline.

## 3. Operational Procedure
### Step 1: Input and Contract Audit
- Verify stage and artifact schemas, experimental query budgets, private measurement values, evidence rubrics, and calibration labels.
- Verify that hidden reference tables are stored evaluator-side and never directly exposed to candidate agents.
- Align verification mechanics with shared oracle contracts: [execution-metric](../../../../../verifier/references/oracles/execution-metric-oracle.md), [llm-judge](../../../../../verifier/references/oracles/llm-judge-oracle.md), and [hybrid](../../../../../verifier/references/oracles/hybrid-oracle.md).

### Step 2: Reference Trajectory and Budget Feasibility Verification
- Execute the reference trajectory within declared query budgets and verify that all required intermediate artifacts are produced.
- Verify that reference submissions achieve target thresholds across all composite score components without exceeding step quotas.

### Step 3: Atomic Budget and Robustness Mutation Testing
- Submit invalid requests, repeated queries, unknown coordinates, and over-budget batches; confirm atomic rejection with zero budget deduction.
- Inject edge-case candidate submissions: plausible unsupported claims, contradictory reports, and malformed files.
- Confirm that unsupported findings are penalized under evidence rubrics while valid alternative formulations receive appropriate credit.

### Step 4: Component Metric Recomputation and Reset Verification
- Independently recalculate composite scores (grid accuracy, regret minimization, evidence support) and compare with harness output.
- Reset purchased-cell ledgers, worker containers, and evaluator caches; run gold-reset-nop sequence to verify complete state isolation.
- Audit candidate communication channels to verify that private measurement coordinates and response surfaces remain strictly hidden.

## 4. Critical Invariants & Pitfalls
- **Atomic Budget Integrity**: A query batch containing even one invalid parameter must reject entirely without deducting budget or returning partial readings.
- **Mandatory Evidence Citations**: Rubric evaluators must cite concrete file names and data rows for every validated claim.
- **Independent Metric Recomputation**: Benchmark verifiers must compute scores directly from intermediate artifacts rather than trusting candidate assertions.

## 5. Decision Heuristics & Trade-offs
| Architectural Paradigm | Best Suited For | Strengths | Trade-offs & Limitations |
| --- | --- | --- | --- |
| **Staged Budgeted Inquiry** | Active learning, response-surface exploration, hypothesis testing | Quantifies query efficiency and exploration strategy | Requires explicit simulation mocks and budget bookkeeping |
| **Free-Form Autonomous Workflow** | End-to-end paper reproduction, computational discovery | High agent autonomy and realistic tool chain freedom | Harder to grade deterministically; requires multi-modal evidence rubrics |
| **Fixed Parameter Optimization Sweeps** | Grid search, hyperparameter tuning, sensitivity analysis | Trivially reproducible and fully parallelizable | Less representative of iterative, hypothesis-driven scientific inquiry |

## 6. Self-Verification Checklist
- [ ] Reference discovery trajectory finishes within declared query budgets and produces all required evidence files.
- [ ] Partially invalid or over-budget query batches reject atomically with zero budget deduction and zero partial leakage.
- [ ] Unsupported or contradictory claims fail evidence rubrics while valid alternative analyses receive credit.
- [ ] Independently recomputed component scores (grid error, regret, evidence support) match harness totals.
- [ ] `gold -> reset -> nop` sequence clears purchased-cell ledgers and keeps hidden response surfaces unexposed.

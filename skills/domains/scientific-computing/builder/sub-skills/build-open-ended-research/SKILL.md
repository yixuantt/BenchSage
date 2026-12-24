---
name: build-open-ended-research
description: Builds staged research workflows with budgeted operations, artifact evidence, deterministic checks, calibrated rubric judging, and baseline analysis.
---

# Build open-ended research workflows

## 1. Scope & Contracts
### Input Context
- **Input Context**: Staged research workflow definitions, operation budgets, submission schemas, and candidate task seeds.

### Output Artifacts
- **Output Artifacts**: Executable staged workflow harnesses, budget tracking logs, artifact-grounded grading rubrics, and baseline comparison records.

### Role Boundary
- **Role Boundary**: Implement and package multi-stage open-ended scientific research tasks and rubric-gated grading; do not redefine high-level scientific hypotheses or evaluation criteria without designer handoff.

## 2. Construct Validity Criteria
### Target Capability
- **Target Capability**: Evaluate staged open-ended scientific research execution, including operational budget management, verifiable intermediate evidence production, and claim-grounded reporting.

### Observable Evidence
- **Observable Evidence**: Deterministic stage transitions, auditable query budget debits, reproducible artifact evidence, and multi-component composite score exports.

### Construct Smells
- **Construct Smells**:
  - *Unbounded Query Sandboxes*: Permitting unlimited experimental inquiries without budget caps or debit accounting.
  - *Ungrounded Free-Form Text Reports*: Scoring open-ended natural language reports without checking underlying numerical artifacts or data citations.
  - *Reward Hacking Exploits*: Accepting submissions that optimize superficial rubric keywords without generating reproducible scientific computations.
  - *Conflating Agent Errors with Harness Failures*: Lumping model submission formatting mistakes into environment crash tallies.

## 3. Operational Procedure
### Step 1: Define Staged Workflows and State Transitions
- Establish explicit stage progressions: inspect, plan, measure, implement, validate, submit.
- Define strict input schemas, permissible action sets, budget costs, output formats, and failure states for each operation.
- Validate measurement batches before deducting budget from the agent's experimental allowance.

### Step 2: Implement Budgeted Execution Harness
- Execute candidate agent steps in disposable, resource-bounded containers.
- Maintain immutable execution ledgers capturing code snapshots, queries, outputs, execution timestamps, and resource consumption.
- Reference [implementation E: atomic response-surface queries](../../references/implementation-examples.md) for batch validation, budget state transitions, and deterministic oracle output tracking.

### Step 3: Implement Deterministic Checks and Rubric Gates
- Enforce strict deterministic formatting and mathematical assertions (e.g. finite numbers, valid schemas, artifact presence) prior to invoking qualitative evaluation.
- Require automated rubric judges to cite exact file paths and numerical values from submitted artifacts to justify scores.
- Handle unsupported claims, duplicated findings, contradictory reports, and judge abstentions (`not_assessable`) gracefully.

### Step 4: Compute Composite Scores and Baseline Benchmarks
- Calculate composite scores balancing quantitative error (e.g. grid error `max(0, 1 - MAE / 0.15)`), decision regret, and evidence support.
- Export individual component metrics alongside aggregate scores to enable transparent diagnostic ablation.
- Benchmark reference baselines (random valid sampling, heuristic domain methods, oracle upper bounds) across paired random seeds.

## 4. Critical Invariants & Pitfalls
- **Atomic Budget Accounting**: Validate full query batches for schema compliance before charging experimental budgets to prevent unrecoverable agent penalization from minor syntax errors.
- **Deterministic Pre-Gating**: Never route submissions directly to LLM-as-a-judge evaluators if basic numerical or format checks fail.
- **Artifact Citation Requirement**: Rubric scoring must be strictly grounded in exported intermediate simulation results or data files rather than unstructured agent narrative.

## 5. Decision Heuristics & Trade-offs
| Architectural Paradigm | Best Suited For | Strengths | Trade-offs & Limitations |
| --- | --- | --- | --- |
| **Staged Budgeted Inquiry** | Active learning, response-surface exploration, hypothesis testing | Quantifies query efficiency and exploration strategy | Requires explicit simulation mocks and budget bookkeeping |
| **Free-Form Autonomous Workflow** | End-to-end paper reproduction, computational discovery | High agent autonomy and realistic tool chain freedom | Harder to grade deterministically; requires multi-modal evidence rubrics |
| **Fixed Parameter Optimization Sweeps** | Grid search, hyperparameter tuning, sensitivity analysis | Trivially reproducible and fully parallelizable | Less representative of iterative, hypothesis-driven scientific inquiry |

## 6. Self-Verification Checklist
- [ ] Query batches are schema-validated atomically before debiting any experimental budget.
- [ ] Reference trajectory completes within step and query budgets and emits all required intermediate artifacts.
- [ ] Deterministic schema and numerical sanity gates run before invoking calibrated rubric judges.
- [ ] Rubric judges cite concrete submitted artifact paths and numerical outputs rather than ungrounded prose.
- [ ] Component scores (quantitative error, decision regret, evidence support) export alongside composite totals.

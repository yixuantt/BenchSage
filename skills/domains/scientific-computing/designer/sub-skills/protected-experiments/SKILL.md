---
name: design-protected-scientific-experiments
description: Design scientific machine learning, optimization, and modeling benchmarks with strictly protected held-out test splits, competition medals, and iterative search.
---

# Design Protected Scientific Experiments

This sub-skill specifies evaluations measuring an agent's capability to iteratively optimize predictive scientific models, tune hyperparameters, discover physical representations, and generalize to strictly protected, held-out scientific test datasets.

- **References**: [design-decisions](../../references/design-decisions.md), [source-provenance](../../references/source-provenance.md), [worked-designs](../../references/worked-designs.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Scientific datasets (molecular property tables, physical sensor time series, PDE solution grids), objective optimization metrics (RMSE, MAE, R2, AUROC), compute resources, and budget quotas from the accepted plan.

### Output Artifacts
- **Output Artifacts**: Formal task specifications, train/validation/test dataset partitions, evaluation metric formulas, submission format schemas, and builder handoff documentation.

### Role Boundary
- **Role Boundary**: Specifies dataset splits, optimization objectives, and leakage barriers.
  - *Mandatory Duties*: Create strictly partitioned train, validation, and held-out test splits; isolate test splits behind private evaluator execution barriers; define deterministic metric estimators; prevent iterative test set snooping.
  - *Strict Prohibitions*: Prohibited from provisioning model training clusters (reserved for Builder). Prohibited from certifying verification admission passes (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate scientific modeling, feature engineering, architecture selection, hyperparameter optimization, and generalization to unseen scientific data without overfitting.

### Observable Evidence
- **Observable Evidence**: Submitted predictive models or generated predictions achieving metric scores superior to established domain baselines on the held-out test split, within compute and time limits.

### Construct Smells
- **Construct Smells**:
  - *Test Split Leakage*: Exposing held-out test inputs or target labels in agent-visible workspaces or training datasets.
  - *Unlimited Test Probing*: Allowing agents to submit unlimited test set predictions, enabling test set memorization and hill-climbing on the test label.
  - *Trivial Baseline Beating*: Setting baselines so weak (e.g., predicting global mean) that arbitrary random models appear state-of-the-art.
  - *Uncalibrated Compute Advantage*: Giving certain models unlimited GPU hours while restricting others, confounding algorithmic skill with raw hardware compute.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Curate scientific benchmark datasets (e.g., MoleculeNet, Open Catalyst Project, PDEBench).
- Pin dataset files and partition into three disjoint sets: training data, public validation data, and strictly private test data.

### Step 2: Observation & Interface Surface Mapping
- Expose training data, validation data, and prediction submission interfaces to the agent.
- Author `instruction.md` stating target prediction variables, evaluation metric formulas, submission file paths, and compute budgets.
- Keep held-out test labels and test ground-truth evaluation scripts strictly inside private evaluator scope.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Implement deterministic metric oracles: compute exact metric scores (e.g., RMSE, Spearman correlation) on the held-out test split.
- Enforce submission budgets: limit agents to a maximum number of validation feedback submissions (e.g., 5 submissions) to prevent test set hill-climbing.
- Author negative controls: a constant baseline model fails the performance threshold; an empty submission scores 0.0.

### Step 4: Package Validation & Downstream Handoff
- Group datasets by scientific domain and physical representation.
- Assemble builder handoff package containing partitioned datasets, metric evaluation scripts, and baseline scores.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Strict Held-Out Test Isolation)*: Held-out test target labels must never enter the agent-facing container image or filesystem; test grading must occur in isolated evaluator scope.
- *Invariant 2 (Submission Budget Enforcement)*: Evaluation feedback must enforce strict submission caps to prevent models from overfitting via test set hill-climbing.
- *Invariant 3 (Fixed Resource Budgets)*: All evaluated agents must operate under identical hardware, memory, and wall-clock budgets to ensure fair algorithmic comparison.
- *Invariant 4 (Complete Metric Denominators)*: Predictive submissions must provide predictions for 100% of test instances; submissions with missing rows must fail format validation.

## 5. Decision Heuristics & Trade-offs

| Experiment Benchmark Paradigm | Submission Mechanics | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **Kaggle-Style Held-Out Predictions** | Agent submits CSV of test predictions; evaluated by private test oracle | Clean, standard evaluation paradigm; zero model execution risk | Tests predictive output only; does not verify code quality | Scientific ML prediction and tabular data modeling |
| **Model Code Submission & Retraining** | Agent submits training script; grader executes training on held-out data | Guarantees zero data contamination; evaluates full training pipeline | Heavy compute requirements for verifier retraining runs | Autonomous AutoML and deep learning architecture discovery |
| **Iterative Optimization Search** | Multi-turn agent modifies model code and queries validation leaderboard | Evaluates iterative scientific reasoning and hypothesis refinement | Requires careful submission rate limits to avoid leakage | Iterative hyperparameter tuning and model refinement |

## 6. Self-Verification Checklist

- [ ] Held-out test labels are cryptographically verified to be absent from agent-visible directories.
- [ ] Metric evaluation script executes deterministically on candidate prediction files.
- [ ] Missing or incomplete prediction rows are rejected by format validation.
- [ ] Submission limits are enforced to prevent test set hill-climbing.
- [ ] Baseline models achieve expected reference performance thresholds.

---
name: design-scientific-data-discovery
description: Design data-analysis and scientific discovery benchmarks with verifiable closed-form answers, table statistics, and data quality constraints.
---

# Design Scientific Data Discovery Benchmarks

This sub-skill specifies evaluations measuring an agent's capability to clean raw scientific datasets, discover statistical correlations, estimate effect sizes, and test scientific hypotheses from empirical tables.

- **References**: [design-decisions](../../references/design-decisions.md), [source-provenance](../../references/source-provenance.md), [worked-designs](../../references/worked-designs.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Raw empirical scientific datasets (CSV, HDF5, NetCDF, Parquet), statistical hypotheses, measurement uncertainty bounds, data cleaning requirements, and compute budgets from the plan.

### Output Artifacts
- **Output Artifacts**: Formal task specifications, noisy dataset fixtures, expected statistical parameter bounds (point estimates, confidence intervals), data cleaning validation rules, and builder handoff documentation.

### Role Boundary
- **Role Boundary**: Specifies dataset cleaning constraints, statistical hypothesis tests, and estimation oracles.
  - *Mandatory Duties*: Curate authentic scientific datasets with realistic noise, outliers, and missing values; define rigorous statistical estimators; specify tolerance bounds on parameter estimates.
  - *Strict Prohibitions*: Prohibited from provisioning execution containers or generating synthetic data (reserved for Builder). Prohibited from certifying verification admission passes (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate scientific data wrangling, outlier identification, weighted statistical estimation (e.g., WLS, Kalman filters), hypothesis testing, and uncertainty quantification.

### Observable Evidence
- **Observable Evidence**: Estimated parameter values falling within analytical confidence intervals, correct identification of contaminated data rows, and valid statistical significance reporting.

### Construct Smells
- **Construct Smells**:
  - *Idealized Synthetic Tables*: Providing idealized synthetic 5-row CSV files without missing values, calibration drift, or sensor noise.
  - *Uncalibrated Significance*: Accepting p-values or significance claims calculated without verifying normality or homoscedasticity assumptions.
  - *Overfitting to Noise*: Models that fit outliers and high-frequency noise rather than extracting underlying physical trends.
  - *Exact Point Matches*: Requiring bitwise identical parameter estimates on noisy statistical regressions.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Retrieve empirical datasets from open scientific repositories (e.g., climate observations, astronomical light curves, genomic expression matrices).
- Pin raw data files by cryptographic hash; document instrument calibration and provenance.

### Step 2: Observation & Interface Surface Mapping
- Expose raw data files, data dictionaries, and problem statements to the agent.
- Keep ground-truth parameter values, cleaning masks, and evaluation tolerance bounds in private evaluator scope.
- Define resource limits: execution time and memory limits.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Construct statistical oracles: compare estimated parameters against analytical reference bounds using confidence intervals (`expected - 2*sigma <= value <= expected + 2*sigma`).
- Author negative controls: an estimate computed on uncleaned data including outliers fails the precision boundary; an empty submission scores 0.0.

### Step 4: Package Validation & Downstream Handoff
- Group datasets by scientific domain and noise characteristics to ensure balanced evaluation splits.
- Assemble builder handoff package containing raw datasets, schema documentation, and statistical oracles.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Statistical Confidence Intervals)*: Oracles evaluating empirical estimates must use statistically principled intervals derived from measurement uncertainty; arbitrary narrow thresholds are invalid.
- *Invariant 2 (Raw Data Immutability)*: Input scientific data files must be mounted read-only; agents must produce derived outputs without modifying original raw data.
- *Invariant 3 (Outlier Robustness Requirement)*: Datasets must include realistic sensor artifacts or outliers to verify that agents apply robust statistical methods rather than naive averages.
- *Invariant 4 (Deterministic PRNG Seeding)*: Any stochastic statistical sampling (e.g., bootstrapping, MCMC) must have pinned PRNG seeds to guarantee reproducible bounds.

## 5. Decision Heuristics & Trade-offs

| Data Analysis Paradigm | Statistical Mechanics | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **Interval-Bounded Parameter Estimation** | Compare estimated coefficients against confidence intervals | Clean, objective, mathematically grounded verification | Reference intervals must be derived from verified ground truth | Physical parameter discovery and astronomy curves |
| **Outlier & Quality Mask Audit** | Compare agent-identified outlier masks against ground-truth mask | Directly evaluates data cleaning and anomaly detection skills | Requires authoritative labeling of anomalous rows | Sensor data calibration and experimental data cleaning |
| **Hypothesis Test Decision Match** | Compare reject/fail-to-reject decision and test statistic | Evaluates higher-level scientific inference and hypothesis testing | Sensitive to chosen significance threshold (alpha) | Biomedical studies, clinical trials, and epidemiology |

## 6. Self-Verification Checklist

- [ ] Raw scientific datasets represent realistic empirical noise, missing values, or outliers.
- [ ] Evaluation oracles use statistically derived confidence intervals rather than arbitrary point checks.
- [ ] Input data files are mounted read-only to preserve raw dataset immutability.
- [ ] Baseline estimation on uncleaned data fails declared accuracy bounds.
- [ ] Random seeds are locked across all statistical libraries for deterministic replay.

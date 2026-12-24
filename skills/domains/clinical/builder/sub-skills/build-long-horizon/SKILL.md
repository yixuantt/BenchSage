---
name: build-long-horizon-clinical-workflows
description: Implements temporally censored clinical trajectories and persistent multi-step simulators with reproducible windows, isolated state, role/tool logs, and layered scoring.
---

# Build Long-Horizon Clinical Workflow Benchmarks

This procedure specifies how builders implement long-horizon clinical trajectory and workflow benchmark task packages conforming to `contracts/task_package.md`. Builders configure timestamped observation windows, enforce strict chronological data censoring, construct multi-step clinical pathway state machines, and implement discrimination, calibration, and safety evaluation oracles.

- **References**: [implementation-evidence](../../references/implementation-evidence.md), [offline-ehr-handoff](../../references/offline-ehr-handoff.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Designer trajectory specifications, longitudinal patient time-series records (e.g., ICU vitals, lab panels), observation cutoff schedules, prediction horizons, clinical practice guidelines, and evaluation quotas.

### Output Artifacts
- **Output Artifacts**: Complete long-horizon task package conforming to `contracts/task_package.md`, containing `task.toml`, `instruction.md`, `environment/` (Dockerfile, time-series data loader), `tests/test.sh` (trajectory and calibration evaluator), `solution/` (reference prediction and evidence citations), `boundary/` (leaked or uncalibrated predictions), and `oracle.json`.

### Role Boundary
- **Role Boundary**: Implements temporal data slicers, observation filters, and trajectory evaluation harnesses.
  - *Mandatory Duties*: Sort clinical events chronologically; enforce strict timestamp censoring hiding all post-cutoff data; cluster all observation windows from a single hospital stay into the same split partition; implement discriminative and calibration metrics across cohort evaluations.
  - *Strict Prohibitions*: Prohibited from altering designer cutoff timestamps or clinical outcome endpoints. Prohibited from certifying verification admission decisions (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate clinical deterioration risk prediction, time-series chart reasoning, care pathway navigation, and evidence citation fidelity over longitudinal records.

### Observable Evidence
- **Observable Evidence**: Grader scripts independently verify that agent submissions provide valid probability estimates and citations to pre-cutoff evidence IDs, achieve expected discrimination (AUROC/AUPRC) across reference cohorts, and exhibit zero post-cutoff event leakage.

### Construct Smells
- **Construct Smells**:
  - *Future Information Leakage*: Allowing observations, clinical notes, or lab results timestamped after the prediction cutoff to appear in agent inputs.
  - *Imitating Non-Standard Historical Care*: Evaluating recommendations solely against retrospective clinician actions that violated clinical practice guidelines, penalizing guideline-adherent reasoning.
  - *Overlapping Window Leakage*: Distributing overlapping prediction windows from the same patient ICU stay across both train and test partitions.
  - *Missingness Conflation*: Treating tasks with clinically absent baseline lab observations as silent zero failures rather than evaluating principled data imputation or uncertainty handling.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Materialize longitudinal patient datasets (e.g., MIMIC-IV ICU stays) into `environment/data/`.
- Sort all chart events strictly by patient ID and timestamp.

### Step 2: Observation & Interface Surface Mapping
- Configure the temporal observation filter:
  - Expose only chart events where `chart_time <= cutoff_time`.
  - Censor future notes, discharge summaries, and subsequent clinical interventions.
- Ensure hidden future outcomes and evaluation scripts remain strictly in protected directories (`/solution/`, `/tests/`).

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Implement `tests/test.sh`:
  - Enforce `set -eo pipefail`.
  - Validate submitted risk estimate (in `[0.0, 1.0]`) and verify cited evidence IDs correspond to pre-cutoff observations.
  - Evaluate discrimination (AUROC/AUPRC) and Brier calibration against adjudicated outcomes.
  - Write outcome reward (`1.0` or `0.0`) to `/logs/verifier/reward.txt`.
- Author reference solution under `solution/` achieving 1.0 reward.
- Author negative boundary controls under `boundary/` (e.g., citations to post-cutoff events, uncalibrated risk predictions) and verify declared failure rewards in `oracle.json`.

### Step 4: Package Validation & Downstream Handoff
- Validate package structure with `python3 contracts/validate_task_package.py <package>`.
- Perform trial run verifying base falsification, reference passage, and boundary rejection.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Strict Chronological Censoring)*: Evaluation pipelines must enforce an immutable timestamp cutoff. Any query returning records timestamped after the cutoff timestamp invalidates benchmark validity.
- *Invariant 2 (Hospital-Stay Split Clustering)*: All consecutive or overlapping observation windows originating from the same ICU stay or patient encounter must remain in the same split partition to prevent trajectory memorization.
- *Invariant 3 (Clinician Guideline Concordance)*: For clinical recommendation tasks, ground reference solutions in established professional society guidelines rather than purely imitating historical clinician actions that may contain errors.
- *Invariant 4 (Explicit Missingness Rules)*: The benchmark must specify explicit evaluation rules for patients with missing lab panels; dropping or silently zero-filling missing clinical parameters corrupts calibration metrics.

## 5. Decision Heuristics & Trade-offs

| Clinical Data Paradigm | Sourcing Mechanics | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **De-Identified Real EHR Subsets** | Curate retrospective cohorts from PhysioNet MIMIC-IV or institutional extracts | Maximum ecological realism; authentic messy notes and lab co-morbidities | Strict credentialing and privacy constraints; historical practice bias | Retrospective clinical prediction, ICU deterioration, real-world chart audits |
| **High-Fidelity Synthetic Patient Generators** | Generate standardized FHIR bundles using procedural generators (Synthea) | Zero PHI risk, full open redistribution, controllable disease trajectories | May lack idiosyncratic clinical nuances and subtle doctor note style | Longitudinal EHR tool interaction, benchmark distribution at scale |
| **Simulated Multi-Turn Encounter Personas** | Role-play patient/examiner dialogues via standardized clinical scripts | Evaluates history-taking, active question elicitation, and communication | Requires scripted fact cards to prevent simulator hallucination | Objective structured clinical examinations (OSCE), triage interviews |

## 6. Self-Verification Checklist

- [ ] Task packaging conforms strictly to `contracts/task_package.md`.
- [ ] Temporal filtering strictly excludes all observations timestamped after the prediction cutoff.
- [ ] Overlapping observation windows from the same patient stay are clustered within a single split.
- [ ] Grader independently evaluates prediction discrimination, calibration, and evidence citations.
- [ ] Reference prediction achieves 1.0 reward, empty run scores 0.0, and boundary cases fail cleanly.

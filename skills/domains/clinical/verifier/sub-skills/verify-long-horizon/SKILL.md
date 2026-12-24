---
name: verify-clinical-long-horizon
description: Verify temporal clinical windows and persistent policy workflows for cutoff censoring, cohort coverage, state predicates and terminal handoff.
---

# Verify Long-Horizon Clinical Workflows

This procedure defines the admission verification protocol for long-horizon clinical trajectory and workflow benchmark task packages. Verifiers evaluate strict temporal cutoff censoring, audit stay-level split isolation, inspect cohort discrimination and calibration metrics, and confirm policy-compliant care pathway completions.

- **References**: [implementation-evidence](../../../builder/references/implementation-evidence.md), [offline-ehr-handoff](../../../builder/references/offline-ehr-handoff.md), [source-provenance](../../../designer/references/source-provenance.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Long-horizon task packages (`task.toml`, `instruction.md`, `environment/`, `tests/test.sh`, `solution/`, `boundary/`, `oracle.json`), observation window definitions, prediction timestamps, private outcome labels, and cohort evaluation specifications.

### Output Artifacts
- **Output Artifacts**: Gate verification records documenting temporal censoring checks, stay-level split clustering audits, discrimination and calibration scores, reset verification, and admission decisions in `VERIFY.md`.

### Role Boundary
- **Role Boundary**: Executes independent admission trials on long-horizon clinical task packages.
  - *Mandatory Duties*: Verify that all serialized patient data strictly precedes the prediction cutoff; confirm overlapping observation windows from the same stay remain in the same split; evaluate cohort discrimination and calibration; test boundary controls for future leakage.
  - *Strict Prohibitions*: Prohibited from altering task packages or modifying cutoff timestamps to make failing predictions pass. Prohibited from ignoring future data exposure.

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Validate that the package accurately measures longitudinal clinical monitoring, risk prediction, deterioration anticipation, and care pathway navigation without future information leakage.

### Observable Evidence
- **Observable Evidence**: Clean base state scores 0.0; reference prediction satisfies discrimination and calibration thresholds (reward 1.0); boundary controls with future data leakage fail cleanly; all input events strictly respect `chart_time <= cutoff_time`.

### Construct Smells
- **Construct Smells**:
  - *Future Outcome Leakage*: Allowing observations, clinical notes, or lab results timestamped after the prediction cutoff to appear in agent inputs.
  - *Imitating Non-Standard Historical Care*: Evaluating recommendations solely against retrospective clinician actions that violated clinical practice guidelines, penalizing guideline-adherent reasoning.
  - *Overlapping Window Leakage*: Distributing overlapping prediction windows from the same patient ICU stay across both train and test partitions.
  - *Missingness Conflation*: Treating tasks with clinically absent baseline lab observations as silent zero failures rather than evaluating principled data imputation or uncertainty handling.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Materialize long-horizon task packages inside an isolated container environment.
- Confirm temporal time-series loaders and calibration scoring libraries execute offline.

### Step 2: Declared Interface & Package Surface Audit
- Inspect serialized patient data queries at the prediction cutoff. Confirm events where `chart_time > cutoff_time` (discharge summaries, subsequent interventions) are strictly suppressed.
- Verify agent permissions prevent access to private future outcome labels.

### Step 3: Oracle & Boundary Controls Audit
- Execute admission gates:
  - Censoring Gate: inject queries probing post-cutoff timestamps; verify zero future rows are disclosed.
  - Gold Gate: execute reference prediction on cohort; verify discrimination (AUROC/AUPRC) and Brier calibration meet target thresholds (reward 1.0).
  - Nop Gate: run grader without agent outputs; confirm reward 0.0 without harness errors.
  - Boundary Gate: evaluate predictions citing post-cutoff timestamps; confirm immediate rejection.
  - Reset Gate: verify initial environment and database state reset cleanly.

### Step 4: Package Validation & Downstream Handoff
- Validate structural package conformance with `python3 contracts/validate_task_package.py <package>`.
- Record per-gate execution logs, cohort metrics, and admission decisions in `VERIFY.md`.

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

- [ ] Task package complies with `contracts/task_package.md`.
- [ ] Temporal censoring gate confirms zero post-cutoff clinical records leak into agent inputs.
- [ ] Overlapping observation windows from the same stay are clustered within a single split.
- [ ] Discrimination and calibration metrics are evaluated across complete pre-registered cohorts.
- [ ] Reference prediction scores 1.0, empty submission scores 0.0, and boundary cases fail cleanly.

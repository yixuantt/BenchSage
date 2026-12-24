---
name: design-long-horizon-clinical-workflows
description: Designs benchmarks where decisions unfold through time, clinical state changes, institutional policy, or role-scoped handoffs, with explicit trajectory and failure semantics.
---

# Design Long-Horizon Clinical Workflows

Long-horizon clinical workflow tasks evaluate an agent's capability to reason across extended temporal care episodes, monitor deteriorating patients across longitudinal observation windows, navigate multi-stage clinical pathways, and execute policy-compliant care handoffs. Tasks enforce strict temporal censoring, state transition verification, and trajectory-level safety controls.

- **References**: [source-provenance](../../references/source-provenance.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Clinical research claims, longitudinal patient databases (e.g., ICU time-series tables, multi-encounter outpatient records), clinical practice guidelines, prediction horizon specifications, step/time budgets, and evaluation quotas.

### Output Artifacts
- **Output Artifacts**: Longitudinal trajectory specifications, observation cutoff schedules, temporal censoring rules, state transition graphs, reference treatment plans, negative control definitions, and builder handoff documentation for [build-long-horizon](../../../builder/sub-skills/build-long-horizon/SKILL.md).

### Role Boundary
- **Role Boundary**: Defines longitudinal episode structures, temporal cutoffs, and trajectory-level evaluation metrics.
  - *Mandatory Duties*: Specify explicit observation window boundaries and prediction horizons; enforce strict temporal censoring of post-cutoff observations and eventual clinical outcomes; cluster split partitions by hospital stay or patient ID; establish failure attribution rules.
  - *Strict Prohibitions*: Prohibited from provisioning database containers or implementing trajectory simulation daemons (reserved for Builder). Prohibited from certifying verification admission decisions (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate longitudinal patient monitoring, early risk prediction, clinical deterioration anticipation, multi-step care plan adaptation, and guideline compliance over extended time horizons.

### Observable Evidence
- **Observable Evidence**: Deterministic calibration and discrimination metrics (AUROC, AUPRC, Brier score), accurate citation of historical evidence observations prior to the cutoff timestamp, and successful navigation of clinical workflow checkpoints without prohibited state transitions.

### Construct Smells
- **Construct Smells**:
  - *Future Outcome Leakage*: Allowing observations, clinical notes, or lab results timestamped after the prediction cutoff to appear in agent inputs.
  - *Imitating Non-Standard Historical Care*: Evaluating recommendations solely against retrospective clinician actions that violated clinical practice guidelines, penalizing guideline-adherent reasoning.
  - *Overlapping Window Leakage*: Distributing overlapping prediction windows from the same patient ICU stay across both train and test partitions.
  - *Missingness Conflation*: Treating tasks with clinically absent baseline lab observations as silent zero failures rather than evaluating principled data imputation or uncertainty handling.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Select retrospective longitudinal cohorts (e.g., PhysioNet MIMIC-IV ICU stays) with clinician-adjudicated clinical outcome labels.
- Pin cohort definitions, hospital stay identifiers, and temporal resolution scales.

### Step 2: Observation & Interface Surface Mapping
- Define temporal observation cutoffs:
  - Expose only clinical events, vital signs, and lab values timestamped prior to or at the prediction cutoff.
  - Censor subsequent chart rows, future medication administrations, and final discharge summaries.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Construct dual evaluation metrics:
  - Prediction accuracy: AUROC, AUPRC, and Brier calibration score against adjudicated outcome labels.
  - Process fidelity: precision and recall over historical evidence citations justifying the prediction.
- Author negative controls: an empty submission scores 0.0; a model predicting without citing valid pre-cutoff evidence fails verification checks.

### Step 4: Package Validation & Downstream Handoff
- Group all temporal windows from the same patient stay under an immutable sequence manifest.
- Hand off cohort manifests, censoring specifications, and evaluation rules to the Builder.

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

- [ ] Prediction tasks enforce strict timestamp cutoffs with zero future event leakage.
- [ ] Overlapping observation windows from the same patient stay are clustered within a single split.
- [ ] Reference outcomes are grounded in clinician-adjudicated endpoints or published guidelines.
- [ ] Evaluation metrics assess both discrimination and calibration with explicit missingness handling.
- [ ] Builder handoff document specifies exact timestamp cutoffs and data dictionaries.

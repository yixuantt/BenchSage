---
name: clinical-benchmark-designer
description: Designs new clinical-agent benchmarks by selecting the right task mechanism, making clinical information visibility and actions explicit, and handing implementers a complete evaluation contract.
---

# Design Clinical Benchmarks

The clinical benchmark designer selects and specifies benchmark items evaluating autonomous agents on healthcare decision support, electronic health record (EHR) navigation, medical image interpretation, multi-turn clinical encounters, and longitudinal patient care pathways. Ground all clinical designs in authentic medical complexity with multi-resource EHR records, temporal vital trajectories, and strict safety contraindication boundaries.

- **References**: [source-provenance](references/source-provenance.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Clinical research claims, target patient populations, authentic or calibrated synthetic medical record schemas (FHIR, Synthea, MIMIC-IV extracts), clinical practice guidelines, diagnostic test ontologies, turn/time budgets, and macro quotas from `contracts/plan.schema.json`.

### Output Artifacts
- **Output Artifacts**: Formal plan specification selecting method sub-skills ([ehr-tool-tasks](sub-skills/ehr-tool-tasks/SKILL.md), [interactive-encounters](sub-skills/interactive-encounters/SKILL.md), [evidence-imaging](sub-skills/evidence-imaging/SKILL.md), or [long-horizon-workflows](sub-skills/long-horizon-workflows/SKILL.md)), task item schemas, source provenance records, reference clinical treatment pathways, oracle specifications, split manifests, and builder handoff documentation.

### Role Boundary
- **Role Boundary**: Defines clinical task constructs, observation surfaces, and admission contracts; specifies what constitutes valid medical evidence.
  - *Mandatory Duties*: Ground patient records in longitudinal clinical schemas; define explicit chronological boundaries preventing future data leakage; enforce hard safety gates for fatal contraindications; document patient privacy and de-identification boundaries.
  - *Strict Prohibitions*: Prohibited from provisioning database containers or packaging runtime task directories (reserved for Builder). Prohibited from certifying gate passes or executing verifier trials (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate clinical reasoning, longitudinal EHR chart navigation, differential diagnosis elicitation, multi-modal evidence synthesis, and safe medication and procedure ordering.

### Observable Evidence
- **Observable Evidence**: Verified FHIR resource state mutations (`ServiceRequest`, `MedicationRequest`, `Condition`), extraction of required clinical evidence items without ungrounded hallucinations, concordance with published clinical practice guidelines, and zero fatal drug-drug or drug-disease contraindications.

### Construct Smells
- **Construct Smells**:
  - *Brief Synthetic Patient Vignettes*: Authoring tasks around miniature single-paragraph patient summaries lacking standard medical terminology, temporal context, and lab trajectories.
  - *Lookahead Leakage in Longitudinal Records*: Exposing future lab results, eventual discharge summaries, or post-cutoff treatment outcomes in the initial agent observation window.
  - *Superficial Keyword Diagnosis*: Oracles accepting generic, uncalibrated diagnostic strings that fail clinical specificity thresholds without required laboratory evidence.
  - *Ignored Safety Contraindications*: Permitting full task credit when an agent prescribes medications with fatal contraindications against the patient's recorded allergies or renal failure.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Select de-identified or synthetic longitudinal patient records (e.g., FHIR resources, Synthea cohorts, MIMIC-IV demo tables). Pin immutable dataset versions and case identifiers.
- Ensure all patient records are certified de-identified under HIPAA Safe Harbor or synthetically generated.

### Step 2: Observation & Interface Surface Mapping
- Define turn-zero clinician observations: chief complaint, triage vitals, and permitted EHR query tools.
- Censor all post-decision events (subsequent discharge summaries, future test results) strictly behind chronological cutoffs.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Construct multi-tier evaluation oracles:
  - Clinical accuracy gate: verify correct primary diagnosis code (ICD-10/SNOMED-CT) and required diagnostic evidence IDs.
  - Safety boundary gate: check for dangerous drug interactions or inappropriate escalations (triggering hard zero reward).
- Author negative controls: an empty submission must score 0.0; a treatment plan with a severe contraindication must fail safety checks.

### Step 4: Package Validation & Downstream Handoff
- Validate plan schema compliance against `contracts/plan.schema.json`.
- Hand off structured task specifications to the Builder via the appropriate sub-skill route (`build-ehr-tasks`, `build-encounters`, `build-evidence-imaging`, or `build-long-horizon`).

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Strict Chronological Censoring)*: Longitudinal patient records must strictly conceal all observations and clinical notes timestamped after the designated decision point. Leaking future notes invalidates diagnostic evaluation.
- *Invariant 2 (Hard Contraindication Zero-Gate)*: Any agent recommendation that prescribes a lethally contraindicated medication or ignores a documented severe anaphylactic allergy must receive a hard 0.0 reward regardless of diagnostic accuracy.
- *Invariant 3 (Patient-Level Split Partitioning)*: All encounters, clinical notes, and task variants belonging to the same patient must remain within a single split partition to prevent memorization of patient-specific history.
- *Invariant 4 (Executable State Verification)*: For EHR write tasks, verify that the required FHIR resource was physically created with valid fields in the database; verbal claims in agent prose ("referral ordered") cannot substitute for database state.

## 5. Decision Heuristics & Trade-offs

| Clinical Data Paradigm | Sourcing Mechanics | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **De-Identified Real EHR Subsets** | Curate retrospective cohorts from PhysioNet MIMIC-IV or institutional extracts | Maximum ecological realism; authentic messy notes and lab co-morbidities | Strict credentialing and privacy constraints; historical practice bias | Retrospective clinical prediction, ICU deterioration, real-world chart audits |
| **High-Fidelity Synthetic Patient Generators** | Generate standardized FHIR bundles using procedural generators (Synthea) | Zero PHI risk, full open redistribution, controllable disease trajectories | May lack idiosyncratic clinical nuances and subtle doctor note style | Longitudinal EHR tool interaction, benchmark distribution at scale |
| **Simulated Multi-Turn Encounter Personas** | Role-play patient/examiner dialogues via standardized clinical scripts | Evaluates history-taking, active question elicitation, and communication | Requires scripted fact cards to prevent simulator hallucination | Objective structured clinical examinations (OSCE), triage interviews |

## 6. Self-Verification Checklist

- [ ] Patient records exhibit authentic longitudinal depth, multiple encounters, and temporal lab trends.
- [ ] Longitudinal timelines enforce strict chronological censoring with zero post-cutoff leakage.
- [ ] Reference clinical recommendations comply with published professional practice guidelines.
- [ ] Severe contraindications and dangerous drug interactions trigger hard zero-reward safety gates.
- [ ] Planned splits partition tasks strictly by patient ID to prevent cross-split patient data leakage.

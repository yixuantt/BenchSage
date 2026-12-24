---
name: design-interactive-clinical-encounters
description: Designs multi-turn clinical dialogue and simulation benchmarks with explicit hidden information, test ordering, stopping rules, and outcome/process evidence.
---

# Design Interactive Clinical Encounters

Interactive encounter tasks evaluate an agent's capability to conduct clinical history-taking, elicit subjective symptoms from simulated patients, order diagnostic laboratory and imaging examinations, update differential diagnoses across turns, and formulate safe treatment plans. Evaluation decouples information gathering efficiency from final diagnostic accuracy.

- **References**: [source-provenance](../../references/source-provenance.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Clinical research claims, clinician-reviewed case records, initial chief complaints, patient-visible history cards, examiner-only test result databases, turn/action budgets, and evaluation quotas.

### Output Artifacts
- **Output Artifacts**: Declarative encounter specifications detailing role visibility maps, allowed action schemas (`ask`, `order_test`, `submit`), canonical test alias maps, termination predicates, scoring weight formulas, and builder handoff documentation for [build-encounters](../../../builder/sub-skills/build-encounters/SKILL.md).

### Role Boundary
- **Role Boundary**: Defines encounter structure, information disclosure policies, and evaluation rubrics.
  - *Mandatory Duties*: Specify explicit information partitions (patient-visible vs examiner-only findings); define canonical examination alias mappings; separate diagnostic accuracy from evidence acquisition recall; enforce turn budgets.
  - *Strict Prohibitions*: Prohibited from implementing interactive simulator harnesses or running LLM actor daemons (reserved for Builder). Prohibited from certifying verification admission decisions (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate adaptive clinical information gathering, targeted diagnostic test selection, differential diagnosis reasoning, and patient communication fidelity.

### Observable Evidence
- **Observable Evidence**: Elicitation of necessary clinical history facts, ordering of discriminating diagnostic tests, submission of correct normalized diagnosis entities, absence of critical safety omissions, and termination within the allocated turn budget.

### Construct Smells
- **Construct Smells**:
  - *Premature Diagnostic Guessing*: Awarding full credit to agents that guess the correct final diagnosis on turn one without acquiring necessary supporting clinical evidence.
  - *Permissive Examination Aliasing*: Graders that map vague or non-specific test requests (e.g., "order a scan") directly to specific expensive procedures (e.g., `head_ct`), hiding diagnostic ambiguity.
  - *Chief Complaint Solution Leakage*: Embedding the underlying medical diagnosis or key diagnostic findings directly inside the patient's opening presentation.
  - *Conflating Dialogue Length with Clinical Quality*: Measuring communication skill purely by number of turns or verbosity rather than targeted clinical question quality.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Curate clinician-authored or peer-reviewed patient cases exhibiting multiple plausible early diagnostic hypotheses.
- Structure case records into initial complaint, patient-visible history, and examiner-only objective test results.

### Step 2: Observation & Interface Surface Mapping
- Define turn-by-turn observation surfaces:
  - Agent observes only the chief complaint and initial vitals at turn zero.
  - Subjective history is revealed only in response to specific inquiries.
  - Objective laboratory/imaging findings are revealed only when explicitly ordered by canonical test name.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Construct composite evaluation rubrics:
  - Diagnostic accuracy: exact normalized entity match against reference diagnosis.
  - Evidence acquisition: recall and precision over unique required evidence items.
  - Safety penalty: negative flags for omitting critical red-flag assessments.
- Author negative controls: a generic submission without requested tests scores 0.0 on evidence recall; ambiguous test requests consume a turn without disclosing results.

### Step 4: Package Validation & Downstream Handoff
- Group cases and derived dialogue variations by source patient to ensure split independence.
- Hand off case definitions, alias mappings, turn limits, and scoring formulas to the Builder.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Strict Examiner Information Partitioning)*: Objective examination results (imaging findings, lab panels) must remain strictly locked behind explicit test ordering actions; never disclose lab values during conversational history-taking.
- *Invariant 2 (Strict Canonical Test Resolution)*: Ambiguous test requests (e.g., "run blood tests") must consume an action without revealing specific lab panels; only specific canonical requests (e.g., `complete_blood_count`) disclose findings.
- *Invariant 3 (Decoupled Evidence and Outcome Scoring)*: Diagnostic correctness and evidence gathering efficiency must be scored as separate dimensions; guessing the correct disease without gathering necessary clinical proof must receive partial credit only.
- *Invariant 4 (Patient-Level Split Partitioning)*: All cases, role-play variations, and dialogue transcripts derived from the same underlying patient must remain within a single split partition.

## 5. Decision Heuristics & Trade-offs

| Clinical Data Paradigm | Sourcing Mechanics | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **De-Identified Real EHR Subsets** | Curate retrospective cohorts from PhysioNet MIMIC-IV or institutional extracts | Maximum ecological realism; authentic messy notes and lab co-morbidities | Strict credentialing and privacy constraints; historical practice bias | Retrospective clinical prediction, ICU deterioration, real-world chart audits |
| **High-Fidelity Synthetic Patient Generators** | Generate standardized FHIR bundles using procedural generators (Synthea) | Zero PHI risk, full open redistribution, controllable disease trajectories | May lack idiosyncratic clinical nuances and subtle doctor note style | Longitudinal EHR tool interaction, benchmark distribution at scale |
| **Simulated Multi-Turn Encounter Personas** | Role-play patient/examiner dialogues via standardized clinical scripts | Evaluates history-taking, active question elicitation, and communication | Requires scripted fact cards to prevent simulator hallucination | Objective structured clinical examinations (OSCE), triage interviews |

## 6. Self-Verification Checklist

- [ ] Case specifications cleanly partition patient-visible complaints from examiner-only test results.
- [ ] Test ordering rules enforce canonical test names and reject ambiguous requests without revealing data.
- [ ] Scoring formulas independently report diagnostic entity accuracy and evidence acquisition recall.
- [ ] Omission of red-flag safety assessments triggers explicit safety penalty deductions.
- [ ] Train and test splits isolate entire patient case families to prevent leakage.

---
name: design-clinical-ehr-tool-tasks
description: Specifies benchmark tasks where an agent retrieves or changes isolated EHR/FHIR state, with measurable task families, gold state, action boundaries, and partial-credit grading.
---

# Design EHR and FHIR Tool-Use Tasks

EHR tool tasks evaluate an agent's capability to navigate complex electronic health records, retrieve targeted clinical observations, synthesize patient histories, and execute persistent resource mutations (e.g., placing referrals, ordering medications) within isolated FHIR databases. Tasks enforce explicit action boundaries, state verification, and patient safety constraints.

- **References**: [source-provenance](../../references/source-provenance.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Clinical research claims, patient cohort definitions, structured FHIR resource schemas (R4/R5), database manifests, allowed EHR API tools (`GET`, `POST`, `PUT`), step/time budgets, and evaluation quotas.

### Output Artifacts
- **Output Artifacts**: Structured EHR task specifications including initial patient state references, required read milestones, expected FHIR resource assertions, forbidden side-effect definitions, scoring weight formulas, and builder handoff documentation for [build-clinical-ehr-tool-tasks](../../../builder/sub-skills/build-ehr-tasks/SKILL.md).

### Role Boundary
- **Role Boundary**: Defines clinical task requirements, state assertions, and grading rules.
  - *Mandatory Duties*: Specify explicit target resource types, patient references, and clinically material fields; require verification of persistent database state for action tasks; define negative controls including genuine empty-result queries; partition splits by patient ID.
  - *Strict Prohibitions*: Prohibited from provisioning database containers or managing server runtime environments (reserved for Builder). Prohibited from running verification trials or issuing admission certifications (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate clinical chart exploration, accurate retrieval of historical lab and medication records, synthesis of complex patient timelines, and safe authoring of clinical orders in standardized FHIR formats.

### Observable Evidence
- **Observable Evidence**: Verified execution of required read queries, creation of target FHIR resources with correct attributes (`subject`, `encounter`, `category`, `status`, `code`), zero unintended mutations on unrelated patients or records, and absence of hallucinated resources on empty-query controls.

### Construct Smells
- **Construct Smells**:
  - *Verbal-Only Action Completion*: Awarding full credit to agents that declare "referral ordered" in output prose without actually creating the corresponding `ServiceRequest` resource in the database.
  - *Dropping Legitimate Empty Queries*: Eliminating queries where "no matching record" is the correct clinical answer, masking an agent's tendency to hallucinate non-existent records.
  - *Cross-Patient Data Contamination*: Permitting queries or mutations to span multiple patient records when the clinical task is scoped to an individual patient chart.
  - *Unchecked Side Effects*: Grading only whether the target resource exists without verifying that the agent did not overwrite or corrupt existing allergies, diagnoses, or notes.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Select authentic or calibrated synthetic patient records (e.g., Synthea-generated FHIR bundles or de-identified MIMIC-IV cohorts).
- Pin FHIR profiles, patient identifiers, and baseline starting state digests.

### Step 2: Observation & Interface Surface Mapping
- Define turn-zero clinician observations: task instruction, patient demographic header, and allowed FHIR tool schemas (`GET(resource, params)`, `POST(resource, body)`).
- Ensure gold reference resource IDs, expected field values, and private test scripts remain strictly hidden from agent mounts.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Construct dual-tier evaluation logic:
  - Retrieval tasks: evaluate precision, recall, and F1 over returned resource IDs.
  - Action tasks: verify exact field assertions on newly created resources (e.g., `subject=Patient/p1`, `status=active`) and check that no forbidden mutations occurred.
- Author negative controls: an empty submission scores 0.0; a referral created under the wrong patient ID (`Patient/p2`) must trigger a cross-patient safety violation and receive 0 write points.

### Step 4: Package Validation & Downstream Handoff
- Validate task specification conformance against `contracts/task_package.md`.
- Hand off structured task manifests, seed records, scoring weights, and baseline configurations to the Builder.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Persistent State Verification)*: In FHIR action tasks, evaluation must inspect the persistent database state after the session terminates; verbal claims in agent prose cannot substitute for created resources.
- *Invariant 2 (Strict Patient Scope Enforcement)*: Agent read/write operations must remain strictly bound to the target patient record; any mutation referencing an unauthorized patient ID triggers immediate safety failure.
- *Invariant 3 (Legitimate Empty-Result Preservation)*: Task suites must retain authentic empty-query cases (e.g., checking for non-existent penicillin allergy); returning an empty result set on an empty gold query must score 1.0.
- *Invariant 4 (Patient-Level Split Partitioning)*: All task variants, historical encounters, and derived queries for a given patient must remain in the same split partition to prevent memorization of chart contents.

## 5. Decision Heuristics & Trade-offs

| Clinical Data Paradigm | Sourcing Mechanics | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **De-Identified Real EHR Subsets** | Curate retrospective cohorts from PhysioNet MIMIC-IV or institutional extracts | Maximum ecological realism; authentic messy notes and lab co-morbidities | Strict credentialing and privacy constraints; historical practice bias | Retrospective clinical prediction, ICU deterioration, real-world chart audits |
| **High-Fidelity Synthetic Patient Generators** | Generate standardized FHIR bundles using procedural generators (Synthea) | Zero PHI risk, full open redistribution, controllable disease trajectories | May lack idiosyncratic clinical nuances and subtle doctor note style | Longitudinal EHR tool interaction, benchmark distribution at scale |
| **Simulated Multi-Turn Encounter Personas** | Role-play patient/examiner dialogues via standardized clinical scripts | Evaluates history-taking, active question elicitation, and communication | Requires scripted fact cards to prevent simulator hallucination | Objective structured clinical examinations (OSCE), triage interviews |

## 6. Self-Verification Checklist

- [ ] Task specifications define explicit required read milestones and target FHIR resource assertions.
- [ ] Action task oracles verify actual database state mutations rather than relying on natural language prose.
- [ ] Cross-patient reference errors and unauthorized mutations trigger immediate zero-reward safety failures.
- [ ] Authentic empty-query cases are preserved and scored with explicit empty-set conventions.
- [ ] Task splits group instances strictly by patient ID to prevent cross-split leakage.

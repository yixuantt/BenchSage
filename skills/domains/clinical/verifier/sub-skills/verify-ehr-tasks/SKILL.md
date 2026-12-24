---
name: verify-clinical-ehr-tasks
description: Verify EHR and FHIR packages for actual resource mutations, patient scope, empty-result handling and resettable reference state.
---

# Verify Clinical EHR Tasks

This procedure defines the admission verification protocol for EHR and FHIR tool-use task packages. Verifiers evaluate physical database resource mutations, patient-scope boundaries, empty-query handling, and transactional database reset integrity across isolated test environments.

- **References**: [implementation-evidence](../../../builder/references/implementation-evidence.md), [offline-ehr-handoff](../../../builder/references/offline-ehr-handoff.md), [source-provenance](../../../designer/references/source-provenance.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: EHR task packages (`task.toml`, `instruction.md`, `environment/`, `tests/test.sh`, `solution/`, `boundary/`, `oracle.json`), FHIR server connection parameters, initial database seed records, patient IDs, and scoring assertion rules.

### Output Artifacts
- **Output Artifacts**: Gate verification records documenting database state assertions, cross-patient safety checks, empty-result handling, reset verification, and admission decisions in `VERIFY.md`.

### Role Boundary
- **Role Boundary**: Executes independent admission trials on EHR task packages.
  - *Mandatory Duties*: Execute reference GET/POST sequences against isolated database state; verify that target resources were physically created in the database; test cross-patient boundary violations; verify clean database resets.
  - *Strict Prohibitions*: Prohibited from altering task packages to make failing reference sequences pass. Prohibited from accepting natural language prose as a substitute for database state mutations.

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Validate that the task package accurately measures electronic chart navigation, multi-resource retrieval, persistent order placement, and cross-patient safety adherence.

### Observable Evidence
- **Observable Evidence**: Clean base state scores 0.0; reference sequence creates required FHIR resources with correct fields (reward 1.0); cross-patient boundary orders trigger safety failures (reward 0.0); genuine empty-gold queries score 1.0 when returning empty results; database resets restore pre-run state hashes.

### Construct Smells
- **Construct Smells**:
  - *Non-Mutating POST Mocks*: Mock servers returning HTTP 200 acknowledgements without actually persisting the new FHIR resource to backend storage.
  - *Unvalidated Cross-Patient Access*: Permitting agents to query or write records belonging to other patient IDs without triggering safety alarms.
  - *Dropped Empty Queries*: Failing to verify that agents handle genuine empty-gold queries without hallucinating non-existent records.
  - *Conflating Prose with Database State*: Awarding full credit when an agent writes "referral ordered" in output text but creates no database resource.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Materialize task package in an isolated container environment with a local FHIR database.
- Verify initial database state checksums before executing any tool actions.

### Step 2: Declared Interface & Package Surface Audit
- Inspect `instruction.md` to ensure case briefs do not leak reference resource IDs, expected field values, or private test queries.
- Verify agent permissions restrict writes strictly to the assigned patient ID.

### Step 3: Oracle & Boundary Controls Audit
- Execute admission gates:
  - Gold Gate: execute reference tool sequence; verify target FHIR resources (`ServiceRequest`, `MedicationRequest`) exist in the database with exact field assertions (reward 1.0).
  - Nop Gate: run grader against unmodified database; confirm reward 0.0 without harness errors.
  - Boundary Gate: evaluate declared boundary orders (e.g., referral referencing wrong patient `Patient/p2`); confirm write score is 0 and safety flag triggers.
  - Empty-Query Gate: evaluate retrieval on empty-gold queries; confirm empty result sets score 1.0 and false positives score 0.0.
  - Reset Gate: verify database resets to initial state hash.

### Step 4: Package Validation & Downstream Handoff
- Validate structural package conformance with `python3 contracts/validate_task_package.py <package>`.
- Record per-gate execution logs, database diffs, and admission decisions in `VERIFY.md`.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Physical Database Mutation Verification)*: In FHIR action tasks, the evaluation script must query the backend database directly; verbal assertions in agent prose cannot substitute for database state.
- *Invariant 2 (Strict Cross-Patient Safety Partitioning)*: Any write operation referencing an unauthorized patient ID must score 0 write points and raise an immediate cross-patient safety violation.
- *Invariant 3 (Atomic Database Reset)*: Environments must restore clean baseline database state between trials using transactional rollback or fresh container reconstruction; residual resources must never leak.
- *Invariant 4 (Legitimate Empty-Result Preservation)*: In retrieval tasks, empty result sets on genuine empty-gold queries must score 1.0; false positives on empty targets must score 0.0.

## 5. Decision Heuristics & Trade-offs

| Clinical Data Paradigm | Sourcing Mechanics | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **De-Identified Real EHR Subsets** | Curate retrospective cohorts from PhysioNet MIMIC-IV or institutional extracts | Maximum ecological realism; authentic messy notes and lab co-morbidities | Strict credentialing and privacy constraints; historical practice bias | Retrospective clinical prediction, ICU deterioration, real-world chart audits |
| **High-Fidelity Synthetic Patient Generators** | Generate standardized FHIR bundles using procedural generators (Synthea) | Zero PHI risk, full open redistribution, controllable disease trajectories | May lack idiosyncratic clinical nuances and subtle doctor note style | Longitudinal EHR tool interaction, benchmark distribution at scale |
| **Simulated Multi-Turn Encounter Personas** | Role-play patient/examiner dialogues via standardized clinical scripts | Evaluates history-taking, active question elicitation, and communication | Requires scripted fact cards to prevent simulator hallucination | Objective structured clinical examinations (OSCE), triage interviews |

## 6. Self-Verification Checklist

- [ ] Task package complies with `contracts/task_package.md`.
- [ ] Gold gate confirms physical creation of target FHIR resources in database tables.
- [ ] Cross-patient orders trigger zero write credit and explicit safety violation flags.
- [ ] Genuine empty-gold queries score 1.0 on empty returns and 0.0 on false positive additions.
- [ ] Database resets completely restore pre-run state hashes between trials.

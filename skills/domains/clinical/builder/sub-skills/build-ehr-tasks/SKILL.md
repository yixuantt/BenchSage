---
name: build-clinical-ehr-tool-tasks
description: Materializes EHR/FHIR benchmark handoffs as isolated patient state, strict read/write tool execution, reference-state grading, and task-level audit records.
---

# Build EHR and FHIR Tool-Use Tasks

This procedure guides builders in materializing EHR/FHIR benchmark handoffs into isolated patient databases, configuring transactional REST/MCP tool execution harnesses, implementing reference-state evaluation scripts, and capturing structured audit trails conforming to `contracts/task_package.md`.

- **References**: [implementation-evidence](../../references/implementation-evidence.md), [offline-ehr-handoff](../../references/offline-ehr-handoff.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Designer EHR task specifications (`SYN-EHR-01` schema), raw FHIR patient bundles, database connection parameters, allowed tool schemas (`GET`, `POST`), step budgets, and checkpoint scoring formulas.

### Output Artifacts
- **Output Artifacts**: Complete task package conforming to `contracts/task_package.md`, containing `task.toml`, `instruction.md`, `environment/` (Dockerfile, database initialization scripts), `tests/test.sh` (FHIR state inspector), `solution/` (reference FHIR API call sequence), `boundary/` (faulty orders), and `oracle.json`.

### Role Boundary
- **Role Boundary**: Implements database containers, tool adapters, and automated state-evaluation scripts.
  - *Mandatory Duties*: Deploy isolated FHIR servers with pre-seeded patient records; enforce strict patient-scope query validation; execute state-checking oracles directly against database tables; implement atomic reset mechanisms.
  - *Strict Prohibitions*: Prohibited from altering designer patient records or modifying scenario scoring formulas. Prohibited from certifying verification admission decisions (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate clinical record retrieval, multi-resource chart navigation, persistent order placement, and cross-patient safety compliance in EHR tool tasks.

### Observable Evidence
- **Observable Evidence**: Grader scripts independently query the FHIR database post-execution, verifying the existence and exact field attributes of newly created resources (`ServiceRequest`, `MedicationRequest`), confirming zero unintended side-effect mutations, and logging reward `1.0` for reference sequences.

### Construct Smells
- **Construct Smells**:
  - *Non-Mutating POST Mocks*: Deploying mock servers that return HTTP 200 acknowledgements without actually committing the new FHIR resource to the database.
  - *Unvalidated Cross-Patient Queries*: Permitting agents to query or write records belonging to other patient IDs without triggering safety alarms.
  - *Silent Failure on Unparseable Calls*: Aborting entire test runs on invalid tool syntax rather than penalizing one step and returning a structured error.
  - *Conflating Retrieval with Action*: Awarding full credit for natural language answers describing an order without verifying database state mutation.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Seed the container database (HAPI FHIR, SQLite, or PostgreSQL) with isolated patient records (`Patient/p1`, `Encounter/e1`, `DocumentReference/d1`).
- Verify database readiness and record baseline pre-run cryptographic hashes of all tables.

### Step 2: Observation & Interface Surface Mapping
- Author `instruction.md` detailing the clinical case, patient demographic header, and allowed tool endpoints.
- Ensure reference tool call traces and expected field values remain strictly in protected directories (`/solution/`, `/tests/`).

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Implement `tests/test.sh`:
  - Enforce `set -eo pipefail`.
  - Check required read operations from execution trace logs.
  - Query backend database: assert created resource matches required fields (`subject=Patient/p1`, `status=active`, etc.).
  - Check absence of unintended mutations on other patient tables.
  - Write outcome reward (`1.0` or `0.0`) to `/logs/verifier/reward.txt`.
- Author reference solution under `solution/` achieving full credit.
- Author negative boundary controls under `boundary/` (e.g., wrong patient ID `Patient/p2`) and verify expected failure rewards in `oracle.json`.

### Step 4: Package Validation & Downstream Handoff
- Validate package structure with `python3 contracts/validate_task_package.py <package>`.
- Perform trial run verifying base falsification, reference passage, and boundary rejection.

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

- [ ] Task packaging conforms strictly to `contracts/task_package.md`.
- [ ] Evaluation harness independently queries backend database tables for physical resource creation.
- [ ] Cross-patient reference errors trigger zero write credit and explicit safety flags.
- [ ] Database resets completely restore pre-run state hashes between trials.
- [ ] Reference sequence achieves 1.0 reward, empty submission scores 0.0, and boundary cases fail cleanly.

---
name: clinical-benchmark-builder
description: Implements clinical-agent benchmark handoffs as versioned datasets, isolated clinical environments, agent/tool interfaces, auditable graders, and reproducible run artifacts.
---

# Build Clinical Benchmarks

The clinical benchmark builder materializes design specifications into reproducible clinical benchmark task packages conforming to `contracts/task_package.md`. Builders configure isolated EHR/FHIR database containers, implement medical tool interfaces, enforce strict chronological data censoring, and construct multi-tier clinical grading harnesses with hard patient safety boundaries.

- **Sub-skills**: [build-ehr-tasks](sub-skills/build-ehr-tasks/SKILL.md), [build-encounters](sub-skills/build-encounters/SKILL.md), [build-evidence-imaging](sub-skills/build-evidence-imaging/SKILL.md), [build-long-horizon](sub-skills/build-long-horizon/SKILL.md).
- **References**: [implementation-evidence](references/implementation-evidence.md), [offline-ehr-handoff](references/offline-ehr-handoff.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Designer handoff specifications, patient datasets (FHIR bundles, MIMIC-IV extracts, Synthea cohorts), medical imaging files, diagnostic test ontologies, scoring formulas, and environment resource limits from `contracts/plan.schema.json`.

### Output Artifacts
- **Output Artifacts**: Self-contained task packages containing `task.toml`, `instruction.md`, `environment/` (Dockerfile, database seeding scripts, workspace checkout), `tests/test.sh` (clinical grader invoker), `solution/` (reference clinical trajectory or order), `boundary/` (contraindicated or incomplete orders), `oracle.json` (admission gates), and provenance metadata.

### Role Boundary
- **Role Boundary**: Implements database containers, tool adapters, and automated clinical verification harnesses.
  - *Mandatory Duties*: Deploy isolated FHIR/database servers with transactional rollback or container per-task isolation; enforce strict temporal cutoffs hiding post-decision patient data; implement hard zero-reward safety gates for lethal contraindications; author verified boundary controls.
  - *Strict Prohibitions*: Prohibited from altering designer clinical hypotheses or relaxing medical safety constraints. Prohibited from certifying verification admission decisions (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate clinical reasoning, longitudinal EHR chart navigation, differential diagnosis elicitation, multi-modal evidence synthesis, and safe medication and procedure ordering.

### Observable Evidence
- **Observable Evidence**: Verified FHIR resource state mutations (`ServiceRequest`, `MedicationRequest`, `Condition`), extraction of required clinical evidence items without ungrounded hallucinations, concordance with published clinical practice guidelines, and zero fatal drug-drug or drug-disease contraindications in agent deliverables.

### Construct Smells
- **Construct Smells**:
  - *Brief Synthetic Patient Notes*: Authoring tasks around miniature single-paragraph patient descriptions lacking standard medical terminology, temporal context, and lab trajectories.
  - *Unrecorded Mock POSTs*: Using mock API endpoints that acknowledge write requests without actually persisting the created resources in backend database storage.
  - *Future Information Leakage*: Permitting patient records to include notes, laboratory results, or outcome flags dated after the declared prediction cutoff.
  - *Soft-Pedaling Severe Contraindications*: Awarding partial credit to treatment plans that prescribe lethally contraindicated medications alongside correct supportive care.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Materialize patient records (FHIR bundles or database tables) inside container definitions. Pre-populate seed databases and verify initial state checksums.
- Confirm patient records are certified de-identified or synthetically generated.

### Step 2: Observation & Interface Surface Mapping
- Author `instruction.md` presenting the clinical case brief, patient demographic header, and allowed tool schemas (`GET`, `POST`, `order_test`).
- Ensure reference treatment plans, gold test answers, and private evaluator probes reside strictly in protected directories (`/solution/`, `/tests/`).

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Implement `tests/test.sh`:
  - Enforce `set -eo pipefail`.
  - Evaluate diagnostic entity accuracy and required evidence IDs.
  - Inspect backend database tables for physical creation of required FHIR resources with correct attributes.
  - Evaluate safety gate: zero reward immediately if lethal contraindications are present.
  - Write the oracle-defined outcome reward to `/logs/verifier/reward.txt`: gold `1.0`, nop `0.0`, boundary rewards as the numeric values declared in `oracle.json` (partial credit allowed) for this benchmark.
- Author reference solution under `solution/` achieving 1.0 reward.
- Author negative boundary controls under `boundary/` (e.g., contraindicated medication, referral to wrong patient ID) and record expected failure rewards in `oracle.json`.

### Step 4: Package Validation & Downstream Handoff
- Validate package structure with `python3 contracts/validate_task_package.py <package>`.
- Perform trial run verifying base falsification, reference passage, and boundary rejection.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Build-Time Chronological Censoring)*: When seeding longitudinal environments, implement the censoring layer so all observations and chart notes dated after the decision instant are excluded from every exposed view, index, and API response; future event leakage invalidates the build.
- *Invariant 2 (Hard Contraindication Zero-Gate Construction)*: Implement the safety gate so any treatment recommendation that prescribes a lethally contraindicated medication or ignores a documented severe allergy short-circuits to a hard 0.0 reward before partial-credit scoring runs.
- *Invariant 3 (Transactional Reset Implementation)*: Build EHR environments with clean state reset between trials via container recreation or transactional rollback scripts; verify during build that residual patient records from previous runs cannot contaminate subsequent evaluations.
- *Invariant 4 (Physical Database State Checks in Graders)*: In FHIR action tasks, implement the evaluation script to query the database directly for physical creation of the required resource with correct attributes; never grade from natural language assertions in agent prose.

## 5. Decision Heuristics & Trade-offs

| Implementation Strategy | How It Materializes the Task | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **Containerized FHIR Server + Seeded Database** | Run HAPI FHIR or SQLite-backed stores per task with seed scripts and transactional rollback | Authentic write semantics and physical state verification; clean per-trial reset | Heavier image build and startup cost per episode | Medication/ordering tasks requiring physical resource mutations |
| **Pinned Snapshot of Real Records** | Freeze a versioned MIMIC-IV/Synthea extract with checksums and precomputed cutoff views | Maximum ecological realism; zero generation drift | Licensing constraints; fixed case distribution limits scaling | Retrospective prediction and chart-audit tasks on authentic messy data |
| **Procedural Generator (Synthea) Pipeline** | Generate FHIR bundles deterministically from pinned seeds at build time | Zero PHI risk; controllable disease trajectories; scales to large case counts | May lack idiosyncratic note style; requires calibration against real cohorts | Distribution-scale longitudinal EHR interaction benchmarks |
| **Scripted Encounter Simulator** | Implement patient/examiner personas as deterministic fact-card state machines | Reproducible multi-turn dialogues; direct history-taking evaluation | Hallucination risk if personas are LLM-driven without pinned scripts | OSCE-style interviews and triage dialogue tasks |

## 6. Self-Verification Checklist

- [ ] Task package conforms strictly to `contracts/task_package.md`.
- [ ] Evaluation harness executes against isolated EHR database containers with atomic reset.
- [ ] Grader scripts query physical database state rather than parsing natural language text.
- [ ] Lethal drug contraindications trigger hard zero-reward safety gate terminations.
- [ ] Reference clinical trajectory scores 1.0, empty submission scores 0.0, and boundary cases fail cleanly.

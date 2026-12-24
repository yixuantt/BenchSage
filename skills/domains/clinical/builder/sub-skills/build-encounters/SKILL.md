---
name: build-interactive-clinical-encounters
description: Builds encounter benchmarks from case records into role-scoped patient/examiner interactions, auditable episode traces, diagnosis scores, and process evidence.
---

# Build Interactive Clinical Encounters

This procedure specifies how builders implement multi-turn clinical encounter benchmarks conforming to `contracts/task_package.md`. Builders convert clinical cases into role-scoped interaction packets, construct deterministic patient and examiner simulation state machines, enforce turn budgets, and capture auditable multi-turn interaction traces.

- **References**: [implementation-evidence](../../references/implementation-evidence.md), [offline-ehr-handoff](../../references/offline-ehr-handoff.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Designer encounter specifications (`SYN-H01` schema), canonical case records, role-specific visibility tables, examination alias dictionaries, turn limits, and composite scoring formulas.

### Output Artifacts
- **Output Artifacts**: Complete task package conforming to `contracts/task_package.md`, containing `task.toml`, `instruction.md`, `environment/` (Dockerfile, state-machine scripts), `tests/test.sh` (trace and outcome evaluator), `solution/` (reference interaction trajectory), `boundary/` (faulty trajectories), and `oracle.json`.

### Role Boundary
- **Role Boundary**: Implements simulation state machines, role-scoped observation packets, and trace evaluation scripts.
  - *Mandatory Duties*: Isolate role-specific packets (`doctor-visible.json`, `patient-script.json`, `examiner-key.json`); enforce strict canonical test alias resolution; capture append-only interaction traces; implement clean per-episode state reset.
  - *Strict Prohibitions*: Prohibited from altering designer case facts or expanding allowable test aliases. Prohibited from certifying verification admission decisions (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate targeted medical history-taking, discriminating test ordering, differential diagnosis formulation, and communication quality in clinical encounters.

### Observable Evidence
- **Observable Evidence**: Grader scripts independently parse interaction traces, verifying that required subjective facts were elicited, canonical tests were ordered, normalized diagnosis entities match reference keys, and safety criteria were satisfied within the turn budget.

### Construct Smells
- **Construct Smells**:
  - *Premature Diagnostic Guessing*: Awarding full credit to agents that guess the correct final diagnosis on turn one without acquiring necessary supporting clinical evidence.
  - *Permissive Examination Aliasing*: Graders that map vague or non-specific test requests (e.g., "order a scan") directly to specific expensive procedures (e.g., `head_ct`), hiding diagnostic ambiguity.
  - *Role-Packet Information Leakage*: Supplying a single master JSON file to the agent container and attempting to hide examiner fields via client-side code rather than physical role isolation.
  - *Unrecorded Dialogue Actions*: Omitting structured trace logging, preventing evaluators from auditing whether diagnosis was deduced or randomly guessed.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Load canonical patient case records. Verify de-identification and clinical consistency across history, vitals, and examination findings.
- Generate physical role-specific files: `doctor-visible.json`, `patient-script.json`, `examiner-key.json`.

### Step 2: Observation & Interface Surface Mapping
- Configure the encounter state machine:
  - Turn zero: expose chief complaint and patient demographic header.
  - `ask(fact_id)`: returns fact from patient script if present; returns "I don't know" otherwise.
  - `order_test(test_id)`: resolves canonical test name; returns examination findings if matched.
  - `submit(diagnosis, rationale)`: terminates encounter and logs final submission.
- Ensure examiner keys and diagnostic ground-truth remain strictly inaccessible to the agent.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Implement `tests/test.sh`:
  - Enforce `set -eo pipefail`.
  - Parse execution trace: verify turns consumed <= budget and count invalid action calls.
  - Evaluate evidence recall: check unique requested gold evidence items (`onset`, `weakness`, `head_ct`).
  - Evaluate diagnosis entity match (normalized string or ICD-10 code).
  - Write outcome reward (`1.0` or `0.0`) to `/logs/verifier/reward.txt`.
- Author reference interaction trace under `solution/` achieving 1.0 reward.
- Author negative boundary controls under `boundary/` (e.g., ambiguous test request "scan", omitted head CT) and verify declared failure rewards in `oracle.json`.

### Step 4: Package Validation & Downstream Handoff
- Validate package structure with `python3 contracts/validate_task_package.py <package>`.
- Perform trial run verifying base falsification, reference passage, and boundary rejection.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Physical Role-Packet Isolation)*: Never deliver a unified case record to the agent; patient scripts, examiner test findings, and grading keys must reside in separate files with restricted read permissions.
- *Invariant 2 (Strict Canonical Test Resolution)*: Ambiguous test names (e.g., "scan", "blood test") must consume a turn without revealing specific examination findings; test resolution must enforce unambiguous alias mappings.
- *Invariant 3 (Decoupled Evidence and Outcome Scoring)*: Diagnostic accuracy and evidence acquisition efficiency must be scored as independent dimensions; guessing the correct disease without gathering necessary clinical proof must receive partial credit only.
- *Invariant 4 (Complete Transcript Auditability)*: The execution harness must log an append-only JSON transcript containing all raw agent utterances, parsed tool actions, simulator responses, and elapsed turn counts.

## 5. Decision Heuristics & Trade-offs

| Clinical Data Paradigm | Sourcing Mechanics | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **De-Identified Real EHR Subsets** | Curate retrospective cohorts from PhysioNet MIMIC-IV or institutional extracts | Maximum ecological realism; authentic messy notes and lab co-morbidities | Strict credentialing and privacy constraints; historical practice bias | Retrospective clinical prediction, ICU deterioration, real-world chart audits |
| **High-Fidelity Synthetic Patient Generators** | Generate standardized FHIR bundles using procedural generators (Synthea) | Zero PHI risk, full open redistribution, controllable disease trajectories | May lack idiosyncratic clinical nuances and subtle doctor note style | Longitudinal EHR tool interaction, benchmark distribution at scale |
| **Simulated Multi-Turn Encounter Personas** | Role-play patient/examiner dialogues via standardized clinical scripts | Evaluates history-taking, active question elicitation, and communication | Requires scripted fact cards to prevent simulator hallucination | Objective structured clinical examinations (OSCE), triage interviews |

## 6. Self-Verification Checklist

- [ ] Task packaging conforms strictly to `contracts/task_package.md`.
- [ ] Role packets (`doctor-visible.json`, `patient-script.json`, `examiner-key.json`) are physically partitioned.
- [ ] Ambiguous test requests consume turns without leaking objective findings.
- [ ] Evaluation harness independently evaluates diagnostic accuracy and evidence recall.
- [ ] Reference trajectory achieves 1.0 reward, empty run scores 0.0, and boundary cases fail cleanly.

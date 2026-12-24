---
name: verify-interactive-clinical-encounters
description: Verify encounter packages for role-packet isolation, alias-matching integrity, trace completeness and reproducible reset.
---

# Verify Interactive Clinical Encounters

This procedure defines the admission verification protocol for interactive clinical encounter task packages. Verifiers evaluate physical role-packet isolation, audit canonical test alias resolution, inspect append-only interaction traces, and confirm simulation state machine reset determinism across multi-turn clinical episodes.

- **References**: [implementation-evidence](../../../builder/references/implementation-evidence.md), [offline-ehr-handoff](../../../builder/references/offline-ehr-handoff.md), [source-provenance](../../../designer/references/source-provenance.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Encounter task packages (`task.toml`, `instruction.md`, `environment/`, `tests/test.sh`, `solution/`, `boundary/`, `oracle.json`), role-scoped files (`doctor-visible.json`, `patient-script.json`, `examiner-key.json`), alias dictionaries, and trace schemas.

### Output Artifacts
- **Output Artifacts**: Gate verification records documenting role isolation audits, alias matching tests, evidence recall checks, diagnostic accuracy scores, reset verification, and admission decisions in `VERIFY.md`.

### Role Boundary
- **Role Boundary**: Executes independent admission trials on clinical encounter task packages.
  - *Mandatory Duties*: Verify physical isolation between doctor and examiner files; test ambiguous test requests to ensure zero data disclosure; evaluate reference interaction trajectories; confirm turn limit enforcement and clean state resets.
  - *Strict Prohibitions*: Prohibited from altering case facts or expanding alias tables to make failing trajectories pass. Prohibited from ignoring safety critical omissions.

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Validate that the encounter package accurately assesses clinical history-taking, discriminating diagnostic test ordering, differential diagnosis reasoning, and patient safety adherence.

### Observable Evidence
- **Observable Evidence**: Clean base state scores 0.0; reference interaction trace gathers required gold evidence and submits matching normalized diagnosis (reward 1.0); ambiguous test requests fail to disclose findings; omission of critical red-flag assessments triggers explicit safety penalty deductions.

### Construct Smells
- **Construct Smells**:
  - *Premature Diagnostic Guessing*: Awarding full credit to agents that guess the correct final diagnosis on turn one without acquiring necessary supporting clinical evidence.
  - *Permissive Examination Aliasing*: Graders that map vague or non-specific test requests (e.g., "order a scan") directly to specific expensive procedures (e.g., `head_ct`), hiding diagnostic ambiguity.
  - *Role-Packet Information Leakage*: Supplying a single master JSON file to the agent container and attempting to hide examiner fields via client-side code rather than physical role isolation.
  - *Unrecorded Dialogue Actions*: Omitting structured trace logging, preventing evaluators from auditing whether diagnosis was deduced or randomly guessed.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Materialize the encounter task package inside an isolated container environment.
- Confirm role-specific files (`doctor-visible.json`, `patient-script.json`, `examiner-key.json`) are physically partitioned.

### Step 2: Declared Interface & Package Surface Audit
- Inspect `instruction.md` to ensure chief complaints and patient prompts do not leak hidden diagnostic entities or examiner test results.
- Verify agent permissions prevent access to examiner keys and reference solution scripts.

### Step 3: Oracle & Boundary Controls Audit
- Execute admission gates:
  - Gold Gate: execute reference interaction trajectory; verify all gold evidence items acquired and normalized diagnosis matches (reward 1.0).
  - Nop Gate: run grader without agent interactions; confirm reward 0.0 without harness errors.
  - Boundary Gate: submit ambiguous test requests (e.g., "scan"); confirm action consumes a turn without disclosing objective results.
  - Safety Gate: evaluate trajectory omitting critical red-flag assessments; confirm safety penalty deductions are enforced.
  - Reset Gate: verify simulation state resets to initial state hash between episodes.

### Step 4: Package Validation & Downstream Handoff
- Validate structural package conformance with `python3 contracts/validate_task_package.py <package>`.
- Record per-gate execution logs, trace audits, and admission decisions in `VERIFY.md`.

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

- [ ] Task package complies with `contracts/task_package.md`.
- [ ] Role packets (`doctor-visible.json`, `patient-script.json`, `examiner-key.json`) are physically isolated.
- [ ] Ambiguous test requests consume turns without leaking objective findings.
- [ ] Evaluation harness independently checks diagnostic accuracy and evidence recall.
- [ ] Reference trajectory scores 1.0, empty submission scores 0.0, and boundary cases fail cleanly.

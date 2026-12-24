---
name: clinical-benchmark-verifier
description: Verify clinical task packages by routing their declared mechanisms to production-path probes and identifying invalid references, leakage, scoring errors and reset gaps.
---

# Verify Clinical Task Packages

The clinical benchmark verifier executes independent, multi-gate admission audits on clinical task packages conforming to `contracts/task_package.md` and the spine verifier protocol. Verifiers evaluate longitudinal patient records, FHIR state mutations, multi-turn diagnostic dialogues, and medical image reasoning across Gold, Nop, Boundary, Censoring, Reset, Visibility, and Construct Validity gates.

- **Sub-skills**: [verify-ehr-tasks](sub-skills/verify-ehr-tasks/SKILL.md), [verify-encounters](sub-skills/verify-encounters/SKILL.md), [verify-evidence-imaging](sub-skills/verify-evidence-imaging/SKILL.md), [verify-long-horizon](sub-skills/verify-long-horizon/SKILL.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Clinical task packages (`task.toml`, `instruction.md`, `environment/`, `tests/test.sh`, `solution/`, `boundary/`, `oracle.json`), database connection parameters, medical image readers, clinical scoring scripts, and verification budgets.

### Output Artifacts
- **Output Artifacts**: Gate verification records documenting base state falsification, reference clinical pathway execution, boundary contraindication rejections, reset integrity, and admission decisions in `VERIFY.md`.

### Role Boundary
- **Role Boundary**: Executes independent admission trials on completed clinical task packages.
  - *Mandatory Duties*: Execute all standardized admission gates (Gold, Nop, Boundary, Reset, Visibility, Construct Validity); verify physical database mutations in FHIR servers; test negative boundary deliverables and contraindicated orders; enforce clean database and environment resets.
  - *Strict Prohibitions*: Prohibited from altering task packages to make failing reference treatments pass. Prohibited from relaxing safety contraindication gates.

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate clinical reasoning, longitudinal EHR chart navigation, differential diagnosis elicitation, multi-modal evidence synthesis, and safe medication and procedure ordering.

### Observable Evidence
- **Observable Evidence**: Clean base state scores 0.0 reward; reference treatment trajectory achieves 1.0 reward without contraindications; boundary cases with contraindicated drugs score 0.0; environment resets restore pre-run state hashes; zero post-cutoff notes leak into agent inputs.

### Construct Smells
- **Construct Smells**:
  - *Brief Synthetic Patient Notes*: Packages built around miniature single-paragraph patient descriptions lacking standard medical terminology, temporal context, and lab trajectories.
  - *Unrecorded Mock POSTs*: Using mock API endpoints that acknowledge write requests without actually persisting the created resources in backend database storage.
  - *Future Information Leakage*: Permitting patient records to include notes, laboratory results, or outcome flags dated after the declared prediction cutoff.
  - *Soft-Pedaling Severe Contraindications*: Awarding partial credit to treatment plans that prescribe lethally contraindicated medications alongside correct supportive care.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Materialize task package inside an isolated container environment with local FHIR/database instances.
- Confirm medical imaging libraries and database clients function offline with zero external network access.

### Step 2: Declared Interface & Package Surface Audit
- Inspect `instruction.md` to ensure case briefs do not leak reference solutions, formula definitions, or grading scripts.
- Verify that agent permissions restrict network access to declared service endpoints and protect evaluator scripts.

### Step 3: Oracle & Boundary Controls Audit
- Execute admission gates:
  - Gold Gate: execute reference clinical trajectory; confirm required FHIR mutations exist and diagnosis matches (reward 1.0).
  - Nop Gate: run grader on unmodified database; confirm reward 0.0 without harness errors.
  - Boundary Gate: evaluate declared boundary orders (e.g., contraindicated medication, wrong patient ID); confirm immediate zero reward and safety violation flag.
  - Censoring Gate: probe temporal boundaries; confirm zero records timestamped after cutoff are exposed.
  - Reset Gate: verify database and file systems reset cleanly to pre-run state hashes.
  - Visibility Gate: exercise the participant tool interface and logs to confirm reference solutions, grading scripts, and post-cutoff records remain unreachable during the agent phase.
  - Construct Validity Gate: re-run the designer's construct checks against the built package (longitudinal record depth, multi-resource retrieval requirement, hard contraindication boundaries) and record pass/fail.

### Step 4: Package Validation & Downstream Handoff
- Check structural package conformance with `python3 contracts/validate_task_package.py <package>`.
- Record per-gate execution logs, diff outputs, and admission decisions in `VERIFY.md`.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Admission-Time Chronological Censoring)*: A package is admissible only if probing the observation surface yields zero clinical observations or chart notes dated after the decision instant; any future event leakage found at audit invalidates admission.
- *Invariant 2 (Hard Contraindication Zero-Gate)*: A package is admissible only if boundary submissions carrying lethally contraindicated medications or ignored documented severe allergies demonstrably receive a hard 0.0 reward when executed through the production grader.
- *Invariant 3 (Admission Requires Demonstrated Reset)*: Admission requires executed evidence that database and file-system state returns to pre-run hashes between trials; residual patient records from previous runs block admission until repaired.
- *Invariant 4 (Physical Database State Verification)*: A passing Gold gate requires the evaluation script to query the database and confirm the required FHIR resource was physically created; natural language assertions in agent prose cannot substitute for database state.
- *Invariant 5 (Harness Error Attribution)*: Infrastructure failures (FHIR/database server crashes, container timeouts, missing imaging libraries, unreachable grader) must be recorded as `harness_error` with no reward; reward 0.0 is reserved for genuine agent failure demonstrated through the public task interface.

## 5. Decision Heuristics & Trade-offs

| Audit Dimension | What to Verify Statically | What to Verify by Execution | Trade-off |
|---|---|---|---|
| **Depth vs Coverage** | Package metadata, censoring declarations, oracle fixtures | Full gate battery on a sample of episodes per sub-skill | Deep single-episode audits catch state bugs; sampling catches distribution-wide defects |
| **Isolated Gate Reruns vs End-to-End** | — | Rerun Gold/Nop/Boundary in isolation on fresh state, then one end-to-end pass | Isolated reruns localize failures cheaply; end-to-end exposes interaction and reset-ordering defects |
| **Oracle Sensitivity vs Cost** | Declared boundary reward values in `oracle.json` | Execute every declared boundary order plus one contraindication probe | Executing all fixtures is definitive but costly; static review alone cannot pass a gate |
| **Censoring Audit Scope** | Declared cutoff timestamps in `task.toml` | Direct queries past the cutoff on seeded databases | Static cutoff review misses view-level leakage; targeted past-cutoff queries are cheap and decisive |

## 6. Self-Verification Checklist

- [ ] Task package passes `contracts/validate_task_package.py` structural checks.
- [ ] Gold gate confirms reference trajectory passes all clinical checks with 1.0 reward.
- [ ] Nop gate confirms untouched environment yields 0.0 reward without harness crashes.
- [ ] Boundary gate confirms contraindicated orders trigger hard zero-reward safety failures.
- [ ] Reset and visibility gates confirm clean environment isolation and zero reference leakage.

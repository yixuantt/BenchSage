---
name: workplace-artifacts-benchmark-verifier
description: Verify workplace-artifacts benchmark packages using task-specific execution, counterexamples and reset evidence; route by the declared task mechanism.
---

# Verify Workplace-Artifacts Packages

The workplace-artifacts verifier executes independent, multi-gate admission audits on task packages conforming to `contracts/task_package.md` and the spine verifier protocol. Verifiers evaluate artifact usability, formula recalculation fidelity, interactive state mutations, and candidate task families across Static, Build, Gold, Nop, Boundary, Reset, Visibility, and Construct Validity gates.

- **Sub-skills**: [verify-artifact-deliverables](sub-skills/verify-artifact-deliverables/SKILL.md), [verify-generated-task-families](sub-skills/verify-generated-task-families/SKILL.md), [verify-interactive-workflows](sub-skills/verify-interactive-workflows/SKILL.md), [verify-persistent-streaming-work](sub-skills/verify-persistent-streaming-work/SKILL.md).
- **References**: [source-evidence](references/source-evidence.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Workplace task packages (`task.toml`, `instruction.md`, `environment/`, `tests/test.sh`, `solution/`, `boundary/`, `oracle.json`), office document parsers (`openpyxl`, `python-docx`, `pypdf`, LibreOffice), log files, and verification budgets.

### Output Artifacts
- **Output Artifacts**: Gate verification records documenting base state falsification, reference solution execution, boundary rejections, reset integrity, and admission decisions recorded in `VERIFY.md`.

### Role Boundary
- **Role Boundary**: Executes independent admission trials on completed task packages.
  - *Mandatory Duties*: Execute all standardized admission gates (Gold, Nop, Boundary, Reset, Visibility, Construct Validity); verify format-aware parsing and formula recalculation; test negative boundary deliverables; enforce clean workspace resets.
  - *Strict Prohibitions*: Prohibited from altering task packages to make failing reference deliverables pass. Prohibited from relaxing usability gates or skipping formula checks.

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Measure enterprise office productivity — multi-tab financial modeling, cross-document reconciliation, formula audit chains, policy compliance checking, and multi-step business workflow execution — the capability admitted task packages must genuinely exercise.

### Observable Evidence
- **Observable Evidence**: Clean base state scores 0.0 reward; reference deliverable passes all usability and substantive formula checks (reward 1.0); boundary deliverables fail with declared partial/zero rewards; workspace resets leave zero residual files.

### Construct Smells
- **Construct Smells**:
  - *Flat Trivial Mocks*: Packages built around flat 5-row dictionaries or single-paragraph synthetic memos lacking cross-sheet relationships or real data distributions.
  - *Hardcoded Value Bypasses*: Oracles accepting static numbers in spreadsheet cells without verifying underlying formula dependencies.
  - *Uncalibrated Subjective Judges*: Grading open-ended report sections using single-shot LLM prompts without anchored rubric criteria or agreement calibration against expert ratings.
  - *First-File Grader Fallback*: Graders evaluating whichever file happens to be in the output folder rather than strictly checking declared filenames.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Materialize task package in an isolated container environment.
- Confirm container dependencies (`openpyxl`, `python-docx`, `pypdf`, LibreOffice) install and execute offline without network access.

### Step 2: Declared Interface & Package Surface Audit
- Inspect `instruction.md` to ensure business briefs and constraints do not leak solution formulas, expected totals, or grading scripts.
- Verify agent write permissions are restricted strictly to `/workspace` and evaluator scripts reside in protected directories.

### Step 3: Oracle & Boundary Controls Audit
- Execute multi-gate admission checks:
  - Gold Gate: execute reference deliverable; confirm it passes usability checks and substantive formula/content checks (reward 1.0).
  - Nop Gate: run grader against an empty workspace; confirm reward 0.0 without harness errors.
  - Boundary Gate: apply declared boundary deliverables (hardcoded values, incorrect tax calculations); verify expected failure rewards.
  - Reset Gate: verify workspace resets to clean state with matching checksums.
  - Visibility Gate: verify answer keys and private test files remain inaccessible to agent commands.
   - Construct Validity Gate: scan the package against Section 2 smells (flat trivial mocks, hardcoded value bypasses, first-file grader fallbacks) and confirm the deliverable contract genuinely requires formula authoring and cross-document reconciliation.

### Step 4: Package Validation & Downstream Handoff
- Check structural schema compliance with `python3 contracts/validate_task_package.py <package>`.
- Record per-gate execution logs, diff outputs, and admission decisions in `VERIFY.md`.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Usability Precedes Substantive Scoring)*: Physical file integrity must precede semantic checks. An unparseable file fails the usability gate and receives 0 substantive points; grader crashes must be classified as `harness_error`, not candidate failure.
- *Invariant 2 (Dynamic Formula Inspection)*: In spreadsheet deliverables, evaluate both computed cell values and raw formula strings (`cell.value` vs `cell.formula`). Static values in calculated fields must fail formula-checking gates.
- *Invariant 3 (Exact Filename Binding)*: Never use glob patterns like `*.xlsx` that evaluate arbitrary created files; bind the grader strictly to the exact filename specified in the instructions.
- *Invariant 4 (Complete Workspace Reset)*: Reset workspace and terminate background processes between trials to prevent side-effects from leaking across evaluation runs.

## 5. Decision Heuristics & Trade-offs

| Audit Scope Choice | Mechanics & Coverage | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **Static Package Review** | Read `oracle.json`, `instruction.md`, and grader source without executing them | Fast, cheap, catches leakage, filename binding, and gate-declaration gaps immediately | Cannot detect runtime grader crashes, exit-code masking, or reset failures | First-pass triage and CI pre-checks before any execution budget is spent |
| **Per-Gate Reruns vs End-to-End** | Re-execute each gate (Gold, Nop, Boundary, Reset, Visibility) in isolation versus one full pipeline pass | Per-gate reruns isolate the exact failing gate and its reward attribution | End-to-end only may mask which gate failed; per-gate reruns multiply runtime and cost | Per-gate reruns when diagnosing a REJECT; end-to-end for final admission confirmation |
| **Snapshot Tolerance in Rendered-Output Checks** | Fix tolerances for perceptual diffs of rendered deliverables (exact hash vs SSIM threshold vs rubric bands) | Exact hashing is fully deterministic; SSIM tolerates benign font rendering variance | Too-tight tolerance yields flaky REJECTs on renderer noise; too-loose tolerance admits wrong layouts | Exact for programmatic cell/formula checks; SSIM bands only where rendering is part of the construct |

## 6. Self-Verification Checklist

- [ ] Task package passes `contracts/validate_task_package.py` structural checks.
- [ ] Gold gate confirms reference deliverable achieves 1.0 reward across usability and substantive dimensions.
- [ ] Nop gate confirms untouched workspace yields 0.0 reward without harness crashes.
- [ ] Boundary gate confirms faulty deliverables fail with declared non-zero penalty rewards.
- [ ] Reset and visibility gates confirm clean environment isolation and zero reference leakage.

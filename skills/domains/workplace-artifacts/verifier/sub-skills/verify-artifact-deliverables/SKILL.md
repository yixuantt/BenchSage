---
name: workplace-artifacts-verify-artifact-deliverables
description: Verify saved workplace artifacts for usability gates, substantive rubric checks and independent score recomputation.
---

# Verify Artifact Deliverable Packages

This procedure executes independent multi-gate verification on artifact-producing workplace task packages. Verifiers validate format-aware usability gates, evaluate formula calculation graphs, verify substantive business rubric dimensions, and recompute scores independently across clean test environments.

- **References**: [source-evidence](../../references/source-evidence.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Artifact task packages (`task.toml`, `instruction.md`, `environment/`, `tests/test.sh`, `solution/`, `boundary/`, `oracle.json`), expected output schemas, rubric weights, and format-aware parsers (`openpyxl`, `python-docx`, `pypdf`, LibreOffice).

### Output Artifacts
- **Output Artifacts**: Gate verification records documenting usability pass/fail status, per-dimension formula and calculation scores, boundary rejection rewards, and admission decisions in `VERIFY.md`.

### Role Boundary
- **Role Boundary**: Executes independent gate verification on artifact task packages.
  - *Mandatory Duties*: Execute dual-gate verification (usability gate followed by substantive rubrics); test boundary deliverables (hardcoded values, wrong calculation formulas); verify exact filename matching; enforce complete workspace resets.
  - *Strict Prohibitions*: Prohibited from altering rubric weights or modifying task files to make failing solutions pass. Prohibited from bypassing formula verification gates.

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Measure autonomous office productivity, spreadsheet modeling, cross-document reconciliation, and formatting compliance — the capability admitted artifact packages must genuinely exercise.

### Observable Evidence
- **Observable Evidence**: Clean base state fails (reward 0.0); reference deliverable passes usability gates and achieves 1.0 reward on substantive formula/data checks; boundary deliverables fail with declared non-zero partial rewards; recomputed total matches grader logs exactly.

### Construct Smells
- **Construct Smells**:
  - *Flat Trivial Mocks*: Packages built around flat 5-row dictionaries or single-paragraph synthetic memos lacking cross-sheet relationships or real data distributions.
  - *Hardcoded Value Substitution*: Accepting static numbers in summary cells rather than authentic formulas (`SUM`, `VLOOKUP`, `INDEX/MATCH`) that recalculate when inputs vary.
  - *First-File Grader Fallback*: Graders that evaluate whichever file appears first in the directory rather than strictly checking the declared output filename.
  - *Uncalibrated Subjective Judges*: Grading open-ended report sections using single-shot LLM prompts without anchored rubric criteria or agreement calibration against expert ratings.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Materialize task package inside an isolated container environment.
- Confirm format-aware tools (`openpyxl`, `python-docx`, `pypdf`, LibreOffice) operate offline with zero network access.

### Step 2: Declared Interface & Package Surface Audit
- Inspect `instruction.md` to ensure business problem briefs do not leak reference solutions, formula definitions, or grading scripts.
- Verify agent permissions restrict writes strictly to the output workspace.

### Step 3: Oracle & Boundary Controls Audit
- Execute admission gates:
  - Usability Gate: verify file existence, valid zip container (OOXML), and successful schema parsing.
  - Gold Gate: apply reference deliverable from `solution/`; confirm all formula checks and rubric dimensions pass (reward 1.0).
  - Nop Gate: run grader on clean workspace; confirm reward 0.0 without harness errors.
  - Boundary Gate: evaluate declared boundary deliverables (e.g., hardcoded values, wrong calculation formulas); confirm expected rejection rewards.
  - Reset Gate: verify workspace resets to clean initial state.

### Step 4: Package Validation & Downstream Handoff
- Validate structural package conformance with `python3 contracts/validate_task_package.py <package>`.
- Record per-gate execution logs, diff outputs, and admission decisions in `VERIFY.md`.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Usability Precedes Substantive Scoring)*: Physical file integrity must precede semantic checks. An unparseable file fails the usability gate and receives 0 substantive points; grader crashes must be classified as `harness_error`, not candidate failure.
- *Invariant 2 (Dynamic Formula Inspection)*: In spreadsheet deliverables, evaluate both computed cell values and raw formula strings (`cell.value` vs `cell.formula`). Static values in calculated fields must fail formula-checking gates.
- *Invariant 3 (Exact Filename Binding)*: Never use glob patterns like `*.xlsx` that evaluate arbitrary created files; bind the grader strictly to the exact filename specified in the instructions.
- *Invariant 4 (Complete Workspace Reset)*: Reset workspace and terminate background processes between trials to prevent side-effects from leaking across evaluation runs.

## 5. Decision Heuristics & Trade-offs

| Verification Strategy | Inspection Mechanics | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **Programmatic AST/DOM Inspection** | Parse OOXML/PDF structures using `openpyxl`, `python-docx`, or `pypdf` | Fast, deterministic, exact formula and cell metadata verification | Does not evaluate visual layout or font rendering fidelity | Spreadsheet modeling, financial reconciliation, structured forms |
| **Visual Render & Diffing** | Convert deliverable to PDF/image via LibreOffice and run perceptual diffs | Evaluates human-visible formatting, margins, alignment, and page breaks | Environment dependency on headless office suites; font rendering discrepancies | Executive presentations, slide decks, formatted formal reports |
| **Hybrid Semantic-Visual Rubric** | Combine programmatic cell/formula checks with anchored VLM visual rubrics | Complete coverage of functional correctness and professional presentation | Requires dual execution passes; higher grader runtime | Comprehensive workplace benchmark suites (e.g., OfficeVal, SkillsBench) |

## 6. Self-Verification Checklist

- [ ] Task package complies with `contracts/task_package.md`.
- [ ] Gold gate confirms reference deliverable achieves 1.0 reward across usability and substantive dimensions.
- [ ] Nop gate confirms untouched workspace yields 0.0 reward without harness crashes.
- [ ] Boundary gate confirms faulty deliverables fail with declared non-zero penalty rewards.
- [ ] Grader independently verifies formula dependencies rather than relying on static values.

---
name: build-task-package-and-oracle
description: Packages an artifact-producing workplace task with auditable inputs, protected reference state, deterministic or calibrated grading, and release metadata.
---

# Build a Task Package and Oracle

This procedure specifies how builders package office document, spreadsheet, and business deliverable benchmark tasks into self-contained, reproducible task directories conforming to `contracts/task_package.md`. Builders establish immutable input packages, protected reference solutions, format-aware evaluation harnesses, and calibrated negative boundary controls.

- **References**: [artifact-builder-run](../../references/artifact-builder-run.md); reference grader & fixtures: [grade_deliverable.py](../../scripts/grade_deliverable.py) ([expenses.csv](../../assets/expenses.csv), [expense_policy.json](../../assets/expense_policy.json), [expense_task_spec.json](../../assets/expense_task_spec.json), [expense_submission_valid.json](../../assets/expense_submission_valid.json), [expense_submission_boundary.json](../../assets/expense_submission_boundary.json), [expense_submission_invalid.json](../../assets/expense_submission_invalid.json)).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Designer task specifications, raw business data files (`expenses.csv`, financial statements, policy manuals), target file formats (`.xlsx`, `.docx`, `.pptx`, `.pdf`, `.json`), expected output schemas, multi-tier scoring formulas, and timeout budgets.

### Output Artifacts
- **Output Artifacts**: Complete task package conforming to `contracts/task_package.md`, containing `task.toml`, `instruction.md`, `environment/` (Dockerfile and workspace checkout), `tests/test.sh` (grader invoker), `solution/` (reference deliverable), `boundary/` (faulty deliverables), and `oracle.json`.

### Role Boundary
- **Role Boundary**: Materializes directory layouts, writes automated grading scripts, and packages reference solutions and boundary controls.
  - *Mandatory Duties*: Place agent-visible inputs under `environment/workspace/`; keep reference solutions and grading scripts under protected directories (`/solution/`, `/tests/`); implement format-aware parsing; bind graders to exact declared filenames.
  - *Strict Prohibitions*: Prohibited from altering designer research hypotheses or modifying scenario scoring formulas. Prohibited from certifying verification admission decisions (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Measure spreadsheet formula authoring, multi-source document reconciliation, formatting compliance, and structured report synthesis, as exercised by the built artifact benchmarks.

### Observable Evidence
- **Observable Evidence**: Grader scripts parse generated deliverables using format-aware libraries (`openpyxl`, `python-docx`, `pypdf`), verify cell formulas and calculation dependency graphs, reject boundary controls with non-zero failure penalties, and log reward `1.0` for reference deliverables.

### Construct Smells
- **Construct Smells**:
  - *Flat Trivial Mocks*: Authoring tasks around flat 5-row dictionaries or single-paragraph synthetic memos lacking cross-sheet relationships or real data distributions.
  - *Hardcoded Value Substitution*: Accepting static numbers in summary cells rather than authentic formulas (`SUM`, `VLOOKUP`, `INDEX/MATCH`) that recalculate when inputs vary.
  - *Piped Exit Code Masking*: Running test runners through pipes (e.g., `pytest | tee log.txt`) without `pipefail`, causing grader crashes to report success.
  - *First-File Grader Fallback*: Graders evaluating whichever file happens to be created first rather than enforcing the exact declared output filename.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Materialize raw input files into `environment/workspace/` and verify immutable SHA-256 hashes.
- Build the container environment with pre-installed office parsing tools (`openpyxl`, `python-docx`, `pypdf`, LibreOffice) and verify offline execution.

### Step 2: Observation & Interface Surface Mapping
- Author `instruction.md` detailing the task request, input files, constraints, and the exact expected output path and filename.
- Ensure reference deliverables, answer keys, and private test scripts remain strictly outside the agent-visible workspace.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Implement `tests/test.sh`:
  - Enforce `set -eo pipefail`.
  - Check usability gate: file existence, valid zip container (OOXML), and successful schema parsing.
  - Check substantive dimensions: cell formulas, reconciled totals, required sections, and formatting rules.
  - Write outcome reward (`1.0` or `0.0`) to `/logs/verifier/reward.txt`.
- Author reference deliverable under `solution/` and confirm it passes all checks with score 1.0.
- Author negative boundary controls under `boundary/` (e.g., hardcoded numbers, inverted formulas, missing summary rows) and verify declared failure rewards in `oracle.json`.

### Step 4: Package Validation & Downstream Handoff
- Validate package structure with `python3 contracts/validate_task_package.py <package>`.
- Perform trial run verifying base falsification, reference passage, and boundary rejection.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Pipefail Exit Enforcement)*: In all shell grading scripts (`tests/test.sh`), ensure `set -eo pipefail` is enabled so that pipeline failures are never masked by downstream logging commands.
- *Invariant 2 (Usability Precedes Substantive Scoring)*: If an output deliverable is missing or corrupted, the usability gate must fail immediately; substantive grading rules must not execute.
- *Invariant 3 (Formula Graph Inspection)*: In spreadsheet deliverables, evaluate both calculated values and raw formula strings (`cell.value` vs `cell.formula` in `openpyxl`). Hardcoded values in calculated cells must fail formula gates.
- *Invariant 4 (Exact Filename Binding)*: Never use glob patterns like `*.xlsx` that evaluate arbitrary created files; bind the grader strictly to the exact filename specified in the instructions.

## 5. Decision Heuristics & Trade-offs

| Verification Strategy | Inspection Mechanics | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **Programmatic AST/DOM Inspection** | Parse OOXML/PDF structures using `openpyxl`, `python-docx`, or `pypdf` | Fast, deterministic, exact formula and cell metadata verification | Does not evaluate visual layout or font rendering fidelity | Spreadsheet modeling, financial reconciliation, structured forms |
| **Visual Render & Diffing** | Convert deliverable to PDF/image via LibreOffice and run perceptual diffs | Evaluates human-visible formatting, margins, alignment, and page breaks | Environment dependency on headless office suites; font rendering discrepancies | Executive presentations, slide decks, formatted formal reports |
| **Hybrid Semantic-Visual Rubric** | Combine programmatic cell/formula checks with anchored VLM visual rubrics | Complete coverage of functional correctness and professional presentation | Requires dual execution passes; higher grader runtime | Comprehensive workplace benchmark suites (e.g., OfficeVal, SkillsBench) |

## 6. Self-Verification Checklist

- [ ] Task package conforms strictly to `contracts/task_package.md`.
- [ ] Evaluation harness implements explicit usability gating before substantive scoring.
- [ ] Grader scripts inspect formula dependencies rather than relying solely on static values.
- [ ] Shell scripts enforce `set -eo pipefail` to prevent exit code masking.
- [ ] Reference deliverable scores 1.0, empty submission scores 0.0, and boundary cases fail cleanly.

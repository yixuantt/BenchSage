---
name: workplace-artifacts-builder
description: Turns workplace benchmark design handoffs into task packages, reproducible environments, graders, calibrated task families, and auditable result releases.
---

# Build Workplace-Artifacts Benchmarks

The workplace-artifacts builder transforms design specifications into reproducible benchmark task packages conforming to `contracts/task_package.md`. Builders materialize enterprise office templates, configure immutable input datasets, construct multi-tier grading harnesses, and implement boundary controls for spreadsheets, documents, interactive workflows, and task families.

- **Sub-skills**: [build-generation-split-and-quality-gates](sub-skills/build-generation-split-and-quality-gates/SKILL.md), [build-interactive-environment-and-trace](sub-skills/build-interactive-environment-and-trace/SKILL.md), [build-persistent-and-streaming-work](sub-skills/build-persistent-and-streaming-work/SKILL.md), [build-task-package-and-oracle](sub-skills/build-task-package-and-oracle/SKILL.md).
- **References**: [artifact-builder-run](references/artifact-builder-run.md), [family-builder-run](references/family-builder-run.md), [interactive-builder-run](references/interactive-builder-run.md).
- **Scripts**: [grade_deliverable.py](scripts/grade_deliverable.py).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Designer handoff specifications, raw business data files (CSV ledgers, transaction records, corporate policies), deliverable format requirements (`.xlsx`, `.docx`, `.pptx`, `.pdf`, `.json`), scoring rubrics, and environment resource limits from `contracts/plan.schema.json`.

### Output Artifacts
- **Output Artifacts**: Self-contained task packages containing `task.toml`, `instruction.md`, `environment/` (Dockerfile and workspace checkout), `tests/test.sh` (grader invoker), `solution/` (reference deliverable or trajectory), `boundary/` (faulty deliverables), `oracle.json` (admission gates), and provenance records.

### Role Boundary
- **Role Boundary**: Materializes task environments, packages physical artifacts, and implements automated test harnesses.
  - *Mandatory Duties*: Construct reproducible container images with pre-installed office parsing tools (`openpyxl`, `python-docx`, `pypdf`, LibreOffice); enforce strict separation between agent mounts and evaluator gold files; implement multi-tier grading logic; author verified boundary controls.
  - *Strict Prohibitions*: Prohibited from altering designer research hypotheses or modifying scenario scoring formulas. Prohibited from certifying verification admission decisions or bypassing verifier gates.

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Measure enterprise office productivity — multi-tab financial modeling, cross-document reconciliation, formula audit chains, policy compliance checking, and multi-step business workflow execution — as exercised by the built task packages.

### Observable Evidence
- **Observable Evidence**: Grader scripts execute deterministically in offline container environments, accurately parsing generated artifacts, calculating exact formula dependencies, rejecting boundary controls with designated non-zero failure rewards, and logging reward `1.0` for reference solutions.

### Construct Smells
- **Construct Smells**:
  - *Flat Trivial Mocks*: Synthesizing flat 5-row dictionaries or single-paragraph synthetic memos lacking cross-sheet relationships or real data distributions.
  - *Piped Exit Code Masking*: Running test runners through pipes (e.g., `pytest | tee log.txt`) without `pipefail`, causing grader crashes or failed assertions to report success.
  - *Missing Formula Checks*: Inspecting only static cell values while allowing hardcoded constants to earn full credit on formula-authoring tasks.
  - *Gold Leakage in Environment*: Leaving reference solution files, test keys, or hidden rubric specifications inside directories accessible to the agent.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Materialize input datasets and document templates into `environment/workspace/`. Ensure inputs are immutable and permissions are set to read-only where appropriate.
- Configure container environment with pinned office libraries (`openpyxl`, `python-docx`, `pypdf`) and headless document processors (LibreOffice).

### Step 2: Observation & Interface Surface Mapping
- Author `instruction.md` providing clear instructions, input file descriptions, expected deliverable filenames, required sheets, and constraints.
- Ensure reference solutions and test scripts are mounted strictly under protected, hidden directories (`/tests/`, `/solution/`).

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Implement `tests/test.sh`:
  - Usability gate: verify deliverable file exists, opens without corruption, and matches required format (`.xlsx`, `.docx`, etc.).
  - Substantive checks: evaluate formula accuracy, data completeness, cross-table joins, and formatting compliance.
  - Write the oracle-defined outcome reward to `/logs/verifier/reward.txt`: gold `1.0`, nop `0.0`, boundary rewards as the numeric values declared in `oracle.json` (partial credit allowed) for this benchmark.
- Author reference solution under `solution/` that achieves 1.0 reward.
- Author negative boundary controls under `boundary/` (e.g., hardcoded values instead of formulas, incorrect tax calculations) and record expected failure rewards in `oracle.json`.

### Step 4: Package Validation & Downstream Handoff
- Validate package structure with `python3 contracts/validate_task_package.py <package>`.
- Perform trial run verifying base state fails, reference solution passes, and boundary controls fail as declared.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Pipefail Exit Enforcement)*: In all shell grading scripts (`tests/test.sh`), ensure `set -eo pipefail` is enabled so that pipeline failures are never masked by downstream logging commands.
- *Invariant 2 (Format-Aware Parse Verification)*: Validate that office files are parsed via format-aware libraries rather than raw string scans; corrupt zip archives in `.xlsx` or `.docx` must trigger clean usability failure codes.
- *Invariant 3 (Evaluator Isolation)*: Keep all rubric files, expected cell tables, and solution artifacts in paths separate from the agent's work directory; never place answer keys under `/workspace`.
- *Invariant 4 (Substantive Gate Dependencies)*: If a deliverable fails the usability gate (missing file, unparseable archive), substantive score dimensions must not execute or score points.

## 5. Decision Heuristics & Trade-offs

| Construction Paradigm | Implementation Mechanics | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **Spreadsheet Modeling & Reconciliation** | Multi-tab workbooks with transaction data and automated formula inspection | Highly objective, exact formula graph checking, fast execution | Requires domain knowledge of accounting and financial modeling rules | Financial modeling, inventory auditing, tax reconciliation |
| **Cross-Document Policy Audit** | Heterogeneous inputs (PDF policies + CSV data) producing compliance memos | Evaluates cross-modal synthesis and structured business reporting | Requires calibrated rubrics for text sections | Regulatory compliance, vendor audit reports, executive briefs |
| **Stateful Interactive Workspace** | Containerized database and mock office services with REST/CLI tools | Evaluates multi-step tool execution, recovery, and audit trail fidelity | Higher environment complexity; requires health checks and reset logic | ERP operations, IT support ticketing, business process automation |

## 6. Self-Verification Checklist

- [ ] Task package complies with `contracts/task_package.md` directory structure.
- [ ] Evaluation harness implements explicit usability gating before substantive scoring.
- [ ] Grader scripts inspect formula dependencies rather than relying solely on static values.
- [ ] Shell scripts enforce `set -eo pipefail` to prevent exit code masking.
- [ ] Reference deliverable scores 1.0, empty submission scores 0.0, and boundary cases fail cleanly.

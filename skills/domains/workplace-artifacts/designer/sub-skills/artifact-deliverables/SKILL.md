---
name: artifact-deliverables-design
description: Designs benchmark tasks whose primary outcome is an office, data, code, or other saved artifact, including deterministic and rubric-based grading.
---

# Design Artifact-Deliverable Tasks

Artifact-deliverable tasks evaluate an agent's capability to produce correct, usable workplace deliverables from fixed business requests and input data packs. Target outputs include financial spreadsheets, audit workbooks, compliance memos, structured data extractions, and presentation slide decks. Evaluation combines deterministic format and formula checks with anchored substantive scoring dimensions.

- **References**: [artifact-worked-design](../../references/artifact-worked-design.md), [evidence-boundaries](../../references/evidence-boundaries.md), [source-provenance](../../references/source-provenance.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Capability claims, business problem briefs, immutable input packages (raw CSV transaction files, enterprise policies, document templates), allowed authoring tools, evaluation budgets, and target file formats (`.xlsx`, `.docx`, `.pptx`, `.pdf`, `.json`).

### Output Artifacts
- **Output Artifacts**: Structured task specification including immutable input manifest with cryptographic checksums, exact expected output paths and schemas, format-aware evaluation rules, gold reference implementation, negative control definitions, and builder handoff documentation for [build-task-package-and-oracle](../../../builder/sub-skills/build-task-package-and-oracle/SKILL.md).

### Role Boundary
- **Role Boundary**: Defines episode schemas, input-output boundaries, and grading contracts.
  - *Mandatory Duties*: Specify exact output paths, formats, precision, and units; construct independent gold reference deliverables; design multi-tier grading rubrics separating usability from substantive credit; document contamination boundaries.
  - *Strict Prohibitions*: Prohibited from creating container runtime images or packaging physical task folders (reserved for Builder). Prohibited from running verification trials or issuing admission certifications (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate autonomous document synthesis, multi-table financial modeling, formula recalculation fidelity, and compliance with explicit formatting and business constraints.

### Observable Evidence
- **Observable Evidence**: Generated file parses cleanly via format-aware tools (`openpyxl`, `python-docx`, `pypdf`), dynamic cell formulas compute correct balances without reference errors (`#REF!`, `#VALUE!`), required tables and headers match expected schemas, and quantitative values satisfy declared tolerances.

### Construct Smells
- **Construct Smells**:
  - *Flat Trivial Mocks*: Authoring tasks around flat 5-row dictionaries or single-paragraph synthetic memos lacking cross-sheet relationships or real data distributions.
  - *Hardcoded Value Substitution*: Accepting static numbers in summary cells rather than authentic formulas (`SUM`, `VLOOKUP`, `INDEX/MATCH`) that recalculate when inputs vary.
  - *Filename Fallback Leakage*: Graders that evaluate whichever file happens to be in the output folder rather than strictly checking declared filenames.
  - *Uncalibrated Subjective Judges*: Grading open-ended report sections using single-shot LLM prompts without anchored rubric criteria or agreement calibration against expert ratings.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Curate realistic business source documents and data tables (e.g., travel expense logs, departmental budgets, corporate travel policies). Compute SHA-256 hashes for all input assets.
- Verify licensing permissions, sanitize private identifying information, and pin immutable revisions.

### Step 2: Observation & Interface Surface Mapping
- Detail agent-visible workspace elements: task instruction, input files, template documents, and allowed CLI/API tools.
- Keep gold reference artifacts, evaluation scripts, and private grading criteria strictly isolated from agent-visible mounts.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Define dual-tier evaluation logic:
  - Usability gate: verify deliverable file exists, opens without corruption, and matches required format (`.xlsx`, `.docx`, etc.).
  - Substantive dimensions: evaluate formula accuracy, data completeness, cross-table joins, and formatting compliance.
- Construct negative controls: no-op submission must score 0.0; a deliverable with incorrect reconciliation totals or missing formulas must fail designated checks.

### Step 4: Package Validation & Downstream Handoff
- Verify specification compliance against `contracts/task_package.md` requirements.
- Package handoff metadata for the Builder, detailing input manifests, expected output paths, scoring weights, and reference fixtures.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Usability Precedes Substantive Scoring)*: Graders must verify physical file integrity (valid zip structure in OOXML, valid magic bytes) before attempting semantic evaluation. A corrupt file fails the usability gate and receives 0 substantive points.
- *Invariant 2 (Dynamic Formula Inspection)*: In spreadsheet deliverables, evaluate both computed cell values and raw formula strings. Static values in calculated fields indicate shortcut behaviors and must be penalized.
- *Invariant 3 (Exact Filename Binding)*: Never use glob patterns like `*.xlsx` that evaluate arbitrary created files; bind the grader strictly to the exact filename specified in the instructions.
- *Invariant 4 (Input Immutability Preservation)*: Ensure input files remain read-only during task execution; modify verification to confirm that input data was not altered to force formulas to balance.

## 5. Decision Heuristics & Trade-offs

| Verification Strategy | Inspection Mechanics | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **Programmatic AST/DOM Inspection** | Parse OOXML/PDF structures using `openpyxl`, `python-docx`, or `pypdf` | Fast, deterministic, exact formula and cell metadata verification | Does not evaluate visual layout or font rendering fidelity | Spreadsheet modeling, financial reconciliation, structured forms |
| **Visual Render & Diffing** | Convert deliverable to PDF/image via LibreOffice and run perceptual diffs | Evaluates human-visible formatting, margins, alignment, and page breaks | Environment dependency on headless office suites; font rendering discrepancies | Executive presentations, slide decks, formatted formal reports |
| **Hybrid Semantic-Visual Rubric** | Combine programmatic cell/formula checks with anchored VLM visual rubrics | Complete coverage of functional correctness and professional presentation | Requires dual execution passes; higher grader runtime | Comprehensive workplace benchmark suites (e.g., OfficeVal, SkillsBench) |

## 6. Self-Verification Checklist

- [ ] Task specification defines immutable input packages with verified cryptographic hashes.
- [ ] Deliverable contracts require format-aware parsing and explicit formula dependency validation.
- [ ] Usability gate cleanly precedes substantive rubric dimensions with explicit failure isolation.
- [ ] Negative controls (empty output, hardcoded values, incorrect reconciliation totals) are verified to fail evaluation gates.
- [ ] Builder handoff package specifies exact output filenames, schemas, and scoring weights.

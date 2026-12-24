---
name: workplace-artifacts-designer
description: Selects and specifies benchmarks for agents that create workplace deliverables, operate work applications, retain useful state, or construct new benchmark tasks.
---

# Design Workplace-Artifacts Benchmarks

The workplace-artifacts designer specifies benchmark items evaluating autonomous agents that create office files, manipulate enterprise spreadsheets, synthesize business documents, operate stateful workplace applications, and retain multi-session organizational context. All tasks must instantiate authentic enterprise complexity with interacting formulas, heterogeneous business constraints, and auditable deliverables.

- **References**: [artifact-worked-design](references/artifact-worked-design.md), [evidence-boundaries](references/evidence-boundaries.md), [generated-family-worked-design](references/generated-family-worked-design.md), [interactive-worked-design](references/interactive-worked-design.md), [persistence-worked-design](references/persistence-worked-design.md), [source-provenance](references/source-provenance.md), [specialized-methods](references/specialized-methods.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Capability claims, target population of enterprise workflows, raw business data sources (CSV dumps, transaction ledgers, policy documents, ERP records), target deliverable formats (`.xlsx`, `.docx`, `.pptx`, `.pdf`, `.json`), time/step budgets, and macro quotas from `contracts/plan.schema.json`.

### Output Artifacts
- **Output Artifacts**: Formal plan specification selecting method sub-skills ([artifact-deliverables](sub-skills/artifact-deliverables/SKILL.md), [interactive-workflows](sub-skills/interactive-workflows/SKILL.md), [persistent-and-streaming-work](sub-skills/persistent-and-streaming-work/SKILL.md), or [generated-task-families](sub-skills/generated-task-families/SKILL.md)), task item schemas, source provenance records, reference solutions, oracle specifications, split manifests, and builder handoff packages.

### Role Boundary
- **Role Boundary**: Defines macro constructs, interaction protocols, and admission contracts; specifies what constitutes valid observable evidence.
  - *Mandatory Duties*: Ground tasks in authentic enterprise data schemas; define clear episode boundaries and immutable input packages; specify multi-dimensional rubric formulas and cell-level invariants; document deduplication and cross-split contamination boundaries.
  - *Strict Prohibitions*: Prohibited from generating container images or packaging task directories (reserved for Builder). Prohibited from certifying gate passes or executing verifier trials (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate enterprise office productivity, including multi-tab financial modeling, cross-document reconciliation, formula audit chains, policy compliance checking, and multi-step business workflow execution.

### Observable Evidence
- **Observable Evidence**: Deterministic deliverable inspection via format-aware parsers (`openpyxl`, `python-docx`, `pypdf`), successful formula dependency evaluation, exact monetary reconciliation balances, valid structured schema conformance, and verifiable execution traces in stateful workplace services.

### Construct Smells
- **Construct Smells**:
  - *Flat Trivial Mocks*: Evaluating office work on flat 5-row dictionaries or single-paragraph synthetic memos lacking cross-sheet relationships or real data distributions.
  - *Hardcoded Value Bypasses*: Oracles accepting static hardcoded numbers in spreadsheet cells instead of dynamic calculation formulas and cross-cell references.
  - *Uncalibrated Subjective Rubrics*: Relying entirely on uncalibrated, open-ended LLM judge prompts without anchoring scores to concrete factual discrepancies or deterministic cell values.
  - *First-File Grader Fallbacks*: Graders that evaluate whichever file appears first in the directory rather than strictly enforcing expected output filenames and formats.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Select authentic business scenarios, accounting policies, or enterprise document templates. Pin source datasets, document schemas, and transaction tables.
- Verify licensing terms and document provenance. Ensure all source inputs are sanitized of sensitive personal data or enterprise secrets.

### Step 2: Observation & Interface Surface Mapping
- Define turn-zero observations: user brief, input data files (`expenses.csv`, policy manuals, template workbooks), allowed tools, and workspace root.
- Keep gold answers, rubric grading scripts, and private verification probes strictly hidden from the agent environment.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Construct multi-tier evaluation oracles:
  - Usability gate: verify deliverable file exists, opens without corruption, and matches required format (`.xlsx`, `.docx`, etc.).
  - Substantive gate: inspect cell formulas, calculated values, layout styles, and policy reconciliation line items.
- Author negative controls: an empty submission must score 0.0; a deliverable with hardcoded values instead of formulas or inverted tax calculations must fail boundary checks.

### Step 4: Package Validation & Downstream Handoff
- Validate plan schema compliance against `contracts/plan.schema.json`.
- Hand off structured task specifications to the Builder via the appropriate sub-skill route (`build-task-package-and-oracle`, `build-interactive-environment-and-trace`, `build-persistent-and-streaming-work`, or `build-generation-split-and-quality-gates`).

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Formula Dependency Enforcement)*: Spreadsheet tasks must evaluate formula presence and calculation dependency trees, not just static cell values. Statically pasting numbers into cells must fail formula-checking gates.
- *Invariant 2 (Usability Gate Separation)*: Format parsing errors (e.g., corrupt zip container in OOXML) must gate substantive evaluation. An unparseable file receives 0 substantive points, but infrastructure tool crashes must be classified as `harness_error`, not agent failure.
- *Invariant 3 (Immutable Input Isolation)*: Graders must verify that the agent did not overwrite or mutate input source files (e.g., source CSV tables) to bypass reconciliation logic.
- *Invariant 4 (Disjoint Family Splits)*: Tasks derived from the same corporate scenario or template family must not be partitioned across train and test splits to prevent memorization of specific template quirks.

## 5. Decision Heuristics & Trade-offs

| Verification Strategy | Inspection Mechanics | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **Programmatic AST/DOM Inspection** | Parse OOXML/PDF structures using `openpyxl`, `python-docx`, or `pypdf` | Fast, deterministic, exact formula and cell metadata verification | Does not evaluate visual layout or font rendering fidelity | Spreadsheet modeling, financial reconciliation, structured forms |
| **Visual Render & Diffing** | Convert deliverable to PDF/image via LibreOffice and run perceptual diffs | Evaluates human-visible formatting, margins, alignment, and page breaks | Environment dependency on headless office suites; font rendering discrepancies | Executive presentations, slide decks, formatted formal reports |
| **Hybrid Semantic-Visual Rubric** | Combine programmatic cell/formula checks with anchored VLM visual rubrics | Complete coverage of functional correctness and professional presentation | Requires dual execution passes; higher grader runtime | Comprehensive workplace benchmark suites (e.g., OfficeVal, SkillsBench) |

## 6. Self-Verification Checklist

- [ ] Task specifications define multi-source business data with authentic field structures and cross-table invariants.
- [ ] Deliverable contracts require format-aware parsing and explicit formula dependency validation.
- [ ] Usability gate cleanly precedes substantive rubric dimensions with explicit failure isolation.
- [ ] Negative controls (empty output, hardcoded values, incorrect reconciliation totals) are verified to fail evaluation gates.
- [ ] Planned train and evaluation splits group instances by scenario and template family to prevent leakage.

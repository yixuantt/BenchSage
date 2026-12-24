---
name: build-data-discovery
description: Builds dataset-grounded analysis tasks from raw files through normalized records, strict parsers, exact or rubric grading, and split-aware reporting.
---

# Build data-analysis and discovery tasks

## 1. Scope & Contracts
### Input Context
- **Input Context**: Raw empirical datasets, data dictionaries, research queries, and analytical schema contracts.

### Output Artifacts
- **Output Artifacts**: Normalized tabular records, deterministic JSONL question/gold pairs, isolated sandbox execution harness, and multi-metric scoring engine.

### Role Boundary
- **Role Boundary**: Implement and package dataset-grounded tasks and strict grading; do not redefine research discovery questions or domain validity criteria without designer handoff.

## 2. Construct Validity Criteria
### Target Capability
- **Target Capability**: Evaluate scientific data discovery and statistical analysis capability, including data hygiene, parser integrity, tolerance-aware computation, and split discipline.

### Observable Evidence
- **Observable Evidence**: Deterministic data normalization, reproducible gold answers across seeds, isolated execution logs, and multi-metric statistical reporting.

### Construct Smells
- **Construct Smells**:
  - *Idealized In-Memory Tables*: Synthetic trivial data lacking real-world noise, missing values, or calibration drift.
  - *Silent Record Dropping*: Dropping unparseable model responses from denominators instead of scoring them as failures.
  - *Data Leakage Across Splits*: Splitting by question row rather than by underlying study or source dataset, leaking table context.
  - *Host-Level Arbitrary Execution*: Running model-generated analysis scripts directly on host without sandboxing.

## 3. Operational Procedure
### Step 1: Ingest and Normalize Raw Datasets
- Record source/provider, URL, retrieval date, version, license/terms, digest and source identifier.
- Preserve raw bytes and apply versioned transformations; record encoding, delimiter, units, null policy, timezone, row count and schema.
- For database tasks, freeze schema and seed; for mined data-quality cases, preserve pre-fix snapshots and issue evidence.
- Reject path-traversal archives and oversize inputs.

### Step 2: Build Linked Question and Gold Records
- Generate structured JSONL records pairing question IDs, data files, target schema formats, gold values, and study split groups.
- Format example:
  ```json
  {"id":"q-01","file":"table.csv","question":"Compute...","format":{"mean_A":"number"},"gold":{"mean_A":3.0},"split_group":"source-7"}
  ```
- Validate unique IDs, links to existing files/gold, exact output/gold key equality, finite values and source-group split integrity.
- Recompute deterministic labels independently; preserve prompt/model/seed metadata for human-reviewed candidate queries.

### Step 3: Execute in Isolated Environment
- Isolate generated code using secure execution boundaries; avoid running uncontained Jupyter or host subprocesses.
- Enforce CPU, memory, and wall-clock execution timeouts; terminate lingering processes and clear scratch directories.
- Store both raw and parsed responses separately to support transparent ablation and repair tracking.

### Step 4: Multi-Metric Scoring and Reporting
- Evaluate numeric correctness using the relative/absolute tolerance formula `|prediction - gold| <= max(abs_tol, rel_tol * |gold|)` after standardizing units.
- Compute exact-question accuracy, average partial credit, and micro accuracy across task instances without dropping failures from denominators.
- Reference [implementation C: strict linked-record grading](../../references/implementation-examples.md) for loader invariants, parser behavior, and harness-error handling.

## 4. Critical Invariants & Pitfalls
- **Denominator Integrity**: Never silently discard invalid or unparseable JSON outputs; all attempted tasks must remain in the final score denominator.
- **Split Grouping**: Always split by source dataset or scientific experiment rather than individual question rows to prevent prompt contamination.
- **Unit Normalization**: Verify unit alignment (e.g. Kelvin vs Celsius, meters vs nanometers) before computing numerical tolerance errors.
- **Path Traversal Protection**: Inspect dataset archive extractions to prevent zip-slip or relative path escapes.

## 5. Decision Heuristics & Trade-offs
| Architectural Paradigm | Best Suited For | Strengths | Trade-offs & Limitations |
| --- | --- | --- | --- |
| **Strict Linked-Record Parsing** | Tabular Q&A, discrete parameter extraction | Sub-millisecond evaluation, exact key-level accounting | Requires strict output formatting; vulnerable to formatting variance |
| **Callable Unit Test Harness** | Function generation, library API invocations | Directly tests algorithmic logic and edge cases | Less representative of conversational or report-based science workflows |
| **Multi-Metric Plot/DataFrame Verification** | Exploratory data analysis, curve fitting | Validates end-to-end data processing pipelines | Requires image diffing or complex multidimensional array tolerances |

## 6. Self-Verification Checklist
- [ ] Every question ID links to an existing normalized dataset file and exact gold output schema.
- [ ] Reference analysis computes gold values within declared relative/absolute tolerances after unit normalization.
- [ ] Malformed, wrong-type, or missing responses score 0.0 as `invalid_submission` while remaining in denominators.
- [ ] Train/dev/test splits are grouped by underlying source dataset or study with zero cross-split table leakage.
- [ ] Sandboxed execution enforces CPU, memory, and wall-clock timeouts and blocks private label access.

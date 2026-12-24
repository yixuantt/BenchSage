---
name: verify-scientific-computing-data-discovery
description: Verify data-analysis answer packages for linked-record coverage, typed parsing, numeric rules and artifact-grounded evidence.
---

# Verify data discovery

## 1. Scope & Contracts
### Input Context
- **Input Context**: Built tabular and database data-discovery benchmark packages, question and gold schemas, execution sandboxes, and scoring parsers.

### Output Artifacts
- **Output Artifacts**: Verification reports, independent gold recomputation results, parser stress test logs, and admission decisions.

### Role Boundary
- **Role Boundary**: Execute independent verification on data-discovery benchmark packages; do not create or redefine data schemas and tasks directly.

## 2. Construct Validity Criteria
### Target Capability
- **Target Capability**: Verify data discovery tasks for linked-record integrity, typed parser robustness, tolerance accuracy, and denominator preservation.

### Observable Evidence
- **Observable Evidence**: Deterministic recomputation of gold values, failure on malformed or invalidly typed inputs, rejection of boundary mutants, and persistent denominators including empty submissions.

### Construct Smells
- **Construct Smells**:
  - *Silent Record Discarding*: Omitting malformed agent responses from aggregate denominators instead of recording them as failed attempts.
  - *Hardcoded In-Memory Assertions*: Evaluating data analysis scripts against synthetic mock dictionaries rather than raw data files.
  - *Ungrounded Qualitative Reports*: Accepting analysis summaries without verifying cited data columns or rows against source datasets.
  - *Tolerance Boundary Leakage*: Tolerances set wide enough to admit trivial constants or uncalibrated approximations.

## 3. Operational Procedure
### Step 1: Input and Schema Audit
- Verify immutable table and database files, question/label IDs, output-key grammar, unit/null policies, and aggregate denominators.
- Audit joins between question IDs and input datasets; verify absence of duplicate IDs, dangling files, or schema discrepancies.
- Align verification mechanics with shared oracle contracts: [exact-test](../../../../../verifier/references/oracles/exact-test-oracle.md) and [execution-metric](../../../../../verifier/references/oracles/execution-metric-oracle.md).

### Step 2: Independent Gold Recomputation and Reference Run
- Independently recompute expected values directly from frozen data files rather than relying on author-supplied labels or candidate prose.
- Execute the reference solver through the declared parser; verify that reference outputs pass all key assertions and tolerance bounds.

### Step 3: Parser Stress Testing and Boundary Mutation
- Probe with edge-case test vectors: duplicate JSON keys, non-finite numbers (NaN, Inf), string-encoded numbers where numeric types are required, and values just outside declared tolerance margins.
- Confirm that malformed outputs are classified as `invalid_submission` with zero score rather than crashing the evaluation harness.

### Step 4: Baseline Control, Reset Invariance, and Isolation Check
- Submit an empty nop response; ensure it receives zero reward while strictly remaining in the denominator.
- Reset the sandbox twice, clearing scratch files, databases, and processes; confirm identical data hashes across runs.
- Inspect agent execution spaces to guarantee private ground-truth files and grader logic are completely inaccessible.

## 4. Critical Invariants & Pitfalls
- **Denominator Integrity**: Never allow unparseable submissions to drop from denominator counts; macro and micro accuracy metrics must reflect all attempted instances.
- **Independent Gold Calculation**: Ground-truth answers must be verified through independent execution over the raw data substrates.
- **Strict Type Parsing**: Parsing engines must reject string-formatted numerals (e.g. `"2"` for `2`) when integer/float schemas are enforced.

## 5. Decision Heuristics & Trade-offs
| Architectural Paradigm | Best Suited For | Strengths | Trade-offs & Limitations |
| --- | --- | --- | --- |
| **Strict Linked-Record Parsing** | Tabular Q&A, discrete parameter extraction | Sub-millisecond evaluation, exact key-level accounting | Requires strict output formatting; vulnerable to formatting variance |
| **Callable Unit Test Harness** | Function generation, library API invocations | Directly tests algorithmic logic and edge cases | Less representative of conversational or report-based science workflows |
| **Multi-Metric Plot/DataFrame Verification** | Exploratory data analysis, curve fitting | Validates end-to-end data processing pipelines | Requires image diffing or complex multidimensional array tolerances |

## 6. Self-Verification Checklist
- [ ] Gold answers are independently recomputed from raw frozen tables and match packaged references within tolerance.
- [ ] Strict typed parser rejects duplicate keys, `NaN`/`Inf`, and string-typed numbers as `invalid_submission` (0.0 reward).
- [ ] Boundary mutants just outside numeric tolerances fail while empty nop remains in the aggregate denominator.
- [ ] Double sandbox reset restores identical input file hashes and clears all scratch files and processes.
- [ ] Private ground-truth labels and grader modules are verified unreachable from the candidate workspace.

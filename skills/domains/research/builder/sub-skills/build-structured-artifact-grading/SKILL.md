---
name: build-structured-artifact-grading
description: Implement research extraction and analysis benchmarks using typed artifacts, protected reference state, strict validation, and explicit delta scoring.
---

# Build Grading for Structured Research Artifacts

## 1. Scope & Contracts

### Input Context
- **Input Context**: Scientific literature inputs (papers, tables, supplementary data), target relational database schemas (e.g. SQLite), simulation config specifications (e.g. cosmology or chemistry parameter files), immutable initial state snapshots, and gold delta ground truth.

### Output Artifacts
- **Output Artifacts**: Isolated disposable execution environments, validated candidate submission records (`submission.json` / modified database state), structured tuple delta extractors, diff engines, and multi-metric evaluators (Tuple Precision, Recall, Macro-F1, and Schema Validity).

### Role Boundary
- **Role Boundary**: Builder implements database sandboxes, schema validation rules, transactional rollback wrappers, and state-diff scoring engines. Verifier audits grading fidelity and confirms transactional integrity across edge cases.

## 2. Construct Validity Criteria
- **Strict Transactional and Foreign Key Enforcement**: For database benchmarks (e.g. SQLite), execution connections must strictly enforce foreign key constraints (`PRAGMA foreign_keys = ON`) on every disposable connection. Unenforced constraints invalidate relational mutation benchmarks.
- **Delta-Based State Evaluation**: Scoring must evaluate mutated delta tuples relative to initial base state rather than comparing whole database snapshots. Untouched background rows must not inflate accuracy metrics.
- **Explicit Unit and Tolerance Canonicalization**: Numeric parameters extracted from literature must define strict absolute or relative tolerances (`atol`, `rtol`) and explicit dimension/unit conversions.
- **Disposable Sandbox Hermeticity**: Each agent evaluation runs against an isolated, disposable copy of the database or configuration file, preventing cross-test state leakage.

## 3. Operational Procedure
1. **Initial State and Reference Packaging**:
   - Package immutable starting state (`input.sqlite`), schema definition DDL, task instructions, and source document excerpts.
   - Maintain gold reference delta records in a protected store isolated from agent read access.
2. **Execution Environment Sandboxing**:
   - For relational database tasks, initialize disposable working copy for each candidate episode.
   - Execute `PRAGMA foreign_keys = ON;` on connection creation and verify status.
   - Wrap mutations in transactional boundaries with strict timeouts and statement caps.
3. **Structured Submission Parsing and Schema Validation**:
   - Ingest submitted SQL scripts, JSON payloads, or configuration files.
   - Validate against JSON schema or SQL type rules: reject NaN, infinity, untyped boolean-integer coercions, and undeclared extraneous fields.
4. **State Diff and Tuple Delta Scoring**:
   - Extract candidate modified tuples $\Delta_{\text{cand}}$ and compare against gold reference delta $\Delta_{\text{gold}}$:
     $$\text{Precision} = \frac{|\Delta_{\text{cand}} \cap \Delta_{\text{gold}}|}{|\Delta_{\text{cand}}|}, \quad \text{Recall} = \frac{|\Delta_{\text{cand}} \cap \Delta_{\text{gold}}|}{|\Delta_{\text{gold}}|}, \quad \text{F1} = \frac{2 \cdot P \cdot R}{P + R}$$
   - Penalize spurious updates to unrelated baseline rows.
5. **Boundary Fixture Validation**:
   - Run unit test fixture covering: correct delta insertion, missing updates, spurious mutations, foreign key constraint violation rollback, malformed SQL syntax, and no-op baseline tasks.

## 4. Critical Invariants & Pitfalls
- **Default SQLite Foreign Key Disabling**: In SQLite, foreign key constraints are disabled by default. Failing to explicitly execute `PRAGMA foreign_keys = ON` allows invalid dangling foreign keys to insert silently.
- **Full-Table Overlap Inflation**: Comparing full database tables instead of mutated deltas causes high baseline scores even when an agent performed zero mutations or made erroneous changes.
- **Silent Floating Point Clamping**: Never silently round or clamp numerical scientific extractions without explicit tolerance rules; record exact numerical discrepancies.
- **Non-Rollback State Contamination**: If an agent submission raises a database execution error, the environment must cleanly roll back to pristine baseline state before proceeding.

## 5. Decision Heuristics & Trade-offs

| Strategy | Primary Advantages | Latent Risks & Trade-offs | Recommended Context |
| :--- | :--- | :--- | :--- |
| **Relational Tuple Delta Diffing** | Mathematically rigorous; isolates exact state mutations from baseline rows | Requires formal relational schema definitions and clean delta extraction | Database extraction and lab inventory state mutation tasks |
| **Pydantic / Typed Schema Validation** | Enforces rigorous field types, units, and nested hierarchy constraints | Brittle if multiple valid schema variations exist in the source literature | Scientific parameter extraction from literature into structured configs |
| **Simulation End-to-End Execution** | Verifies functional executability and downstream physical validity | High compute overhead; fragile external simulator software dependencies | High-stakes downstream simulation benchmark environments |

## 6. Self-Verification Checklist
- [ ] Database connection setup explicitly enforces `PRAGMA foreign_keys = ON` and verifies status.
- [ ] State grading evaluates delta changes relative to base state rather than unmutated full tables.
- [ ] Schema validator strictly checks data types, required fields, and dimensioned units without silent coercion.
- [ ] Transaction rollbacks cleanly restore pristine state on database syntax or integrity errors.
- [ ] Offline test fixture validates correct handling of spurious edits, no-op tasks, and foreign key failures.
- [ ] Follows [worked implementation D](../../references/worked-implementations.md#implementation-d-paper-to-sqlite-delta) for LabDBDelta L-07 reference schema and delta calculations.

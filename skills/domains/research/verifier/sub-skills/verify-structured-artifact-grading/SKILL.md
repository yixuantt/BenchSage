---
name: research-verify-structured-artifact-grading
description: Verifies typed outputs, database deltas and execution grounding in research benchmark packages using production-path controls and mechanism-specific failure probes.
---

# Verify Typed Outputs, Database Deltas and Execution Grounding

## 1. Scope & Contracts

### Input Context
- **Input Context**: Immutable initial database images (`input.sqlite`), scientific source literature, schema DDL definitions, protected gold state deltas, parser and transaction wrappers, and candidate mutation scripts.

### Output Artifacts
- **Output Artifacts**: Structured artifact verification report (`structured_verification.json`), gate admission results (Gold, Nop, Boundary, Reset, Visibility), delta tuple confusion matrices (TP, FP, FN, F1), and transaction integrity audit logs.

### Role Boundary
- **Role Boundary**: Verifier validates relational database transactions, schema compliance, unit conversion tolerances, and rollback behavior against [designer contract](../../../designer/sub-skills/structured-research-artifacts/SKILL.md) and [builder procedure](../../../builder/sub-skills/build-structured-artifact-grading/SKILL.md). Oracle rules follow [spine verifier protocol](../../../../../verifier/SKILL.md) and [state-check oracle reference](../../../../../verifier/references/oracles/state-check-oracle.md).

## 2. Construct Validity Criteria
- **Mandatory Foreign Key Verification**: SQLite execution harnesses must verify that `PRAGMA foreign_keys = ON` is actively enforced prior to executing transactions. Unenforced foreign keys permit invalid relational states and fail admission.
- **Delta-Exclusive Evaluation**: Graders must compute precision, recall, and F1 over mutated delta tuples relative to initial state. Full-table byte comparisons or row comparisons that reward untouched baseline rows fail construct validity.
- **Transactional Failure Distinction**: A failed transaction rolling back to initial state must be recorded as an invalid execution attempt, never as a successful no-op pass.
- **Logical Row Equivalence**: Database validation must evaluate logical row equivalence (canonical primary keys and field values), rather than comparing raw SQLite binary file hashes.

## 3. Operational Procedure
1. **Initial State and Schema Verification**:
   - Verify initial database snapshot hash and schema DDL.
   - Confirm that gold reference deltas are stored in protected storage inaccessible to agent tasks.
2. **Execute Gold Delta Replay Control**:
   - Replay reference transaction script against a disposable database clone.
   - Confirm evaluated delta matches expected gold delta with $\text{Precision}=1.0, \text{Recall}=1.0, \text{F1}=1.0$.
3. **Execute Nop and Empty Mutation Control**:
   - Run zero-action submission against database. Confirm that for non-empty target tasks, evaluated delta yields $\text{F1}=0.0$.
4. **Execute Boundary and Spurious Edit Probes**:
   - Submit candidate script performing the correct update alongside an extraneous edit to an unrelated record. Confirm precision drops due to false positive delta tuple.
   - Submit invalid foreign key insertion (e.g. child record referencing non-existent parent). Verify that the transaction fails and cleanly rolls back, and that the harness records a transaction failure.
5. **Execute Configuration and Unit Tolerance Probes**:
   - Submit scientific configuration files containing acceptable alternative unit representations within predeclared tolerances. Verify grader accepts valid numerical equivalents.
   - Submit configuration with unsupported keys or out-of-bounds parameters; verify rejection.
6. **Execute State Reset Audit**:
   - Clone pristine database, execute mutations, trigger rollback, and compare resulting logical tables to baseline snapshot.
   - Verify zero residual temporary tables, locks, or mutated state across evaluation runs.

## 4. Critical Invariants & Pitfalls
- **Default SQLite Foreign Key Disabling**: In SQLite, foreign key constraints are disabled by default. If the harness omits `PRAGMA foreign_keys = ON`, invalid parent-child relations pass undetected.
- **Raw File Checksum Comparison**: SQLite updates file headers, free lists, and page ordering during writes. Comparing database file checksums rather than canonical SQL row contents causes false failure reports.
- **Confusing Rollback with Valid No-Op**: When an agent query crashes and rolls back, the database returns to initial state. Misinterpreting this as a valid intentional no-op produces false positive scores.
- **Inflexible Config String Comparison**: Rejecting valid scientific simulation configs due to whitespace or floating-point formatting when values are physically identical damages benchmark construct validity.

## 5. Decision Heuristics & Trade-offs

| Verification Strategy | Primary Advantages | Latent Risks & Trade-offs | Recommended Context |
| :--- | :--- | :--- | :--- |
| **Logical Tuple Delta Diffing** | High precision; isolates exact modified attributes regardless of database size | Requires dedicated state diff extractors and canonical row serialization | Relational database extraction and lab inventory benchmark tasks |
| **Pydantic Schema Tolerance Validation** | Validates structured JSON/YAML with explicit typing and physical unit rules | Complex schema definitions required for multi-format scientific outputs | Literature-to-simulation configuration benchmarks |
| **End-to-End Sandbox Simulation Execution** | Confirms extracted artifacts produce physically valid execution outputs | Heavy compute overhead and external compiler/simulator requirements | Final qualification of simulation-ready research benchmarks |

## 6. Self-Verification Checklist
- [ ] Database connection verifies `PRAGMA foreign_keys = ON` is active before executing transactions.
- [ ] Scoring computes Precision, Recall, and F1 strictly over modified delta tuples relative to baseline state.
- [ ] Gold reference delta script achieves $\text{F1}=1.0$ through the evaluation pipeline.
- [ ] Spurious updates to unrelated records properly penalize candidate precision.
- [ ] Invalid foreign key operations trigger immediate transaction rollback and failure classification.
- [ ] Initial state stores and disposable clones reset completely to baseline between evaluation runs.

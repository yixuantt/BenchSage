---
name: tool-use-verify-domain-workflows
description: Verify enterprise domain workflows, multi-table database queries, multimodal evidence bindings, and transactional business logic constraints.
---

# Verify Domain Workflows and Business Logic Invariants

This procedure verifies enterprise domain tool packages by executing multi-table SQL queries, validating multimodal asset extractions, enforcing transactional business logic invariants, and checking relational integrity.

- **References**: [offline-protocol-runtime](../../../builder/references/offline-protocol-runtime.md), [resource-and-evidence](../../../builder/references/resource-and-evidence.md), [source-provenance](../../../designer/references/source-provenance.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Domain workflow task packages (`task.toml`, `instruction.md`, `environment/`, `solution/`, `boundary/`, `tests/test.sh`, `oracle.json`), database dump files, multimodal evidence assets, business logic rules, and query timeout budgets.

### Output Artifacts
- **Output Artifacts**: Gate verification records documenting query result set comparisons, database integrity checks, balance invariant proofs, and admission decisions in `VERIFY.md`.

### Role Boundary
- **Role Boundary**: Verifies enterprise domain query and workflow packages independently.
  - *Mandatory Duties*: Execute queries directly against database engines; compare result tuples by value; enforce relational foreign keys; verify transactional business invariants.
  - *Strict Prohibitions*: Prohibited from evaluating SQL queries by raw string matching. Prohibited from allowing analytical queries to modify database state.

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Measure multi-table SQL query synthesis, data extraction from multimodal artifacts, and transactional ledger operations — the capability admitted packages must genuinely exercise.

### Observable Evidence
- **Observable Evidence**: Syntactically valid SQL queries, correct returned relational tuples matching ground-truth result sets, and verified transactional state updates preserving domain balance equalities.

### Construct Smells
- **Construct Smells**:
  - *Raw String Query Matching*: Comparing SQL queries via string regex rather than executing them against the database and inspecting result sets.
  - *Unchecked Schema Invariants*: Allowing inserts that violate foreign keys or balance constraints without raising database errors.
  - *Mutable Contamination in Read Tasks*: Allowing analytical query tasks to mutate database tables during evaluation.
  - *Unpinned Seed Data*: Database fixtures that drift or vary between trials, breaking relational joins.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Deploy relational database engine (e.g., SQLite or PostgreSQL) and initialize schemas with foreign keys and indexes.
- Populate seed data from immutable SQL dumps and verify checksums.

### Step 2: Declared Interface & Package Surface Audit
- Audit the declared query and schema inspection tools and their parameter validation.
- Verify that multimodal evidence assets (receipt images, invoice PDFs) exposed in the agent workspace match task manifests without leaking private labels or metadata.
- Confirm `instruction.md` states the business query or update objective without leaking expected SQL or result tuples.

### Step 3: Oracle & Boundary Controls Audit
- Execute reference solution: confirm queries execute cleanly and returned tuples match ground truth (reward 1.0).
- Confirm transactional update tasks preserve balance equalities (e.g., debits equal credits in ledger).
- Execute boundary cases: malformed SQL syntax returns a typed error; query with missing join returning wrong tuples fails with 0.0 reward.

### Step 4: Package Validation & Downstream Handoff
- Verify database state resets completely from seed dump between trials.
- Record query results, execution times, and admission decisions in `VERIFY.md`.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Execution-Grounded SQL Oracles)*: Never evaluate SQL or database queries by string matching; queries must be executed against the database and results compared by value and type.
- *Invariant 2 (Relational Referential Integrity)*: Database operations must enforce strict foreign key constraints; inserting orphaned records must trigger typed constraint violations.
- *Invariant 3 (Transactional Invariant Preservation)*: Operations involving account balances, inventory tallies, or double-entry ledgers must preserve domain invariants.
- *Invariant 4 (Read-Only Safety on Query Tasks)*: Analytical query tasks must execute within read-only transactions to prevent accidental state modification during read operations.

## 5. Decision Heuristics & Trade-offs

| Domain Verification Strategy | Execution Mechanics | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **Direct Tuple Set Comparison** | Execute SQL against database; sort and compare returned relational tuples | 100% objective, execution-grounded, handles alternative valid queries | Query formatting must be normalized before tuple diff | Enterprise SQL query synthesis and database agent benchmarks |
| **Transactional Invariant Audit** | Verify mathematical invariants (e.g., total account balance sum remains constant) | Verifies business logic integrity beyond simple field assertions | Requires formal domain invariant modeling | Financial reconciliation, banking, and ERP workflow tasks |
| **Multimodal Evidence Grounding** | Reconcile extracted document data against database state | Evaluates end-to-end multimodal perception and structured reasoning | Multimodal rendering variance across operating systems | Invoice processing, receipt parsing, and auditing tasks |

## 6. Self-Verification Checklist

- [ ] Task package passes `validate_task_package.py` validation.
- [ ] Database schema enforces foreign keys, unique constraints, and check constraints.
- [ ] Evaluation script executes queries against the database and compares result sets by value.
- [ ] Transactional updates preserve domain balance equalities and double-entry invariants.
- [ ] Reference solution executes cleanly and scores 1.0; boundary cases fail as declared.

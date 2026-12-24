---
name: build-tool-domain-workflows
description: Build structured-domain workflows, relational database harnesses, multimodal evidence adapters, and transactional business logic validators.
---

# Build Domain Workflows

This sub-skill implements relational database backends, multimodal document extractors, transactional business logic runners, and data integrity oracles for enterprise domain tool-use benchmarks.

- **References**: [offline-protocol-runtime](../../references/offline-protocol-runtime.md), [resource-and-evidence](../../references/resource-and-evidence.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Relational database schemas, SQL fixtures, enterprise business logic constraints, multimodal asset files, tool schemas, and query timeout limits from the designer handoff.

### Output Artifacts
- **Output Artifacts**: Self-contained task packages containing database instances (SQLite or containerized SQL), document assets, query execution hooks (`tests/test.sh`), reference query scripts (`solution/`), and `oracle.json`.

### Role Boundary
- **Role Boundary**: Materializes database engines, document fixtures, and relational query evaluators.
  - *Mandatory Duties*: Provision relational databases with foreign key constraints; enforce read-only analytical query boundaries; compare query result sets by value; verify transactional invariants.
  - *Strict Prohibitions*: Prohibited from evaluating SQL queries by raw string matching. Prohibited from certifying verification admission decisions.

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Measure multi-table SQL query synthesis, data extraction from multimodal artifacts, and transactional ledger operations in enterprise workflows, as exercised by the built tasks.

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
- Deploy relational database engine (e.g., SQLite or containerized PostgreSQL) and initialize schemas with foreign keys and indexes.
- Populate seed data from immutable SQL dumps and verify checksums.

### Step 2: Observation & Interface Surface Mapping
- Expose query and schema inspection tools with parameter validation.
- Provide multimodal evidence assets (receipt images, invoice PDFs) in the agent workspace.
- Author `instruction.md` stating the business query or update objective without leaking the expected SQL query or result tuples.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Implement `tests/test.sh` that executes the submitted query or script against the database, sorting and comparing returned tuples against ground truth.
- Verify transactional invariants: verify account balance equalities or inventory counts remain balanced after update tasks.
- Author negative controls under `boundary/` (e.g., syntactically malformed SQL, query with missing join returning wrong tuples) and record expected failures in `oracle.json`.

### Step 4: Package Validation & Downstream Handoff
- Validate static structure: `python3 contracts/validate_task_package.py <package>`.
- Confirm reference solution scores 1.0 and boundary controls fail as declared.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Execution-Grounded SQL Oracles)*: Never evaluate SQL or database queries by string matching; queries must be executed against the database and results compared by value and type.
- *Invariant 2 (Relational Referential Integrity)*: Database operations must enforce strict foreign key constraints; inserting orphaned records must trigger typed constraint violations.
- *Invariant 3 (Transactional Invariant Preservation)*: Operations involving account balances, inventory tallies, or double-entry ledgers must preserve domain invariants.
- *Invariant 4 (Read-Only Safety on Query Tasks)*: Analytical query tasks must execute within read-only transactions to prevent accidental state modification during read operations.

## 5. Decision Heuristics & Trade-offs

| Domain Implementation | Database Engine & Runtime | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **Local SQLite Enterprise Schema** | Embedded SQLite database with multi-table relational schema | Ultra-fast startup; 100% deterministic; zero external service dependencies | Lacks distributed database features (stored procedures, roles) | Enterprise SQL query synthesis and database agent benchmarks |
| **PostgreSQL Container Lab** | Containerized PostgreSQL instance with complex schemas and JSONB | Authentic enterprise database behavior; supports complex extensions | Higher container overhead; requires socket connection wait loops | Advanced database administration and complex migration tasks |
| **Multimodal Document-DB Pipeline** | Image/PDF evidence coupled with relational database records | Measures multi-modal information extraction and reconciliation | Multimodal rendering variance across operating systems | Financial reconciliation, invoice processing, and audit workflows |

## 6. Self-Verification Checklist

- [ ] Task package passes `validate_task_package.py` validation.
- [ ] Database schema enforces foreign keys, unique constraints, and check constraints.
- [ ] Evaluation script executes queries against the database and compares result sets by value.
- [ ] Transactional updates preserve domain balance equalities and double-entry invariants.
- [ ] Reference solution executes cleanly and scores 1.0; boundary cases fail as declared.

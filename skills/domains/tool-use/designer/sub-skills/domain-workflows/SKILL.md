---
name: design-tool-domain-workflows
description: Design structured-domain, database, spreadsheet, or multimodal tool workflows governed by strict business logic and hard schema constraints.
---

# Design Domain and Multimodal Tool Workflows

This sub-skill specifies evaluations measuring agent execution over enterprise domains (SQL databases, financial ledgers, spreadsheet workbooks, multimodal search APIs) governed by rigorous domain constraints, schema invariants, and relational integrity.

- **References**: [method-comparison](../../references/method-comparison.md), [source-provenance](../../references/source-provenance.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Domain database schemas, relational foreign keys, enterprise business logic rules, multimodal evidence assets (receipts, charts, tables), and evaluation budgets from the accepted plan.

### Output Artifacts
- **Output Artifacts**: Formal workflow task specifications, domain database dumps, schema validation contracts, multi-table query benchmarks, multimodal asset bindings, and builder handoff documentation.

### Role Boundary
- **Role Boundary**: Specifies enterprise domain schemas, relational invariants, and business logic constraints.
  - *Mandatory Duties*: Ground tasks in realistic multi-table relational databases or multimodal asset stores; author declarative constraints; enforce domain validation rules.
  - *Strict Prohibitions*: Prohibited from provisioning database server processes (reserved for Builder). Prohibited from certifying verification admission passes (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate multi-table relational reasoning, schema-constrained query synthesis, cross-modal evidence extraction, and transactional consistency in complex enterprise domains.

### Observable Evidence
- **Observable Evidence**: Syntactically valid SQL queries, schema-compliant tool payloads, verified database updates satisfying foreign key and balance constraints, and accurate extracted multimodal values.

### Construct Smells
- **Construct Smells**:
  - *Single-Table Flat Toys*: Mocking enterprise data as flat 3-column CSV files without relational joins, foreign keys, or integrity constraints.
  - *Unchecked SQL Injections / Malformed Queries*: Accepting invalid SQL or malformed payloads without database syntax and type verification.
  - *Missing Transactional Invariants*: Tasks where financial balances or inventory counts can be modified without preserving double-entry accounting equalities.
  - *Textual Query Approximation*: Scoring SQL queries by comparing raw query strings rather than executing queries and inspecting result sets.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Curate realistic multi-table schemas (e.g., e-commerce orders, hospital patient records, corporate accounting ledgers) with authentic column constraints and indexes.
- Pin database seed state in immutable SQL or SQLite fixtures.

### Step 2: Observation & Interface Surface Mapping
- Expose domain query tools (e.g., `execute_sql`, `get_schema`, `inspect_table`) with strict timeout and row-limit policies.
- Provide multimodal evidence assets (e.g., invoice PDFs, receipt images, CSV reports) in the agent workspace.
- Ensure private ground-truth query answers and evaluation assertions remain hidden.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Implement deterministic oracles: execute candidate queries and verify that result sets match expected relational tuples, accounting for allowable column ordering.
- Enforce transactional invariants: verify that balance updates preserve net-zero sum or invariant equalities across related tables.
- Author negative controls: malformed SQL syntax returns a typed error; queries failing relational foreign keys are rejected.

### Step 4: Package Validation & Downstream Handoff
- Group database schemas and scenario templates by domain family to prevent split contamination.
- Assemble builder handoff package containing database dump files, schema definitions, and expected query results.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Execution-Grounded SQL Oracles)*: Never evaluate SQL or database queries by string matching; queries must be executed against the database and results compared by value and type.
- *Invariant 2 (Relational Referential Integrity)*: Database operations must enforce strict foreign key constraints; inserting orphaned records must trigger typed constraint violations.
- *Invariant 3 (Transactional Invariant Preservation)*: Operations involving account balances, inventory tallies, or double-entry ledgers must preserve domain invariants.
- *Invariant 4 (Read-Only Safety on Query Tasks)*: Analytical query tasks must execute within read-only transactions to prevent accidental state modification during read operations.

## 5. Decision Heuristics & Trade-offs

| Domain Architecture | Data Engine & Runtime | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **Local SQLite Enterprise Schema** | Embedded SQLite database with multi-table relational schema | Ultra-fast startup; 100% deterministic; zero external service dependencies | Lacks distributed database features (stored procedures, roles) | Enterprise SQL query synthesis and database agent benchmarks |
| **PostgreSQL Container Lab** | Containerized PostgreSQL instance with complex schemas and JSONB | Authentic enterprise database behavior; supports complex extensions | Higher container overhead; requires socket connection wait loops | Advanced database administration and complex migration tasks |
| **Multimodal Document-DB Pipeline** | Image/PDF evidence coupled with relational database records | Measures multi-modal information extraction and reconciliation | Multimodal rendering variance across operating systems | Financial reconciliation, invoice processing, and audit workflows |

## 6. Self-Verification Checklist

- [ ] Database schema embodies multi-table relational complexity with foreign keys and constraints.
- [ ] Query evaluations execute against the database and compare result sets by value rather than string match.
- [ ] Financial or inventory operations enforce domain invariants and double-entry balance constraints.
- [ ] Analytical queries run in read-only sandboxes to prevent accidental state mutation.
- [ ] Database seeds and scenario templates reset cleanly between evaluation episodes.

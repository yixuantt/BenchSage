---
name: build-stateful-software-interaction-benchmark
description: Implement resettable multi-step application tasks with controlled state, typed tool/UI actions, event traces, protected terminal-state oracles, and intent-aware result records.
---

# Build Stateful Interaction Benchmarks

The stateful-interaction builder implements multi-turn environments with persistent databases, REST/CLI interfaces, action schema adapters, trace logging, and terminal state oracles.

- **References**: [source-provenance](../../references/source-provenance.md), [specialized-oracles](../../references/specialized-oracles.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Application schemas, initial database fixtures, action API definitions, user requests, goal predicates, and turn/step limits from the designer handoff.

### Output Artifacts
- **Output Artifacts**: Self-contained task package directory conforming to `contracts/task_package.md` containing `instruction.md`, `environment/` (application backend and database containers), `tests/test.sh` (state evaluator), `solution/` (reference multi-turn trace script), `boundary/` (faulty trace scripts), and `oracle.json`.

### Role Boundary
- **Role Boundary**: Materializes application servers, action dispatchers, event loggers, and state evaluators.
  - *Mandatory Duties*: Provision ephemeral databases and mock services; enforce action schemas and budgets; record timestamped action/observation traces; evaluate persistent state deltas.
  - *Strict Prohibitions*: Prohibited from allowing agents to inspect grading database tables directly. Prohibited from certifying verification admission decisions.

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Reify multi-turn software workflows assessing sequential action planning, state tracking across tool invocations, error recovery, and data integrity preservation.

### Observable Evidence
- **Observable Evidence**: Persistent entities and relations exist in the application database matching goal predicates, complete structured event logs, absence of prohibited side effects, and score 1.0 in `/logs/verifier/reward.txt`.

### Construct Smells
- **Construct Smells**:
  - *Unpersisted In-Memory State*: Evaluating responses that exist only in server memory or process state without durable database commits.
  - *Permissive Unvalidated Actions*: Tool servers that accept arbitrary untyped payloads without validating schemas or foreign key constraints.
  - *Ignored Critical Failures*: Allowing agents to pass overall goals even when critical safety, authorization, or privacy constraints are violated.
  - *Non-Deterministic State Leakage*: State mutations from previous runs surviving into subsequent evaluation trials due to missing database drops.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Deploy application backend service and database engine within the task environment.
- Initialize database from immutable initial fixture (e.g., SQLite file, SQL dump, JSON store).
- Verify database state hashes deterministically before any agent action.

### Step 2: Observation & Interface Surface Mapping
- Expose typed tool/API surface with formal OpenAPI or JSONSchema specifications.
- Author `instruction.md` detailing user requests, available tools, parameters, and operational constraints.
- Configure interaction limits: maximum action turns, step timeouts, and error allowances.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Implement `tests/test.sh` that queries the database directly, checking each goal predicate and verifying no unauthorized record modifications occurred.
- Author reference solution under `solution/` executing the required multi-turn sequence and achieving 100% goal predicate satisfaction.
- Author negative controls under `boundary/` (e.g., solution omitting critical privacy flag, solution failing error recovery) and declare expected failure in `oracle.json`.

### Step 4: Package Validation & Downstream Handoff
- Validate task package using `python3 contracts/validate_task_package.py <package>`.
- Confirm reference solution scores 1.0 and boundary cases score within `[0.0, 1.0)`.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Direct Database Inspection)*: State evaluation must inspect persistent storage directly via SQL/ORM queries, rather than relying on agent self-reported completion messages.
- *Invariant 2 (Critical Predicate Gating)*: Safety, authorization, and privacy predicates must serve as hard gates; failure of a critical predicate results in immediate 0.0 reward.
- *Invariant 3 (Atomic Database Snapshotting)*: The database must be completely wiped and reloaded from the immutable snapshot before every evaluation trial.
- *Invariant 4 (Stale Version Recovery)*: Concurrent modification or stale version conflicts must be handled gracefully by returning typed error codes that allow agent recovery.

## 5. Decision Heuristics & Trade-offs

| Implementation Paradigm | Architecture & State Engine | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **Local SQLite / Mock Backend** | Ephemeral SQLite file with lightweight Python/Node API server | Zero network overhead; instantaneous state reset; simple packaging | Reduced fidelity for distributed systems features | API tool use, workflow automation, database ops |
| **Multi-Container Microservices** | Docker-compose running backend, PostgreSQL, and Redis | Authentic production architecture and network behavior | Higher memory footprint and container startup time | Enterprise application workflows and SaaS benchmarks |
| **In-Process State Machine** | Python class tracking state transitions and emitting events | Deterministic, ultra-fast, seamless programmatic fault injection | Does not test real network protocols or serializations | Algorithmic state tracking and recovery benchmarks |

## 6. Self-Verification Checklist

- [ ] Task package passes `validate_task_package.py` validation.
- [ ] Initial database fixture is cryptographically verified and resets atomically.
- [ ] Reference trace executes within turn limits and satisfies all goal predicates.
- [ ] Boundary trace violating critical privacy/safety predicates produces reward 0.0.
- [ ] Grader queries persistent storage directly without relying on text assertions.

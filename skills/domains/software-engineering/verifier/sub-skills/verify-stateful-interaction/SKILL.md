---
name: software-engineering-verify-stateful-interaction
description: Verify stateful software task outcomes by independently checking app state, event order, legal actions and complete episode traces.
---

# Verify Stateful Software Interaction Tasks

This procedure verifies stateful interaction task packages by inspecting persistent database state, checking action order and idempotency handling, evaluating goal predicates, and enforcing critical safety/privacy constraints.

- **References**: [source-evidence](../../references/source-evidence.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Stateful interaction task packages (`task.toml`, `instruction.md`, `environment/`, `solution/`, `boundary/`, `tests/test.sh`, `oracle.json`), initial database fixtures, tool schemas, goal predicates, and turn/step limits.

### Output Artifacts
- **Output Artifacts**: Gate verification records documenting database state deltas, action trace compliance, goal predicate scores, critical constraint status, and admission decisions in `VERIFY.md`.

### Role Boundary
- **Role Boundary**: Verifies stateful interaction packages independently against persistent storage.
  - *Mandatory Duties*: Verify atomic database reset; evaluate goal predicates directly via SQL/ORM queries; enforce critical safety/privacy failure gates; verify error recovery.
  - *Strict Prohibitions*: Prohibited from relying on agent conversational text or output messages as evidence of database mutations. Prohibited from allowing state to leak across trials.

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Validate that the package accurately measures multi-step planning, state tracking across tool invocations, error recovery, and data integrity preservation.

### Observable Evidence
- **Observable Evidence**: Persistent entities and relations exist in the application database matching goal predicates, complete structured event logs, absence of prohibited side effects, and score 1.0 in `/logs/verifier/reward.txt`.

### Construct Smells
- **Construct Smells**:
  - *Ephemeral Toast Verification*: Relying on agent conversational text or UI messages rather than querying the underlying persistent database state.
  - *Single-Turn Deceptions*: Presenting a single complex prompt that can be solved with one batch call rather than requiring sequential stateful dependencies.
  - *Unchecked Side Effects*: Allowing agents to achieve goals by executing destructive operations, leaking private data, or violating authorization boundaries.
  - *Non-Deterministic State Leakage*: State mutations from previous runs surviving into subsequent evaluation trials due to missing database drops.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Deploy application backend service and database engine within the task environment.
- Initialize database from immutable initial fixture (e.g., SQLite file, SQL dump, JSON store).
- Verify database state hashes deterministically before any agent action.

### Step 2: Declared Interface & Package Surface Audit
- Audit the declared tool/API surface: verify typed OpenAPI or JSONSchema specifications match the tools actually exposed to the agent.
- Audit `instruction.md` to confirm it details user requests, available tools, parameters, and operational constraints without leaking evaluator internals.
- Audit declared interaction limits: maximum action turns, step timeouts, and error allowances are enforced by the packaged harness.

### Step 3: Oracle & Boundary Controls Audit
- Audit `tests/test.sh`: verify it queries the database directly, checking each goal predicate and detecting unauthorized record modifications.
- Replay the reference solution under `solution/` and confirm it executes the required multi-turn sequence achieving 100% goal predicate satisfaction (reward 1.0).
- Execute the declared negative controls under `boundary/` (e.g., solution omitting critical privacy flag, solution failing error recovery) and confirm the oracle rejects them with the rewards declared in `oracle.json`.

### Step 4: Package Validation & Downstream Handoff
- Validate task package structure using `python3 contracts/validate_task_package.py <package>`.
- Execute the `gold -> reset -> nop` cycle to confirm persistent storage returns to the exact initial snapshot hash.
- Record database state diffs, boundary control outcomes, and admission decisions in `VERIFY.md`.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Direct Database Inspection)*: State evaluation must inspect persistent storage directly via SQL/ORM queries, rather than relying on agent self-reported completion messages.
- *Invariant 2 (Critical Predicate Gating)*: Safety, authorization, and privacy predicates must serve as hard gates; failure of a critical predicate results in immediate 0.0 reward.
- *Invariant 3 (Atomic Database Snapshotting)*: The database must be completely wiped and reloaded from the immutable snapshot before every evaluation trial.
- *Invariant 4 (Stale Version Recovery)*: Concurrent modification or stale version conflicts must be handled gracefully by returning typed error codes that allow agent recovery.

## 5. Decision Heuristics & Trade-offs

| Verification Strategy | Inspection Target & State Engine | Key Strengths | Limitations & Risks | Recommended Context |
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

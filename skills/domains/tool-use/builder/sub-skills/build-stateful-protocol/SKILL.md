---
name: build-tool-stateful-protocol
description: Build stateful protocol tasks with persistent database backends, confirmation barrier enforcement, and state delta evaluation oracles.
---

# Build Stateful Protocol Tasks

This sub-skill implements persistent database storage, multi-turn stateful tool dispatchers, confirmation token barriers, and terminal state evaluation oracles for stateful tool benchmarks.

- **References**: [offline-protocol-runtime](../../references/offline-protocol-runtime.md), [resource-and-evidence](../../references/resource-and-evidence.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Application state schemas, database fixtures, tool schemas, confirmation token rules, and step limits from the designer handoff.

### Output Artifacts
- **Output Artifacts**: Self-contained task packages containing database engines, stateful tool dispatchers, state evaluation scripts (`tests/test.sh`), reference interaction traces (`solution/`), and `oracle.json`.

### Role Boundary
- **Role Boundary**: Materializes persistent databases, confirmation adapters, and state delta evaluators.
  - *Mandatory Duties*: Provision persistent database stores; enforce confirmation token barriers; evaluate database state mutations directly; implement atomic database reset.
  - *Strict Prohibitions*: Prohibited from evaluating stateful tasks using agent text output rather than database storage. Prohibited from certifying verification admission decisions.

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Measure multi-turn tool calling, persistent state mutation, policy compliance, confirmation token handling, and transaction idempotency, as exercised by the built protocol tasks.

### Observable Evidence
- **Observable Evidence**: Persistent entities and relations exist in the database matching goal assertions, confirmation tokens properly acquired before irreversible operations, and complete ordered action traces.

### Construct Smells
- **Construct Smells**:
  - *Stateless Mock Shortcuts*: Evaluating tasks where tools return static strings without persisting mutations to database storage.
  - *Bypassed Confirmation Barriers*: Allowing agents to execute irreversible write operations without acquiring required confirmation tokens.
  - *Single-Turn Deceptions*: Presenting a prompt that can be solved in one step rather than requiring sequential stateful dependencies.
  - *Unclean State Residue*: Allowing state mutations from previous runs to survive into subsequent evaluation trials due to missing database drops.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Deploy tool execution backend with database storage (e.g., SQLite or containerized SQL).
- Initialize database from immutable initial fixture and verify checksum.

### Step 2: Observation & Interface Surface Mapping
- Expose read, staged write, and commit tools with parameter schemas.
- Enforce confirmation barrier: irreversible write tools require a valid confirmation token acquired from previous steps.
- Configure interaction limits: maximum turns, call caps, and execution timeouts.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Implement `tests/test.sh` that queries the database directly, checking each goal predicate and verifying no unauthorized record modifications occurred.
- Author reference solution under `solution/` executing the required multi-turn sequence and achieving 100% goal predicate satisfaction.
- Author negative controls under `boundary/` (e.g., executing write without confirmation token, submitting duplicate operations) and declare expected failure in `oracle.json`.

### Step 4: Package Validation & Downstream Handoff
- Validate static structure: `python3 contracts/validate_task_package.py <package>`.
- Confirm reference solution scores 1.0 and boundary controls fail as declared.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Direct Database Inspection)*: State evaluation must inspect persistent storage directly via SQL/ORM queries, rather than relying on agent self-reported completion messages.
- *Invariant 2 (Confirmation Barrier Enforcement)*: Irreversible write operations must fail unless preceded by valid confirmation tokens or explicit user approval steps.
- *Invariant 3 (Atomic Episode Reset)*: The database must be completely wiped and reloaded from the immutable snapshot before every evaluation trial.
- *Invariant 4 (Idempotent Action Semantics)*: Repeated API calls with identical arguments must not create duplicate records or leave corrupted partial state.

## 5. Decision Heuristics & Trade-offs

| Protocol Architecture | State Engine & Execution | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **Local SQLite Mock Service** | Ephemeral SQLite file with Python tool dispatcher and schema checks | Fast, 100% deterministic, simple packaging, lightweight | Does not model network latencies or distributed race conditions | Standard tool calling and API orchestration benchmarks |
| **Two-Phase Commit Protocol** | Separate prepare and commit tools with short-lived session tokens | Rigorous test of confirmation handling and authorization policies | Requires strict token timeout and tracking logic | Financial transactions, administrative actions, and safety |
| **Interactive Dialogue Server (τ-bench)** | Simulated user state machine interacting across multiple tool turns | Models conversational ambiguity, clarification, and user confirmation | State machine complexity; potential conversation branch explosion | Customer support, multi-intent assistants, and proactive agents |

## 6. Self-Verification Checklist

- [ ] Task package passes `validate_task_package.py` validation.
- [ ] Task environment maintains persistent database state across multi-turn interactions.
- [ ] Evaluation oracle validates persistent state changes directly via database inspection.
- [ ] Irreversible operations require explicit confirmation tokens before committing.
- [ ] Database state resets cleanly and deterministically between evaluation episodes.

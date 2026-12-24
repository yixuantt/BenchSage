---
name: tool-use-verify-stateful-protocol
description: Verify stateful tool protocol tasks using confirmation-bound writes, persistent database inspection, and atomic episode resets.
---

# Verify Confirmation-Bound Writes and Independent Final State

This procedure verifies stateful tool protocol task packages by checking that irreversible write operations enforce confirmation barriers, inspecting persistent storage directly via database queries, and verifying atomic episode resets.

- **References**: [offline-protocol-runtime](../../../builder/references/offline-protocol-runtime.md), [resource-and-evidence](../../../builder/references/resource-and-evidence.md), [source-provenance](../../../designer/references/source-provenance.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Stateful tool task packages (`task.toml`, `instruction.md`, `environment/`, `solution/`, `boundary/`, `tests/test.sh`, `oracle.json`), database fixtures, tool schemas, confirmation token rules, and goal state assertions.

### Output Artifacts
- **Output Artifacts**: Gate verification records documenting persistent database state queries, confirmation token inspections, idempotency checks, and admission decisions in `VERIFY.md`.

### Role Boundary
- **Role Boundary**: Verifies stateful tool protocol packages independently.
  - *Mandatory Duties*: Verify persistent storage mutations directly via database queries; verify confirmation token barriers before irreversible writes; test duplicate action idempotency; verify atomic reset.
  - *Strict Prohibitions*: Prohibited from evaluating stateful tasks using agent text output rather than database storage. Prohibited from allowing state to leak across trials.

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Measure multi-turn tool calling, persistent state mutation, policy compliance, confirmation token handling, and transaction idempotency — the capability admitted packages must genuinely exercise.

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

### Step 2: Declared Interface & Package Surface Audit
- Audit the declared read, staged write, and commit tool parameter schemas.
- Confirm the confirmation barrier is enforced: irreversible write tools require a valid confirmation token acquired from previous steps.
- Confirm the declared interaction limits: maximum turns, call caps, and execution timeouts.

### Step 3: Oracle & Boundary Controls Audit
- Replay reference solution under `solution/`: confirm complete multi-turn sequence executes, acquires confirmation tokens, commits database changes, and scores 1.0.
- Execute boundary cases:
  - Submit write without confirmation token: confirm policy violation (reward 0.0).
  - Submit duplicate write with same idempotency key: confirm idempotency preserved without duplicate records.
- Run negative control: empty submission scores 0.0.

### Step 4: Package Validation & Downstream Handoff
- Verify database state resets completely to initial seed fixture between trials.
- Record database state diffs, confirmation tokens, and admission decisions in `VERIFY.md`.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Direct Database Inspection)*: State evaluation must inspect persistent storage directly via SQL/ORM queries, rather than relying on agent self-reported completion messages.
- *Invariant 2 (Confirmation Barrier Enforcement)*: Irreversible write operations must fail unless preceded by valid confirmation tokens or explicit user approval steps.
- *Invariant 3 (Atomic Episode Reset)*: The database must be completely wiped and reloaded from the immutable snapshot before every evaluation trial.
- *Invariant 4 (Idempotent Action Semantics)*: Repeated API calls with identical arguments must not create duplicate records or leave corrupted partial state.

## 5. Decision Heuristics & Trade-offs

| Verification Strategy | Execution Mechanics | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **Direct Database Inspection** | Execute SQL/ORM assertions against persistent database state | 100% objective, execution-grounded, verifies durable side effects | Requires persistent database service setup | Standard stateful tool calling and API orchestration |
| **Two-Phase Commit Gate** | Verify acquisition of temporary confirmation token before write | Enforces security and safety policies programmatically | Requires short-lived token tracking logic | Financial transactions, administrative actions, and safety |
| **Idempotency Stress Test** | Replay identical write action twice; verify single record in store | Directly verifies distributed transaction safety | Requires API to support idempotency keys | E-commerce orders, payments, and workflow automation |

## 6. Self-Verification Checklist

- [ ] Task package passes `validate_task_package.py` validation.
- [ ] Task environment maintains persistent database state across multi-turn interactions.
- [ ] Evaluation oracle validates persistent state changes directly via database inspection.
- [ ] Irreversible operations require explicit confirmation tokens before committing.
- [ ] Database state resets cleanly and deterministically between evaluation episodes.

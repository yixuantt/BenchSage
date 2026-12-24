---
name: design-tool-stateful-protocol
description: Design multi-turn tool interaction protocols requiring state tracking, confirmation gates, idempotency handling, and persistent state verification.
---

# Design Stateful Protocol Tasks

This sub-skill specifies evaluations measuring an agent's capability to operate across multi-turn stateful tool sessions where tool actions mutate underlying system state, confirmation gates protect high-risk operations, and terminal success depends on persistent storage verification.

- **References**: [method-comparison](../../references/method-comparison.md), [source-provenance](../../references/source-provenance.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Application state schemas, database fixtures, tool schemas, confirmation policy rules, multi-turn interaction limits, and evaluation budgets from the accepted plan.

### Output Artifacts
- **Output Artifacts**: Formal stateful protocol task specifications, initial database dumps, tool contracts, confirmation token protocols, goal state assertions, and builder handoff documentation.

### Role Boundary
- **Role Boundary**: Specifies stateful tool interaction protocols, state mutation schemas, and terminal oracles.
  - *Mandatory Duties*: Define persistent state entities and relations; author confirmation barrier protocols for irreversible writes; specify goal assertions over terminal storage snapshots; enforce atomic state reset.
  - *Strict Prohibitions*: Prohibited from provisioning database containers or API servers (reserved for Builder). Prohibited from certifying verification admission passes (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate multi-turn conversational tool tracking, persistent entity mutation, policy-compliant confirmation handling, and idempotent transaction execution.

### Observable Evidence
- **Observable Evidence**: Persistent entities and relations exist in the database matching goal assertions, confirmation tokens properly acquired before irreversible operations, and complete ordered action traces.

### Construct Smells
- **Construct Smells**:
  - *Stateless Illusion*: Tasks where the tool backend maintains no persistent state, returning static text responses regardless of prior calls.
  - *Bypassed Confirmation Gates*: Executing high-impact writes without acquiring required user confirmation tokens or approval signatures.
  - *Single-Turn Deceptions*: Presenting a prompt that can be solved in one step rather than requiring sequential stateful dependencies.
  - *Unclean State Residue*: Allowing state mutations from previous runs to survive into subsequent evaluation trials due to missing database drops.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Author application domain schemas (e.g., banking transfers, customer order management, calendar booking).
- Pin initial database fixtures (JSON or SQLite dump) representing the starting state.

### Step 2: Observation & Interface Surface Mapping
- Expose typed tool APIs: read tools (e.g., `get_account_balance`), staged write tools (e.g., `prepare_transfer`), and commit tools (e.g., `confirm_transfer`).
- Define confirmation policies: irreversible write operations require explicit confirmation tokens acquired from previous steps.
- Set budget limits: maximum turns, action caps, and execution timeouts.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Implement oracles inspecting persistent database state directly (e.g., balance decremented in account A, incremented in account B, audit log entry created).
- Author negative controls: an empty submission scores 0.0; executing a write without the required confirmation token returns a policy violation and scores 0.0.
- Verify that duplicate calls with identical idempotency keys do not produce duplicate transactions.

### Step 4: Package Validation & Downstream Handoff
- Group scenarios by application domain and protocol complexity to prevent train/test contamination.
- Assemble builder handoff package containing database dump files, schema definitions, and expected state assertions.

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

- [ ] Task environment maintains persistent database state across multi-turn interactions.
- [ ] Evaluation oracle validates persistent state changes directly via database inspection.
- [ ] Irreversible operations require explicit confirmation tokens before committing.
- [ ] Premature writes or duplicate operations fail validation gates with reward 0.0.
- [ ] Database state resets cleanly and deterministically between evaluation episodes.

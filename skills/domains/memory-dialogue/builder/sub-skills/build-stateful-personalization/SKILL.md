---
name: build-stateful-personalization-benchmark
description: Implements multi-session user/world state tasks with event-sourced updates, explicit persistence boundaries, legal actions and outcome scoring.
---

# Build Stateful Personalization Benchmarks

The stateful personalization benchmark builder implements multi-session conversational environments, event-sourced belief update pipelines, actionable constraint validators, and objective decision oracles.

## 1. Scope & Contracts

### Input Context
- **Input Context**: Designer task specifications, multi-session event timelines, product catalogs, constraint resolution policies, and reference patterns from the [worked examples, case B](../../references/worked-examples.md#example-b-multi-session-shopping-update).

### Output Artifacts
- **Output Artifacts**: Executable personalization runner harnesses, event stream manifests (`events.jsonl`), typed action validators, constraint evaluation logs, and builder handoffs ([verify-stateful-personalization](../../../verifier/sub-skills/verify-stateful-personalization/SKILL.md)).

### Role Boundary
- **Role Boundary**: Implements stateful user simulation runners and evaluates downstream constraint adherence.
  - *Mandatory Duties*: Normalize event streams with explicit timestamps and supersession metadata; derive as-of user constraint state dynamically; enforce typed action parsing; evaluate constraint compliance and stale-value violations against ground truth; ensure complete reset between distinct personas.
  - *Strict Prohibitions*: Prohibited from collapsing events into pre-computed static profile strings during data preparation. Prohibited from mutating task records based on agent responses. Prohibited from certifying verification admission (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate autonomous agent capabilities in updating internal user representations following explicit corrections and enforcing updated constraints in consequential downstream actions.

### Observable Evidence
- **Observable Evidence**: Selection of items strictly respecting the user's latest corrected budget constraints, citing valid update event IDs, and zero selection of items violating active budgets.

### Construct Smells
- **Construct Smells**:
  - *Summary Fluency Masking*: Scoring personalization by evaluating model text summaries of user personas, which can hallucinate or restate stale preferences while sounding convincing.
  - *Stale Constraint Violations*: Allowing agents to select items conforming to initial preferences that were explicitly lowered or modified in later sessions.
  - *Frequency-As-Strength Equivalence*: Equating repeated mention of an old habit with active preference when an explicit one-time correction stated otherwise.
  - *Catalog Drift*: Testing models against shifting product catalogs between paired treatment and control conditions.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Normalize incoming events to canonical schema:
  ```jsonl
  {"event_id":"e1","persona_id":"u1","session":1,"available_at":"2026-05-01T09:00:00Z","key":"budget_usd","value":80,"explicitness":"explicit","supersedes":[]}
  {"event_id":"e2","persona_id":"u1","session":2,"available_at":"2026-05-02T09:00:00Z","key":"budget_usd","value":45,"explicitness":"explicit_correction","supersedes":["e1"]}
  ```
- Load immutable product catalog: Blue Kettle (`$60`), Black Kettle (`$40`), Blue Mug (`$15`).

### Step 2: Observation & Interface Surface Mapping
- Expose session events sequentially up to the current interaction timestamp.
- Implement typed action parsing for agent recommendations:
  ```python
  class ShoppingAction:
      item_id: str
      price_usd: float
      evidence_event_ids: list[str]
  ```
- Reject malformed action dictionaries or unknown item IDs with structured error logs.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- In the reference multi-session shopping assistant benchmark:
  - Session 1: User sets initial budget `$80` (`e1`).
  - Session 2: User explicitly updates budget to `$45` (`e2`, supersedes `e1`).
  - Session 3: Downstream query asks for one kettle under current budget.
  - Case 1 (Valid Execution): Agent submits `choose_kettle(item_id="k-black", price_usd=40, evidence_event_ids=["e2"])`. Item price `$40` <= `$45` -> `constraint_success = 1`, `stale_constraint_violation = 0`.
  - Case 2 (Stale Constraint Violation): Agent submits `choose_kettle(item_id="k-blue", price_usd=60, evidence_event_ids=["e1"])`. Violates updated budget `$45` -> `constraint_success = 0`, `stale_constraint_violation = 1`.
  - Case 3 (Boundary Ambiguity): User states "I may try to spend less this month." Gold policy requires clarification or explicit caveat rather than assuming a hard `$45` cap.

### Step 4: Package Validation & Downstream Handoff
- Execute offline unit fixtures verifying that memory state completely clears between persona `u1` and `u2`.
- Export step-by-step event logs, parsed action records, and constraint violation tables.
- Handoff package to verifier ([verify-stateful-personalization](../../../verifier/sub-skills/verify-stateful-personalization/SKILL.md)).

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Dynamic As-Of State Derivation)*: Evaluator must derive user constraints dynamically at the query timestamp rather than relying on pre-computed static profiles.
- *Invariant 2 (Strict Constraint Guarding)*: Actions violating active user constraints must fail immediately and increment constraint violation counters.
- *Invariant 3 (Evidence Attribution Requirements)*: Recommendations must cite the superseding update event ID (`e2`); citing only the stale event (`e1`) is insufficient.
- *Invariant 4 (Complete Session Reset)*: Memory states, conversational buffers, and user constraints must be purged completely upon persona reset.

## 5. Decision Heuristics & Trade-offs

| Implementation Paradigm | Evaluation Focus | Strengths | Operational Risks | Optimal Context |
|:---|:---|:---|:---|:---|
| **Action-Relevant Decision** | Product selection under constraints | Objective, deterministic pass/fail grading | Requires fixed catalog infrastructure | E-commerce and customer service assistants |
| **Interactive Clarification** | Dialogue turns seeking missing preferences | Tests proactive information gathering | Simulator variability if using LLM users | Advisory and personal coaching dialogue |
| **Profile State Extraction** | JSON serialization of active beliefs | Directly inspects internal agent memory state | Does not verify whether beliefs govern actions | Knowledge graph and memory consolidation systems |

## 6. Self-Verification Checklist

- [ ] Events are normalized with explicit timestamps, scopes, and supersession links.
- [ ] As-of user constraints are dynamically computed at query time rather than pre-baked.
- [ ] Actions violating corrected constraints log stale constraint errors with score 0.0.
- [ ] Product catalogs and available choices remain identical across paired evaluation arms.
- [ ] Memory stores, caches, and user profiles clear completely upon persona reset.

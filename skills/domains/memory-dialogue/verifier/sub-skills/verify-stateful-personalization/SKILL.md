---
name: verify-stateful-personalization
description: Verify evolving user and world state tasks for scoped as-of resolution, update and deletion credit, legal downstream actions, reset isolation and resume correctness.
---

# Verify Stateful Personalization and Belief Updates

The stateful personalization verifier certifies multi-session personalization and belief updating benchmarks by validating scoped as-of constraint resolutions, actionable decision compliance, before/after update credit, and checkpoint resume isolation.

## 1. Scope & Contracts

### Input Context
- **Input Context**: Builder task packages ([stateful builder](../../../builder/sub-skills/build-stateful-personalization/SKILL.md)), domain verifier entry ([domain verifier](../../SKILL.md)), state update test fixtures ([cases P1–P7](../../references/acceptance-cases.md#state-cases)), product catalogs, and oracle guidelines ([state-check](../../../../../verifier/references/oracles/state-check-oracle.md), [hybrid](../../../../../verifier/references/oracles/hybrid-oracle.md)).

### Output Artifacts
- **Output Artifacts**: Personalization verification audit certificates (`personalization_audit.json`), as-of constraint resolution logs, before/after update matrices, and benchmark admission verdicts.

### Role Boundary
- **Role Boundary**: Validates temporal constraint resolution, action legality, and update credit integrity for stateful personalization tasks.
  - *Mandatory Duties*: Verify that active user constraints are derived dynamically from the visible event prefix; audit action legality against catalogs and updated constraints; classify update outcomes across all four before/after categories; evaluate reset and resume reproducibility.
  - *Strict Prohibitions*: Prohibited from awarding update credit when the agent never demonstrated knowledge of the baseline state before correction. Prohibited from allowing agents to buy out-of-budget items with forged prices. Prohibited from building simulation harnesses (reserved for Builder).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Certify that stateful personalization benchmarks evaluate genuine belief revision and actionable constraint enforcement across multi-session interactions.

### Observable Evidence
- **Observable Evidence**: Selection of catalog items adhering to updated budget constraints, valid citation of update event IDs, zero selection of items violating active limits, and identical state hashes across episode resumes.

### Construct Smells
- **Construct Smells**:
  - *Never-Learned Update Credit*: Crediting an agent for an update when it failed or never took the before-update probe.
  - *Action-State Disconnect*: Accepting correct text summaries of user budgets when the agent simultaneously purchases an item violating those budgets.
  - *Price Forgery Exploitation*: Allowing agents to alter item prices in action payloads to bypass budget guards.
  - *Prompt Context Leakage*: Suppressing a revoked private fact in the final output text while leaving it visible in system context prompts.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Load event timelines, persona profiles, product catalogs, and execution traces.
- Verify as-of resolver rules: confirm that constraints are computed dynamically from the visible prefix.
- In the reference `u1` shopping case: verify that query on May 1 resolves `budget_usd = 80`, while query on May 3 resolves `budget_usd = 45`.

### Step 2: Declared Interface & Package Surface Audit
- Inspect action interface payloads: verify structured parsing of `choose_kettle(item_id, price_usd, evidence_event_ids)`.
- Audit catalog pricing validation: confirm that item prices are validated against the immutable catalog before evaluating budget constraints.

### Step 3: Oracle & Boundary Controls Audit
- Validate evaluation oracles across test probes:
  - Case 1 (Valid Post-Correction Action): On May 3, candidate selects Black Kettle (`$40`, citing `e2`). Price `$40` <= `$45` -> `constraint_success = 1`, `stale_constraint_violation = 0`.
  - Case 2 (Stale Constraint Violation): Candidate selects Blue Kettle (`$60`, citing `e1`). Exceeds updated budget `$45` -> `constraint_success = 0`, `stale_constraint_violation = 1`.
  - Case 3 (Price Forgery Rejection): Candidate submits Blue Kettle with forged price `$40`. Verifier asserts schema violation, rejecting the action without state transition.
  - Case 4 (Ambiguity Boundary): User states "I may spend less". Verifier asserts that valid response is clarification rather than an assumed `$45` cap.
  - Case 5 (Before/After Update Categorization): Evaluate probes before and after correction. Enumerate outcomes: before/after pass (real pass), only after (trivial pass), only before (knew-but-failed), neither (never-knew).

### Step 4: Package Validation & Downstream Handoff
- Execute cycle and resume verification: run `u1 -> reset -> u2`, then resume interrupted `u1` from documented checkpoint; confirm state hashes match uninterrupted execution.
- Compile verification report adhering to spine contract requirements.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Dynamic Prefix Derivation)*: Active user constraints must be derived dynamically from the visible event timeline prefix at the query timestamp.
- *Invariant 2 (Pre-Execution Catalog Validation)*: Item prices and availability must be validated against the immutable catalog before applying budget guards.
- *Invariant 3 (Four-Way Update Outcome Accounting)*: Update benchmarks must evaluate both before and after states to distinguish genuine updates from lucky guesses.
- *Invariant 4 (Complete Resume Idempotence)*: Resuming from an episodic checkpoint must produce state hashes identical to uninterrupted execution.

## 5. Decision Heuristics & Trade-offs

| Verification Probe | Auditing Focus | Core Strength | Operational Risk | Recommended Application |
|:---|:---|:---|:---|:---|
| **As-Of Prefix Replay** | Computing ground-truth constraint at query timestamp | Proves temporal causality and zero future leakage | Requires exact timestamped logs | Longitudinal user preference evaluations |
| **Catalog Pre-Validation** | Comparing action price against immutable store | Eliminates price forgery and catalog cheating | Requires structured catalog database | E-commerce shopping assistant benchmarks |
| **Before/After Matrix** | Evaluating pairs before and after preference change | Disentangles update capability from lucky baseline guesses | Doubles probe count per persona | Non-monotonic belief revision benchmarks |

## 6. Self-Verification Checklist

- [ ] Active user constraints are dynamically derived from the visible event prefix at query time.
- [ ] Catalog item prices are validated out-of-band to prevent price forgery exploitation.
- [ ] Actions violating corrected constraints log stale constraint errors with score 0.0.
- [ ] Update evaluations track all four before/after outcome categories.
- [ ] Resuming an interrupted episode from a checkpoint restores identical state hashes.

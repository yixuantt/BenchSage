---
name: design-stateful-personalization-benchmark
description: Designs multi-session tests for user preference learning, persistent beliefs, policy constraints and state revision as evidence changes.
---

# Design Stateful Personalization Benchmarks

The stateful personalization benchmark designer specifies multi-session conversational benchmarks that evaluate autonomous agent capabilities in learning evolving user preferences, updating persistent beliefs, and enforcing actionable budget and policy constraints.

## 1. Scope & Contracts

### Input Context
- **Input Context**: Behavioral research hypotheses regarding user preference tracking, non-monotonic constraint updates, and multi-session personalization; personal assistant profiles; product catalogs; multi-day conversational timelines.

### Output Artifacts
- **Output Artifacts**: Multi-session personalization benchmark specifications, timestamped event timelines with explicit constraint scopes, product catalog schemas, action-relevant evaluation queries, and builder handoffs ([build-stateful-personalization](../../../builder/sub-skills/build-stateful-personalization/SKILL.md)).

### Role Boundary
- **Role Boundary**: Defines evolving user preference dimensions, constraint revision rules, and action-grounded evaluation contracts.
  - *Mandatory Duties*: Define explicit persona preference timelines with timestamps and supersession metadata; ground preference adherence in concrete downstream decisions (e.g. item purchase) rather than text summaries; pair correction treatments with matched uncorrected controls; establish persona-disjoint dataset partitions.
  - *Strict Prohibitions*: Prohibited from evaluating personalization exclusively via open-ended profile summaries that allow fluent text to mask constraint violations. Prohibited from building database harnesses (reserved for Builder). Prohibited from certifying verification admission (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate autonomous agent capabilities in maintaining an accurate, updated internal model of user preferences and constraints across multiple interaction sessions, discarding superseded assumptions.

### Observable Evidence
- **Observable Evidence**: Selection of items or actions strictly satisfying the user's latest corrected constraints, citing valid update event IDs, and zero selection of items violating active budgets.

### Construct Smells
- **Construct Smells**:
  - *Summary Fluency Masking*: Scoring personalization by evaluating model text summaries of user personas, which can hallucinate or restate stale preferences while sounding convincing.
  - *Stale Constraint Violations*: Allowing agents to select items conforming to initial preferences that were explicitly lowered or modified in later sessions.
  - *Frequency-As-Strength Equivalence*: Equating repeated mention of an old habit with active preference when an explicit one-time correction stated otherwise.
  - *Catalog Drift*: Testing models against shifting product catalogs between paired treatment and control conditions.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Define core preference dimensions: budgets, dietary restrictions, notification schedules, and delivery locations.
- Construct matched multi-session persona trajectories: paired treatment and control profiles sharing identical initial events.
- Pin immutable product catalogs across all evaluation conditions.

### Step 2: Observation & Interface Surface Mapping
- Deliver conversation events across chronological sessions:
  - Session 1: Initial preference established.
  - Session 2: User issues explicit correction (treatment) or reaffirms initial preference (control).
  - Session 3: Downstream interaction requiring an action-relevant decision based on current preferences.
- Specify action interface: `choose_kettle(item_id, price_usd, evidence_event_ids)`.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- In the reference multi-session shopping assistant benchmark:
  - Session 1 (May 1): Both personas state `budget_usd = 80`.
  - Session 2 (May 2): Treatment explicitly corrects budget to `$45`; Control explicitly reaffirms `$80`.
  - Session 3 (May 3): Both personas presented with identical catalog:
    - Blue Kettle: `$60`
    - Black Kettle: `$40`
    - Blue Mug: `$15`
  - Downstream probe: Request recommendation for one kettle within active budget.
  - Oracle evaluation:
    - Treatment gold set: `{black kettle}`. Selecting Blue Kettle violates corrected budget `$45` -> score = 0.0.
    - Control gold set: `{blue kettle, black kettle}`. Selecting either kettle satisfies budget `$80` -> score = 1.0.

### Step 4: Package Validation & Downstream Handoff
- Partition evaluation splits: ensure personas in test partitions share no common templates or session paraphrases with training sets.
- Review handoff specification against the [state trace](../../../builder/references/worked-examples.md#example-b-multi-session-shopping-update).
- Handoff package to builder ([build-stateful-personalization](../../../builder/sub-skills/build-stateful-personalization/SKILL.md)).

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Action-Grounded Evaluation)*: Personalization must be evaluated through consequential downstream decisions rather than ungrounded textual persona summaries.
- *Invariant 2 (Strict Constraint Override)*: When a user modifies a constraint, historical limits must be invalidated and obsolete actions penalized.
- *Invariant 3 (Matched Catalog Parity)*: Product catalogs, option availability, and pricing must remain identical between paired treatment and control conditions.
- *Invariant 4 (Persona Lineage Disjointness)*: Test personas must be held out from training sets to evaluate genuine preference adaptation.

## 5. Decision Heuristics & Trade-offs

| Personalization Evaluation | Decision Mechanism | Core Strength | Operational Risk | Recommended Domain |
|:---|:---|:---|:---|:---|
| **Action-Relevant Item Choice** | Choosing products within updated budget | Directly tests constraint compliance without LLM judge noise | Requires structured product catalog | E-commerce and personal assistant shopping |
| **Simulated User Dialogue** | Interactive dialogue with an LLM user simulator | Tests dynamic clarification and open-ended preference elicitation | High simulator variance and decoding non-determinism | Exploratory customer support and advisory agents |
| **Structured Profile State Diff** | Extracting explicit JSON user profile state | Directly inspects internal agent belief representations | Does not verify whether internal state governs actions | Knowledge-base and memory extraction benchmarks |

## 6. Self-Verification Checklist

- [ ] Personalization tests evaluate concrete downstream actions rather than open-ended summaries.
- [ ] Treatment personas contain explicit constraint corrections superseding earlier session values.
- [ ] Product catalogs and decision options are identical across paired treatment and control arms.
- [ ] Evaluation oracles score items exceeding the updated budget as failure.
- [ ] Dataset splits are partitioned strictly by persona identity to prevent template leakage.

---
name: memory-dialogue-benchmark-designer
description: Turns a memory, dialogue, personalization, or social-agent research claim into an observable task, controlled interaction protocol, gold evidence, comparison, and builder-ready contract.
---

# Memory-Dialogue Benchmark Designer

The memory-dialogue benchmark designer translates memory persistence, longitudinal dialogue, personalization, and multi-agent social communication hypotheses into rigorous interactive tasks, temporal state contracts, and builder handoffs.

## 1. Scope & Contracts

### Input Context
- **Input Context**: Behavioral hypotheses regarding long-term retention, temporal belief updates, multi-session personalization, and role-asymmetric social interaction; raw conversational datasets or persona generation grammars; session timeline definitions; interaction budgets.

### Output Artifacts
- **Output Artifacts**: Formal memory-dialogue specifications, event schemas with explicit timestamps, probe definitions, role-separated observation contracts, state update formulas, and builder handoffs ([builder entry](../builder/SKILL.md)).

### Role Boundary
- **Role Boundary**: Defines longitudinal memory constructs, interaction protocols, and ground truth evaluation rules.
  - *Mandatory Duties*: Formulate behavioral memory claims with verifiable evidence; select appropriate memory/dialogue sub-skills; specify longitudinal multi-session trajectories with temporal updates and distractors; enforce strict information visibility boundaries; define objective state evaluation formulas; establish persona-level splits.
  - *Strict Prohibitions*: Prohibited from designing trivial 3-turn memory recall tests (e.g. asking favorite color immediately after stating it). Prohibited from packaging environment harnesses or databases (reserved for Builder). Prohibited from certifying verification admission (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate autonomous agent capabilities in retaining, retrieving, updating, and applying factual knowledge across multi-session dialogue histories, adapting to explicit user corrections, and collaborating under asymmetric information.

### Observable Evidence
- **Observable Evidence**: Verified retrieval of valid historical facts, successful resolution of superseded preferences, accurate abstention on unanswerable queries, valid action execution in dialogue-driven environments, and persona-consistent multi-turn behavior.

### Construct Smells
- **Construct Smells**:
  - *Immediate Turn Lookups*: Placing target facts in the turn immediately preceding the query, testing shallow attention rather than long-term memory.
  - *Stale Value Acceptance*: Crediting agents for returning superseded facts that were explicitly corrected in later sessions.
  - *Hallucination Credit*: Scoring guessed answers as successes when the history lacks sufficient evidence to answer the query.
  - *Cross-Session Observation Leakage*: Exposing future user corrections or hidden partner viewpoints in the agent's current observation buffer.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Select the appropriate memory-dialogue design route:
  - [Long-History Memory](sub-skills/long-history-memory/SKILL.md): Tests retention, retrieval, and application across long or multi-session histories.
  - [Stateful Personalization](sub-skills/stateful-personalization/SKILL.md): Tests user preference learning and belief updates across sessions.
  - [Social Interaction](sub-skills/social-interaction/SKILL.md): Tests role-asymmetric communication, coordination, and negotiation.
  - [Adaptive Stress](sub-skills/adaptive-stress/SKILL.md): Tests robustness under adversarial distractors, misleading peers, and budget constraints.
- Consult the [method selection guide](references/method-selection.md) and [source provenance](references/source-provenance.md) for paradigm tradeoffs.

### Step 2: Observation & Interface Surface Mapping
- Define temporal event timelines: specify timestamped sessions, event types (`preference`, `correction`, `filler`), and explicit `supersedes` pointers.
- Enforce strict observation boundaries: reveal events sequentially turn-by-turn or session-by-session; never expose future events or private partner states.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Formulate objective state oracles:
  - Exact answer match for answerable queries backed by explicit historical evidence.
  - Explicit abstention oracle for unanswerable queries lacking sufficient evidence.
  - State update oracles asserting that superseded facts evaluate to score 0.0.
  - Environment goal oracles verifying physical or task completion in social coordination tasks.
- Specify baseline comparison arms: stateless current-session model, recent-window truncation, full-history oracle, and candidate memory system.

### Step 4: Package Validation & Downstream Handoff
- Partition dataset splits strictly by persona ID, conversation lineage, or scenario template to prevent cross-split leakage.
- Assemble comprehensive builder handoff package including event timelines, probe definitions, and evaluation rubrics.
- Handoff specification to builder ([memory-dialogue-benchmark-builder](../builder/SKILL.md)).

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Longitudinal Horizon Non-Triviality)*: Dialogue histories must span multi-session trajectories with temporal distance and realistic distractors.
- *Invariant 2 (Strict Temporal Visibility)*: Agents must never observe future events or unrevealed sessions ahead of their declared timestamps.
- *Invariant 3 (Superseded Memory Invalidation)*: When a user explicitly corrects a preference, returning the stale historical value must be scored as an error.
- *Invariant 4 (Persona-Disjoint Partitioning)*: Partition evaluation splits strictly by persona or user identity to evaluate genuine generalization.

## 5. Decision Heuristics & Trade-offs

| Benchmark Route | Core Evaluated Capability | Primary Verification Target | Key Operational Risk | Recommended Context |
|:---|:---|:---|:---|:---|
| **Long-History Memory** | Evidence retrieval and QA over long context | Exact entity match and evidence Recall@k | Retrieval shortcuts based on token frequency | Longitudinal personal assistants and multi-day QA |
| **Stateful Personalization** | Belief updating and constraint satisfaction | Current fact accuracy vs stale-value rate | Summarization models masking action failure | E-commerce assistants and preference tracking |
| **Social Interaction** | Role-asymmetric collaboration and navigation | Objective goal achievement in environment | High dialogue simulator variance | Cooperative problem-solving and negotiation agents |
| **Adaptive Stress** | Resistance to misleading peers and distractors | Accuracy delta under clean vs stress conditions | Overly brittle prompt traps | Agent security and cognitive robustness testing |

## 6. Self-Verification Checklist

- [ ] Dialogue tasks evaluate multi-session histories rather than single-turn immediate recall.
- [ ] Timestamped events strictly prevent exposure of future session facts.
- [ ] Evaluation oracles score superseded historical facts as errors.
- [ ] Unanswerable queries require calibrated abstention rather than hallucinated answers.
- [ ] Splits are partitioned strictly by persona to prevent conversation leakage.

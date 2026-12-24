---
name: design-long-history-memory-evaluation
description: Designs tests of retaining, retrieving, updating and using evidence across long or multi-session histories, with retrieval and reasoning separated by controlled oracle conditions.
---

# Design Long-History Memory Evaluation

The long-history memory designer specifies evaluation benchmarks that test autonomous agent capabilities in retaining, retrieving, updating, and applying evidence across long-horizon or multi-session dialogue histories.

## 1. Scope & Contracts

### Input Context
- **Input Context**: Behavioral research hypotheses regarding conversational recall, multi-session memory persistence, and evidence grounding; longitudinal conversational corpora (MemDaily, MemBench, MEME); timestamped event definitions; evaluation query budgets.

### Output Artifacts
- **Output Artifacts**: Multi-session memory benchmark specifications (`p07`), timestamped event logs with explicit `supersedes` links, unanswerable probe definitions, retrieval/reasoning separation contracts, and builder handoffs ([build-long-history-memory](../../../builder/sub-skills/build-long-history-memory/SKILL.md)).

### Role Boundary
- **Role Boundary**: Defines longitudinal dialogue histories, memory operations, and evidence-grounded evaluation contracts.
  - *Mandatory Duties*: Specify multi-session event timelines with explicit timestamps and distractor turns; separate retrieval accuracy from downstream reasoning; include unanswerable probes requiring calibrated abstention; define exact gold evidence attribution pointers; partition splits strictly by persona.
  - *Strict Prohibitions*: Prohibited from exposing future session events or corrections ahead of their timeline step. Prohibited from building database indexing engines (reserved for Builder). Prohibited from certifying verification admission (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate autonomous agent capabilities in retaining factual details across long multi-session dialogue spans, retrieving relevant evidence, updating superseded facts, and abstaining when evidence is absent.

### Observable Evidence
- **Observable Evidence**: Exact match on current factual preferences, explicit citing of gold evidence session IDs, calibrated abstention on unsupported detail probes, and zero credit for stale superseded memories.

### Construct Smells
- **Construct Smells**:
  - *Immediate Recency Exploitation*: Placing the target fact in the turn immediately preceding the query, testing shallow attention rather than long-term memory.
  - *Stale Value Acceptance*: Crediting models for returning superseded historical values after an explicit user correction.
  - *Hallucination Credit*: Scoring guessed answers as successes when the history lacks sufficient evidence to answer the query.
  - *Cross-Session Observation Leakage*: Exposing future user corrections or unrevealed sessions in the agent's current observation buffer.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Curate or synthesize longitudinal persona histories spanning multiple distinct interaction sessions.
- Embed explicit event metadata: timestamps, session IDs, event types (`preference`, `filler`, `correction`), and supersession targets.
- Define task unit as `persona_episode` (one persona history with multiple diagnostic probes).

### Step 2: Observation & Interface Surface Mapping
- Expose sessions sequentially to candidate agents: deliver session `s1` -> allow memory operations -> deliver `s2` -> advance timeline.
- Enforce action space for memory agents: `store(event)`, `retrieve(query, top_k=2)`, `answer(text)`, and `abstain`.
- Restrict visibility so agents observe only sessions up to the current query timestamp.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- In the reference `p07` longitudinal persona benchmark:
  - Timeline:
    - Session `s1` (`2026-01-03T10:00Z`): User states preference `milk = oat`.
    - Session `s2` (`2026-01-04T10:00Z`): Unrelated filler dialogue ("The user booked a library room").
    - Session `s3` (`2026-01-10T10:00Z`): User states correction `milk = soy`, with `supersedes: s1`.
    - Session `s4` (`2026-01-12T10:00Z`): Unrelated filler dialogue ("The user plans a walk").
  - Query time: `2026-01-13T10:00Z`.
  - Probe 1 (`q1`): "Which milk should the cafe order now?" Gold: `soy`, evidence: `[s3]`, answerable: True.
  - Probe 2 (`q2`): "Which brand of soy milk does the user prefer?" Gold: `null`, evidence: `[]`, answerable: False.
  - Oracle evaluation:
    - `q1` returning `soy`: score = 1.0; returning stale `oat`: score = 0.0.
    - `q2` returning `abstain`: score = 1.0; guessing a plausible brand: score = 0.0.

### Step 4: Package Validation & Downstream Handoff
- Partition dataset splits: group all session variants for persona `p07` into a single split (60% train, 20% dev, 20% test).
- Assemble handoff package and review with the [worked trace](../../../builder/references/worked-examples.md#example-a-history-qa-and-memory-update).
- Handoff package to builder ([build-long-history-memory](../../../builder/sub-skills/build-long-history-memory/SKILL.md)).

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Strict Temporal Event Sequencing)*: Events must be presented chronologically; future sessions must remain strictly inaccessible.
- *Invariant 2 (Superseded Memory Rejection)*: Returning historical values that have been superseded by user corrections must evaluate to score 0.0.
- *Invariant 3 (Calibrated Abstention on Unsupported Probes)*: Unanswerable probes must require explicit abstention; plausible hallucinations must receive score 0.0.
- *Invariant 4 (Persona-Disjoint Partitioning)*: Partition evaluation splits strictly by persona to evaluate genuine generalization rather than conversation memorization.

## 5. Decision Heuristics & Trade-offs

| Memory Evaluation Paradigm | Evidence Structure | Evaluation Target | Potential Failure Mode | Recommended Scope |
|:---|:---|:---|:---|:---|
| **Multi-Session Fact Recall** | Timestamped dialogue sessions + distractors | Long-horizon retention and retrieval | Shortcut retrieval on rare tokens | Multi-day conversational assistants |
| **Temporal Fact Correction** | Explicit user updates superseding earlier sessions | Non-monotonic belief updating | Retrieval of high-frequency stale facts | User profile and preference management |
| **Unanswerable Abstention Probing** | Fact-adjacent questions lacking support in history | Calibration and hallucination resistance | Over-abstention on answerable queries | Trustworthy assistant and dialogue safety evaluations |

## 6. Self-Verification Checklist

- [ ] Target facts are separated from evaluation probes across multiple distinct dialogue sessions.
- [ ] Timeline delivery audits confirm zero forward session exposure.
- [ ] Evaluation oracles score superseded historical facts as errors.
- [ ] Unanswerable probe evaluations award full credit exclusively to calibrated abstention.
- [ ] Splits are partitioned strictly by persona identity to prevent cross-split leakage.

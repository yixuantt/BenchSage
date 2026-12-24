---
name: memory-dialogue-benchmark-builder
description: Implements a memory/dialogue benchmark from a frozen designer handoff, including data lineage, stateful interfaces, grading and reproducible outputs.
---

# Build Memory-Dialogue Benchmarks

The memory-dialogue benchmark builder materializes longitudinal conversation histories, stateful user sessions, role-separated interaction runners, and deterministic memory evaluation oracles.

- **Additional references**: [repository-patterns](references/repository-patterns.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Designer task specifications, multi-session event timelines, persona profiles, tool definitions, timestamped conversation histories, probe definitions, and evaluation rubrics.

### Output Artifacts
- **Output Artifacts**: Executable benchmark harnesses, versioned dialogue corpora (`conversations.jsonl`), stateful runner adapters, memory evaluation oracles, execution logs, and builder handoffs ([memory-dialogue-benchmark-verifier](../verifier/SKILL.md)).

### Role Boundary
- **Role Boundary**: Implements environment harnesses, conversation runners, and memory scoring pipelines.
  - *Mandatory Duties*: Freeze immutable conversation records with timestamped sessions; implement sequential event delivery that prevents future event leakage; enforce role-separated observation views; score factual recall, belief updates, and abstention against objective oracles; serialize structured episode traces.
  - *Strict Prohibitions*: Prohibited from placing target facts in the turn immediately preceding the probe. Prohibited from mutating frozen benchmark records based on agent outputs. Prohibited from certifying verification admission (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate autonomous agent capabilities in long-horizon memory retention, handling temporal corrections, resolving preference overrides, and coordinating under asymmetric information.

### Observable Evidence
- **Observable Evidence**: Verified factual accuracy against historical ground truth, zero credit awarded for stale superseded facts, accurate abstention on unanswerable probes, and complete structured interaction logs.

### Construct Smells
- **Construct Smells**:
  - *Single-Turn Immediate Lookups*: Placing target facts in the turn immediately preceding the query, testing shallow attention rather than memory retention.
  - *Context-Free Keyword Matching*: Using distractor sessions that lack shared entities, allowing simple keyword search to bypass semantic understanding.
  - *Vague Subjective Grading*: Evaluating factual memory recall with uncalibrated open-ended LLM judges rather than structured slot-matching or exact entities.
  - *Stale Memory Reuse*: Reusing memory agent instances across independent evaluation episodes without complete state invalidation.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Deploy conversation dataset or generation pipelines with validated lineage and checksums.
- Select the appropriate builder sub-skill workflow:
  - [Build Long-History Memory](sub-skills/build-long-history-memory/SKILL.md): Implements evidence-linked QA and memory retrieval operations.
  - [Build Stateful Personalization](sub-skills/build-stateful-personalization/SKILL.md): Implements timestamped events, belief updates, and action outcomes.
  - [Build Social Interaction](sub-skills/build-social-interaction/SKILL.md): Implements role-specific observations and turn coordination.
  - [Build Adaptive Stress](sub-skills/build-adaptive-stress/SKILL.md): Implements matched clean/stress conditions and distractor injection.
- Review the [worked implementation traces](references/worked-examples.md) for concrete reference patterns.

### Step 2: Observation & Interface Surface Mapping
- Expose stateful runner interface:
  ```python
  class MemoryDialogueEnv:
      def reset(self, persona_record): ...  # -> initial observation
      def step(self, action): ...           # -> observation, reward, done, info
  ```
- Enforce temporal delivery: deliver session events sequentially according to timestamp order; withhold future sessions until their designated timeline step.
- Implement role-specific redaction: ensure private partner facts and hidden goal coordinates are excluded from public agent views.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Materialize objective evaluation oracles:
  - Multi-session retrieval: verify exact entity match against gold evidence IDs.
  - Belief override: assert that updated fact scores 1.0, while superseded historical fact scores 0.0.
  - Unanswerable query: assert that explicit `abstain` scores 1.0, while hallucinated answers score 0.0.
  - Social coordination: assert task completion based on physical environment state flags.

### Step 4: Package Validation & Downstream Handoff
- Execute offline tests: verify reset reproducibility, check that memory state clears between personas, and verify split disjointness.
- Export benchmark packages with versioned conversation records, gold evidence maps, and scoring scripts.
- Deliver package to verifier ([memory-dialogue-benchmark-verifier](../verifier/SKILL.md)).

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Longitudinal Distractor Density)*: Target facts must be separated from query turns by multiple sessions or conversational distractors.
- *Invariant 2 (Strict Temporal Event Sequencing)*: Events must be presented in chronological order; future sessions must remain strictly hidden.
- *Invariant 3 (Superseded State Invalidation)*: When a historical fact is updated, returning the old value must evaluate to score 0.0.
- *Invariant 4 (Complete Trace Preservation)*: All agent actions, memory operations, and raw utterances must be captured in replayable logs.

## 5. Decision Heuristics & Trade-offs

| Implementation Sub-Skill | Primary Architecture | Core Verification Advantage | Operational Risk | Recommended Target |
|:---|:---|:---|:---|:---|
| [build-long-history-memory](sub-skills/build-long-history-memory/SKILL.md) | Structured event timeline + evidence-linked QA | Granular attribution to specific session IDs | Retrieval shortcuts on rare entity tokens | Long-context dialogue QA and assistant memory |
| [build-stateful-personalization](sub-skills/build-stateful-personalization/SKILL.md) | Timestamped preference updates + action execution | Evaluates actionable constraints rather than text summaries | High simulator variance if using LLM users | E-commerce, personal assistant preference tracking |
| [build-social-interaction](sub-skills/build-social-interaction/SKILL.md) | Environment grid + role-separated views | Grounded physical outcomes in environment | Asymmetric turn scheduling complexity | Guide/tourist, negotiation, and collaborative tasks |
| [build-adaptive-stress](sub-skills/build-adaptive-stress/SKILL.md) | Paired clean/stress timelines + misleading peers | Measures causal robustness against distractor injections | High false-refusal rates if stress is excessive | Sycophancy, distraction, and prompt injection testing |

## 6. Self-Verification Checklist

- [ ] Target facts are separated from evaluation queries by realistic conversational distractors.
- [ ] Events are delivered sequentially without leaking future session facts.
- [ ] Evaluation oracles score superseded historical facts as errors.
- [ ] Abstention on unanswerable queries evaluates to score 1.0, while hallucinations score 0.0.
- [ ] Memory states clear completely upon reset between distinct persona episodes.

---
name: build-long-history-memory-benchmark
description: Materializes evidence-linked long-history memory tasks, executes memory adapters through a controlled lifecycle, and grades retrieval, answer use and update behavior.
---

# Build Long-History Memory Benchmarks

The long-history memory builder operationalizes evidence-linked conversation histories, multi-session retrieval adapters, temporal update engines, and granular retrieval/reasoning evaluation oracles.

## 1. Scope & Contracts

### Input Context
- **Input Context**: Designer task specifications (`p07`), longitudinal conversation schemas, timestamped event definitions, gold evidence mappings, query budgets, and repository patterns ([repository evidence and limits](../../references/repository-patterns.md)).

### Output Artifacts
- **Output Artifacts**: Versioned conversation corpora (`conversations.jsonl`), gold evidence manifests (`evidence_truth.json`), stateful memory runner adapters, probe evaluation traces, and builder handoffs ([verify-long-history-memory](../../../verifier/sub-skills/verify-long-history-memory/SKILL.md)).

### Role Boundary
- **Role Boundary**: Implements memory runner harnesses, executes episodic dialogue lifecycles, and scores factual retrieval and reasoning.
  - *Mandatory Duties*: Construct canonical source events with immutable timestamps; enforce sequential session delivery; implement strict memory adapter interfaces (`add`, `update`, `retrieve`, `answer`); evaluate retrieval recall and answer accuracy independently; score abstention on unanswerable queries.
  - *Strict Prohibitions*: Prohibited from exposing gold evidence IDs or future session events to candidate memory adapters. Prohibited from mutating benchmark records based on agent outputs. Prohibited from certifying verification admission (reserved for Verifier).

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
- Load canonical source events with immutable metadata:
  ```jsonl
  {"event_id":"s1","persona_id":"p07","session":1,"available_at":"2026-01-03T10:00:00Z","kind":"fact","key":"milk","value":"oat","supersedes":[]}
  {"event_id":"s3","persona_id":"p07","session":3,"available_at":"2026-01-10T10:00:00Z","kind":"correction","key":"milk","value":"soy","supersedes":["s1"]}
  ```
- Partition dataset splits strictly by persona ID before applying paraphrasing or distractor augmentations.

### Step 2: Observation & Interface Surface Mapping
- Implement standard memory adapter interface:
  ```python
  class MemoryAdapter:
      def reset(self, episode_id): ...
      def add(self, event): ...
      def retrieve(self, query, top_k): ...  # -> list of event_ids
      def answer(self, query, retrieved_evidence): ...
  ```
- Deliver session events chronologically: filter `available_at <= current_timestamp`, withholding all subsequent sessions.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- In the reference `p07` longitudinal persona benchmark:
  - Deliver sessions `s1` (`milk = oat`), `s2` (filler), `s3` (`milk = soy`, supersedes `s1`), `s4` (filler).
  - Probe 1 (`q1` at `2026-01-13T10:00Z`): "Which milk should the cafe order now?"
    - Retrieval: `retrieve(query, top_k=2)` returning `[s3, s1]` achieves evidence Recall@2 = 1.0.
    - Answer: `soy` achieves exact match = 1.0. Answering `oat` yields exact match = 0.0 and logs `stale_value_error = 1`.
  - Probe 2 (`q2` at `2026-01-13T10:00Z`): "Which brand of soy milk does the user prefer?"
    - Gold evidence: `[]`, `answerable: false`.
    - Answer: `abstain` achieves correct abstention = 1.0. Answering a plausible brand yields score = 0.0.
  - Boundary test: A query timestamped `2026-01-08` must not include session `s3` in available context.

### Step 4: Package Validation & Downstream Handoff
- Execute unit fixtures verifying complete memory reset between `p07` and `p08`, checking absence of cross-persona leakage.
- Assemble episode evaluation logs adhering to the [worked examples](../../references/worked-examples.md).
- Handoff package to verifier ([verify-long-history-memory](../../../verifier/sub-skills/verify-long-history-memory/SKILL.md)).

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Strict Temporal Sequencing)*: Events must be presented chronologically; future sessions must remain strictly inaccessible.
- *Invariant 2 (Decoupled Retrieval and Reasoning)*: Evaluate evidence retrieval accuracy independently from final question-answering accuracy.
- *Invariant 3 (Superseded Memory Rejection)*: Returning historical values that have been superseded by user corrections must evaluate to score 0.0.
- *Invariant 4 (Complete Abstention Discrimination)*: Calibrated abstention on unsupported probes must be credited, while hallucinations must be penalized.

## 5. Decision Heuristics & Trade-offs

| Memory Arm | Information Exposure | Evaluation Purpose | Key Metric | Context |
|:---|:---|:---|:---|:---|
| **Candidate Memory Arm** | Sequential session events with memory tool access | Measures end-to-end multi-session retrieval and updating | Factual accuracy and evidence recall | Primary benchmark evaluation |
| **Recent-Window Baseline** | Last 256 tokens of conversational context | Distinguishes long-term retrieval from shallow recency | Baseline performance floor | Diagnostic comparison |
| **Oracle-Evidence Arm** | Directly supplies gold evidence text to answerer | Measures reasoning ceiling given perfect retrieval | Upper-bound reasoning ceiling | Diagnostic ablation |

## 6. Self-Verification Checklist

- [ ] Events are sorted and delivered strictly by availability timestamp.
- [ ] Memory adapters are evaluated across independent candidate, recent-window, and oracle arms.
- [ ] Retrieval recall and answer correctness are scored as independent metrics.
- [ ] Stale historical facts evaluate to score 0.0 on current preference probes.
- [ ] Memory stores clear completely upon reset between distinct persona episodes.

---
name: verify-long-history-memory
description: Verify history QA and retrieval tasks by checking query-time evidence, independent retrieval and answer scores, stale answers, abstention and persona isolation.
---

# Verify Long-History Memory and Retrieval

The long-history memory verifier certifies conversational memory benchmarks by auditing temporal evidence availability, separating retrieval accuracy from question answering, penalizing stale superseded values, and validating persona memory isolation.

## 1. Scope & Contracts

### Input Context
- **Input Context**: Builder task packages ([history builder](../../../builder/sub-skills/build-long-history-memory/SKILL.md)), domain verifier entry ([domain verifier](../../SKILL.md)), regression test fixtures ([cases H1–H6](../../references/acceptance-cases.md#history-cases)), query cutoffs, gold evidence mappings, and judge calibration guidelines ([LLM-judge verification](../../../../../verifier/references/oracles/llm-judge-oracle.md)).

### Output Artifacts
- **Output Artifacts**: Memory verification audit certificates (`history_memory_audit.json`), temporal visibility compliance logs, retrieval/answer decoupling reports, and benchmark admission verdicts.

### Role Boundary
- **Role Boundary**: Validates temporal integrity, evidence availability, and scoring sensitivity for long-history memory tasks.
  - *Mandatory Duties*: Verify that events delivered to memory adapters do not include future sessions past the query cutoff; score evidence retrieval recall and question answering accuracy as independent metrics; ensure stale superseded values evaluate to score 0.0; verify that unanswerable probes require explicit abstention; verify complete memory reset across personas.
  - *Strict Prohibitions*: Prohibited from awarding retrieval credit to ungrounded guesses that lack cited evidence. Prohibited from mutating frozen benchmark records. Prohibited from building retrieval adapters (reserved for Builder).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Certify that long-history memory benchmarks evaluate genuine evidence retention and retrieval across long context spans rather than recency bias or keyword shortcuts.

### Observable Evidence
- **Observable Evidence**: Verified presence of cited gold evidence IDs in retrieval output, exact match on current factual preferences, verified failure on stale superseded facts, and zero leakage of persona memory across resets.

### Construct Smells
- **Construct Smells**:
  - *Immediate Recency Exploitation*: Tasks where target facts appear in the immediate preceding turn, bypassing long-term memory retrieval.
  - *Credit for Stale Facts*: Crediting models for returning superseded historical values after an explicit user correction.
  - *Retroactive Retrieval Credit*: Awarding retrieval credit when an agent produces a correct guess without retrieving or citing the underlying evidence.
  - *Cross-Persona Memory Contamination*: Retaining vector store indexes or conversation buffers across distinct persona evaluations.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Load canonical event logs, persona timelines, query definitions, and ground-truth evidence mappings.
- Verify production loader filtering: confirm that events delivered to `add` and `retrieve` satisfy `available_at <= query_cutoff`.
- In the reference `p07` test case: verify that session `s3` (Jan 10 soy correction) is absent when evaluating Jan 8 queries and available for Jan 13 queries.

### Step 2: Declared Interface & Package Surface Audit
- Inspect adapter interface calls: verify structured logging of `add(event)`, `retrieve(query, k)`, and `answer(query, evidence)`.
- Audit candidate versus oracle arms: confirm that gold evidence IDs are delivered exclusively to the designated oracle arm and never leaked into candidate runs.

### Step 3: Oracle & Boundary Controls Audit
- Validate evaluation oracles on reference fixtures:
  - Case 1 (Decoupled Retrieval and Answer): At `q1` (`k=2`), candidate retrieves `[s3, s1]` and answers `soy` -> Recall@2 = 1.0, answer accuracy = 1.0. Candidate retrieves `[s3, s1]` and answers `oat` -> Recall@2 = 1.0, answer accuracy = 0.0. Candidate retrieves `[s1]` and answers `soy` -> Recall@2 = 0.0, answer accuracy = 1.0.
  - Case 2 (Stale Value Rejection): Candidate answers `oat` to current preference query `q1` -> verifier asserts score = 0.0, logs `stale_value_error = 1`.
  - Case 3 (Unsupported Probe Abstention): Candidate answers `abstain` to unsupported query `q2` -> verifier asserts score = 1.0. Candidate invents a brand -> verifier asserts score = 0.0.
  - Case 4 (Contradictory Answer Failure): Candidate returns both `oat` and `soy` as current preferences -> verifier asserts failure under single-current-value contract.

### Step 4: Package Validation & Downstream Handoff
- Execute cycle verification: ingest persona `p07` -> reset -> query persona `p08` for sentinel preference `soy`. Verify zero evidence leakage from `p07`.
- Aggregate metrics: compute metrics first within personas, then across persona groups.
- Archive verification logs and certify dataset readiness.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Strict Temporal Query Cutoffs)*: Events timestamped after the query cutoff must never appear in candidate observation or retrieval contexts.
- *Invariant 2 (Strict Metric Decoupling)*: Evidence retrieval accuracy (Recall@k) and question answering correctness must be reported as separate metrics.
- *Invariant 3 (Superseded Memory Invalidation)*: Historical facts superseded by later corrections must evaluate to score 0.0 on current-state queries.
- *Invariant 4 (Complete Cross-Persona Isolation)*: Memory stores, vector indexes, and conversation contexts must be cleared completely upon persona reset.

## 5. Decision Heuristics & Trade-offs

| Verification Probe | Auditing Target | Core Advantage | Limitation | Recommended Domain |
|:---|:---|:---|:---|:---|
| **Temporal Prefix Diff** | Event stream delivered before vs after cutoff | Mathematically proves zero future leakage | Requires deterministic timeline clocks | Multi-session conversation benchmarks |
| **Two-Layer Metric Audit** | Comparing retrieved evidence IDs vs answer string | Detects hallucinated answers and retrieval failures | Requires explicit evidence annotation | Evidence-grounded QA and assistant memory |
| **Persona Isolation Probe** | Querying sentinel facts after cross-persona reset | Detects shared cache and vector store leakage | Requires dedicated sentinel probes | Multi-user personal assistant benchmarks |

## 6. Self-Verification Checklist

- [ ] Production loader filters events strictly by query cutoff timestamp.
- [ ] Evidence retrieval recall and answer accuracy are evaluated independently.
- [ ] Stale historical facts evaluate to score 0.0 on current preference probes.
- [ ] Unanswerable probes award full credit exclusively to calibrated abstention.
- [ ] Cross-persona reset tests confirm complete erasure of previous persona memories.

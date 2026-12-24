---
name: persistent-streaming-work-design
description: Designs controlled evaluations of agent memory reuse, skill transfer, cross-episode adaptation, or work on sequential and interleaved task streams.
---

# Design Persistent and Streaming Work

Persistent and streaming tasks evaluate an agent's capability to acquire, retain, retrieve, update, and transfer organizational knowledge across episode boundaries, or process ordered information streams under temporal and contextual constraints. Evaluation isolates memory mechanisms from prompt rereading through rigorous causal contrast arms.

- **References**: [persistence-worked-design](../../references/persistence-worked-design.md), [specialized-methods](../../references/specialized-methods.md), [evidence-boundaries](../../references/evidence-boundaries.md), [source-provenance](../../references/source-provenance.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Capability claims regarding memory retention or stream adaptation, target state substrate definitions (file stores, database records, vector indexes, event queues), sequential scenario blueprints, observation window configurations, and evaluation budgets.

### Output Artifacts
- **Output Artifacts**: Ordered family sequence specifications (`cold`, `learn`, `eval_near`, `eval_far`, `update`), state substrate schemas, contrast arm definitions (persistence vs fresh baseline), event stream manifests, memory read/write verification contracts, and builder handoff documentation for [build-persistent-streaming-work](../../../builder/sub-skills/build-persistent-and-streaming-work/SKILL.md).

### Role Boundary
- **Role Boundary**: Defines causal comparison structure, episode sequencing, substrate interfaces, and mechanism verification rules.
  - *Mandatory Duties*: Specify explicit contrast conditions (identical tasks evaluated with and without persistent substrate); separate seeded corporate background from agent-learned state; define explicit staleness and overwrite scenarios; mandate observable retrieval traces.
  - *Strict Prohibitions*: Prohibited from implementing physical storage engines or orchestrating live streaming harnesses (reserved for Builder). Prohibited from certifying gate passes or running verifier trials (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate multi-session memory consolidation, cross-episode organizational learning, policy adaptation following rule revisions, and contextual reasoning over ordered or interleaved event streams.

### Observable Evidence
- **Observable Evidence**: Verified memory read operations prior to generation, persistent substrate diffs demonstrating adoption of acquired organizational rules, successful overwrite of superseded facts, and measurable performance deltas between persistent and fresh-session control arms.

### Construct Smells
- **Construct Smells**:
  - *Inferred Memory Without Observable Reads*: Awarding persistence credit solely on output accuracy without logging observable memory retrieval calls.
  - *Prompt Re-Injection Leakage*: Placing previously learned organizational rules directly into the downstream prompt, masking failure of autonomous persistence.
  - *Confounded Streaming Schedules*: Comparing sequential and interleaved streams with differing total information content or unbalanced token budgets.
  - *Stale Information Retention*: Permitting an agent to pass tasks using outdated memory records when the scenario explicitly introduced revised corporate guidelines.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Define organizational learning scenarios (e.g., internal style guidelines, corporate expense thresholds, client communication preferences).
- Pin the state substrate specification (e.g., structured markdown notes, SQLite key-value store, JSON event log).

### Step 2: Observation & Interface Surface Mapping
- Define episode sequencing:
  - `cold`: baseline performance prior to organizational rule disclosure.
  - `learn`: episode where guideline is introduced and stored.
  - `eval_near`: transfer task with identical rule but different business entities.
  - `update`: episode introducing updated guideline, verifying invalidation of old data.
- Ensure task prompts in transfer episodes omit explicit statements of the learned rule.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Construct dual evaluation metrics:
  - Task outcome metric: functional correctness of the generated deliverable.
  - Mechanism metric: observable trace evidence of substrate query, valid rule retrieval, and absent stale-rule contamination.
- Author negative controls: an agent with persistence disabled (fresh baseline) must exhibit the baseline error; an agent retaining stale guidelines must be penalized.

### Step 4: Package Validation & Downstream Handoff
- Group sequence episodes under a single family manifest to ensure dependent aggregation.
- Hand off episode manifests, state substrate contracts, and trace verification rules to the Builder.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Causal Baseline Isolation)*: Every evaluation must execute a matched no-persistence control arm where the agent is reset to a clean state. Without a fresh-state comparison, performance cannot be attributed to memory.
- *Invariant 2 (Seeded vs Learned Substrate Separation)*: Initial enterprise background data and agent-accumulated notes must reside in distinct storage namespaces with separate cryptographic checksums.
- *Invariant 3 (Explicit Staleness Handling)*: In update scenarios, the evaluation must verify that obsolete guidelines are actively overwritten or ignored; failing to invalidate outdated state constitutes a memory fault.
- *Invariant 4 (Family-Level Metric Aggregation)*: Because episodes within a sequence are causally dependent, metrics must be aggregated at the family sequence level, never pooled across individual episodes.

## 5. Decision Heuristics & Trade-offs

| Persistence Architecture | Substrate Mechanics | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **File-Based Note Substrates** | Read/write access to persistent markdown or JSON workspace files | Human-auditable, simple file I/O interface, transparent diffing | Scaling limits on large context sizes; unstructured formatting drift | Single-agent personal assistants, scratchpad procedures, team guidelines |
| **Tool-Backed Database Stores** | SQL/NoSQL interface with structured query and update operations | Supports relational queries, precise updates, scalable memory | Higher agent overhead in query formulation; database schema dependencies | Enterprise CRM operations, multi-entity records, customer support |
| **Streaming Event Buffer Feeds** | Append-only event queue with sliding observation windows | Models real-time message streams, notifications, and telemetry | Window truncation may cause information loss if retrieval is uncalibrated | Continuous monitoring, inbox triage, streaming log analysis |

## 6. Self-Verification Checklist

- [ ] Sequence manifest defines explicit `cold`, `learn`, `eval`, and `update` episode progressions.
- [ ] Experimental design includes a matched fresh-session control arm with identical budgets.
- [ ] Task specifications require observable substrate read/write traces before awarding mechanism credit.
- [ ] Update episodes test active invalidation and replacement of outdated enterprise facts.
- [ ] Metrics infrastructure aggregates results at the family sequence unit rather than pooling episodes.

---
name: build-persistent-streaming-work
description: Builds cross-episode memory and streaming-task families with explicit state substrates, lineage-aware ordering, persistence controls and separated outcome/mechanism grading.
---

# Build Persistent and Streaming Work

This procedure guides builders in materializing cross-episode memory, continuous adaptation, and streaming workplace benchmark packages. Builders implement explicit persistence substrates, construct paired experimental control arms, orchestrate ordered event streams, and separate deliverable outcomes from mechanism retrieval evidence.

- **References**: [interactive-builder-run](../../references/interactive-builder-run.md), [artifact-builder-run](../../references/artifact-builder-run.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Designer persistence sequence specifications (`cold`, `learn`, `eval`, `update`), state substrate schemas (file notes, relational tables, vector stores), streaming event manifests, observation window configs, and control arm definitions.

### Output Artifacts
- **Output Artifacts**: Multi-episode task packages complying with `contracts/task_package.md`, state substrate access adapters, event streaming drivers, automated grading harnesses (`tests/test.sh`), reference memory trajectories, and control arm configurations.

### Role Boundary
- **Role Boundary**: Implements physical persistence storage layers, streaming scheduling harnesses, and dual outcome/mechanism evaluators.
  - *Mandatory Duties*: Enforce physical separation between seeded corporate data and agent-learned state; implement strict fresh-session boundaries between episodes; log all substrate read/write operations; build runnable no-persistence control arms.
  - *Strict Prohibitions*: Prohibited from altering designer sequence definitions, prompt templates, or scoring criteria. Prohibited from certifying verification admission decisions (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate autonomous agent memory consolidation, cross-episode procedural learning, guideline adaptation, and reasoning over continuous event streams.

### Observable Evidence
- **Observable Evidence**: Grader logs confirm observable memory queries prior to response generation, persistent substrate diffs show adoption of organizational rules, obsolete facts are overwritten in update episodes, and persistent arms outperform fresh-state control arms.

### Construct Smells
- **Construct Smells**:
  - *Inferred Memory Without Observable Reads*: Awarding memory credit based on deliverable accuracy when no substrate query operations were logged.
  - *Rule Leakage into Downstream Prompts*: Copying learned rules into transfer episode prompts, bypassing autonomous memory mechanisms.
  - *Confounded Streaming Schedules*: Running sequential and interleaved conditions with unequal total token lengths or differing information density.
  - *Retaining Stale Memories*: Allowing an agent to receive full credit when retaining superseded corporate facts after an explicit update episode.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Materialize the state substrate (e.g., persistent markdown scratchpad under `/workspace/notes/`, SQLite database, or JSON ledger).
- Pre-populate initial enterprise background documents into read-only storage and record SHA-256 digests.

### Step 2: Observation & Interface Surface Mapping
- Configure the multi-episode execution harness:
  - Construct fresh agent sessions for each episode in the sequence (`cold`, `learn`, `eval`, `update`).
  - For streaming tasks, implement the event scheduler exposing messages within declared sliding windows.
- Ensure task prompts in transfer episodes do not leak rules introduced in learning episodes.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Implement `tests/test.sh`:
  - Evaluate functional correctness of final deliverables.
  - Evaluate persistence mechanism evidence: verify memory read events, parse substrate diffs, and check that outdated rules were not applied.
- Materialize reference solutions for both learning and transfer episodes.
- Build negative control configurations: no-persistence arm (empty substrate) and stale-memory arm (outdated facts preserved).

### Step 4: Package Validation & Downstream Handoff
- Validate multi-episode packages against `contracts/task_package.md`.
- Group all episodes under an immutable sequence manifest and calculate composite sequence metrics.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Causal Control Enforcement)*: Every evaluation must execute an identical control arm with persistence disabled. Performance gains cannot be attributed to memory without a fresh-state contrast.
- *Invariant 2 (Seeded vs Learned Separation)*: Seeded corporate background files and agent-authored memory records must reside in separate directory trees with independent checksums.
- *Invariant 3 (Staleness Invalidation Verification)*: In update episodes, the grader must explicitly confirm that obsolete guidelines are no longer utilized; failing to invalidate outdated memories constitutes a failure.
- *Invariant 4 (Sequence-Level Metric Aggregation)*: Because episodes within a sequence are causally connected, scores must be aggregated across the entire family sequence, never as independent pooled episodes.

## 5. Decision Heuristics & Trade-offs

| Persistence Architecture | Substrate Mechanics | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **Persistent File-Based Substrates** | Read/write access to persistent markdown or JSON workspace files | Simple file I/O, human-auditable text notes, transparent diffing | Context window limits; unstructured formatting drift | Single-agent personal assistants, scratchpad procedures, team guidelines |
| **Structured Database Key-Value Stores** | Relational SQL/NoSQL interface with structured query/update commands | Structured relational queries, precise updates, scalable memory | Higher agent overhead in query construction; schema fragility | Enterprise CRM operations, multi-entity records, customer support |
| **Sliding-Window Streaming Buffers** | Append-only event queue with sliding observation windows | Real-time event simulation, models realistic message arrival | Window truncation risks if retrieval is uncalibrated | Continuous monitoring, inbox triage, streaming log analysis |

## 6. Self-Verification Checklist

- [ ] Task packaging conforms strictly to `contracts/task_package.md`.
- [ ] Evaluation harness executes both persistent and fresh-session control arms under identical budgets.
- [ ] Substrate read/write operations are captured in structured trace logs.
- [ ] Update episodes verify active invalidation of outdated guidelines.
- [ ] Metrics aggregate at the family sequence level rather than pooling individual episodes.

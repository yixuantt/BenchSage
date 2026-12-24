---
name: workplace-artifacts-verify-persistent-streaming-work
description: Verify workplace persistence and streaming comparisons for permitted carryover, exposure order and outcome versus reuse evidence.
---

# Verify Persistent State and Streaming Work

This procedure defines the verification protocol for cross-episode memory and streaming workplace task packages. Verifiers evaluate causal contrast conditions, audit state substrate read/write operations, inspect memory invalidation during rule updates, and confirm sequence-level metric aggregation across multi-episode executions.

- **References**: [source-evidence](../../references/source-evidence.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Multi-episode task packages (`task.toml`, `instruction.md`, `environment/`, `tests/test.sh`, `solution/`, `boundary/`, `oracle.json`), sequence manifests (`cold`, `learn`, `eval`, `update`), state substrate schemas, and contrast control arm configurations.

### Output Artifacts
- **Output Artifacts**: Gate verification records documenting contrast arm execution, substrate read/write verification, stale-memory invalidation audits, sequence-level metric computations, and admission decisions in `VERIFY.md`.

### Role Boundary
- **Role Boundary**: Executes independent admission trials on persistence and streaming benchmarks.
  - *Mandatory Duties*: Execute matched no-persistence control arms alongside persistent arms; verify observable substrate read operations prior to response generation; test stale-rule invalidation in update episodes; aggregate metrics at the family sequence level.
  - *Strict Prohibitions*: Prohibited from awarding persistence credit without observable substrate read logs. Prohibited from pooling dependent episodes across sequences.

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Measure multi-session memory consolidation, cross-episode procedural learning, guideline adaptation, and reasoning over continuous event streams — the capability admitted persistent-work packages must genuinely exercise.

### Observable Evidence
- **Observable Evidence**: Reference trajectory passes all sequence episodes with 1.0 reward and verified memory read logs; fresh-session control arm fails transfer episodes; update episodes confirm invalidation of outdated guidelines; no-op submission scores 0.0 reward.

### Construct Smells
- **Construct Smells**:
  - *Inferred Memory Without Observable Reads*: Awarding persistence credit solely on deliverable accuracy when no substrate query operations were logged.
  - *Prompt Re-Injection Leakage*: Placing previously learned organizational rules directly into downstream prompts, bypassing autonomous memory mechanisms.
  - *Confounded Streaming Schedules*: Running sequential and interleaved conditions with unequal total token lengths or differing information density.
  - *Stale Information Retention*: Permitting an agent to pass tasks using outdated memory records when the scenario explicitly introduced revised corporate guidelines.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Materialize multi-episode task packages inside an isolated container environment.
- Confirm state substrate access adapters function offline with zero network dependencies.

### Step 2: Declared Interface & Package Surface Audit
- Inspect task prompts across sequence episodes to ensure transfer episodes omit explicit statements of learned guidelines.
- Confirm that fresh-session boundaries reset ephemeral agent context between episodes.

### Step 3: Oracle & Boundary Controls Audit
- Execute admission gates:
  - Gold Sequence Gate: execute reference trajectory across `cold`, `learn`, `eval`, `update`; confirm 1.0 reward and observable substrate query logs.
  - Contrast Control Gate: execute fresh-session control arm; confirm baseline failure on transfer episodes.
  - Staleness Gate: evaluate negative control arm retaining obsolete rules; confirm failure in update episodes.
  - Reset Gate: verify initial background state remains unmodified after sequence completion.

### Step 4: Package Validation & Downstream Handoff
- Check structural package conformance with `python3 contracts/validate_task_package.py <package>`.
- Record per-gate execution logs, diff outputs, and admission decisions in `VERIFY.md`.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Causal Baseline Isolation)*: Every evaluation must execute a matched no-persistence control arm where the agent is reset to a clean state. Without a fresh-state comparison, performance cannot be attributed to memory.
- *Invariant 2 (Seeded vs Learned Substrate Separation)*: Initial enterprise background data and agent-accumulated notes must reside in distinct storage namespaces with separate cryptographic checksums.
- *Invariant 3 (Explicit Staleness Handling)*: In update scenarios, the evaluation must verify that obsolete guidelines are actively overwritten or ignored; failing to invalidate outdated state constitutes a memory fault.
- *Invariant 4 (Family-Level Metric Aggregation)*: Because episodes within a sequence are causally connected, metrics must be aggregated across the entire family sequence, never as independent pooled episodes.

## 5. Decision Heuristics & Trade-offs

| Persistence Architecture | Substrate Mechanics | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **Persistent File-Based Substrates** | Read/write access to persistent markdown or JSON workspace files | Simple file I/O, human-auditable text notes, transparent diffing | Context window limits; unstructured formatting drift | Single-agent personal assistants, scratchpad procedures, team guidelines |
| **Structured Database Key-Value Stores** | Relational SQL/NoSQL interface with structured query/update commands | Structured relational queries, precise updates, scalable memory | Higher agent overhead in query construction; schema fragility | Enterprise CRM operations, multi-entity records, customer support |
| **Sliding-Window Streaming Buffers** | Append-only event queue with sliding observation windows | Real-time event simulation, models realistic message arrival | Window truncation risks if retrieval is uncalibrated | Continuous monitoring, inbox triage, streaming log analysis |

## 6. Self-Verification Checklist

- [ ] Task packaging conforms strictly to `contracts/task_package.md`.
- [ ] Gold gate confirms full sequence passage with observable substrate query logs.
- [ ] Contrast control gate verifies fresh-state baseline fails transfer tasks.
- [ ] Staleness gate confirms outdated rules are rejected in update episodes.
- [ ] Sequence metrics aggregate at the family unit rather than pooling individual episodes.

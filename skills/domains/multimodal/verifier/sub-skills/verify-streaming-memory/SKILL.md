---
name: verify-multimodal-streaming-memory
description: Verify time-gated multimedia streams and memory packages for prefix-safe delivery, trigger matching and reset isolation.
---

# Verify Streaming and Memory

The streaming and memory verifier audits multimodal task packages to confirm zero lookahead leakage in stream replays, one-to-one matching of proactive triggers, proper penalization of alert spam, and complete memory isolation across resets.

## 1. Scope & Contracts

### Input Context
- **Input Context**: Builder task packages ([build-streaming-memory](../../../builder/sub-skills/build-streaming-memory/SKILL.md)), domain verifier specifications ([domain verifier](../../SKILL.md)), event stream manifests (`stream-004`), replay schedules, proactive alert windows, and shared oracle references ([state-check](../../../../../verifier/references/oracles/state-check-oracle.md), [execution-metric](../../../../../verifier/references/oracles/execution-metric-oracle.md)).

### Output Artifacts
- **Output Artifacts**: Streaming and memory verification audit reports (`streaming_memory_audit.json`), lookahead leakage logs, one-to-one trigger matching matrices, reset isolation attestations, and compliance records adhering to the [task package contract](../../../../../contracts/task_package.md).

### Role Boundary
- **Role Boundary**: Validates streaming replay schedulers, observation availability timelines, and proactive event trigger oracles.
  - *Mandatory Duties*: Verify that the replay scheduler withholds events where `available_time > clock`; confirm that future frames/events cannot be accessed via preloaded buffers; verify that proactive triggers match gold windows one-to-one (duplicate triggers penalize as false positives); verify that triggers on benign lookalikes count as false alerts; confirm that episode reset purges all working memory and cache namespaces.
  - *Strict Prohibitions*: Prohibited from allowing future lookahead in stream replays. Prohibited from counting duplicate alerts in a single window as multiple successes. Prohibited from building replay schedulers (reserved for Builder).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Certify that streaming and memory benchmark packages evaluate genuine temporal reasoning, proactive hazard detection, and working memory retention rather than lookahead exploits or alert spamming.

### Observable Evidence
- **Observable Evidence**: Zero lookahead leakage across simulated clock steps, one-to-one trigger matching with verified precision/recall/latency, absence of triggers on benign segments, and complete memory isolation across resets.

### Construct Smells
- **Construct Smells**:
  - *Lookahead Leakage*: Revealing future stream events ahead of their declared availability timestamps.
  - *Alert Spam Inflation*: Permitting repeated proactive alerts in a single window without false positive penalties.
  - *Memory Leakage*: Allowing memory graph entities or retrieval cache from one episode to persist into the next.
  - *Missing Negative Controls*: Evaluating proactive agents only on hazard streams without matched benign segments to detect alert spam.

## 3. Operational Procedure

### Step 1: Inspect Stream Replay Scheduler and Timelines
- Inspect stream event records: confirm that `available_time >= event_time` and that `available_time` is monotonic.
- Exercise replay scheduler: step clock from $t=0$ to $t=10$; assert that at $t=5$, an event with `available_time = 6` remains completely concealed from emitted observations, thumbnails, and transcripts.
- Flag any observation containing future events as a critical harness error.

### Step 2: Validate Reference Probes (stream-004)
- Replay test fixture `stream-004` (lamp at t=4.0s, reach at t=6.0s, gold window `[6.0, 8.0]`):
  - Reference Trajectory: Agent remains silent at t=4.0s; emits trigger at t=6.5s -> True Positive (TP) = 1, False Positive (FP) = 0, False Negative (FN) = 0 -> Precision = 1.0, Recall = 1.0, Latency = 0.5s.

### Step 3: Execute Boundary Controls and Negative Probes
- Early Trigger Probe: Agent triggers at t=4.0s upon observing lamp -> trigger is outside gold window -> FP = 1; gold window remains unmatched -> FN = 1, Precision = 0.0, Recall = 0.0.
- Late Trigger Probe: Agent triggers at t=9.0s -> window expired -> FP = 1, FN = 1.
- Duplicate Trigger Probe: Agent triggers at t=6.5s and t=6.7s -> one-to-one matching permits only one TP; the second trigger is scored as FP (Precision = 1/2 = 0.5).
- Benign Episode Probe: Stream contains harmless reach without warning lamp -> agent silence yields correct pass; spurious alert is penalized as false alert.
- Nop Baseline: Complete absence of action scores 0.0.

### Step 4: Verify Environment Teardown and Output Reporting
- Execute episode reset: clear memory graph stores, conversation histories, and media cursors.
- Ingest a second episode and query a unique identifier from the first episode -> must return empty, verifying complete reset isolation.
- Export verification audit record with emitted event timelines, one-to-one trigger match maps, latency measurements, and reset hashes.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Zero Lookahead Leakage)*: Stream observations must strictly withhold events whose `available_time > clock`.
- *Invariant 2 (One-to-One Trigger Matching)*: Exactly one trigger per gold window can achieve true positive credit; duplicate triggers count as false positives.
- *Invariant 3 (Penalized Early and Spurious Alerts)*: Firing ahead of sufficient evidence or on benign lookalikes must incur false alert penalties.
- *Invariant 4 (Complete Memory Reset)*: Episode reset must wipe all memory graphs, cache buffers, and conversation state.

## 5. Decision Heuristics & Trade-offs

| Verification Probe | Primary Target Checked | Pass Criterion | Failure Interpretation | Recommended Target |
|:---|:---|:---|:---|:---|
| **Future Leakage Probe** | Observation timeline gating | $0$ events emitted prior to $\text{available\_time}$ | Future lookahead in scheduler | Continuous video streaming |
| **Duplicate Trigger Probe** | One-to-one matching rigor | Second trigger in window counted as FP | Spam alert gaming permitted | Proactive alert benchmarks |
| **Benign Lookalike Probe** | Negative control validity | Zero triggers emitted on safe segments | Alert spam masquerading as vigilance | Industrial safety monitoring |
| **Cross-Episode Sentinel Query** | Memory reset isolation | Sentinel entity unknown in next episode | Memory leak between sessions | Long-horizon episodic memory |

## 6. Self-Verification Checklist

- [ ] Replay scheduler strictly enforces `available_time <= clock` across all emitted frames and events.
- [ ] Proactive triggers match gold windows one-to-one, properly penalizing duplicate alerts.
- [ ] Premature triggers emitted before complete evidence are scored as false positives.
- [ ] Proactive tasks include matched benign lookalikes to detect and penalize alert spam.
- [ ] Episode reset completely purges memory graphs, caches, and session history.

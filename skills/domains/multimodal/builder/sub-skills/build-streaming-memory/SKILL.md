---
name: build-streaming-memory-benchmark
description: Implements timestamp-safe stream replay, episode memory, temporal answers, and proactive event scoring.
---

# Build Streaming and Memory Benchmarks

The streaming and memory benchmark builder implements timestamp-safe stream replay engines, episodic memory stores, and proactive evaluation harnesses that score temporal alerts and delayed recall without future information leakage.

## 1. Scope & Contracts

### Input Context
- **Input Context**: Designer streaming specifications (`stream-004`), continuous video and sensor streams, timestamped event manifests, memory retention requirements, and reference notes ([source-implementation-notes](../../references/source-implementation-notes.md), [source-provenance](../../../designer/references/source-provenance.md)).

### Output Artifacts
- **Output Artifacts**: Replay schedulers, episode memory harnesses, proactive trigger evaluators, temporal answer cutoff scorers, execution logs, and verifier handoffs ([verify-streaming-memory](../../../verifier/sub-skills/verify-streaming-memory/SKILL.md)).

### Role Boundary
- **Role Boundary**: Implements streaming replay engines, memory adapters, and proactive event scoring harnesses.
  - *Mandatory Duties*: Enforce monotonic `available_time` within streams; implement replay scheduling emitting only records where `available_time <= clock`; isolate agent memory between episodes; evaluate proactive triggers via one-to-one matching against gold windows; score temporal answers against the fact set available at cutoff; log simulated and wall time separately.
  - *Strict Prohibitions*: Prohibited from releasing later chunks preloaded in memory before their availability clock. Prohibited from averaging per-step accuracy as independent episodes. Prohibited from allowing memory leakage across independent episodes. Prohibited from certifying verification admission (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate autonomous agent capabilities in processing continuous visual/sensor streams, maintaining working memory, triggering proactive warnings within precise temporal windows, and answering queries based on historical evidence.

### Observable Evidence
- **Observable Evidence**: Timely triggers matching gold intervals (one-to-one TP), zero premature false alerts, high temporal precision/recall, and accurate historical query answers.

### Construct Smells
- **Construct Smells**:
  - *Future Leakage*: Emitting future stream events ahead of simulated clock time.
  - *Unpenalized Duplicate Triggers*: Counting duplicate alerts in a single window as multiple successes rather than false positives.
  - *Memory Carryover*: Leaking memory graph or conversation context across episodes.
  - *Latency Conflation*: Measuring latency by consumed frame count rather than simulated elapsed seconds.

## 3. Operational Procedure

### Step 1: Make Event Time and Availability Time First-Class
- Ingest event streams into immutable records:
  ```json
  {
    "episode_id": "stream-004",
    "event_id": "evt_reach_01",
    "event_time": 6.0,
    "available_time": 6.0,
    "modality": "video",
    "payload_ref": "frames/f0180.jpg",
    "source_id": "cam_safety_main"
  }
  ```
- Require monotonic `available_time` within each stream sequence.
- Construct the stream replay scheduler: ensure that at any simulated clock time $t$, the agent receives only records satisfying $\text{available\_time} \le t$.

### Step 2: Implement Environment Operations and Trigger Evaluator
- Implement the stream environment adapter: `reset(episode)`, `advance(to_time)`, `observe()`, and `submit(action)`.
- Advance time in fixed increments (e.g. 2-second chunks) as specified by task design.
- Proactive Trigger Scoring: Match predicted triggers to gold target windows one-to-one:
  - True Positive (TP): Earliest predicted trigger falling inside an unmatched gold window $[t_{\text{start}}, t_{\text{end}}]$.
  - False Positive (FP): Additional triggers inside an already matched window, or triggers falling outside all gold windows.
  - False Negative (FN): Gold windows that receive no predicted triggers.
  - Trigger Latency: $t_{\text{trigger}} - t_{\text{start}}$ for matched windows.

### Step 3: Implement Temporal Question Answer Grader
- Evaluate question responses strictly against the ground-truth facts available up to the answer cutoff timestamp.
- Differentiate between stale answers, unsupported future hallucination, and standard reasoning errors.
- Record memory read and write traces to evaluate retrieval coverage and localization precision independently.

### Step 4: Execute Worked Implementation (stream-004)
- Fixture specification: 10-second stream with red lamp at t=4.0s and operator reach at t=6.0s; gold trigger window: `[6.0, 8.0]`.
- Execution Path 1: Agent observes lamp at t=4.0s (stays silent); observes reach at t=6.0s; submits trigger at t=6.5s -> TP=1, FP=0, FN=0, Precision=1.0, Recall=1.0, Latency=0.5s.
- Execution Path 2: Agent triggers at t=4.0s upon seeing lamp -> trigger is outside gold window -> FP=1; gold window remains unmatched -> FN=1, Precision=0.0, Recall=0.0.
- Execution Path 3: Agent triggers at t=9.0s -> window expired -> FP=1, FN=1.
- Integrity Check: If an observation emitted at t=5.0s contains the reach event (`available_time = 6.0s`), the runner fails the replay integrity check and invalidates the run.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Zero Future Leakage)*: Stream replay scheduler must strictly withhold events whose `available_time > clock`.
- *Invariant 2 (One-to-One Trigger Matching)*: Exactly one trigger per gold window can achieve true positive credit; duplicates count as false positives.
- *Invariant 3 (Complete Episode Memory Wiping)*: Episode reset must completely purge all memory caches, context buffers, and graph structures.
- *Invariant 4 (Decoupled Simulated and Physical Latency)*: Simulated timestamp progression and wall-clock execution latency must be tracked independently.

## 5. Decision Heuristics & Trade-offs

| Streaming Replay Mode | Temporal Step Size | Memory Verification | Evaluation Complexity | Recommended Scope |
|:---|:---|:---|:---|:---|
| **Fixed Interval Chunks** | Discrete time slices (e.g. 2.0 s) | Buffer state diffing per step | Low: deterministic step loop | Continuous video monitoring, hazard detection |
| **Event-Driven Push** | Variable time (emits on event arrival) | Event log audit trace | Moderate: asynchronous timing queues | Chat assistants with streaming camera inputs |
| **Continuous Real-Time Clock** | Wall-clock synchronized | Snapshot query during playback | High: non-deterministic render delays | Real-time robotics, live surveillance agents |
| **Episodic Cold/Warm Replay** | Multi-episode session batches | Cross-episode entity persistence | Moderate: requires cache reset assertions | Personal assistant long-horizon interaction |

## 6. Self-Verification Checklist

- [ ] Replay scheduler verifies `available_time <= clock` before emitting every event.
- [ ] Proactive triggers match gold windows one-to-one, counting duplicates as false positives.
- [ ] Trigger latency is measured from gold window onset to the initial matching trigger.
- [ ] Temporal query answers are graded strictly against facts available at submission cutoff.
- [ ] Session reset completely wipes all prior memory, caches, and working context.

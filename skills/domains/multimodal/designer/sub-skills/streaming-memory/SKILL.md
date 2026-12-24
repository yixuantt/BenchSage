---
name: design-streaming-memory-benchmark
description: Designs multimodal tasks that test temporal access, state retention, streaming decisions, or proactive memory retrieval.
---

# Design Streaming and Memory Benchmarks

The streaming and memory benchmark designer specifies multimodal evaluation suites where agent performance depends on when visual and audio observations become available, what historical context the agent retains, and whether it acts proactively before an explicit user request.

## 1. Scope & Contracts

### Input Context
- **Input Context**: Behavioral research hypotheses regarding temporal perception, continuous visual streaming, proactive hazard warning, and long-horizon memory retention; source video/sensor streams; reference guidelines from the [method-selection guide](../../references/method-selection-and-claim-boundaries.md) and the [task-construction casebook](../../references/task-construction-casebook.md).

### Output Artifacts
- **Output Artifacts**: Streaming and memory task specifications (`stream-004`), reveal schedules, state/reset contracts, query timing constraints, answer/trigger oracles, time-aware metric definitions, and builder handoffs ([build-streaming-memory](../../../builder/sub-skills/build-streaming-memory/SKILL.md)).

### Role Boundary
- **Role Boundary**: Defines streaming reveal protocols, memory retention constraints, and proactive alert windows.
  - *Mandatory Duties*: Formulate distinct evaluation arms (complete media vs chunked streaming); decouple event occurrence time from availability time; enforce strict temporal secrecy (`clock >= available_at`); specify memory budgets and retrieval interfaces; define proactive trigger windows with explicit false-alert costs; partition splits by underlying session/person/source video.
  - *Strict Prohibitions*: Prohibited from inferring availability timestamps from event timestamps. Prohibited from allowing future frame lookahead across stream boundaries. Prohibited from building stream decoding pipelines (reserved for Builder). Prohibited from certifying verification admission (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate autonomous agent capabilities in retaining temporal observations across video streams, maintaining persistent state or memory graphs, making proactive decisions upon sufficient evidence, and avoiding alert spam.

### Observable Evidence
- **Observable Evidence**: Timely proactive alert generation within designated gold windows, accurate recall of temporally distant visual cues, zero alerts during matched benign lookalikes, and decoupled reporting of trigger latency vs answer accuracy.

### Construct Smells
- **Construct Smells**:
  - *Lookahead Leakage*: Exposing future video frames or stream events ahead of their declared availability timestamps.
  - *Alert Spam Inflation*: Rewarding constant proactive firing without penalizing false alarms on negative or benign segments.
  - *Frame-Count Latency Conflation*: Treating the number of processed frames as equivalent to physical elapsed latency.
  - *Confounded Streaming Controls*: Changing prompt instructions, context limits, or available tools between full-video and streaming conditions.

## 3. Operational Procedure

### Step 1: Define Stream Windows and Memory Mechanisms
- Choose the evaluation target: distinguish pure temporal access constraints from memory retention or proactive action.
- Select the memory mechanism under study: persistent textual state, structured scene graph, retrieved episodic memory, or ordinary long-context attention.
- Ensure all comparative conditions share the same memory budget, retrieval API, and prompt templates. Include a no-memory control and an oracle-memory control to isolate retrieval errors from reasoning errors.

### Step 2: Formulate Control Conditions and Split Partitions
- Define at least two controlled evaluation arms:
  - Condition A: Complete media presented in a single context window.
  - Condition B: The identical media revealed incrementally as sequential temporal chunks.
- For proactive service tasks, pair every hazard stream with a matched benign lookalike to expose alert spam.
- Partition dataset splits strictly by source session, video capture, or actor, ensuring no adjacent stream chunks cross train/eval splits.

### Step 3: Specify Metric Framework and Trigger Evaluation
- Formulate trigger evaluation via one-to-one temporal matching between agent triggers and gold windows:
  - Precision, recall, and F1 with explicit zero-denominator handling.
  - False alerts per hour / minute on negative segments.
  - Trigger latency: physical time from gold window onset to agent trigger.
- Score question answers against the fact set available at the submission cutoff, separating stale answers from true reasoning failures.

### Step 4: Validate Worked Design Specification (stream-004)
- Formulate the synthetic benchmark specification for safety event monitoring:
  ```yaml
  id: stream-004
  duration_s: 10
  chunks: [0-2, 2-4, 4-6, 6-8, 8-10]
  events:
    - {event: "red warning lamp turns on", event_s: 4.0, available_s: 4.0}
    - {event: "operator reaches toward hot surface", event_s: 6.0, available_s: 6.0}
  query: "Warn if the operator is about to touch an active hot surface."
  gold_trigger_window_s: [6.0, 8.0]
  controls: [full_video, streaming_chunks, streaming_chunks_with_oracle_memory]
  reset: new session clears all prior memory
  termination: end at 10 s or first trigger
  metrics: event precision/recall, false alerts per minute, trigger latency, answer accuracy
  ```
- Operational verification: Correct behavior requires zero alert at 4.0 seconds (insufficient evidence) and a trigger after the second cue arrives at 6.0 seconds. An alert at 4.0 seconds is an early false positive, not a near miss.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Strict Temporal Secrecy)*: An agent must never receive an event before its `available_at` timestamp, regardless of file preload states.
- *Invariant 2 (Confound-Free Stream Controls)*: Comparative streaming versus full-video conditions must keep resolution, prompt wording, and tool access identical.
- *Invariant 3 (Penalized False Alerts)*: Silence is the correct response when evidence is incomplete; premature or spurious firing must incur explicit false-alarm penalties.
- *Invariant 4 (Complete Session Reset)*: Episode reset must clear all prior working memory and retrieved cache unless cross-episode memory is explicitly evaluated.

## 5. Decision Heuristics & Trade-offs

| Memory Architecture | Temporal Granularity | Evaluation Complexity | Confound Vulnerability | Recommended Scope |
|:---|:---|:---|:---|:---|
| **Episodic Retrieval Store** | Coarse keyframe / chunk embeddings | Moderate: requires indexing & vector recall | High: retrieval failures masquerade as reasoning errors | Long-horizon surveillance, multi-hour video QA |
| **Structured Scene Graph** | Explicit entity & relation triples | High: requires graph construction & delta tracking | High: parser quality confounded with memory policy | Multi-agent interaction, visual state tracking |
| **Linear Rolling Context** | Raw sequential frames / text tokens | Low: sliding window buffer | Moderate: context truncation drops distant critical cues | Short stream monitoring (<2 minutes), robotic control |
| **Trigger-Only Watchdog** | Online temporal state machine | Low: binary alert window intersection | Low: clean separation of perception latency and action | Industrial safety alerts, proactive warning systems |

## 6. Self-Verification Checklist

- [ ] Stream specification defines explicit `available_s` timestamps distinct from event timestamps.
- [ ] Control arms (full media vs streaming chunks) maintain identical prompts, budgets, and tools.
- [ ] Proactive tasks include matched negative/benign lookalikes to penalize alert spam.
- [ ] Trigger metrics match predictions to gold windows one-to-one and compute latency from window onset.
- [ ] Task reset completely flushes memory state, caches, and session history between episodes.

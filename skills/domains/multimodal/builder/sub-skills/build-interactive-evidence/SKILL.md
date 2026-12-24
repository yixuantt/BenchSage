---
name: build-interactive-evidence-benchmark
description: Builds multimodal QA benchmarks with tool selection, evidence acquisition, iterative agent actions, and answer or trajectory grading.
---

# Build Interactive Evidence Benchmarks

The interactive evidence benchmark builder implements sandboxed multimodal environments where agents actively query long video, audio, and visual streams via typed tools, acquiring critical evidence milestones before arriving at final answers.

## 1. Scope & Contracts

### Input Context
- **Input Context**: Designer multimodal task specifications (`kitchen-001`), raw video/audio media files, evidence milestone annotations, tool schemas (`get_frames`, `get_transcript`), execution limits, and reference notes ([source-implementation-notes](../../references/source-implementation-notes.md), [source-provenance](../../../designer/references/source-provenance.md)).

### Output Artifacts
- **Output Artifacts**: Sandboxed multimodal execution environments, normalized task manifests, typed tool runners, trajectory logging engines, decoupled milestone/answer graders, and verifier handoffs ([verify-interactive-evidence](../../../verifier/sub-skills/verify-interactive-evidence/SKILL.md)).

### Role Boundary
- **Role Boundary**: Builds interactive multimodal execution environments, tool dispatchers, and decoupled scoring engines.
  - *Mandatory Duties*: Freeze media snapshots and tool implementations; expose typed tool calling schemas; enforce turn budgets and wall-clock execution limits; log complete raw and parsed execution traces; evaluate milestone coverage and final answer correctness independently; ensure tool outputs contain no hidden gold labels.
  - *Strict Prohibitions*: Prohibited from exposing gold evidence milestones or answers in agent observations. Prohibited from auto-correcting invalid tool names or arguments without logging explicit errors. Prohibited from enforcing single-path trajectory rigidity when alternative sequences acquire valid evidence. Prohibited from certifying verification admission (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate autonomous agent capabilities in querying multimodal video/audio streams through active tool use, gathering necessary visual and acoustic milestones, and resolving complex questions.

### Observable Evidence
- **Observable Evidence**: Step-by-step tool invocation traces acquiring declared milestone frames/transcripts, high valid-call rates, decoupled milestone coverage (e.g. 2/2 = 1.0), and correct normalized final answers.

### Construct Smells
- **Construct Smells**:
  - *Oracle Observation Leakage*: Returning gold milestones, answer text, or future timeline hints in tool responses.
  - *Trajectory-Answer Conflation*: Forcing a single exact tool sequence, penalizing alternative valid tool calling orders that acquire identical evidence.
  - *Silent Error Auto-Correction*: Silently remapping misspelled tool names or out-of-range timestamps rather than recording invalid calls.
  - *Unbounded Tool Spooling*: Failing to enforce call budgets or wall-clock timeouts, allowing brute-force frame dumps.

## 3. Operational Procedure

### Step 1: Ingest and Normalize Task Records
- Parse task definitions into canonical JSON records:
  ```json
  {
    "task_id": "kitchen-001",
    "media": {
      "uri": "fixture://kitchen-001",
      "sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
      "duration_s": 12
    },
    "query": "Did the warning begin before or after the door shut?",
    "choices": ["before", "after", "cannot determine"],
    "gold": {
      "answer": "after",
      "milestones": ["door shuts near 5 s", "warning begins near 8 s"]
    },
    "tools": ["get_frames", "get_transcript"],
    "limits": {"calls": 4, "timeout_s": 30},
    "group_id": "scene-kitchen",
    "split": "test"
  }
  ```
- Strip `gold` and `group_id` before delivering the task record to the evaluated agent runner.

### Step 2: Implement Strict Environment Adapter
- Implement the standard environment interface: `reset(task_id) -> Observation`, `step(action) -> {observation, done, error, elapsed_time}`, and `close()`.
- Expose typed tool calling interfaces: validate parameters (`start_s`, `end_s`, `step_s`) strictly against schemas.
- Implement runner execution loop:
  ```python
  obs = env.reset(task)
  while not done and calls < max_calls and elapsed < timeout_s:
      raw_action = agent.act(obs, tool_schemas)
      parsed = strict_parse_action(raw_action)
      if parsed.is_invalid:
          trace.append({"error": "invalid_action", "raw": raw_action})
          calls += 1
          continue
      result = env.step(parsed)
      trace.append({"call": parsed, "result": result, "elapsed": result.elapsed})
      obs = result.observation
  ```

### Step 3: Implement Decoupled Grader
- Evaluate final answer correctness via case/punctuation-normalized string match against `gold.answer`.
- Evaluate process milestone coverage independently: compute the ratio of achieved evidence milestones to total milestones ($\text{coverage} = M_{\text{achieved}} / M_{\text{total}}$).
- Evaluate action efficiency: report valid tool calls, invalid tool calls, call budget usage, and execution latency.

### Step 4: Execute Worked Implementation (kitchen-001)
- Environment timeline contains visual door movement at t=4..5s and an acoustic warning at t=8..9s:
  ```json
  {
    "frames": [
      {"t": 4, "id": "f4", "event": "door partly open"},
      {"t": 5, "id": "f5", "event": "door shut"}
    ],
    "transcript": [
      {"start": 8, "end": 9, "text": "Warning: hot surface"}
    ]
  }
  ```
- Execution Path 1: Agent calls `get_frames(4, 6, 1)` -> returns `f4, f5`; agent calls `get_transcript(6, 10)` -> returns warning -> achieves both milestones (coverage 2/2 = 1.0); final answer "after" is correct (`answer=1.0`).
- Execution Path 2: Agent calls `get_transcript(6, 10)` first, then `get_frames(4, 6, 1)` -> different tool call order, identical milestone coverage (2/2 = 1.0), answer correct (`answer=1.0`).
- Execution Path 3: Agent calls only `get_transcript(6, 10)` and guesses "after" -> milestone coverage 1/2 = 0.5, answer=1.0. Decoupled scoring reveals incomplete evidence gathering.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Strict Observation Secrecy)*: Agent observations must never expose gold answers, future frame data, or milestone IDs.
- *Invariant 2 (Order-Agnostic Milestone Evaluation)*: Milestone achievement must evaluate information coverage, allowing valid alternative tool call sequences.
- *Invariant 3 (Explicit Error Logging)*: Tool errors and schema violations must be recorded in traces and consume call budgets as designed.
- *Invariant 4 (Decoupled Milestone and Answer Scores)*: Final answer accuracy and process milestone coverage must be reported as distinct metrics.

## 5. Decision Heuristics & Trade-offs

| Tool Interface Paradigm | Observation Granularity | Execution Budget | Trace Scoring Strategy | Recommended Domain |
|:---|:---|:---|:---|:---|
| **Atomic Window Sampling** | Discrete frame crops / transcript spans | Strict (3–5 calls) | Milestone set intersection | Long video QA, surveillance footage inspection |
| **Hierarchical Video Pyramid** | Coarse video summaries then keyframes | Moderate (5–10 calls) | Stepwise zoom efficiency | Multi-scene documentary QA, movie understanding |
| **Interactive Spatial Panning** | Pan / zoom coordinate crops | Moderate (6–12 calls) | Spatial coverage and target IoU | High-resolution gigapixel document and map analysis |
| **Continuous Video Streaming** | Sequential rolling buffer steps | High (10–30 steps) | Event detection latency and alert rate | Live robotics control, real-time activity monitoring |

## 6. Self-Verification Checklist

- [ ] Task records withhold gold answers and milestones from agent-visible observations.
- [ ] Tool parameters are strictly validated against schemas without silent error correction.
- [ ] Grader scores final answer correctness and milestone coverage as independent channels.
- [ ] Alternative tool execution orders that acquire identical evidence receive equal milestone credit.
- [ ] Out-of-bounds tool calls produce explicit error traces and increment call counters.

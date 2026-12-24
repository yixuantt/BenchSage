---
name: design-interactive-evidence-benchmark
description: Designs multimodal QA tasks where agents acquire evidence through visual tools, search, or iterative interaction.
---

# Design Interactive Evidence Acquisition

The interactive evidence acquisition designer specifies multimodal benchmarks where autonomous agents must plan evidence collection, invoke specialized visual and audio inspection tools, interpret intermediate results, and answer complex cross-modal questions.

## 1. Scope & Contracts

### Input Context
- **Input Context**: Behavioral research hypotheses regarding multi-step video reasoning, active perception, and multimodal tool use; video clips and audio tracks; reference guidelines from the [claim boundary matrix](../../references/method-selection-and-claim-boundaries.md) and the [task-construction casebook](../../references/task-construction-casebook.md); tool schema definitions.

### Output Artifacts
- **Output Artifacts**: Frozen multimodal task specifications (`kitchen-001`), tool calling schemas (`get_frames`, `get_transcript`), evidence milestone definitions, gold answers, and builder handoffs ([builder workflow](../../../builder/sub-skills/build-interactive-evidence/SKILL.md)).

### Role Boundary
- **Role Boundary**: Defines active perception workflows, tool interfaces, and evidence milestone evaluation contracts.
  - *Mandatory Duties*: Formulate questions requiring at least two non-redundant observation steps; define typed tool interfaces with explicit budgets; separate intermediate evidence milestone coverage from final answer correctness; specify unimodal shortcut controls (transcript-only, single-frame); partition splits by source media unit.
  - *Strict Prohibitions*: Prohibited from calling static single-frame QA a "multi-hop interactive task". Prohibited from requiring an exact rigid sequence of tool calls when alternate inspection orders are valid. Prohibited from building tool execution runners (reserved for Builder). Prohibited from certifying verification admission (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate autonomous agent capabilities in active visual information gathering, selecting appropriate inspection tools, reasoning across multi-modal evidence streams, and formulating accurate conclusions.

### Observable Evidence
- **Observable Evidence**: Selection of relevant tool calls, temporal and spatial query arguments matching evidence regions, coverage of declared evidence milestones, and correct final question responses.

### Construct Smells
- **Construct Smells**:
  - *Single-Frame Triviality*: Questions solvable by looking at a single thumbnail image or reading video title metadata.
  - *Transcript Shortcut Bypass*: Questions answerable entirely from spoken transcripts without inspecting video frames.
  - *Rigid Tool Sequence Imposition*: Penalizing valid agents that query video frames before checking audio transcripts when both orders are feasible.
  - *Silent Error Recovery*: Coercing invalid tool arguments into legal ranges without penalizing tool syntax errors.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Deploy authentic media clips or calibrated timeline models (e.g. 12-second synthetic kitchen timeline).
- Formulate question requiring cross-referencing visual events and acoustic cues: "Did the spoken warning begin before or after the cabinet door shut?"
- Define task unit as `(clip_id, query_text, candidate_choices)`.

### Step 2: Observation & Interface Surface Mapping
- Define typed inspection tools:
  - `get_frames(start_s, end_s, fps)`: returns image frames within temporal range.
  - `get_transcript(start_s, end_s)`: returns spoken text and audio events within range.
- Enforce interaction constraints: maximum 4 tool calls, 30-second timeout. Invalid calls consume 1 call budget without modifying state.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- In the reference `kitchen-001` interactive video benchmark:
  - Evidence milestones:
    - Milestone 1: "The cabinet door finishes closing at approximately 5 s." (visual frame).
    - Milestone 2: "The warning begins at approximately 8 s." (acoustic transcript).
  - Gold answer: `after` (cabinet shuts at 5s, warning starts at 8s).
  - Evaluation arms:
    - Primary arm: Interactive tool agent with 4 allowable calls.
    - Control arm 1: Transcript-only (tests whether spoken dialogue reveals the cabinet event).
    - Control arm 2: Single-frame only (tests whether a static frame reveals the ordering).
  - Scoring: Exact answer accuracy (1.0 or 0.0) scored independently from milestone coverage.

### Step 4: Package Validation & Downstream Handoff
- Partition dataset splits: group questions by source video recording to eliminate visual leakage.
- Assemble evaluation package with media files, tool contracts, and milestone rubrics.
- Handoff package to builder ([builder workflow](../../../builder/sub-skills/build-interactive-evidence/SKILL.md)).

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Multi-Step Evidence Requirement)*: Benchmark questions must require at least two distinct, non-redundant observation queries to resolve.
- *Invariant 2 (Strict Shortcut Control Validation)*: Benchmarks must evaluate transcript-only and single-frame baselines to prove the necessity of active tool interaction.
- *Invariant 3 (Tool-Agnostic Milestone Evaluation)*: Grade intermediate progress by evidence acquisition milestones rather than enforcing exact tool invocation order.
- *Invariant 4 (Complete Trace Preservation)*: All tool invocations, arguments, returned frames, and latency metrics must be captured in replayable logs.

## 5. Decision Heuristics & Trade-offs

| Tool Architecture | Granularity Level | Planning Complexity | System Overhead | Optimal Context |
|:---|:---|:---|:---|:---|
| **Atomic Frame/Time Queries** | Sub-second frame and crop tools | High; tests fine-grained spatial and temporal planning | High API call volume | Process-sensitive video reasoning and forensics |
| **High-Level Video Tools** | Segment-level semantic query endpoints | Medium; focuses on high-level strategy | Lower call overhead | Long-form video QA and general assistant tasks |
| **Simulated Visual Environment** | Textual metadata index of video objects | Low; tests pure symbolic tool planning | Zero rendering cost | Diagnostic evaluation of tool-calling algorithms |

## 6. Self-Verification Checklist

- [ ] Question cannot be solved by single-frame inspection or transcript text alone.
- [ ] Tool calling schema enforces typed parameters and bounded invocation budgets.
- [ ] Intermediate evidence milestones are evaluated independently of final answer accuracy.
- [ ] Unimodal shortcut controls confirm that active multimodal interaction is necessary.
- [ ] Dataset splits are grouped strictly by source media unit.

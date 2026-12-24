---
name: multimodal-benchmark-builder
description: Implements multimodal benchmark contracts as reproducible task data, environments, runners, independent graders, and auditable result packages.
---

# Build Multimodal Benchmarks

The multimodal benchmark builder materializes raw visual and audio media files, temporal synchronization harnesses, tool execution environments, and multimodal evaluation oracles into reproducible benchmark packages.

- **References**: [source-implementation-notes](references/source-implementation-notes.md).
- **Scripts**: [check_contract_examples.py](scripts/check_contract_examples.py) (offline arithmetic and invariant checks across multimodal fixtures).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Designer multimodal task specifications, raw media assets (MP4, WAV, PNG, PDF), temporal synchronization metadata, tool definition schemas, and implementation notes ([source-implementation-notes](references/source-implementation-notes.md)).

### Output Artifacts
- **Output Artifacts**: Executable benchmark harnesses, normalized media corpora, containerized tool environments, spatial and temporal evaluation oracles, execution logs, and builder handoffs ([multimodal-benchmark-verifier](../verifier/SKILL.md)).

### Role Boundary
- **Role Boundary**: Implements runtime media pipelines, tool dispatch runners, and multimodal scoring engines.
  - *Mandatory Duties*: Package authentic, trimmed media assets; enforce chronological media and stream delivery; parse multimodal tool invocations strictly against schemas; evaluate spatial/temporal intersections (IOU, tIoU) and structured state diffs; serialize comprehensive episode traces.
  - *Strict Prohibitions*: Prohibited from substituting plain text summaries in place of authentic visual/audio media files. Prohibited from relaxing spatial or temporal tolerance windows to inflate benchmark scores. Prohibited from certifying verification admission (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate autonomous agent capabilities in processing real multimodal substrates, localizing fine-grained spatial and temporal evidence, executing multimodal tools, and generating persistent visual artifacts.

### Observable Evidence
- **Observable Evidence**: Verified spatial coordinate grounding (bounding boxes, masks), temporal interval intersections (tIoU), structured tabular extractions from visual diagrams, verifiable attribute updates in visual files, and objective state predicates.

### Construct Smells
- **Construct Smells**:
  - *Text-Only Disguise*: Creating multimodal benchmarks where questions can be resolved through text reasoning or title metadata without inspecting media.
  - *Coarse Temporal Windows*: Evaluating video localization with broad multi-minute tolerance windows that pass random guesses.
  - *Single-Metric Aesthetic Conflation*: Averaging visual attractiveness with functional instruction following into a single subjective rating.
  - *Premature Media Leakage*: Exposing future video frames or stream events ahead of their declared availability timestamps.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Ingest and normalize raw media files: convert audio to standard 16kHz mono WAV, trim video clips to declared durations (e.g. 720p/30fps MP4), and normalize image color spaces.
- Select the appropriate builder sub-skill workflow:
  - [Build Interactive Evidence](sub-skills/build-interactive-evidence/SKILL.md)
  - [Build Streaming Memory](sub-skills/build-streaming-memory/SKILL.md)
  - [Build Visual Artifact](sub-skills/build-visual-artifact/SKILL.md)
  - [Build Retrieval Composition](sub-skills/build-retrieval-composition/SKILL.md)
  - [Build Audio-Visual Alignment](sub-skills/build-audio-visual-alignment/SKILL.md)
  - [Build Structured Environment](sub-skills/build-structured-environment/SKILL.md)
  - [Build Rubric Evaluation](sub-skills/build-rubric-evaluation/SKILL.md)

### Step 2: Observation & Interface Surface Mapping
- Expose multimodal runner adapters:
  ```python
  class MultimodalRunner:
      def reset(self, task_record): ...  # -> initial media observation
      def step(self, tool_call): ...      # -> observation, reward, done, info
  ```
- Implement tool calling interfaces: validate argument types for temporal windowing (`start_s`, `end_s`), spatial cropping (`x1, y1, x2, y2`), and transcript lookups.
- Enforce strict turn budgets and wall-clock execution limits.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Materialize objective multimodal evaluation oracles:
  - Temporal event localization: compute `tIoU = intersection(I_pred, I_gold) / union(I_pred, I_gold)`. Score 1.0 if tIoU >= 0.5.
  - Spatial grounding: compute bounding box `IoU = area(B_pred ∩ B_gold) / area(B_pred ∪ B_gold)`. Score 1.0 if IoU >= 0.5.
  - Numerical matrix extraction: assert relative numerical error <= 0.05 on reconstructed chart data series.
  - Multi-turn editing: evaluate per-turn instruction delta and session collapse thresholds.

### Step 4: Package Validation & Downstream Handoff
- Execute offline unit fixtures verifying media integrity, tool argument validation, and reset determinism.
- Export versioned benchmark packages with media manifests, ground-truth annotations, and scoring scripts.
- Deliver package to verifier ([multimodal-benchmark-verifier](../verifier/SKILL.md)).

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Authentic Media Substrates)*: Tasks must operate on real media files (images, audio, video); never substitute pre-parsed text tables.
- *Invariant 2 (Strict Temporal Secrecy)*: Stream and video frames must not be exposed ahead of their availability timestamps.
- *Invariant 3 (Decoupled Process and Answer Grading)*: Tool execution efficiency, evidence coverage, and final answer accuracy must be evaluated and reported independently.
- *Invariant 4 (Complete Trace Capture)*: All tool invocations, media crops, intermediate outputs, and error events must be recorded in execution traces.

## 5. Decision Heuristics & Trade-offs

| Plan Method | Builder Sub-Skill | Verifier Sub-Skill | Core Architectural Focus |
|:---|:---|:---|:---|
| `interactive-evidence` | [build-interactive-evidence](sub-skills/build-interactive-evidence/SKILL.md) | [verify-interactive-evidence](../verifier/sub-skills/verify-interactive-evidence/SKILL.md) | Atomic frame/transcript tools, evidence milestones |
| `streaming-memory` | [build-streaming-memory](sub-skills/build-streaming-memory/SKILL.md) | [verify-streaming-memory](../verifier/sub-skills/verify-streaming-memory/SKILL.md) | Chunked media replay, proactive alert windows |
| `artifact-creation-editing` | [build-visual-artifact](sub-skills/build-visual-artifact/SKILL.md) | [verify-visual-artifact](../verifier/sub-skills/verify-visual-artifact/SKILL.md) | Multi-turn image editing, own-history rollouts |
| `retrieval-composition` | [build-retrieval-composition](sub-skills/build-retrieval-composition/SKILL.md) | [verify-retrieval-composition](../verifier/sub-skills/verify-retrieval-composition/SKILL.md) | Candidate pools, ordered relational photo bundles |
| `audio-visual-alignment` | [build-audio-visual-alignment](sub-skills/build-audio-visual-alignment/SKILL.md) | [verify-audio-visual-alignment](../verifier/sub-skills/verify-audio-visual-alignment/SKILL.md) | Subtitle timecode IoU, visual homophone disambiguation |
| `structured-visual-environments` | [build-structured-environment](sub-skills/build-structured-environment/SKILL.md) | [verify-structured-environment](../verifier/sub-skills/verify-structured-environment/SKILL.md) | Linked visual chart widgets, persistent filter state |
| `rubric-first` | [build-rubric-evaluation](sub-skills/build-rubric-evaluation/SKILL.md) | [verify-rubric-evaluation](../verifier/sub-skills/verify-rubric-evaluation/SKILL.md) | Deterministic content gates, anchored qualitative rubrics |

## 6. Self-Verification Checklist

- [ ] Media assets are authentic, validly formatted, and hosted locally in task packages.
- [ ] Tool call arguments are validated strictly against schemas without type coercion.
- [ ] Spatial and temporal localization oracles compute objective intersection metrics.
- [ ] Process tool calls and final answer correctness are scored as independent metrics.
- [ ] Workspace environments and session caches clear completely upon episode reset.

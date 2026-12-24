---
name: multimodal-benchmark-designer
description: Designs new multimodal benchmarks by selecting a task and interaction method, specifying observable evidence and state, and handing builders an executable evaluation contract.
---

# Multimodal Benchmark Designer

The multimodal benchmark designer translates perception, cross-modal grounding, video understanding, artifact generation, and multi-modal tool use research hypotheses into rigorous benchmark specifications, observation contracts, and builder handoffs.

## 1. Scope & Contracts

### Input Context
- **Input Context**: Behavioral research hypotheses regarding visual perception, audio-visual alignment, interactive evidence acquisition, temporal streaming, artifact creation, and structured visual environments; raw media files (MP4, WAV, PNG, PDF); reference documents from [claim-to-method decision guide](references/method-selection-and-claim-boundaries.md) and [task-construction casebook](references/task-construction-casebook.md); provenance records ([source provenance](references/source-provenance.md)).

### Output Artifacts
- **Output Artifacts**: Formal multimodal benchmark specifications, synchronized media manifests, tool calling contracts, state evaluation oracles, rubric schemas, and builder handoffs ([builder entry](../builder/SKILL.md)).

### Role Boundary
- **Role Boundary**: Defines multimodal task constructs, interaction protocols, and ground-truth evaluation rules.
  - *Mandatory Duties*: Formulate explicit behavioral claims grounded in authentic multimodal media; select appropriate specialized multimodal sub-skills; specify fine-grained temporal and spatial annotations; enforce strict observation visibility and timeline constraints; define independent evaluation oracles; establish source-disjoint dataset splits.
  - *Strict Prohibitions*: Prohibited from designing trivial tasks around high-contrast single-digit classification or trivial geometric shape counts. Prohibited from authoring plain text files and misrepresenting them as multimodal media. Prohibited from building media processing pipelines (reserved for Builder). Prohibited from certifying verification admission (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate autonomous agent capabilities across fine-grained visual scene understanding, temporal event localization, cross-modal audio-visual disambiguation, iterative visual artifact creation, and tool-mediated evidence gathering.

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
- Select the appropriate benchmark design route:
  - [Interactive Evidence Acquisition](sub-skills/interactive-evidence/SKILL.md): Video QA, visual search agents, and iterative evidence gathering.
  - [Streaming and Memory](sub-skills/streaming-memory/SKILL.md): Time-aware media streams, proactive alerts, and temporal memory retention.
  - [Visual Artifact Creation and Editing](sub-skills/artifact-creation-editing/SKILL.md): Iterative image, slide, or document generation and multi-turn editing.
  - [Audio-Visual Alignment](sub-skills/audio-visual-alignment/SKILL.md): Cross-modal disambiguation, speech-to-video alignment, and subtitle synchronization.
  - [Retrieval, Grounding, and Composition](sub-skills/retrieval-composition/SKILL.md): Visual search, object localization, and relational image bundle retrieval.
  - [Structured Visual Environments](sub-skills/structured-visual-environments/SKILL.md): Visual analytics widgets, canvases, spreadsheets, and browser workspaces.
  - [Rubric-First Open Outputs](sub-skills/rubric-first/SKILL.md): Open-ended creative generation evaluated via anchored, calibrated rubrics.

### Step 2: Observation & Interface Surface Mapping
- Define media delivery specifications: sample rates (e.g. 16kHz audio), frame rates (e.g. 25fps video), display resolutions, and timebase policies.
- Enforce tool schemas: specify exact arguments and return types for inspection tools (`get_frames`, `get_transcript`, `crop_image`).

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Formulate multimodal evaluation oracles:
  - Exact token/entity matching for closed factual queries backed by visual evidence.
  - Bounding box intersection over union (IOU >= 0.5) for spatial localization.
  - Temporal IoU (tIoU >= 0.5) for audio-visual and video event grounding.
  - Persistent state diff assertions for structured visual environments.
  - Anchored rubric gates for open-ended creative outputs.
- Specify baseline comparison controls: unimodal ablations (text-only, audio-only, single-frame), random controllers, and human references.

### Step 4: Package Validation & Downstream Handoff
- Partition dataset splits strictly by media file, video series, or recording session to eliminate visual near-duplicate leakage.
- Assemble comprehensive builder handoff package with media manifests, timeline metadata, and scoring oracles.
- Handoff specification to builder ([multimodal-benchmark-builder](../builder/SKILL.md)).

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Authentic Cross-Modal Complexity)*: Tasks must present authentic visual or audio substrates requiring genuine perceptual processing; reject text-only shortcuts.
- *Invariant 2 (Strict Temporal Availability)*: Streaming and video observations must be released according to availability timestamps; never leak future media.
- *Invariant 3 (Decoupled Process and Outcome Scoring)*: Evaluate intermediate tool selection, evidence coverage, and final answer correctness as separate metrics.
- *Invariant 4 (Source-Disjoint Partitioning)*: Partition splits strictly by source recording session or scene identity to prevent visual feature leakage.

## 5. Decision Heuristics & Trade-offs

| Benchmark Sub-Skill | Primary Media Channel | Core Evaluated Mechanism | Primary Failure Risk | Recommended Context |
|:---|:---|:---|:---|:---|
| [interactive-evidence](sub-skills/interactive-evidence/SKILL.md) | Video frames + transcripts | Tool selection and evidence planning | Text shortcut bypasses | Video QA and active perception agents |
| [streaming-memory](sub-skills/streaming-memory/SKILL.md) | Incoming video/audio chunks | Time-aware proactive alerts and recall | Frame count vs latency conflation | Live monitoring and streaming assistance |
| [artifact-creation-editing](sub-skills/artifact-creation-editing/SKILL.md) | Rendered images, SVG, PPTX | Multi-turn consistency and editability | Visual drift and catastrophic collapse | Image generation and document editing |
| [audio-visual-alignment](sub-skills/audio-visual-alignment/SKILL.md) | Synchronized audio + video | Cross-modal disambiguation and timing | Single-modality shortcut solutions | Subtitling, dubbing, and video narration |
| [retrieval-composition](sub-skills/retrieval-composition/SKILL.md) | Large image candidate pools | Relational bundle retrieval and ranking | Set overlap masking path order | Visual search and multi-image storytelling |
| [structured-visual-environments](sub-skills/structured-visual-environments/SKILL.md) | Linked widgets, charts, canvases | State-mutating analytical actions | Rigid trajectory over-fitting | Visual analytics and canvas tool benchmarks |
| [rubric-first](sub-skills/rubric-first/SKILL.md) | Rendered open-ended posters/slides | Qualitative design and communication | Subjective judge inconsistency | Creative visual design benchmarks |

## 6. Self-Verification Checklist

- [ ] Tasks require genuine cross-modal perception rather than relying on text-only reasoning shortcuts.
- [ ] Media assets are verified accessible, trimmed, and formatted according to declared schemas.
- [ ] Evaluation oracles score spatial and temporal grounding against objective intersection metrics.
- [ ] Process tool calls and final answer correctness are scored as independent metrics.
- [ ] Splits are partitioned strictly by media source to prevent visual near-duplicate leakage.

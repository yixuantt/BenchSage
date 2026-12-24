---
name: design-audio-visual-alignment-benchmark
description: Designs multimodal tasks where speech, audio events, subtitles, music, or narration must align with visual evidence or generated media.
---

# Design Audio-Visual Alignment Benchmarks

The audio-visual alignment designer specifies multimodal benchmarks where speech, audio cues, subtitles, music, or narration must synchronize with visual events, establishing criteria for cross-modal disambiguation, temporal alignment, and multi-modal grounding.

## 1. Scope & Contracts

### Input Context
- **Input Context**: Behavioral research hypotheses regarding cross-modal speech disambiguation, subtitle synchronization, audio-visual event localization, and narrated video generation; synchronized media assets (audio WAV, video MP4); reference guidelines from the [claim boundary guide](../../references/method-selection-and-claim-boundaries.md) and the [construction casebook](../../references/task-construction-casebook.md).

### Output Artifacts
- **Output Artifacts**: Synchronized audio-visual benchmark specifications (`av-align-01`), timebase and sample rate definitions, cross-modal disambiguation annotations, alignment oracles, and builder handoffs ([audio-visual builder](../../../builder/sub-skills/build-audio-visual-alignment/SKILL.md), [streaming builder](../../../builder/sub-skills/build-streaming-memory/SKILL.md), [artifact builder](../../../builder/sub-skills/build-visual-artifact/SKILL.md)).

### Role Boundary
- **Role Boundary**: Defines synchronized audio-visual task mechanics, temporal alignment tolerances, and cross-modal evaluation contracts.
  - *Mandatory Duties*: Specify synchronized audio-visual assets with exact timestamps and sample rates; construct cases where visual context disambiguates acoustic homophones; separate lexical accuracy from temporal alignment; define unimodal control conditions (audio-only, text-only); partition splits by speaker and scene.
  - *Strict Prohibitions*: Prohibited from reducing audio-visual tasks to plain ASR text transcription when visual grounding is the claim. Prohibited from building media transcoding pipelines (reserved for Builder). Prohibited from certifying verification admission (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate autonomous agent capabilities in integrating visual and auditory signals to resolve acoustic ambiguities, synchronize subtitles to video events, and align narration with visual actions.

### Observable Evidence
- **Observable Evidence**: Selection of visually disambiguated lexical translations, segment alignment temporal IoU (tIoU >= 0.5), accurate character error rates on synchronized text, and performance drop under unimodal ablation controls.

### Construct Smells
- **Construct Smells**:
  - *Text-Only Disambiguation*: Tasks where the ambiguous spoken word is trivially resolvable by textual language models without inspecting video frames.
  - *Timing-Free Transcription*: Scoring subtitle tasks exclusively on word error rate while ignoring whether subtitles appear seconds off from the spoken audio.
  - *Unimodal Inequity*: Claiming multimodal capability without evaluating audio-only or video-only baselines to verify that both modalities are required.
  - *Speaker/Scene Leakage Across Splits*: Placing clips from the same speaker or video episode across both train and test partitions.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Curate synchronized video clips with aligned audio tracks:
  - Video format: 25 FPS, 720p resolution.
  - Audio format: 16 kHz mono WAV.
- Annotate target event timestamps and ambiguous linguistic tokens.
- Define task unit as `(clip_id, audio_track, video_track, timestamp_window)`.

### Step 2: Observation & Interface Surface Mapping
- Expose condition arms to isolate modality contributions:
  - Primary arm: Full audio-visual media delivered synchronously.
  - Control arm 1: Audio-only (evaluates acoustic baseline).
  - Control arm 2: Transcript-only (evaluates language model prior).
- Capture structured candidate outputs: `[{start_s, end_s, source_text, translated_text}]`.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- In the reference `av-align-01` cross-modal disambiguation benchmark:
  - Clip duration: 8.0 seconds.
  - Spoken token at 3.2-3.7s sounds acoustically like "seal".
  - Video frame at 3.0-4.0s clearly shows an envelope being sealed (physical action), not an animal.
  - Gold annotation: `{en: "seal", fr: "sceller", start_s: 3.0, end_s: 4.0}`.
  - Case 1 (Successful Grounding): Agent outputs translated text `"sceller"` with time window `3.0s - 4.0s` -> semantic accuracy = 1.0, timing IoU = 1.0.
  - Case 2 (Acoustic-Only Mistake): Agent outputs translated text `"phoque"` (animal). Correct acoustic token recognition, but fails visual disambiguation -> semantic accuracy = 0.0.
  - Case 3 (Timing Desynchronization): Agent outputs translated text `"sceller"` at timestamps `5.5s - 6.0s`. Semantics pass, but timing IoU < 0.5 -> timing alignment fails.

### Step 4: Package Validation & Downstream Handoff
- Partition dataset splits: group clips by speaker identity and scene series to prevent cross-partition leakage.
- Assemble evaluation bundle with media files, alignment annotations, and scoring scripts.
- Handoff package to builder ([audio-visual builder](../../../builder/sub-skills/build-audio-visual-alignment/SKILL.md)).

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Visual Grounding Indispensability)*: Tasks must present acoustic ambiguities that are strictly resolvable only by inspecting visual frames.
- *Invariant 2 (Dual Evaluation of Semantics and Timing)*: Translation/transcription accuracy and segment timecode alignment (tIoU) must be scored as independent metrics.
- *Invariant 3 (Unimodal Baseline Benchmarking)*: Benchmarks must evaluate audio-only and text-only controls to prove that the task cannot be solved unimodally.
- *Invariant 4 (Speaker and Scene Lineage Isolation)*: Partition splits strictly by speaker and scene recording to evaluate genuine cross-modal generalization.

## 5. Decision Heuristics & Trade-offs

| Alignment Task | Primary Modalities | Evaluation Metrics | Operational Risks | Recommended Scope |
|:---|:---|:---|:---|:---|
| **Audio-Visual Disambiguation** | Speech audio + video frames | Disambiguated semantic accuracy | May degenerate into ASR if homophones are weak | Multi-modal speech translation and assistants |
| **Subtitle Synchronization** | Continuous speech + video | Segment tIoU @ 0.5 + word error rate | Sensitive to boundary timestamp jitter | Automated video subtitling and closed captioning |
| **Narrated Video Generation** | Generated slides + synthetic speech | Slide-speech synchronization + clarity | High subjective judge variance | Automated presentation and tutorial creation |

## 6. Self-Verification Checklist

- [ ] Target tokens present acoustic ambiguity strictly resolvable by visual inspection.
- [ ] Subtitle and alignment evaluations score semantic text and timing tIoU independently.
- [ ] Unimodal control conditions confirm that neither modality alone suffices to solve the task.
- [ ] Media assets are synchronized with explicit sample rates and frame rate metadata.
- [ ] Splits are partitioned strictly by speaker and scene identity to eliminate feature leakage.

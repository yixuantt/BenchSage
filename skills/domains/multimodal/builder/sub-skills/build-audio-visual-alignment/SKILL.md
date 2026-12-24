---
name: build-audio-visual-alignment-benchmark
description: Packages synchronized audio/video tasks and computes transcript, translation, timing, or audiovisual alignment scores.
---

# Build Audio-Visual Alignment Benchmarks

The audio-visual alignment benchmark builder materializes synchronized audio/video task packages, decodes multimodal media streams with explicit container timebases and offsets, and evaluates agent speech transcription, subtitle translation, and temporal boundary alignment.

## 1. Scope & Contracts

### Input Context
- **Input Context**: Designer task specifications (`av-align-01`), raw audio and video assets (MP4, WAV), subtitle and translation annotations, speaker diarization records, and implementation notes ([source-implementation-notes](../../references/source-implementation-notes.md), [source-provenance](../../../designer/references/source-provenance.md)).

### Output Artifacts
- **Output Artifacts**: Synchronized audiovisual benchmark task suites, normalized media manifests, segment alignment validators, temporal IoU scoring harnesses, execution traces, and verifier handoffs ([verify-audio-visual-alignment](../../../verifier/sub-skills/verify-audio-visual-alignment/SKILL.md)).

### Role Boundary
- **Role Boundary**: Packages audiovisual media files and implements alignment scoring engines.
  - *Mandatory Duties*: Decode media through pinned ffmpeg/decoder versions; track container presentation timestamps (PTS) and audio/video offsets; enforce monotonic segment intervals (`start < end <= duration`); evaluate temporal intersection-over-union (tIoU) against a declared threshold (0.5); decouple semantic translation accuracy from temporal boundary alignment.
  - *Strict Prohibitions*: Prohibited from assuming audio streams start at video time zero without checking offsets. Prohibited from equating source-language transcription WER with target translation quality. Prohibited from relaxing temporal IoU thresholds to mask late subtitles. Prohibited from certifying verification admission (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate autonomous agent capabilities in processing synchronized audiovisual streams, extracting speech transcripts, producing aligned translations, and localizing acoustic/visual cues with millisecond precision.

### Observable Evidence
- **Observable Evidence**: Monotonic segment timecodes matching gold intervals with temporal IoU >= 0.5, accurate context-dependent visual homophone disambiguation, and separate reporting of semantic translation vs timing accuracy.

### Construct Smells
- **Construct Smells**:
  - *Zero-Offset Assumption*: Treating audio and video containers as perfectly aligned at t=0 without checking container presentation timestamps (PTS).
  - *Semantic-Timing Conflation*: Rejecting a semantically perfect translation because subtitle timing drifted slightly, or marking late subtitles as wrong translations.
  - *Source WER Conflation*: Using source-language ASR transcription word error rate as a proxy for cross-lingual translation quality.
  - *Unchecked Segment Overlap*: Allowing overlapping or non-monotonic predicted subtitle segments to claim multiple gold intervals.

## 3. Operational Procedure

### Step 1: Decode and Synchronize Source Media
- Retain original audio/video files as immutable assets; calculate and record SHA-256 hashes.
- Inspect container metadata: record container timebase, audio sample rate/channels (normalized to 16kHz mono WAV), video FPS, duration, and stream offsets.
- Decode media via pinned ffmpeg pipelines, recording transformation metadata and retaining original timestamps.
- Validate duration drift using a known slate or verified visual/acoustic anchor; abort package preparation if clock drift exceeds declared tolerance.

### Step 2: Build Aligned Records
- Assemble standardized task records:
  ```json
  {
    "task_id": "av-align-01",
    "media_ref": "media/clip_01.mp4",
    "audio_offset_s": 0.12,
    "video_offset_s": 0.0,
    "language_source": "en",
    "language_target": "fr",
    "segments": [
      {
        "start_s": 3.0,
        "end_s": 4.0,
        "speaker_id": "spk_1",
        "source_text": "seal",
        "target_text": "sceller",
        "visual_evidence_id": "vis_pack_seal"
      }
    ],
    "split_group": "session_alpha",
    "rights_ref": "rights/manifest.json"
  }
  ```
- Withhold gold target texts and evidence IDs from agent-visible directories.
- Enforce strict structural checks: assert segment ordering is monotonic and `start_s < end_s <= duration_s`.

### Step 3: Implement Decoupled Multi-Construct Scoring
- Transcription Scoring: Apply language-specific tokenization and casing/punctuation normalization before computing Word Error Rate (WER) and Character Error Rate (CER).
- Translation Scoring: Score semantic accuracy via calibrated judges or reference sets; do not use source WER as a translation proxy.
- Temporal Alignment Scoring: Match predicted intervals to gold intervals one-to-one; compute temporal IoU:
  $$\text{tIoU} = \frac{\max(0, \min(\text{end}_p, \text{end}_g) - \max(\text{start}_p, \text{start}_g))}{\max(\text{end}_p, \text{end}_g) - \min(\text{start}_p, \text{start}_g)}$$
  Require tIoU >= 0.5 for timing pass; unmatched segments count as insertions or deletions.

### Step 4: Execute Worked Implementation (av-align-01)
- Reference interval: `start: 3.0, end: 4.0, source: "seal", target: "sceller"` (visual context indicates mechanical sealing, not the animal).
- Prediction Vector 1: `start: 3.0, end: 4.0, target: "phoque"` -> passes timing (tIoU=1.0) but fails visual-context translation (`translation_score = 0.0`).
- Prediction Vector 2: `start: 5.5, end: 6.0, target: "sceller"` -> correct translation but temporal interval does not overlap (`tIoU = 0.0`, timing fail).
- Prediction Vector 3: `start: 3.2, end: 3.8, target: "sceller"` -> intersection=0.6, union=1.0, `tIoU = 0.6 >= 0.5` -> passes both semantic translation and timing.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Decoupled Semantic and Timing Scoring)*: Translation fidelity and temporal synchronization must be reported as distinct metric channels.
- *Invariant 2 (Explicit Media Offsets)*: Audio and video start offsets must be explicitly tracked and compensated rather than assuming synchronized zero origins.
- *Invariant 3 (One-to-One Segment Matching)*: Each predicted subtitle segment matches at most one reference segment; duplicates count as false insertions.
- *Invariant 4 (Immutable Source Media)*: Raw media assets must remain pristine; decoding transformations must be deterministic and logged with decoder versions.

## 5. Decision Heuristics & Trade-offs

| Alignment Construct | Temporal Tolerance | Evaluation Method | Key Failure Mode | Recommended Scope |
|:---|:---|:---|:---|:---|
| **Subtitling Timecodes** | Strict ($\text{tIoU} \ge 0.5$) | One-to-one interval matching | Late subtitles marked as semantic translation errors | Long-form video subtitling, documentary localization |
| **Audio-Visual Grounding** | Moderate ($\pm 0.5\,\text{s}$ window) | Cross-modal attention intersection | Visual homophones misidentified without image context | Educational lectures, repair tutorials |
| **Acoustic Event Detection** | Fine ($\pm 0.1\,\text{s}$ onset/offset) | Precision, recall, onset error | Background noise triggers spurious insertions | Security monitoring, industrial machinery audio |
| **Narrated Video Generation** | Coarse ($\text{tIoU} \ge 0.3$) | Independent audio clarity + video sync | Audio track ends before slide transition finishes | Automated presentation video rendering |

## 6. Self-Verification Checklist

- [ ] Audio and video start offsets and container timebases are explicitly recorded.
- [ ] Subtitle segment timestamps are validated monotonic with `start < end <= duration`.
- [ ] Temporal IoU uses one-to-one segment matching with an objective threshold (0.5).
- [ ] Semantic translation accuracy and subtitle timing are evaluated as independent channels.
- [ ] Media assets decode without errors through pinned ffmpeg/decoder configurations.

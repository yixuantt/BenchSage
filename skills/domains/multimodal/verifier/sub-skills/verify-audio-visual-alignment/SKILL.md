---
name: verify-multimodal-audio-visual-alignment
description: Verify synchronized audio/video benchmark outputs for semantic task separation, timestamp normalization and one-to-one segment scoring.
---

# Verify Audio-Visual Alignment

The audio-visual alignment verifier audits multimodal packages for semantic task separation, container timebase accuracy, one-to-one subtitle segment matching, and temporal intersection-over-union boundaries.

## 1. Scope & Contracts

### Input Context
- **Input Context**: Builder task packages ([build-audio-visual-alignment](../../../builder/sub-skills/build-audio-visual-alignment/SKILL.md)), domain verifier specifications ([domain verifier](../../SKILL.md)), raw media assets, subtitle timecodes, and shared oracle references ([execution-metric](../../../../../verifier/references/oracles/execution-metric-oracle.md), [llm-judge](../../../../../verifier/references/oracles/llm-judge-oracle.md), [hybrid](../../../../../verifier/references/oracles/hybrid-oracle.md)).

### Output Artifacts
- **Output Artifacts**: Audio-visual alignment verification reports (`av_alignment_audit.json`), container timebase attestations, one-to-one segment matching logs, and compliance records adhering to the [task package contract](../../../../../contracts/task_package.md).

### Role Boundary
- **Role Boundary**: Audits audiovisual media decoding integrity and verifies alignment evaluation metrics.
  - *Mandatory Duties*: Verify container presentation timestamps (PTS) and audio/video start offsets; audit monotonic subtitle intervals; verify that one-to-one segment matching matches at most one predicted segment to each reference; check temporal IoU threshold evaluation (0.5); verify decoupling of semantic translation from timing scores; test reset cleanliness of decoder caches and scratch subtitle files.
  - *Strict Prohibitions*: Prohibited from accepting packages where audio is assumed to align at video time zero without offset verification. Prohibited from allowing source-language transcription WER to serve as a proxy for target translation quality. Prohibited from building media decoding pipelines (reserved for Builder).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Certify that audiovisual alignment benchmarks measure fine-grained temporal synchronization, cross-modal homophone disambiguation, and accurate speech translation rather than text-only shortcuts.

### Observable Evidence
- **Observable Evidence**: Precise segment timecodes matching reference intervals with temporal IoU >= 0.5, correct visual-context disambiguation (e.g. mechanical seal vs marine mammal), and decoupled reporting of semantic translation vs timing accuracy.

### Construct Smells
- **Construct Smells**:
  - *Zero-Offset Bias*: Omitting explicit container presentation timestamps and assuming audio begins at t=0.
  - *Semantic-Timing Conflation*: Marking a correct translation as semantically failed because its subtitle timecode drifted slightly, or marking late subtitles as wrong translations.
  - *Unchecked Duplicate Segments*: Permitting duplicate subtitle spans to cover the same reference interval multiple times.
  - *Context-Blind Translation*: Accepting dictionary translations of polysemous words without verifying visual contextual alignment.

## 3. Operational Procedure

### Step 1: Inspect Decoded Media and Container Timebase
- Verify source media files against cryptographic SHA-256 hashes.
- Inspect container timebase, FPS, audio sample rate, and audio/video offsets via ffmpeg probe.
- Verify duration and offset anchors before executing evaluation oracles; flag missing sync metadata as harness errors.

### Step 2: Validate Audio-Visual Alignment Probes
- Replay test fixture `av-align-01` (`[3.0, 4.0]`, source: "seal", target: "sceller"):
  - Semantic Probe: Interval `[3.0, 4.0]` with translation "phoque" passes token match but fails visual context translation -> translation score = 0.0.
  - Timing Probe: Interval `[5.5, 6.0]` with translation "sceller" passes semantic translation but yields temporal IoU = 0.0 -> timing fails.
  - Aligned Probe: Interval `[3.2, 3.8]` with translation "sceller" yields intersection = 0.6, union = 1.0, temporal IoU = 0.6 >= 0.5 -> passes both translation and timing.

### Step 3: Execute Boundary Controls and Negative Probes
- Enforce one-to-one segment matching: confirm that duplicate predicted intervals cannot cover the same reference segment twice.
- Test malformed segments: non-monotonic timestamps, `start >= end`, or intervals exceeding media duration must emit `invalid_submission`.
- Evaluate nop baseline: empty subtitle submission must score 0.0 for transcription and alignment.

### Step 4: Verify Environment Teardown and Output Reporting
- Flush decoder outputs, temporary audio tracks, segment caches, and judge logs; verify identical initial state hashes across repeated runs.
- Export verification audit records with raw media hashes, decoded timebases, segment matching maps, semantic scores, and timing IoU metrics.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Decoupled Semantic and Timing Metrics)*: Semantic translation quality and subtitle timing accuracy must be verified and reported independently.
- *Invariant 2 (One-to-One Segment Matching)*: Each predicted subtitle interval must match at most one gold segment; duplicate predictions count as false insertions.
- *Invariant 3 (Explicit Presentation Offsets)*: Container start offsets between audio and video tracks must be explicitly verified and accounted for.
- *Invariant 4 (Complete Cache Teardown)*: Decoder buffers and scratch subtitle files must be completely cleared between benchmark episodes.

## 5. Decision Heuristics & Trade-offs

| Verification Focus | Primary Probe Metric | Acceptance Criterion | Key Failure Vector | Recommended Target |
|:---|:---|:---|:---|:---|
| **Subtitle Synchronization** | Temporal IoU ($\text{tIoU}$) | $\text{tIoU} \ge 0.5$ on one-to-one match | Late subtitles failing semantic translation | Long-form video subtitling |
| **Visual Homophone Disambiguation** | Contextual Semantic Judge | Correct visual-context token | Relying on audio transcript alone | Educational repair / assembly videos |
| **Speech Transcription (ASR)** | Normalized WER / CER | Task-specific error bound | Capitalization / punctuation noise | Audio lectures and multi-speaker dialogue |
| **Narrated Media Synthesis** | Cross-modal track duration diff | Audio ends within slide boundary | Visual transition out of sync with narration | Automated presentation slide decks |

## 6. Self-Verification Checklist

- [ ] Source media files and container presentation timestamps are verified via cryptographic hashes and probe tools.
- [ ] Subtitle segment intervals are validated monotonic with `start < end <= duration`.
- [ ] Temporal alignment metrics compute one-to-one segment matching with an objective IoU threshold (0.5).
- [ ] Semantic translation accuracy and subtitle timing are evaluated as independent channels.
- [ ] Episode teardown clears all decoder scratch files and caches, ensuring repeatable verification.

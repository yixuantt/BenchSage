---
name: multimodal-benchmark-verifier
description: Verify multimodal task packages by routing their declared mechanisms to production-path probes and identifying invalid references, leakage, scoring errors and reset gaps.
---

# Verify Multimodal Task Packages

The multimodal benchmark verifier certifies multimodal benchmark packages by auditing media integrity, temporal synchronization, tool execution boundaries, spatial/temporal intersection oracles, and reset reproducibility.

## 1. Scope & Contracts

### Input Context
- **Input Context**: Builder task packages ([builder handoff](../builder/SKILL.md)), designer contracts ([designer](../designer/SKILL.md)), provenance manifests ([domain provenance map](../designer/references/source-provenance.md)), spine verifier protocols ([spine verifier protocol](../../../verifier/SKILL.md)), and shared oracle references ([exact-test](../../../verifier/references/oracles/exact-test-oracle.md), [execution-metric](../../../verifier/references/oracles/execution-metric-oracle.md), [state-check](../../../verifier/references/oracles/state-check-oracle.md), [llm-judge](../../../verifier/references/oracles/llm-judge-oracle.md), [hybrid](../../../verifier/references/oracles/hybrid-oracle.md)).

### Output Artifacts
- **Output Artifacts**: Multimodal verification audit reports (`multimodal_verification_report.json`), media integrity attestations, temporal synchronization logs, and compliance summaries adhering to the [task package contract](../../../contracts/task_package.md).

### Role Boundary
- **Role Boundary**: Validates media asset availability, observation secrecy, and oracle accuracy across multimodal benchmark packages.
  - *Mandatory Duties*: Verify that tasks require fine-grained spatial, structural, or typographic reasoning; confirm that media streams withhold future frames ahead of availability timestamps; evaluate verifiers against positive reference paths, nop baselines, and boundary invalid inputs; audit decoupled reporting of process tools and final answers; verify complete reset of session caches and workspace states.
  - *Strict Prohibitions*: Prohibited from admitting high-contrast single-digit classification or trivial geometric shape count tasks. Prohibited from replacing objective intersection metrics with uncalibrated subjective ratings. Prohibited from building media pipelines (reserved for Builder).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: The benchmark measures autonomous agent capabilities across fine-grained visual scene understanding, temporal event localization, cross-modal audio-visual disambiguation, iterative visual artifact creation, and tool-mediated evidence gathering.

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
- Load multimodal task manifests, media assets, ground-truth annotations, and baseline policies.
- Verify media integrity: confirm that local video, audio, and image files exist, match declared checksums, and decode without errors.
- Route verification to the mechanism-specific sub-skill:
  - [interactive evidence](sub-skills/verify-interactive-evidence/SKILL.md)
  - [streaming memory](sub-skills/verify-streaming-memory/SKILL.md)
  - [visual artifact](sub-skills/verify-visual-artifact/SKILL.md)
  - [retrieval composition](sub-skills/verify-retrieval-composition/SKILL.md)
  - [audio visual alignment](sub-skills/verify-audio-visual-alignment/SKILL.md)
  - [structured environment](sub-skills/verify-structured-environment/SKILL.md)
  - [rubric evaluation](sub-skills/verify-rubric-evaluation/SKILL.md)

### Step 2: Declared Interface & Package Surface Audit
- Inspect delivered observations: verify that media frames and stream payloads do not leak future timeline events ahead of `available_at` timestamps.
- Audit tool interfaces: verify strict schema validation for frame extraction and cropping tools.

### Step 3: Oracle & Boundary Controls Audit
- Validate evaluation oracles across standardized test probes:
  - Positive gold replay: execute reference trajectory to confirm score 1.0.
  - Nop baseline: empty or absent output with zero actions must score 0.0.
  - Boundary invalid actions: execute out-of-bounds frame requests or invalid tool arguments to verify they fail without silent repair.
  - Objective metrics: verify calculation of spatial IoU, temporal tIoU, and structured state diffs against ground truth.

### Step 4: Package Validation & Downstream Handoff
- Execute cycle verification: reset render caches, session directories, media cursors, and retrieval namespaces; verify identical initial state hashes across repeated resets.
- Compile verification report adhering to spine contract requirements.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Construct Validity & Complexity)*: Verify multimodal tasks require fine-grained spatial, structural, or typographic reasoning; reject high-contrast single-digit classification or trivial geometric shape counts.
- *Invariant 2 (Strict Media Availability)*: Observation streams must not leak future video frames, audio segments, or text transcripts ahead of their availability timestamps.
- *Invariant 3 (Objective Grounding Oracles)*: Spatial and temporal localization must be evaluated via objective intersection metrics (IoU, tIoU) rather than visual impression.
- *Invariant 4 (Complete Environment Reset)*: Session work directories, render caches, and media cursors must be purged completely upon reset.
- *Invariant 5 (Harness Error Attribution)*: Crashes, timeouts, and infrastructure failures (media decode faults, runner exceptions, missing assets) must produce `harness_error` and no reward, never reward 0.0; reward 0.0 is reserved for genuine agent failure demonstrated through the public tool interface.

## 5. Decision Heuristics & Trade-offs

| Verification Route | Domain Procedure | What It Establishes | Key Audit Check |
|:---|:---|:---|:---|
| **Interactive Evidence** | [interactive evidence](sub-skills/verify-interactive-evidence/SKILL.md) | Tool/media QA and evidence acquisition | Milestone coverage vs final answer decoupling |
| **Streaming & Memory** | [streaming memory](sub-skills/verify-streaming-memory/SKILL.md) | Availability-time streams, delayed recall | Zero future leakage before availability timestamp |
| **Visual Artifacts** | [visual artifact](sub-skills/verify-visual-artifact/SKILL.md) | Creation/editing of persistent visual files | Multi-turn consistency and session collapse rate |
| **Retrieval & Composition** | [retrieval composition](sub-skills/verify-retrieval-composition/SKILL.md) | Visual retrieval, localization, ordered bundles | Set overlap vs relational path order |
| **Audio-Visual Alignment** | [audio visual alignment](sub-skills/verify-audio-visual-alignment/SKILL.md) | Speech/translation and media timing | Temporal alignment window IoU at 0.5 threshold |
| **Structured Environments** | [structured environment](sub-skills/verify-structured-environment/SKILL.md) | Action-driven visual workspace state | Persistent state predicate satisfaction |
| **Rubric Evaluation** | [rubric evaluation](sub-skills/verify-rubric-evaluation/SKILL.md) | Open-ended quality and calibrated judges | Hard content gate compliance and blinded scoring |

## 6. Self-Verification Checklist

- [ ] Evaluated tasks require fine-grained spatial, structural, or audio-visual reasoning.
- [ ] Media assets are authentic, validly formatted, and hosted locally in task packages.
- [ ] Temporal streams strictly withhold future media segments ahead of availability timestamps.
- [ ] Gold reference replays achieve score 1.0 and nop baselines score 0.0.
- [ ] Session work directories, render caches, and media cursors clear completely upon reset.

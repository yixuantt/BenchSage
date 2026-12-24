---
name: build-visual-artifact-benchmark
description: Implements artifact creation and editing benchmarks with input packaging, rendering, structural or rubric grading, and auditable outputs.
---

# Build Visual Artifact Benchmarks

The visual artifact benchmark builder implements sandboxed creation and editing environments for images, slides, diagrams, and vector documents, executing both single-turn and multi-turn rollout pipelines with structural inspection and calibrated rubric evaluation.

## 1. Scope & Contracts

### Input Context
- **Input Context**: Designer artifact specifications (`edit-session-01`), starting image assets (PNG, SVG, PPTX), multi-turn instruction sequences, referent rules, evaluation rubrics, and reference notes ([source-implementation-notes](../../references/source-implementation-notes.md), [source-provenance](../../../designer/references/source-provenance.md)).

### Output Artifacts
- **Output Artifacts**: Sandboxed artifact editing work directories, multi-turn rollout runners, rendering pipelines, structural and rubric evaluators, session collapse trackers, and verifier handoffs ([verify-visual-artifact](../../../verifier/sub-skills/verify-visual-artifact/SKILL.md)).

### Role Boundary
- **Role Boundary**: Builds visual artifact generation and editing environments and evaluation engines.
  - *Mandatory Duties*: Ingest frozen base assets with cryptographic hashes; provide isolated session work directories; support both turn-based (gold previous state) and own-history rollout (agent's prior artifact) execution arms; extract structural document attributes (text, layers, shapes) for PPTX/SVG; evaluate per-turn instruction deltas, visual consistency, and session collapse.
  - *Strict Prohibitions*: Prohibited from relying solely on pixel distance (MSE, PSNR) to evaluate semantic image edits. Prohibited from fabricating scores when artifact generation fails hard gates. Prohibited from scoring missing referent instructions as standard deltas. Prohibited from certifying verification admission (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate autonomous agent capabilities in generating structured visual artifacts, following fine-grained local and global visual editing instructions, and maintaining cross-turn consistency across long editing sessions.

### Observable Evidence
- **Observable Evidence**: Valid rendered images or structured documents, high instruction adherence scores, low content degradation, preservation of editable layers/text, and low session collapse rates across 10-turn rollouts.

### Construct Smells
- **Construct Smells**:
  - *Pixel-Distance Sole Metric*: Grading semantic image edits using pixel differences, penalizing valid creative variations.
  - *Rasterization Editability Loss*: Accepting rasterized images of vector graphics or slides where editable text layers are lost.
  - *Single-Turn Isolation*: Evaluating only single-turn edits with gold inputs, masking error propagation in multi-turn rollouts.
  - *Referent Blindness*: Grading instructions that target previously deleted objects as normal prompts rather than logging referent failures.

## 3. Operational Procedure

### Step 1: Ingest Frozen Task Packages
- Load task specifications and base media assets:
  ```json
  {
    "task_id": "edit-session-01",
    "base_asset": "assets/seed_portrait_01.png",
    "base_asset_sha256": "4a5e...9b12",
    "turns": [
      {"turn": 1, "scope": "global-hard", "instruction": "Change the image to a paper-cut collage while keeping the person and red umbrella visible"},
      {"turn": 2, "scope": "local", "instruction": "Add a small white flower to the umbrella handle"}
    ],
    "split_group": "portrait_family_a"
  }
  ```
- Provision a private temporary working directory per evaluation session, copying pristine base assets.

### Step 2: Execute Candidate System Reproducibly
- Implement the execution runner: `run(task, input_artifacts, condition) -> {artifacts, raw_trace, errors}`.
- Support two evaluation arms:
  - Turn-Based Evaluation: Provide gold reference artifacts from the preceding turn as inputs.
  - Own-History Rollout Evaluation: Feed the agent's actual generated output from turn $t-1$ into turn $t$.
- Log per-turn generated files, execution traces, tool parameters, and elapsed latencies.

### Step 3: Implement Multi-Dimensional Grader
- Structural Document Verification (PPTX / SVG): Parse DOM/AST trees to verify presence, positioning, and editability of text runs and shape hierarchies.
- Visual Image Evaluation: Render outputs to fixed canonical resolutions; evaluate per-turn instruction delta ($0..10$), consistency ($0..10$), and degradation scores.
- Session Collapse Tracking: Define collapse as two consecutive turns where $\text{content\_loss} + \text{surface\_corruption} \ge 2$. Log session failure upon collapse.

### Step 4: Execute Worked Implementation (edit-session-01)
- Turn 1: Instruction requires global transformation to paper-cut collage preserving person and red umbrella. Agent produces valid output; scores delta=8, consistency=8, degradation=0 -> passes turn 1.
- Turn 2: Instruction requires adding a white flower to the umbrella handle.
  - Normal Case: Umbrella is present in Turn 1 output -> agent adds flower -> passes turn 2.
  - Referent Loss Case: If the agent omitted the red umbrella during Turn 1, the Turn 2 instruction targets a non-existent referent -> system logs referent rule failure and scores Turn 2 as failure.
- Multi-Turn Rollout: If turns 6 and 7 each exhibit heavy corruption ($\ge 2$), session collapse triggers at turn 7; remaining turns are marked failed due to cumulative drift.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Own-History Rollout Evaluation)*: Multi-turn editing benchmarks must support evaluating agents on their own generated outputs to assess error drift.
- *Invariant 2 (Objective Referent Validation)*: Instructions targeting elements missing from the current artifact must fail under declared referent rules.
- *Invariant 3 (Structural Layer Preservation)*: Structured documents (slides, SVGs) must retain separate editable vector layers and text objects.
- *Invariant 4 (Decoupled Per-Turn and Session Metrics)*: Turn-level instruction following and session-level collapse rates must be reported independently.

## 5. Decision Heuristics & Trade-offs

| Artifact Format | Evaluation Pipeline | Primary Validation Metric | Cost / Execution Latency | Recommended Scope |
|:---|:---|:---|:---|:---|
| **Vector Slide (PPTX)** | XML / AST parser + visual render | Shape / text tree diff + layout overlap | Low (~50 ms) | Corporate presentations, slide layout edits |
| **Vector Graphic (SVG)** | DOM attribute diff + raster diff | Path integrity and text element count | Low (~20 ms) | Technical diagrams, iconography, logo edits |
| **Multi-Turn Raster Image** | Blinded VLM judge + degradation tracker | Per-turn delta, consistency, collapse rate | High (~2 s / turn) | Artistic image editing, sequential design |
| **Interactive Canvas Webpage** | Headless browser DOM + visual diff | Computed style properties and element IDs | Moderate (~200 ms) | Web wireframes, interactive UI prototypes |

## 6. Self-Verification Checklist

- [ ] Task package provides immutable base assets with cryptographic SHA-256 hashes.
- [ ] Runner supports both gold turn-based and own-history rollout evaluation arms.
- [ ] Structural formats (PPTX, SVG) verify editable layer and text properties.
- [ ] Referent feasibility checks verify that target objects exist prior to edit instruction grading.
- [ ] Session collapse logic tracks multi-turn visual degradation across successive turns.

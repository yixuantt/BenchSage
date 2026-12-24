---
name: design-visual-artifact-benchmark
description: Designs benchmarks for generating or editing images, presentations, pages, figures, and other visual artifacts.
---

# Design Visual Artifact Creation and Editing

The visual artifact creation and editing designer specifies multimodal benchmarks where the evaluated agent generates, modifies, or iteratively refines visual files, documents, and graphics, establishing criteria for instruction following, multi-turn consistency, and editability.

## 1. Scope & Contracts

### Input Context
- **Input Context**: Behavioral research hypotheses regarding visual generation, multi-turn instruction following, style preservation, and document editing; base media files (SVG, PPTX, PNG, HTML); reference guidelines from the [claim-to-method matrix](../../references/method-selection-and-claim-boundaries.md) and the [construction casebook](../../references/task-construction-casebook.md).

### Output Artifacts
- **Output Artifacts**: Multi-turn artifact editing task specifications (`edit-session-01`), transformation sequences, per-turn/session evaluation rubrics, referent validity contracts, and builder handoffs ([build-visual-artifact](../../../builder/sub-skills/build-visual-artifact/SKILL.md)).

### Role Boundary
- **Role Boundary**: Defines visual artifact specifications, multi-turn edit sequences, and quality evaluation contracts.
  - *Mandatory Duties*: Specify starting assets and feasible transformation sequences; distinguish one-shot creation from multi-turn editing; separate turn-based evaluation (gold previous state) from session-based rollout (agent's own previous output); define objective referent existence rules; partition splits by seed and template.
  - *Strict Prohibitions*: Prohibited from evaluating structured documents (PPTX, SVG) solely via pixel similarity without checking editability. Prohibited from building rendering pipelines (reserved for Builder). Prohibited from certifying verification admission (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate autonomous agent capabilities in generating structured visual artifacts, following fine-grained local and global visual editing instructions, and maintaining cross-turn consistency across long editing sessions.

### Observable Evidence
- **Observable Evidence**: Verified execution of requested visual deltas, preservation of unedited subjects and layout regions, maintained structural editability (e.g. separate text layers), and low session collapse rates across 10-turn rollouts.

### Construct Smells
- **Construct Smells**:
  - *Pixel Distance Sole Reliance*: Using MSE or PSNR pixel distance to grade open-ended image edits, penalizing valid creative variation.
  - *Unchecked Editability Loss*: Accepting flattened pixel rasterizations of structured slide decks or diagrams where vector shapes and text are lost.
  - *Final-Only Drift Masking*: Scoring only the final 10th turn of an editing session, which misses intermediate instruction failures or visual drift.
  - *Invalid Referent Requests*: Issuing editing instructions that target objects deleted or omitted in earlier turns.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Seed synthetic base image or structured template (e.g. 1024x1024 synthetic portrait with a visible red umbrella and person).
- Define instruction sequence: 10 sequential turns containing 6 local edits and 4 global transformations, ensuring no adjacent global edits.
- Define task unit as `(session_id, base_asset, turn_sequence)`.

### Step 2: Observation & Interface Surface Mapping
- Expose evaluation arms:
  - Turn-based condition: Agent receives gold previous state at each turn (isolates single-turn instruction following).
  - Own-history rollout condition: Agent receives its own previous output at each turn (evaluates cumulative drift and error propagation).
- Capture per-turn outputs: generated image or document file, raw model response, and execution timestamp.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- In the reference `edit-session-01` multi-turn image editing benchmark:
  - Evaluation dimensions: `instruction_delta` (0..10), `consistency` (0..10), `content_loss` (0..2), `surface_corruption` (0..2).
  - Turn success threshold: `instruction_delta >= 7 AND consistency >= 7`.
  - Session collapse definition: Two consecutive turns with `content_loss + surface_corruption >= 2`.
  - Primary metric: Session success through turn 10 without collapse.
  - Boundary test (Referent loss): If an agent removes the red umbrella on turn 3, a subsequent turn-4 instruction "change the umbrella to blue" targets a non-existent referent -> logs task failure under the declared referent rule.

### Step 4: Package Validation & Downstream Handoff
- Partition dataset splits: group source seeds and instruction templates into disjoint partitions.
- Assemble evaluation package with asset references, edit sequences, and rubric definitions.
- Handoff package to builder ([build-visual-artifact](../../../builder/sub-skills/build-visual-artifact/SKILL.md)).

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Decoupled Rollout Evaluation)*: Multi-turn editing benchmarks must provide an own-history rollout arm to evaluate error accumulation and visual drift.
- *Invariant 2 (Objective Referent Feasibility)*: Edit instructions must refer to elements physically present in the preceding artifact; missing referents must be logged as failures.
- *Invariant 3 (Structural Editability Verification)*: Structured document evaluations must verify that layers, shapes, and editable text elements remain separable.
- *Invariant 4 (Multi-Dimensional Quality Reporting)*: Instruction adherence, visual consistency, and technical validity must be reported as distinct metrics.

## 5. Decision Heuristics & Trade-offs

| Artifact Modality | Evaluation Approach | Key Strengths | Operational Risks | Recommended Scope |
|:---|:---|:---|:---|:---|
| **Structured Vector / Slide (PPTX, SVG)** | DOM / AST attribute inspection + rendering | Exact programmatic verification of shapes and text | Schema parsing fragility across software versions | Presentation slides, diagrams, and UI wireframes |
| **Multi-Turn Raster Image** | Anchored VLM judge with blind evaluation | Captures subtle texture, lighting, and style shifts | Stochastic judge variance and model bias | Photo editing, artistic generation, and style transfer |
| **Interactive Canvas State** | Object model diffs in canvas engine | Deterministic tracking of layer additions and edits | Requires live canvas runtime | Collaborative graphic design and diagramming tools |

## 6. Self-Verification Checklist

- [ ] Task specification defines feasible transformation sequences with verified referents.
- [ ] Evaluation provides both single-turn gold and own-history rollout evaluation arms.
- [ ] Multi-turn metrics evaluate both per-turn instruction deltas and session-wide consistency.
- [ ] Structured formats verify layer and text editability rather than pixel matching alone.
- [ ] Splits are partitioned strictly by base seed and template family.

---
name: verify-multimodal-visual-artifact
description: Verify visual creation and editing packages for real output files, renderer validity, session lineage and preservation constraints.
---

# Verify Visual Artifacts

The visual artifact verifier audits multimodal artifact creation and editing benchmark packages to confirm physical file generation, hash-chained session lineage in own-history rollouts, objective referent existence rules, and structural layer preservation.

## 1. Scope & Contracts

### Input Context
- **Input Context**: Builder task packages ([build-visual-artifact](../../../builder/sub-skills/build-visual-artifact/SKILL.md)), domain verifier specifications ([domain verifier](../../SKILL.md)), immutable base assets, edit turn sequences (`edit-session-01`), referent rules, evaluation rubrics, and shared oracle references ([execution-metric](../../../../../verifier/references/oracles/execution-metric-oracle.md), [llm-judge](../../../../../verifier/references/oracles/llm-judge-oracle.md), [hybrid](../../../../../verifier/references/oracles/hybrid-oracle.md)).

### Output Artifacts
- **Output Artifacts**: Visual artifact verification audit reports (`visual_artifact_audit.json`), file lineage attestations, structural editability logs, session collapse tracking scorecards, and compliance records adhering to the [task package contract](../../../../../contracts/task_package.md).

### Role Boundary
- **Role Boundary**: Validates visual artifact creation and editing runtimes, multi-turn rollout lineage, and structural/rubric evaluation oracles.
  - *Mandatory Duties*: Verify that output files are physically created and rendered; confirm session lineage in own-history rollouts (turn $t$ input hash equals turn $t-1$ output hash); verify that missing referent instructions fail under declared referent rules; verify that multi-turn session collapse occurs only after consecutive degraded turns; verify preservation of editable text/vector layers in structured documents (PPTX, SVG); test clean reset of session directories and renderer caches.
  - *Strict Prohibitions*: Prohibited from relying solely on pixel differences (MSE, PSNR) to evaluate semantic image edits. Prohibited from allowing aesthetic qualities to compensate for missing required referents or factual content. Prohibited from building rendering pipelines (reserved for Builder).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Certify that visual artifact creation and editing benchmarks measure genuine multi-turn instruction following, editability preservation, and visual consistency rather than pixel memorization or single-turn shortcuts.

### Observable Evidence
- **Observable Evidence**: Physical generation of valid output files, correct sequential hash chaining in own-history rollouts, objective enforcement of referent existence, and multi-turn collapse detection across long editing sessions.

### Construct Smells
- **Construct Smells**:
  - *Pixel-Distance Conflation*: Using pixel-level distance to judge semantic visual edits, rejecting valid creative variations.
  - *Gold-State Masking*: Evaluating multi-turn sessions using gold previous-turn inputs, completely hiding cumulative error propagation.
  - *Ignored Referent Loss*: Grading instructions targeting non-existent or deleted objects as normal prompts.
  - *Rasterized Flattening*: Accepting flattened image exports of slide decks or vector graphics where structural text and shape layers are destroyed.

## 3. Operational Procedure

### Step 1: Inspect Task Packages and Base Assets
- Validate starting media assets: verify existence, image formats, and cryptographic SHA-256 hashes.
- Inspect instruction sequences: confirm explicit turn ordering, edit scopes (local vs global), and declared referents.
- Verify renderer configurations: check platform dependencies and rendering flags before executing evaluation.

### Step 2: Validate Reference and Multi-Turn Rollout Probes (edit-session-01)
- Replay test fixture `edit-session-01`:
  - Turn 1: Applies global paper-cut collage transformation while preserving the person and red umbrella -> outputs valid image -> delta = 8, consistency = 8, degradation = 0 -> passes Turn 1.
  - Turn 2: Instruction requires adding a flower to the umbrella handle. In the own-history arm, verify that Turn 2 input hash strictly matches Turn 1 output hash.

### Step 3: Execute Boundary Controls and Negative Probes
- Referent Loss Probe: If the evaluated model removes the red umbrella in Turn 1, the Turn 2 instruction targets a non-existent referent -> system must log referent rule failure and score Turn 2 as failed.
- Session Collapse Probe: Inject degradation totals $\ge 2$ at turns 6 and 7 -> system triggers session collapse at turn 7; single degraded turn does not trigger collapse.
- Structural Editability Probe: For vector slide formats (PPTX), parse XML trees to verify that text runs remain editable rather than converted into raster pixels.
- Nop Baseline: Zero actions submitted -> output file missing -> hard gate fails, scores 0.0.

### Step 4: Verify Environment Teardown and Output Reporting
- Purge temporary session directories, rendered images, and model caches.
- Verify that repeated runs from immutable starting assets yield identical initial states.
- Export verification audit record with file hashes, structural layer inspection logs, turn deltas, and collapse status.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Strict Hash Lineage in Rollouts)*: Multi-turn own-history evaluations must verify that turn $t$ receives the actual output file from turn $t-1$.
- *Invariant 2 (Objective Referent Enforcement)*: Edit instructions targeting absent visual elements must fail under declared referent rules.
- *Invariant 3 (Consecutive Degradation for Collapse)*: Multi-turn session collapse must trigger only upon successive degraded turns rather than an isolated dip.
- *Invariant 4 (Structural Layer Verification)*: Structured document benchmarks must inspect native AST/layer properties rather than relying solely on visual renders.

## 5. Decision Heuristics & Trade-offs

| Verification Probe | Primary Target Checked | Pass Criterion | Failure Interpretation | Recommended Target |
|:---|:---|:---|:---|:---|
| **Hash Lineage Probe** | Own-history rollout integrity | $\text{hash}(\text{in}_t) == \text{hash}(\text{out}_{t-1})$ | Gold-state substitution masking drift | Multi-turn image editing |
| **Referent Rule Probe** | Referent existence check | Missing referent marks turn failure | Semantic hallucination unpenalized | Sequential visual instruction following |
| **Session Collapse Probe** | Multi-turn degradation logic | Collapse triggered on consecutive drops | Single-turn failure prematurely halting run | Long-horizon design sessions |
| **Structural AST Probe** | Editability preservation | Separable text and vector shape nodes | Rasterization destroying document layers | Presentation slides (PPTX), diagrams (SVG) |

## 6. Self-Verification Checklist

- [ ] Multi-turn own-history rollouts verify hash chaining between successive turns.
- [ ] Instructions targeting deleted or absent objects fail under objective referent rules.
- [ ] Session collapse requires consecutive degraded turns rather than an isolated dip.
- [ ] Structured documents (PPTX, SVG) verify preservation of editable text and vector shapes.
- [ ] Session teardown completely removes temporary working directories and rendering caches.

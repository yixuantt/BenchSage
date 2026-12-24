---
name: design-bounded-browser-interaction
description: Design short repeatable browser benchmark tasks for components, games, visual puzzles, CAPTCHAs, and coordinate actions.
---

# Design Bounded Interactive Tasks

The bounded interactive task designer specifies short, highly controlled browser challenges evaluating fine-grained visual perception, coordinate grounding, sequential ordering, and fast decision-making within bounded action budgets.

- **References**: [source-provenance](../../references/source-provenance.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Bounded UI components, procedural puzzle generators, synthetic visual challenges, coordinate transforms, action budgets, and seed schedules.

### Output Artifacts
- **Output Artifacts**: Bounded task specifications (`BI-01`), canvas viewports, natural-to-display coordinate mapping functions, circular/polygon target hit masks, order constraints, and builder handoffs ([build-interactive-tasks](../../../builder/sub-skills/build-interactive-tasks/SKILL.md)).

### Role Boundary
- **Role Boundary**: Defines bounded task geometries, interaction constraints, and coordinate evaluation rules.
  - *Mandatory Duties*: Specify deterministic coordinate normalization (e.g. natural vs display resolution); define strict click hit radii and sequence ordering rules; specify timeout and action budgets; author negative controls.
  - *Strict Prohibitions*: Prohibited from packaging local web servers or authoring canvas renderers (reserved for Builder). Prohibited from running verification trials or granting coordinate tolerance exemptions (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate agent visual grounding, precise spatial coordinate positioning, sequential ordered interaction, and abstention under unanswerable conditions.

### Observable Evidence
- **Observable Evidence**: Action coordinates landing within designated Euclidean distance or bounding masks, ordered submission records matching gold sequences, and abstention on no-target instances.

### Construct Smells
- **Construct Smells**:
  - *Third-Party CAPTCHA Reliance*: Calling live external CAPTCHA services that introduce network flakiness, rate limits, and reproducibility issues.
  - *Uncalibrated Viewport Drift*: Evaluating raw pixel coordinates without explicit display-to-canvas coordinate transformation matrices.
  - *Permissive Order Lenience*: Crediting out-of-order target clicks when the task specification explicitly requires sequential dependencies.
  - *Trivial Isolated Targets*: Placing single oversized buttons in empty viewports without distractors or visual clutter.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Select or procedurally generate bounded interactive challenges (e.g., MiniWoB++, WebGames, DMV-Bench visual cues). Pin random seeds and canvas dimensions (e.g., natural 640x360 rendered at 1280x720).
- Host all assets locally within offline sandbox containers with zero external network connectivity.

### Step 2: Observation & Interface Surface Mapping
- Define agent observation: viewport screenshots and allowed coordinate actions (`click(x, y)`, `type(text)`, `submit`).
- Mask underlying target centroids and hit tolerances: the agent must deduce target locations purely from rendered visual observations.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Define coordinate mapping and Euclidean distance oracles: divide viewport click coordinates by scale factor (e.g., 2.0) and verify distance to target center is within tolerance (e.g., 24px radius).
- Author sequential boundary cases: define negative outcomes for inverted click orders (e.g., moon before star in `BI-01`) scoring 0.0 despite hitting both target regions.

### Step 4: Package Validation & Downstream Handoff
- Stratify task instances across clutter density, target count, distractor similarity, and required interaction steps.
- Compile builder handoff package containing canvas dimensions, seed schedules, coordinate transform algorithms, and acceptance test fixtures.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Deterministic Coordinate Scaling)*: Graders must convert display viewport coordinates to canvas natural coordinates via explicit scaling factors; never evaluate raw pixel values across heterogeneous viewports.
- *Invariant 2 (Strict Sequence Ordering)*: When tasks require multi-target sequences (e.g., star then moon), clicks hitting the correct targets in reverse order must score 0.0.
- *Invariant 3 (Self-Hosted Challenge Integrity)*: All puzzle, game, and verification challenges must be self-hosted and synthetically generated with fixed PRNG seeds; never query live external services.
- *Invariant 4 (Action Budget Enforcement)*: Maximum click and time budgets must be strictly enforced; excess actions beyond budget must immediately terminate the trial with 0.0 reward.

## 5. Decision Heuristics & Trade-offs

| Interaction Paradigm | Observation & Action Schema | Key Strengths | Limitations & Risks | Recommended Context |
|:---|:---|:---|:---|:---|
| **Coordinate Canvas Grounding (MiniWoB++)** | Pure screenshot observation + continuous `(x, y)` coordinate clicks | Evaluates pure visual perception without reliance on DOM tree markup | Highly sensitive to CSS scaling and anti-aliasing variations | Visual puzzles, games, and non-standard custom canvas controls |
| **Bounded DOM Component Interaction** | Accessibility tree / DOM elements + semantic action selectors | Directly tests structured UI element manipulation | May bypass visual spatial reasoning if markup exposes answers | Form controls, date pickers, dropdowns, and modal dialogs |
| **Multi-Session Incidental Cue Memory** | Interleaved browsing sessions + visual cue probe across context reset | Measures visual working memory reach across session boundaries | Higher test session duration per trial | Visual memory retention and longitudinal assistant benchmarks |

## 6. Self-Verification Checklist

- [ ] Canvas natural resolution and viewport display scaling are explicitly documented.
- [ ] Hit tolerance radius and coordinate normalization formulas are deterministically specified.
- [ ] Order-dependent tasks strictly enforce sequence correctness in evaluation oracles.
- [ ] Task runs completely offline without calling live third-party services.
- [ ] Out-of-canvas clicks and exceeded action budgets deterministically receive 0.0 score.

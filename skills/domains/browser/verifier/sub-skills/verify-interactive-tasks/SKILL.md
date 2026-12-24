---
name: browser-verify-interactive-tasks
description: Verify coordinate transforms, ordered target hits, and submit boundaries in browser benchmark packages using multi-gate controls.
---

# Verify Coordinate Transforms, Ordered Hits, and Submit Boundaries

The bounded interactive task verifier validates coordinate transforms, sequential target hit rules, canvas boundaries, and submit termination semantics across compact visual browser benchmark packages.

- **References**: [source-boundaries](../../../builder/references/source-boundaries.md), [source-provenance](../../../designer/references/source-provenance.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Materialized bounded interactive packages, canvas natural and display dimensions, target hit masks, tool schemas, and action execution logs.

### Output Artifacts
- **Output Artifacts**: Verification audit report `VERIFY.md` documenting gate admissions (Static, Gold, Nop, Boundary, Reset, Visibility, Construct Validity), coordinate transformation checks, and order compliance logs.

### Role Boundary
- **Role Boundary**: Verifies coordinate transform accuracy, order constraints, and submit boundaries independently.
  - *Mandatory Duties*: Execute coordinate transform verification; test edge-of-mask tolerance boundaries; verify strict target hit ordering; enforce submit/termination boundaries; confirm zero external network requests.
  - *Strict Prohibitions*: Prohibited from modifying hit radii or re-generating test masks (reserved for Builder). Prohibited from granting waivers for order violations.

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Measure fine-grained visual coordinate localization, strict action sequence ordering, and budget discipline — the capability admitted bounded-interactive packages must genuinely exercise.

### Observable Evidence
- **Observable Evidence**: Differential gate evidence: (1) Coordinate transform rounds trip cleanly; (2) Gold sequence achieves reward 1.0; (3) Reverse-order sequence scores 0.0; (4) Clicks outside canvas consume turn without crediting hits; (5) State resets cleanly.

### Construct Smells
- **Construct Smells**:
  - *Permissive Ordering*: Granting passes to click sequences that hit targets in reversed or arbitrary order when sequential constraints are declared.
  - *Post-Submit Action Bleed*: Allowing actions performed after the submit event to alter scores or consume budget.
  - *Unscaled Coordinate Evaluators*: Evaluating raw viewport coordinates against unscaled natural masks without dimension conversion.
  - *Asset Timeout Masking*: Treating canvas asset load failures as candidate 0.0 scores instead of `harness_error`.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Validate task package structure and file paths using `python3 contracts/validate_task_package.py <package>`.
- Confirm local asset readiness: verify that canvas images load completely without network access before starting timers.

### Step 2: Declared Interface & Package Surface Audit
- Inspect agent-visible observations to ensure private target coordinates, tolerance radii, and ground-truth masks remain hidden.
- Verify that agent coordinate inputs conform to declared viewports (e.g. 1280x720 display mapped to 640x360 natural canvas).

### Step 3: Oracle & Boundary Controls Audit
- Run the Gold Gate: replay reference clicks `(200, 160)` then `(1000, 560)` then `submit` in `BI-01`, verifying that Euclidean distance to targets is within 24px and score is 1.0.
- Run the Nop Gate: supply an empty action sequence and verify it receives score 0.0 without harness errors.
- Run the Boundary Gate: test reverse order `(1000, 560)` then `(200, 160)` then `submit`; verify the oracle rejects the sequence with score 0.0.

### Step 4: Package Validation & Downstream Handoff
- Run the Reset Gate: verify that re-running with the same seed reloads identical visual targets and resets action counters.
- Compile all gate transition records and coordinate validation logs into `VERIFY.md` and render the final admission verdict.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Strict Sequence Order Enforcement)*: When a task specifies ordered target hits, any deviation in execution sequence must receive 0.0 reward immediately.
- *Invariant 2 (First-Submit Termination Boundary)*: Only actions executed prior to the first submit action are graded; actions submitted post-termination must be ignored.
- *Invariant 3 (Dimension Normalization Verification)*: Verify that display viewport clicks scale accurately to natural asset pixels using declared dimension factors.
- *Invariant 4 (Action Budget Consumption)*: Non-click actions, invalid tools, and out-of-bounds clicks must consume turns from the total action budget.

## 5. Decision Heuristics & Trade-offs

| Verification Focus | Procedure & Verification Method | Key Strengths | Limitations & Risks | Recommended Context |
|:---|:---|:---|:---|:---|
| **Exact Pixel Coordinate Mask (MiniWoB++)** | Euclidean distance calculation from scaled click point to target centroid | Fast, deterministic mathematical oracle; zero ambiguity | Does not test continuous drag or gesture dynamics | Discrete button, icon, and visual target clicking |
| **Continuous Trajectory Drag Validation (HLL)** | Trace curve checking for continuity, velocity, and drag path | Robust against bot spoofing; measures human-like continuous motion | Higher computational complexity per evaluation episode | Slider CAPTCHAs, puzzle dragging, and drawing tasks |
| **Cross-Session Visual Recall Reach (DMV-Bench)** | Audit presence of visual cue in session N and probe answer in session N+k | Directly measures visual working memory across context resets | Requires orchestrating multiple interleaved browsing sessions | Memory retention and long-horizon visual assistant benchmarks |

## 6. Self-Verification Checklist

- [ ] Static validation passes via `validate_task_package.py` with zero errors.
- [ ] Display-to-natural coordinate scaling matches declared canvas dimensions.
- [ ] Gold action sequence achieves 1.0 reward and reverse-order sequence scores 0.0.
- [ ] Actions executed after first submit are ignored by the evaluation oracle.
- [ ] Canvas assets load locally offline with zero external network requests.

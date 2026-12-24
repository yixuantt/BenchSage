---
name: gui-benchmark-verifier
description: Verify GUI benchmark packages using multi-gate execution, production input replays, counterexamples, and state reset checks.
---

# Verify GUI Packages

The GUI benchmark verifier executes independent, objective admission gate verification across all interface task packages produced by the builder, ensuring task reproducibility, construct validity, and robust oracle behavior before benchmark release.

- **References**: [source-evidence](references/source-evidence.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Materialized GUI benchmark packages conforming to `contracts/task_package.md` (`task.toml`, `instruction.md`, `environment/`, `solution/`, `tests/`, `oracle.json`, `provenance.json`), `BUILD.md` reports, and declared gate rewards from the Builder.

### Output Artifacts
- **Output Artifacts**: Comprehensive verification report `VERIFY.md` documenting trial outcomes across all gates (Static, Build, Gold, Nop, Boundary, Reset, Visibility, Construct Validity), gate transition logs, and final package admission decisions (PASS / REJECT) across sub-skills ([verify-state-changing-tasks](sub-skills/verify-state-changing-tasks/SKILL.md), [verify-offline-trajectories](sub-skills/verify-offline-trajectories/SKILL.md), [verify-synthesized-tasks](sub-skills/verify-synthesized-tasks/SKILL.md), [verify-controlled-interventions](sub-skills/verify-controlled-interventions/SKILL.md)).

### Role Boundary
- **Role Boundary**: Verifies packages independently and renders objective admission verdicts.
  - *Mandatory Duties*: Execute independent multi-gate evaluation; verify virtual display and application startup; run clean base state and reference GUI solution; execute empty/no-op and boundary controls; verify atomic filesystem and application resets; enforce construct validity gates.
  - *Strict Prohibitions*: Prohibited from authoring missing test files or fixing broken reference solutions (reserved for Builder). Prohibited from granting discretionary waivers for failing admission gates.

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Measure autonomous GUI agents across desktop visual perception, multi-window navigation, menu and dialog interaction, keyboard and mouse coordinate manipulation, and persistent system state mutations — the capability admitted benchmark packages must genuinely exercise.

### Observable Evidence
- **Observable Evidence**: Differential gate evidence: (1) Static validation passes cleanly; (2) Display server initializes and application launches; (3) Clean initial state fails goal assertions; (4) Reference GUI solution achieves reward 1.0; (5) Empty/no-op action sequence scores 0.0; (6) Boundary case scores within declared oracle range; (7) Virtual desktop and filesystem reset completely between trials.

### Construct Smells
- **Construct Smells**:
  - *Single-Button Mock Dialogs*: Packages built around single-button synthetic mock windows or trivial headless dummy dialogs.
  - *Shell Shortcut Bypasses*: Allowing candidates or reference solutions to invoke CLI commands to complete tasks when testing GUI visual capabilities.
  - *Harness Crash Masking*: Treating application readiness probe failures or X-server crashes as legitimate candidate 0.0 scores instead of `harness_error`.
  - *Incomplete Resets*: Residual application windows, lock files, or temporary documents persisting into subsequent trials.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Validate task package structure using `python3 contracts/validate_task_package.py <package>`.
- Boot virtual display server (Xvfb/VNC) and launch target desktop application, waiting for window manager readiness probes before initiating agent processes.

### Step 2: Declared Interface & Package Surface Audit
- Inspect `instruction.md` against `task.toml` to ensure strict visibility boundary compliance: no hidden widget IDs, target coordinates, or evaluator scripts exposed.
- Verify that agent observation feeds provide uncompromised screenshots and accessibility dumps without evaluation artifacts.

### Step 3: Oracle & Boundary Controls Audit
- Run the Gold Gate: verify initial state fails goal assertions, replay reference solution through the public mouse/keyboard adapter, and verify postcondition assertions pass scoring 1.0.
- Run the Nop Gate: supply an empty action sequence and verify it scores 0.0 reward without harness crashes.
- Run the Boundary Gate: execute declared boundary actions (e.g., clicking outside widget bounds or omitting document save) and verify the oracle rejects them with declared reward.

### Step 4: Package Validation & Downstream Handoff
- Run the Reset Gate: verify application state, filesystem documents, and window manager sessions reset completely between consecutive trials.
- Run the Construct Validity Gate: scan the package against Section 2 smells (single-button mock dialogs, shell shortcut bypasses, synthetic unrendered coordinates) and confirm the task genuinely requires multi-step GUI interaction via public input channels.
- Document all gate transition logs and admission decisions in `VERIFY.md` and render the final admission verdict.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Live Input Replay Verification)*: Replaying the reference solution must execute actual mouse and keyboard events through the production adapter; verifying static file states without driving the GUI fails admission.
- *Invariant 2 (Independent Postcondition Inspection)*: State verifiers must inspect the OS filesystem, SQLite stores, or application configuration files directly rather than relying on agent self-reports or window titles.
- *Invariant 3 (Complete Environment Teardown)*: Kill all orphan application processes, background daemons, and virtual display servers between trials to prevent state contamination.
- *Invariant 4 (Harness Error Distinction)*: X-server launch timeouts, unhandled driver exceptions, and application crashes must be classified as `harness_error`, never as 0.0 agent failures.

## 5. Decision Heuristics & Trade-offs

| Verification Focus | Procedure & Verification Method | Key Strengths | Limitations & Risks | Recommended Context |
|:---|:---|:---|:---|:---|
| **Filesystem & Database Postcondition Verification** | Query file contents, document formats, or SQLite state after execution | Robust against UI rendering quirks; measures authentic task outcome | Requires direct filesystem access and document parsers | Office documents, file management, and system settings |
| **Coordinate Hit & Action Trajectory Matching** | Verify click coordinates land within target widget bounding boxes | Fast, deterministic; provides fine-grained localization feedback | Brittle if multiple valid UI navigation paths exist | Action prediction, button clicking, and UI grounding tasks |
| **Perceptual Visual Diffing (Screenshot Comparison)** | Compare rendered window screenshot against gold reference via SSIM | Direct visual verification of final visual layouts and graphics | Sensitive to anti-aliasing, font rendering, and window themes | Creative tools (GIMP, Inkscape) and visual layout generation |

## 6. Self-Verification Checklist

- [ ] Static validation passes via `validate_task_package.py` with zero errors.
- [ ] Virtual display initializes and target application launches cleanly.
- [ ] Clean initial state fails goal assertions and reference GUI solution scores 1.0.
- [ ] Empty or no-op action sequence scores 0.0 without harness errors.
- [ ] Boundary action sequence is rejected with score matching `oracle.json`.

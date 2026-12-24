---
name: games-verify-visual-game-suite
description: Verifies frame/action clocks and snapshotted milestone state in games benchmark packages using production-path controls and mechanism-specific failure probes.
---

# Verify Visual and Real-Time Game Suites

The visual and real-time game suite verifier certifies perception-grounded game benchmarks by auditing observation timing cadences, frame/action clock synchronizations, action duration constraints, and protected engine milestone oracles.

## 1. Scope & Contracts

### Input Context
- **Input Context**: Builder visual packages ([builder procedure](../../../builder/sub-skills/build-visual-game-suite/SKILL.md)), designer contracts ([designer contract](../../../designer/sub-skills/visual-real-time-games/SKILL.md)), provenance manifests ([domain provenance map](../../../designer/references/source-provenance.md)), spine verifier protocols ([spine verifier](../../../../../verifier/SKILL.md)), and the [hybrid oracle reference](../../../../../verifier/references/oracles/hybrid-oracle.md).

### Output Artifacts
- **Output Artifacts**: Visual game verification audit certificates (`visual_game_verification.json`), frame/clock timing compliance logs, milestone state attestations, and compliance summaries adhering to the [task package contract](../../../../../contracts/task_package.md).

### Role Boundary
- **Role Boundary**: Validates rendering fidelity, temporal synchronization, and milestone evaluation oracles for visual game benchmarks.
  - *Mandatory Duties*: Verify that observation payloads contain pixels only without leaked engine coordinates; confirm action hold durations are strictly bounded without silent clamping; audit milestone evaluations against protected engine variables rather than image diffing; verify terminal snapshot isolation before any judge evaluation.
  - *Strict Prohibitions*: Prohibited from scoring visual game outcomes via superficial screenshot similarity heuristics. Prohibited from allowing inference time to advance simulation clocks in paused-mode games. Prohibited from building game engines (reserved for Builder).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Certify that visual and real-time game benchmarks evaluate genuine visual perception, spatial navigation, and milestone-directed control rather than exploiting privileged coordinate metadata.

### Observable Evidence
- **Observable Evidence**: Verified triggering of protected milestone flags in engine memory, monotonic frame timestamps, deterministic initial frame hashes across resets, and strict rejection of out-of-bounds action durations.

### Construct Smells
- **Construct Smells**:
  - *Privileged Coordinate Leakage*: Supplying ground-truth agent coordinates or global map matrices in observation metadata when evaluating visual navigation.
  - *Silent Action Duration Clamping*: Clamping oversized frame duration requests down to allowable limits instead of scoring them as action format violations.
  - *Pixel Similarity Oracle Reliance*: Scoring navigation success by raw screenshot image similarity rather than querying internal engine milestone flags.
  - *Timing Inequity*: Comparing models evaluated under pause-on-inference timing against models evaluated under real-time wall-clock countdowns without disclosure.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Load visual benchmark packages, renderer configurations, initial save snapshots, and episode traces.
- Verify headless rendering isolation: confirm that display servers (e.g. Xvfb) deliver stable frame resolutions (256x256 RGB).
- Audit clock synchronization settings: verify whether the benchmark operates in turn-based paused mode or real-time continuous mode.

### Step 2: Declared Interface & Package Surface Audit
- Inspect delivered frame payloads: verify that only RGB pixel matrices are exposed to candidate agents, and confirm absence of hidden coordinate or orientation fields.
- Audit action grammar: verify that button commands and frame hold durations (`hold_frames: integer 1..5`) are strictly validated.

### Step 3: Oracle & Boundary Controls Audit
- Validate evaluation oracles on the reference `pixel-maze-v1` visual game suite:
  - Initial setup: Environment resets to state hash `maze-04:start` at frame 0.
  - Case 1 (Valid Milestone Trace): Action `{"button": "right", "hold_frames": 2}` advances to frame 2. Reference trajectory triggers `switch = True` at frame 24 and `exit = True` at frame 39. Verifier asserts score = 1.0 based on protected engine flags.
  - Case 2 (Out-of-Bounds Duration): Agent requests `hold_frames: 50`. Verifier asserts action rejection (`duration_out_of_range`), confirms world remains at frame 0, and verifies 1 turn consumed.
  - Case 3 (Near Miss Spatial State): Agent navigates to cell adjacent to exit without activating switch. Verifier asserts milestone failure -> score = 0.0 despite high screenshot visual similarity.
  - Case 4 (Terminal Snapshot Isolation): Clone terminal environment state before executing judge evaluations; verify that the original final state hash is completely unmodified.

### Step 4: Package Validation & Downstream Handoff
- Execute cycle verification: reset environment twice per seed and replay identical actions, verifying identical frame sequences and initial digests.
- Compile verification report adhering to spine contract requirements.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Strict Coordinate Withholding)*: Verify that visual observations deliver RGB pixels only, with coordinates and global maps strictly withheld.
- *Invariant 2 (Strict Duration Bound Enforcement)*: Action durations must be validated against declared limits; invalid durations must be rejected without clamping.
- *Invariant 3 (Protected Engine Milestone Grading)*: Milestone completion must be evaluated directly from engine state variables rather than image diffing.
- *Invariant 4 (Terminal Snapshot Isolation)*: Clone the terminal environment state before invoking external judges, ensuring original final state hashes remain unchanged.

## 5. Decision Heuristics & Trade-offs

| Verification Mechanism | Target Observable | Core Advantage | Risk / Limitation | Recommended Context |
|:---|:---|:---|:---|:---|
| **Engine Flag Assertion** | Internal boolean flags (`switch`, `exit`) | Exact ground-truth accuracy; zero visual noise | Requires access to game engine state | Gridworld, roguelike, and custom visual games |
| **Terminal Snapshot Diff** | Hash of world state before and after judge run | Guarantees that evaluation did not mutate game state | Requires serializable environment snapshot | Complex multi-modal benchmarks with external judges |
| **Monotonic Clock Auditing** | Action commit timestamps and frame indices | Detects backdated actions and hidden inference advances | High telemetry volume | Real-time and asynchronous streaming game suites |

## 6. Self-Verification Checklist

- [ ] Observation payload audit confirms zero coordinate or map leakage in pixel streams.
- [ ] Out-of-bounds action durations trigger action rejection without silent clamping.
- [ ] Milestone achievements are verified via internal engine state rather than image diffing.
- [ ] In paused-clock mode, time spent in inference does not advance the simulation clock.
- [ ] Terminal environment states are cloned and isolated before external judge evaluations.

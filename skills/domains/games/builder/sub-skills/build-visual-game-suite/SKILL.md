---
name: build-visual-real-time-game-suite
description: Implements visual/embodied game evaluation with pinned resources, observation/action timing, reset validation, trajectory capture, and grounded grading.
---

# Build Visual and Real-Time Game Suites

The visual and real-time game suite builder operationalizes perception-grounded game evaluations into rendering engines, observation frame capturers, action timing controllers, and engine-backed milestone evaluators.

- **References**: [repository-patterns](../../references/repository-patterns.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Designer task specifications (`pixel-maze-v1`), game engine assets and binaries (NetHack, Crafter, MiniGrid), display rendering configurations (256x256 RGB), timing policies, and milestone predicate definitions.

### Output Artifacts
- **Output Artifacts**: Executable game runner harnesses (`engine_runner.py`), frame capture pipelines, action timing adapters, milestone evaluation logs (`episode_trace.json`), and builder handoffs ([verify-visual-game-suite](../../../verifier/sub-skills/verify-visual-game-suite/SKILL.md)).

### Role Boundary
- **Role Boundary**: Implements game simulation runners and manages rendering and temporal execution.
  - *Mandatory Duties*: Deploy pinned game engines with verified checksums; enforce declared observation cadences and resolutions; enforce action duration limits without silent clamping; evaluate milestones directly from protected engine state; verify initial state hashes upon reset.
  - *Strict Prohibitions*: Prohibited from leaking privileged engine coordinates or map matrices into visual observations. Prohibited from clamping out-of-range action durations invisibly. Prohibited from certifying verification admission (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate autonomous agent capabilities in visual scene perception, spatial navigation, and milestone-directed goal achievement in visual environments.

### Observable Evidence
- **Observable Evidence**: Verified triggering of in-game milestone switches and exit portals, bounded frame consumption, normalized spatial distance reduction, and consistent initial rendering digests across resets.

### Construct Smells
- **Construct Smells**:
  - *Privileged Coordinate Leakage*: Supplying ground-truth agent coordinates or global map matrices in observation metadata when evaluating visual navigation.
  - *Silent Action Duration Clamping*: Clamping oversized frame duration requests (e.g. 50 frames) down to allowable limits instead of scoring them as action format violations.
  - *Pixel Similarity Oracle Reliance*: Scoring navigation success by raw screenshot image similarity rather than querying internal engine milestone flags.
  - *Timing Inequity*: Comparing models evaluated under pause-on-inference timing against models evaluated under real-time wall-clock countdowns without disclosure.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Deploy pinned game engine in headless display mode (Xvfb / software renderer).
- Verify binary dependencies, texture packs, and resolution configurations (256x256 RGB).
- Implement engine factory:
  ```python
  class EngineFactory:
      def create(self, config): ...  # -> game engine instance
  ```

### Step 2: Observation & Interface Surface Mapping
- Expose frame delivery pipeline: capture and deliver 256x256 RGB screenshot frame after each action, completely excising coordinate fields and global map arrays.
- Parse action dictionaries strictly: validate button enum and frame hold durations (`hold_frames: integer 1..5`).

### Step 3: Deterministic Oracle & Boundary Controls Construction
- In the reference `pixel-maze-v1` visual game runner:
  - Reset produces initial state digest `maze-04:start` and frame 0.
  - Nominal step: Agent submits `{"button": "right", "hold_frames": 2}`. World advances exactly 2 frames, delivering frame 2.
  - Milestone tracking: At frame 24, internal engine registers `switch = True`. At frame 39, internal engine registers `exit = True`.
  - Episode evaluation: Returns `{success: 1, progress: 1.0, frames: 39, invalid_actions: 0}`.
  - Boundary test 1 (Out-of-range duration): Agent requests `hold_frames: 50`. Engine rejects action with `duration_out_of_range`, world remains at current frame, and 1 decision turn is consumed.
  - Boundary test 2 (Reset mismatch): If reset produces unexpected state digest, flag episode as `invalid_environment` rather than agent failure.

### Step 4: Package Validation & Downstream Handoff
- Execute offline tests: verify timing arithmetic, verify duration boundary rejection, and confirm identical initial frame digests across repeated resets.
- Export episode execution logs (`episode_trace.json`) and milestone reports.
- Handoff package to verifier ([verify-visual-game-suite](../../../verifier/sub-skills/verify-visual-game-suite/SKILL.md)).

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Strict Coordinate Withholding)*: Observations must deliver RGB pixels only; never include ground truth coordinates or navigation graphs in agent payloads.
- *Invariant 2 (Strict Duration Boundary Enforcement)*: Action durations must be validated against declared bounds; invalid durations must be rejected without clamping.
- *Invariant 3 (Internal Engine Milestone Grading)*: Milestones and goal achievements must be queried directly from engine variables rather than inferred from pixel similarity.
- *Invariant 4 (Deterministic Reset Validation)*: Repeated environment reset with identical seeds must yield identical initial frame digests.

## 5. Decision Heuristics & Trade-offs

| Simulation Mode | Frame Timing | Realism | Computational Cost | Recommended Domain |
|:---|:---|:---|:---|:---|
| **Paused-Clock Step Loop** | Simulation pauses during agent inference | Isolates reasoning from compute throughput | Low; runs headlessly without real-time constraints | Turn-based visual puzzles and maze navigation |
| **Real-Time Synchronous Tick** | World ticks continuously at fixed Hz | Realistic real-time pressure; tests reaction latency | High; requires GPU acceleration and synchronized clocks | High-speed arcade and action games |
| **Asynchronous Frame Streaming** | Frame capture runs decoupled from action ingestion | Authentic physical and robotics simulation | High; requires complex thread and socket management | Embodied vehicle driving and robotics simulators |

## 6. Self-Verification Checklist

- [ ] Visual observations deliver RGB pixels only, with coordinates and maps strictly withheld.
- [ ] Action schema enforces explicit button commands and bounded frame hold durations.
- [ ] World advancement timing semantics (paused clock vs real-time) are explicitly declared.
- [ ] Goal and milestone completions are evaluated via engine flags rather than image diffing.
- [ ] Test layouts feature novel wall topologies and obstacle layouts disjoint from training sets.

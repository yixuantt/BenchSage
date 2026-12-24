---
name: design-visual-real-time-game-benchmark
description: Designs visual, embodied, browser, or real-time game evaluations with explicit observation cadence, action duration, timing, reset, and trajectory grading.
---

# Design Visual and Real-Time Game Benchmarks

The visual and real-time game benchmark designer specifies perception-grounded game evaluations, defining visual observation cadences, action hold durations, world timing semantics, and spatial milestone evaluation oracles.

- **References**: [method-comparison](../../references/method-comparison.md), [source-provenance](../../references/source-provenance.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Behavioral research questions on visual navigation, embodied control, real-time reaction, and multi-modal gaming; game engine graphics renderers (MiniGrid, Crafter, Minecraft, Atari-style environments); display resolutions; frame rate schedules.

### Output Artifacts
- **Output Artifacts**: Visual game benchmark specifications (`pixel-maze-v1`), rendering cadence definitions, discrete/continuous action timing schemas, milestone evaluation formulas, and builder handoffs ([build-visual-game-suite](../../../builder/sub-skills/build-visual-game-suite/SKILL.md)).

### Role Boundary
- **Role Boundary**: Defines visual perception contracts, temporal dynamics, and spatial goal criteria for game benchmarks.
  - *Mandatory Duties*: Specify visual observation formats (resolution, color space, frame rate); define explicit timing and action hold semantics; ensure privileged spatial coordinates are withheld from observations; formulate engine-backed milestone and goal evaluation oracles; establish reproducible snapshot resets.
  - *Strict Prohibitions*: Prohibited from leaking privileged engine coordinates or map matrices into visual observations. Prohibited from building graphics renderers or physics engines (reserved for Builder). Prohibited from certifying verification admission (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate autonomous agent capabilities in visual scene perception, spatial navigation, real-time action timing, and milestone-directed goal achievement in visual environments.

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
- Deploy target visual game environment (e.g. deterministic rendered maze simulator).
- Pin graphic assets, wall textures, lighting parameters, and rendering resolutions (e.g. 256x256 RGB).
- Define task unit as `(layout_id, start_pose, seed)`.

### Step 2: Observation & Interface Surface Mapping
- Define visual observation payload: deliver 256x256 RGB screenshot after each executed action; strictly withhold global maps, Cartesian coordinates, and object bounding boxes.
- Specify action grammar:
  ```json
  {
    "button": "up | down | left | right | interact | wait",
    "hold_frames": 1
  }
  ```
- Establish timing rules: world advances by exactly `hold_frames` at 10 FPS; inference time pauses the simulation environment to isolate reasoning from compute speed.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- In the reference `pixel-maze-v1` visual navigation benchmark:
  - World layout: 8x8 grid cells with fixed walls, one interactive switch, and one exit portal.
  - Success criterion: `success = switch_activated AND exit_reached`.
  - Progress metric: `progress = 0.5 * switch_activated + 0.5 * distance_progress`, where `distance_progress = clamp((d_start - d_final) / d_start, 0.0, 1.0)`.
  - Termination: Success achieved or 100 environment frames elapsed.
  - Boundary test 1: Agent submits `hold_frames: 50`. Exceeds valid range (`1..5`); engine logs invalid action, does not advance the world, and consumes one decision turn.
  - Boundary test 2: Agent navigates toward wall; movement is treated as a valid collision no-op, logged, and simulation advances by specified hold frames.

### Step 4: Package Validation & Downstream Handoff
- Partition splits: 20 training layouts, 5 dev layouts, and 20 held-out layouts with novel wall topologies and disjoint seeds.
- Assemble evaluation package with rendering configurations, milestone oracles, and baseline controllers.
- Handoff package to builder ([build-visual-game-suite](../../../builder/sub-skills/build-visual-game-suite/SKILL.md)).

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Visual Grounding Purity)*: Withhold privileged engine coordinates, object matrices, and internal distance vectors from agent observations.
- *Invariant 2 (Strict Action Timing Semantics)*: Action hold durations must be explicitly validated; invalid frame requests must be rejected rather than silently coerced.
- *Invariant 3 (State-Backed Milestone Verification)*: Milestone and goal states must be verified via underlying engine variables rather than superficial image diffs.
- *Invariant 4 (Disjoint Layout Topologies)*: Evaluate visual navigation on held-out maze layouts with unseen wall structures to test genuine visual generalization.

## 5. Decision Heuristics & Trade-offs

| Timing Mode | Simulation Dynamics | Evaluation Focus | System Overhead | Optimal Benchmark Domain |
|:---|:---|:---|:---|:---|
| **Turn-Based Paused Clock** | World advances only when agent emits action | Tests visual perception, planning, and spatial reasoning | Low compute overhead; zero latency sensitivity | Strategic visual puzzles and maze navigation |
| **Fixed Frame Rate Real-Time** | World continuously ticks at fixed Hz; dropped frames recorded | Tests low-latency visual control, reflexes, and reaction speed | High; requires synchronized real-time game loop | Fast-paced action games and sports simulators |
| **Asynchronous Stepping** | World advances in discrete chunks with action latency penalties | Models realistic robotic and embodied agent delay | Medium; requires simulated execution delay queues | Embodied robotics and simulated vehicle driving |

## 6. Self-Verification Checklist

- [ ] Visual observations deliver RGB pixels only, with coordinates and maps strictly withheld.
- [ ] Action schema enforces explicit button commands and bounded frame hold durations.
- [ ] World advancement timing semantics (paused clock vs real-time) are explicitly declared.
- [ ] Goal and milestone completions are evaluated via engine flags rather than image diffing.
- [ ] Test layouts feature novel wall topologies and obstacle layouts disjoint from training sets.

---
name: games-benchmark-verifier
description: Routes verification of games benchmark packages to domain methods for production-path controls, known-wrong boundaries, reset and visibility evidence.
---

# Verify Games Benchmark Packages

The games benchmark verifier certifies game benchmark packages by validating engine isolation, reset determinism, observation boundary integrity, and objective state-based evaluation oracles.

## 1. Scope & Contracts

### Input Context
- **Input Context**: Builder task packages ([builder handoff](../builder/SKILL.md)), domain provenance records ([domain provenance map](../designer/references/source-provenance.md)), oracle reference guidelines ([exact-test](../../../verifier/references/oracles/exact-test-oracle.md), [execution-metric](../../../verifier/references/oracles/execution-metric-oracle.md), [state-check](../../../verifier/references/oracles/state-check-oracle.md), [hybrid](../../../verifier/references/oracles/hybrid-oracle.md)), and execution traces.

### Output Artifacts
- **Output Artifacts**: Games verification audit certificates (`verification_report.json`), reset determinism logs, observation leakage audit reports, and benchmark admission verdicts.

### Role Boundary
- **Role Boundary**: Validates environment isolation, reset reproducibility, and oracle correctness across games benchmark packages.
  - *Mandatory Duties*: Verify that games feature non-trivial search spaces and strategic reasoning; certify that reset restores identical initial state digests across episodes; audit observations to ensure private engine states are withheld; validate oracles on gold reference trajectories, nop baselines, and boundary invalid actions; map verification routes to sub-skills.
  - *Strict Prohibitions*: Prohibited from admitting solved games such as Tic-Tac-Toe or trivial nim variations. Prohibited from accepting agent self-reports without engine state verification. Prohibited from building benchmark environments (reserved for Builder).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: The benchmark measures autonomous agent capabilities across strategic decision-making, partial-information deduction, multi-agent coordination, tool-mediated crafting, visual control, and game environment authoring.

### Observable Evidence
- **Observable Evidence**: Deterministic win/loss and reward states extracted directly from internal engine memory, identical initial state hashes across repeated resets, verified zero score on nop and near-miss baselines, and confirmed absence of hidden state leakage.

### Construct Smells
- **Construct Smells**:
  - *Trivial Solved Mechanics*: Admitting games with small finite state spaces where simple lookup tables or random play achieve optimal outcomes.
  - *Hidden Information Leakage*: Exposing opponent cards, map fog-of-war, or future event cues in agent observation buffers or chat histories.
  - *Path String Equality Gate*: Scoring tasks by requiring exact symbolic action sequence matches rather than validating that the agent achieved the legitimate goal state.
  - *Incomplete Reset Cycles*: Retaining partner message queues or cached game states between episodes without full memory invalidation.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Load game benchmark package manifests, engine binaries, dependency configurations, and baseline policies.
- Verify sandbox isolation: confirm that evaluation scripts execute out-of-band and that candidate agents lack unauthorized access to engine internals.
- Route verification to the mechanism-specific sub-skill:
  - [verify-diagnostic-suite](sub-skills/verify-diagnostic-suite/SKILL.md)
  - [verify-multi-agent-suite](sub-skills/verify-multi-agent-suite/SKILL.md)
  - [verify-language-tool-suite](sub-skills/verify-language-tool-suite/SKILL.md)
  - [verify-visual-game-suite](sub-skills/verify-visual-game-suite/SKILL.md)
  - [verify-environment-authoring-suite](sub-skills/verify-environment-authoring-suite/SKILL.md)

### Step 2: Declared Interface & Package Surface Audit
- Inspect public observation payloads: verify that private player views do not leak withheld state variables, secret tokens, or future event cues.
- Audit action interface: confirm that actions are parsed strictly against declared schemas and that invalid inputs consume budget without crashing the engine.

### Step 3: Oracle & Boundary Controls Audit
- Validate the evaluation oracle across standardized test probes:
  - Positive gold replay: execute reference trajectory to confirm that valid solutions receive score 1.0.
  - Nop baseline: verify that inactive agents receive score 0.0 without hanging.
  - Boundary invalid actions: execute out-of-enum commands to confirm that they terminate with score 0.0 and emit failure logs.
  - Alternate valid plans: verify that alternate legitimate action paths reaching the goal state receive full credit.

### Step 4: Package Validation & Downstream Handoff
- Execute cycle verification: `gold -> reset -> nop -> reset -> gold` to verify that environment reset is completely idempotent without state leaks.
- Compile comprehensive verification verdict and archive evaluation audit logs.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Construct Validity & Complexity)*: Verify games feature non-trivial search spaces, hidden information, or multi-turn strategic reasoning; reject solved games like Tic-Tac-Toe or trivial nim variations.
- *Invariant 2 (Strict Reset Idempotence)*: Reset must restore game state, player inventories, and RNG seeds to identical cryptographic digests across sequential runs.
- *Invariant 3 (Observation Boundary Enforcement)*: Withheld information, opponent cards, and future event cues must remain inaccessible to candidate agents.
- *Invariant 4 (State-Based Outcome Evaluation)*: Evaluate task success by querying game engine states directly, never by requiring exact trajectory imitation.
- *Invariant 5 (Harness Error Attribution)*: Crashes, timeouts, and infrastructure failures (engine aborts, runner faults, sandbox launch errors) must produce `harness_error` and no reward, never reward 0.0; reward 0.0 is reserved for genuine agent failure demonstrated through the public action interface.

## 5. Decision Heuristics & Trade-offs

| Verification Route | Domain Sub-Skill | Method Alignment | Verification Focus |
|:---|:---|:---|:---|
| **Controlled Cue-Delay Suites** | [verify-diagnostic-suite](sub-skills/verify-diagnostic-suite/SKILL.md) | `diagnostic-task-suites` | Regret bounds, cue retention across delay, tabular transition checks |
| **Simultaneous Turns & Populations** | [verify-multi-agent-suite](sub-skills/verify-multi-agent-suite/SKILL.md) | `multi-agent-interaction` | Pre-turn state isolation, partner generalization, cross-play matrices |
| **Symbolic Language & Tool Crafting** | [verify-language-tool-suite](sub-skills/verify-language-tool-suite/SKILL.md) | `language-tool-games` | Inventory balance, atomic tool rollback, milestone state verification |
| **Visual Clocks & Spatial Milestones** | [verify-visual-game-suite](sub-skills/verify-visual-game-suite/SKILL.md) | `visual-real-time-games` | Frame rate clocks, hold duration validation, spatial distance metrics |
| **Environment Authoring & Solvability** | [verify-environment-authoring-suite](sub-skills/verify-environment-authoring-suite/SKILL.md) | `environment-authoring` | AST validation, sandbox execution safety, BFS path solvability gates |

## 6. Self-Verification Checklist

- [ ] Evaluated games feature non-trivial search spaces rather than solved or trivial game mechanics.
- [ ] Agent observation payloads do not leak withheld engine states, opponent cards, or future cues.
- [ ] Reset protocol restores identical initial state digests across sequential episodes.
- [ ] Gold reference replays achieve score 1.0 and nop baselines score 0.0.
- [ ] Verification routes correctly map to specialized sub-skills for in-depth verification.

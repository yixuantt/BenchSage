---
name: games-benchmark-builder
description: Converts a game-benchmark design handoff into task records, reproducible environments, agent adapters, verifiers, scores, and release evidence.
---

# Build Games Benchmarks

The games benchmark builder materializes game design specifications into executable sandbox engines, agent interaction loops, deterministic reset frameworks, and objective game outcome oracles.

- **References**: [repository-patterns](references/repository-patterns.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Designer task specifications, game engine configurations (TextWorld, NetHack, MiniGrid, Crafter), seed schedules, observation/action schema definitions, and outcome evaluation rules.

### Output Artifacts
- **Output Artifacts**: Executable game benchmark harnesses, containerized runtime environments, step/observe/action runner adapters, state evaluation oracles, execution logs, and builder-to-verifier handoffs ([games-benchmark-verifier](../verifier/SKILL.md)).

### Role Boundary
- **Role Boundary**: Implements game runtime environments and executes benchmark evaluation loops.
  - *Mandatory Duties*: Integrate established, rule-complete game engines; enforce deterministic episodic seeding; implement strict observation adapters that withhold private engine states; enforce structured action validation; evaluate game outcomes directly from internal engine state; serialize replayable execution traces.
  - *Strict Prohibitions*: Prohibited from creating trivial memory games or ad-hoc 5-line loop scripts. Prohibited from relaxing win conditions or game rules. Prohibited from certifying verification admission (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate autonomous agent capabilities in strategic decision-making, game-theoretic reasoning, multi-agent cooperation, and complex gameplay problem solving.

### Observable Evidence
- **Observable Evidence**: Deterministic win/loss status, score/reward accumulation verified via engine state, valid action sequences within turn limits, and identical initial state hashes across resets.

### Construct Smells
- **Construct Smells**:
  - *Ad-Hoc Loop Scripts*: Authoring small sequential loops instead of integrating rule-complete game engines.
  - *Brittle Action Parsing*: Relying on fragile regex string parsing that penalizes valid actions due to minor formatting whitespace.
  - *Unbounded Gameplay Loops*: Failing to enforce strict per-episode action budgets or timeouts, causing hangs on infinite loops.
  - *Stale In-Memory State Reuse*: Reusing environment instances across episodes without clearing internal message buffers, partner caches, or RNG seeds.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Deploy target game engines (e.g. NetHack, TextWorld, MiniGrid, Crafter, custom simulator) in isolated sandboxes.
- Pin engine library versions, assets, rulesets, and dependencies.
- Select the appropriate builder sub-skill implementation:
  - [Build Diagnostic Suite](sub-skills/build-diagnostic-suite/SKILL.md)
  - [Build Multi-Agent Suite](sub-skills/build-multi-agent-suite/SKILL.md)
  - [Build Language/Tool Suite](sub-skills/build-language-tool-suite/SKILL.md)
  - [Build Visual Game Suite](sub-skills/build-visual-game-suite/SKILL.md)
  - [Build Environment-Authoring Suite](sub-skills/build-environment-authoring-suite/SKILL.md)

### Step 2: Observation & Interface Surface Mapping
- Implement standard runner interface adapters:
  ```python
  class GameEnvironment:
      def reset(self, task_record, seed): ...  # -> Observation
      def observe(self, agent_id): ...         # -> Observation
      def step(self, action_dict): ...         # -> StepResult
      def close(self): ...
  ```
- Restrict player observations to authorized fields (public board, visible inventory, personal hand). Completely excise private global states and opponent cards.
- Implement structured action validators: parse incoming commands against declared action schemas, rejecting malformed commands without silent coercion.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Materialize state evaluation oracles that query game engine variables directly (win flags, quest status, inventory counts).
- Verify oracle behavior across standard reference fixtures:
  - Reference gold replay: replaying valid solution paths yields score 1.0.
  - Nop baseline: inactive agent yields score 0.0 without hanging.
  - Boundary invalid actions: out-of-enum commands consume turn budget and log failure.
- Ensure state reset produces identical cryptographic state digests on repeated initialization with the same seed.

### Step 4: Package Validation & Downstream Handoff
- Execute smoke test cycles across all task categories and baseline policies.
- Package benchmark releases with versioned task records, container manifests, and evaluation scripts.
- Deliver package to verifier ([games-benchmark-verifier](../verifier/SKILL.md)).

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Rule-Complete Engine Integrity)*: Use established, rule-complete game engines rather than simplified ad-hoc scripts.
- *Invariant 2 (Observation Information Boundaries)*: Withhold hidden opponent states, future event schedules, and fog-of-war regions from agent observations.
- *Invariant 3 (Direct Engine State Grading)*: Grade task success by querying internal engine state flags rather than agent self-reports or raw text logs.
- *Invariant 4 (Strict Budget and Timeout Enforcement)*: Enforce explicit turn limits and execution timeouts to guarantee bounded episode termination.

## 5. Decision Heuristics & Trade-offs

| Implementation Routing (Plan Method) | Builder Sub-Skill | Verifier Sub-Skill | Key Technical Focus |
|:---|:---|:---|:---|
| `diagnostic-task-suites` | [build-diagnostic-suite](sub-skills/build-diagnostic-suite/SKILL.md) | [verify-diagnostic-suite](../verifier/sub-skills/verify-diagnostic-suite/SKILL.md) | Controlled cue-delay factors, tabular transitions, regret curves |
| `multi-agent-interaction` | [build-multi-agent-suite](sub-skills/build-multi-agent-suite/SKILL.md) | [verify-multi-agent-suite](../verifier/sub-skills/verify-multi-agent-suite/SKILL.md) | Simultaneous turn resolution, communication buffers, cross-play matrices |
| `language-tool-games` | [build-language-tool-suite](sub-skills/build-language-tool-suite/SKILL.md) | [verify-language-tool-suite](../verifier/sub-skills/verify-language-tool-suite/SKILL.md) | Tool parsing, inventory tracking, atomic recipe transitions |
| `visual-real-time-games` | [build-visual-game-suite](sub-skills/build-visual-game-suite/SKILL.md) | [verify-visual-game-suite](../verifier/sub-skills/verify-visual-game-suite/SKILL.md) | Frame rendering, action hold duration, spatial milestone tracking |
| `environment-authoring` | [build-environment-authoring-suite](sub-skills/build-environment-authoring-suite/SKILL.md) | [verify-environment-authoring-suite](../verifier/sub-skills/verify-environment-authoring-suite/SKILL.md) | AST validation, sandbox execution, BFS solvability oracles |

## 6. Self-Verification Checklist

- [ ] Game environments run on rule-complete game engines rather than ad-hoc scripts.
- [ ] Hidden engine state and opponent private information are strictly excised from observations.
- [ ] Evaluation oracle measures game outcomes directly from internal engine memory.
- [ ] Turn limits and timeouts prevent infinite loops during evaluation.
- [ ] Repeated environment reset with identical seeds yields identical initial state digests.

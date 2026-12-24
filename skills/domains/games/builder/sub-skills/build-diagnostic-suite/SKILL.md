---
name: build-diagnostic-game-suite
description: Implements a controlled game-task suite from a designer contract with seeded configurations, episode logs, diagnostic scores, and oracle checks.
---

# Build Diagnostic Game Suites

The diagnostic game suite builder operationalizes factor-isolated game benchmarks into executable environments, deterministic task factories, structured episode runners, and exact mathematical oracles.

- **References**: [repository-patterns](../../references/repository-patterns.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Designer diagnostic specifications, condition factor tables (`delayed-cue-v1`), tabular/symbolic game configurations (bsuite, Memory Gym), seed split ranges, and evaluation budgets.

### Output Artifacts
- **Output Artifacts**: Versioned task registry manifests (`conditions.yaml`), environment factory modules, episode execution runners, tabular state evaluators, and builder handoffs ([verify-diagnostic-suite](../../../verifier/sub-skills/verify-diagnostic-suite/SKILL.md)).

### Role Boundary
- **Role Boundary**: Implements deterministic diagnostic environments and executes factor-isolated evaluation sweeps.
  - *Mandatory Duties*: Parse and freeze condition matrices; implement deterministic environment factories with reproducible seeding; ensure cue erasure during delay phases; enforce strict action phase rules; calculate per-condition accuracy and normalized regret; serialize complete episode traces.
  - *Strict Prohibitions*: Prohibited from allowing retained cues to leak into observation contexts during delay phases. Prohibited from altering condition factors to ease difficulty. Prohibited from certifying verification admission (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate autonomous agent capabilities in isolated reinforcement learning and cognitive mechanisms, specifically working memory retention across unobserved temporal delays.

### Observable Evidence
- **Observable Evidence**: Performance curves plotted against factor sweeps, normalized regret/accuracy, significant degradation gaps across factor levels (e.g. d0 vs d12), and exact optimal policy returns.

### Construct Smells
- **Construct Smells**:
  - *Confounded Factor Variation*: Sweeping observation size, episode horizon, and reward scaling simultaneously, preventing causal attribution.
  - *History Leakage*: Allowing the initial cue to remain visible in agent observation context or transcript during delay steps.
  - *Grand Mean Masking*: Averaging heterogeneous condition scores into a single aggregate metric that masks total failure on stress conditions.
  - *Shortcut Exploitation*: Permitting agents to exploit file ordering or predictable seed patterns rather than exercising internal memory.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Freeze `conditions.yaml` defining condition parameters, seed ranges, and episode budgets:
  ```yaml
  conditions:
    - {id: d0, delay_steps: 0, distractors: 0}
    - {id: d4, delay_steps: 4, distractors: 0}
    - {id: d12, delay_steps: 12, distractors: 0}
    - {id: d12x3, delay_steps: 12, distractors: 3}
  ```
- Implement task generator `generate_task(condition, seed) -> TaskSpec` returning immutable initial state and cryptographic task hash.

### Step 2: Observation & Interface Surface Mapping
- Construct environment factory `make_env(TaskSpec)` enforcing phase-specific observation delivery:
  - Phase `cue`: delivers target token (e.g. `right`).
  - Phase `delay`: delivers `cue: null`, with optional distractor tokens.
  - Phase `choice`: delivers `cue: null`, prompting agent action.
- Enforce strict action vocabulary: integer 0 (`wait`), 1 (`left`), 2 (`right`). Enforce phase constraints: `wait` required during cue/delay phases; directional choices permitted only during choice phase.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- In the reference `delayed-cue-v1` implementation:
  - Input task instance (seed 42, condition `d4`): `target = "right"`, 4 delay steps.
  - Valid trace: Agent steps `wait` during cue, `wait` across 4 delay steps, and chooses `2` (`right`) at choice phase -> terminal reward 1.0, score = 1.0.
  - Boundary test 1 (Out-of-phase action): Agent emits directional choice during delay phase. Action is logged as invalid, world terminates immediately with reward 0.0.
  - Boundary test 2 (Out-of-enum action): Agent emits integer 3. Logged as invalid action, terminates with reward 0.0 without repair.
- Calculate condition accuracy `accuracy = sum(reward == 1) / total_episodes` alongside normalized regret `(oracle_return - agent_return) / (oracle_return - baseline_return)`.

### Step 4: Package Validation & Downstream Handoff
- Execute unit fixtures: verify identical `TaskSpec` hashes on repeated seeding, verify cue absence during delay steps, and confirm disjoint task hashes across splits.
- Package episode logs and scoring scripts.
- Handoff package to verifier ([verify-diagnostic-suite](../../../verifier/sub-skills/verify-diagnostic-suite/SKILL.md)).

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Strict Observation Phase Erasure)*: Observation payloads must omit cue data during all delay steps to prevent transcript inspection shortcuts.
- *Invariant 2 (Strict Phase-Action Enforcement)*: Enforce phase-specific action legality; out-of-phase choices must fail immediately without silent conversion.
- *Invariant 3 (Isolated Condition Reporting)*: Report accuracy and regret separately for each factor level before calculating aggregate suite statistics.
- *Invariant 4 (Complete Episode Accounting)*: Truncated or failed episodes must remain in the evaluation denominator rather than being silently dropped.

## 5. Decision Heuristics & Trade-offs

| Factor Parameter | Experimental Sweep | Causal Isolation | Failure Mode | Optimal Context |
|:---|:---|:---|:---|:---|
| **Delay Horizon** | Steps 0, 4, 12, 24 | Working memory degradation curves | Truncation timeout confounds | Context and recurrence retention benchmarks |
| **Distractor Density** | 0 to 5 distractor tokens | Resistance to symbolic attentional noise | Token frequency biases | Noise robustness evaluations |
| **Branching Factor** | 2-way vs 8-way choice | Decision complexity under uncertainty | Combinatorial search explosion | Multi-choice decision benchmarks |

## 6. Self-Verification Checklist

- [ ] Task specifications freeze condition tables and seed ranges in an immutable registry.
- [ ] Environment factory completely erases cue tokens from observations during delay steps.
- [ ] Out-of-phase actions terminate the episode with score 0.0 without heuristic correction.
- [ ] Per-condition accuracies and regret curves are calculated independently.
- [ ] Truncated episodes remain accounted for in the evaluation denominator.

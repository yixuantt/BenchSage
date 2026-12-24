---
name: design-diagnostic-game-suite
description: Designs controlled, interpretable suites for specific learning capabilities such as exploration, memory, generalization, long-term credit, and robustness.
---

# Design Diagnostic Game Suites

The diagnostic game suite designer specifies controlled, factor-isolated game environments designed to evaluate isolated algorithmic learning mechanisms including memory retention across delays, exploration efficiency, and generalization.

- **References**: [method-comparison](../../references/method-comparison.md), [source-provenance](../../references/source-provenance.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Behavioral research hypotheses regarding isolated learning mechanisms (e.g. memory delay, credit assignment, exploration), factor variation specifications, tabular or symbolic environment primitives (bsuite, Memory Gym), and evaluation budgets.

### Output Artifacts
- **Output Artifacts**: Diagnostic task specifications (`delayed-cue-v1`), condition factor matrices, observation/action lifecycle protocols, baseline definitions, and builder handoffs ([build-diagnostic-suite](../../../builder/sub-skills/build-diagnostic-suite/SKILL.md)).

### Role Boundary
- **Role Boundary**: Defines factor-isolated diagnostic task constructs and evaluation contracts.
  - *Mandatory Duties*: State precise behavioral hypotheses; vary one controlled factor at a time (delay length, distractor count, exploration depth); specify explicit observation visibility rules across delay phases; define exact mathematical oracles for tabular tasks; formulate disjoint seed splits.
  - *Strict Prohibitions*: Prohibited from allowing retained cues to leak into agent observation histories during delay phases. Prohibited from building game simulation engines (reserved for Builder). Prohibited from certifying verification admission (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate autonomous agent capabilities in isolated cognitive and reinforcement learning mechanisms, such as maintaining working memory across unobserved temporal delays.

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
- Identify the target cognitive or algorithmic mechanism to isolate (e.g. working memory retention across unobserved delays).
- Select a minimal, controllable symbolic or tabular environment abstraction to eliminate visual and navigation confounds.
- Define the core task unit as `(condition_id, seed, episode_budget)`.

### Step 2: Observation & Interface Surface Mapping
- Define discrete observation states across task phases:
  - Phase `cue`: Cue token presented (`left` or `right`).
  - Phase `delay`: Cue token completely omitted (`null`), optional distractor tokens presented.
  - Phase `choice`: Choice prompt presented (`left` or `right`).
- Specify constrained action space: `wait` required during cue and delay phases; choice actions (`left`, `right`) permitted only during the choice phase.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- In the reference `delayed-cue-v1` diagnostic suite:
  - Conditions:
    - `d0`: 0 delay steps, 0 distractors.
    - `d4`: 4 delay steps, 0 distractors.
    - `d12`: 12 delay steps, 0 distractors.
    - `d12x3`: 12 delay steps, 3 distractor tokens.
  - Reward: +1 for correct target choice, 0 for incorrect choice; no intermediate shaping reward.
  - Oracle: Exact expected accuracy is 1.0 for an agent with functioning working memory; random choice yields 0.5.
  - Boundary test: Malformed or out-of-phase actions (e.g. attempting to choose during delay) count as invalid and terminate the episode with score 0.

### Step 4: Package Validation & Downstream Handoff
- Partition splits by seed ranges: train seeds (0..199), public dev seeds (200..249), and hidden test seeds (250..349).
- Assemble diagnostic task bundle with condition matrices, oracle formulas, and baseline definitions.
- Handoff specification to builder ([build-diagnostic-suite](../../../builder/sub-skills/build-diagnostic-suite/SKILL.md)).

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Single-Factor Isolation)*: Vary one environmental factor at a time (e.g. delay steps) while holding all other transition rules and reward structures constant.
- *Invariant 2 (Strict Information Erasure)*: Ensure the initial cue is erased from the observation buffer during delay phases to prevent history inspection shortcuts.
- *Invariant 3 (Exact Mathematical Oracles)*: Diagnostic tabular tasks must provide exact theoretical optimal returns to ground agent performance.
- *Invariant 4 (Disjoint Seed Partitioning)*: Partition development and evaluation splits by generating seeds to prevent sequence memorization.

## 5. Decision Heuristics & Trade-offs

| Diagnostic Factor | Experimental Variation | Evaluated Mechanism | Potential Artifacts | Recommended Domain |
|:---|:---|:---|:---|:---|
| **Temporal Delay** | Varying steps of unobserved delay (0 to 12 steps) | Working memory persistence | Transcript leakage; timeout truncation | Recurrent memory and context retention benchmarks |
| **Distractor Noise** | Introducing irrelevant symbolic tokens during delay | Attentional filtering under distraction | Token frequency bias | Robust representation learning evaluations |
| **Exploration Depth** | Expanding state-tree depth with sparse terminal reward | Deep exploration efficiency | Exponential horizon explosion | Tabular and gridworld reinforcement learning suites |

## 6. Self-Verification Checklist

- [ ] Target capability isolates a specific learning mechanism rather than a broad composite skill.
- [ ] Cue tokens are completely excised from observation buffers during the delay phase.
- [ ] Factor variations isolate one independent parameter while keeping transitions and rewards fixed.
- [ ] Evaluation suite provides exact optimal return benchmarks alongside random baseline expectations.
- [ ] Splits are partitioned into disjoint seed groups to prevent task memorization.

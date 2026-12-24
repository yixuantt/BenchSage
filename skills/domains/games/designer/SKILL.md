---
name: games-benchmark-designer
description: Chooses a game-benchmark method and turns a research question into a measurable task, interaction, verifier, comparison, and builder handoff.
---

# Games Benchmark Designer

The games benchmark designer translates strategic capability, reasoning, and game-theoretic research questions into rigorous interactive tasks, environment contracts, evaluation oracles, and builder handoffs.

## 1. Scope & Contracts

### Input Context
- **Input Context**: Research questions regarding agent planning, game-theoretic reasoning, multi-agent coordination, environment authoring, and visual control; existing game engines (NetHack, TextWorld, MiniGrid, Crafter) or simulator specifications; target difficulty and interaction budgets.

### Output Artifacts
- **Output Artifacts**: Formal task specifications (`task_spec.json`), environment interaction schemas, observation/action vocabularies, state verification formulas, split partitioning policies, and builder handoffs ([builder entry](../builder/SKILL.md)).

### Role Boundary
- **Role Boundary**: Defines game task constructs, interaction protocols, and evaluation criteria.
  - *Mandatory Duties*: Formulate explicit behavioral hypotheses; select appropriate game-benchmark routes; specify stateful game mechanics with non-trivial search spaces; define deterministic seeds and reset contracts; separate public player observations from private ground truth; specify baseline comparisons and failure handling.
  - *Strict Prohibitions*: Prohibited from authoring trivial Tic-Tac-Toe or 3-state deterministic nim games. Prohibited from packaging container runtime environments or writing simulation wrappers (reserved for Builder). Prohibited from certifying verification admission (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate autonomous agent capabilities across strategic decision-making, partial-information deduction, multi-agent coordination, tool-mediated crafting, visual control, and game environment authoring.

### Observable Evidence
- **Observable Evidence**: Deterministic win/loss or milestone states in underlying game engines, measurable score or reward accumulation, belief update consistency, valid action execution within turn budgets, and statistically grounded cross-play performance.

### Construct Smells
- **Construct Smells**:
  - *Trivial State Spaces*: Designing tasks around deterministic, solved games where random play or trivial heuristics achieve optimal return.
  - *Context Leakage of Withheld State*: Allowing private game state, opponent hidden cards, or future event cues to remain visible in agent observation histories.
  - *Rigid Trace Equality*: Scoring agents by exact string matching against a single gold trajectory rather than evaluating terminal state satisfaction.
  - *Self-Play Conflation*: Reporting self-play win rates as general strategic capability without evaluating against fixed, diverse, or held-out opponent populations.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Select the appropriate benchmark design route:
  - [Diagnostic Task Suites](sub-skills/diagnostic-task-suites/SKILL.md): Isolate specific learning capabilities (exploration, memory delay, credit assignment).
  - [Multi-Agent Interaction](sub-skills/multi-agent-interaction/SKILL.md): Measure coordination, partner generalization, and social conventions.
  - [Language and Tool-Mediated Games](sub-skills/language-tool-games/SKILL.md): Measure symbolic planning and inventory management via text/tools.
  - [Visual and Real-Time Games](sub-skills/visual-real-time-games/SKILL.md): Measure perception-grounded control and real-time reaction.
  - [Environment-Authoring Benchmarks](sub-skills/environment-authoring/SKILL.md): Evaluate agent generation of novel, solvable game levels or curricula.
- Consult the [construction-route comparison](references/method-comparison.md) and [source provenance](references/source-provenance.md) for architectural trade-offs.

### Step 2: Observation & Interface Surface Mapping
- Define observation structure: strictly specify private player views, public boards, visible items, and message buffers. Ensure hidden engine states (e.g. opponent hand, map fog-of-war) are purged from observation payloads.
- Specify action space: define discrete verbs, argument schemas, valid-action masks, and turn execution protocols (synchronous, asynchronous, or simultaneous).

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Formulate state-based scoring functions directly tied to game engine states rather than surface logs.
- Design baseline comparison controls: random legal actions, heuristic solvers, scripted partners, and gold reference policies.
- Define explicit handling for invalid actions: invalid inputs consume action budgets without modifying game state, preserving diagnostic failure logging.

### Step 4: Package Validation & Downstream Handoff
- Partition dataset splits strictly across game maps, recipe templates, or generator seeds to prevent pattern memorization.
- Assemble design bundle including task specifications, environment schemas, oracle logic, and baseline references.
- Handoff specification to builder ([games-benchmark-builder](../builder/SKILL.md)).

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Construct Complexity Non-Triviality)*: Tasks must present authentic domain complexity featuring non-trivial strategic search spaces, imperfect information, or combinatorial branching.
- *Invariant 2 (Observation Isolation)*: Hidden game states, opponent identities, and future cues must remain strictly inaccessible to agent observation contexts.
- *Invariant 3 (State-Based Outcome Verification)*: Score task completion via underlying game engine state predicates, never by requiring exact trace imitation.
- *Invariant 4 (Disjoint Generalization Splits)*: Partition evaluation splits by map generation rules, game seeds, or partner populations to prevent task memorization.

## 5. Decision Heuristics & Trade-offs

| Game Design Paradigm | Target Capability | Structural Advantages | Potential Pitfalls | Recommended Context |
|:---|:---|:---|:---|:---|
| **Symbolic Diagnostic Suites** | Memory, exploration, credit assignment | Controlled factor variation; exact mathematical oracles | Lower perceptual realism | Algorithmic learning and cognitive capability isolation |
| **Tool-Mediated Text Games** | Multi-step planning, inventory crafting | Auditable text actions; complex stateful engines | Risk of syntax/typo sensitivity | Long-horizon reasoning and tool-use evaluations |
| **Multi-Agent Coordination** | Ad-hoc teamwork, social conventions | Evaluates interaction dynamics and population robustness | High outcome variance; partner dependency | Social intelligence and game-theoretic evaluations |
| **Visual Real-Time Engines** | Embodied control, spatial perception | High visual realism; continuous world dynamics | Compute-intensive rendering; timing jitter | Perceptual robotics and real-time agent arenas |

## 6. Self-Verification Checklist

- [ ] Task presents non-trivial strategic search spaces rather than solved or trivial game mechanics.
- [ ] Agent observation schema strictly hides opponent private hands and fog-of-war states.
- [ ] Evaluation oracle evaluates engine state postconditions rather than rigid trajectory imitation.
- [ ] Invalid actions consume turn budget without causing silent engine crashes or unintended state changes.
- [ ] Benchmark splits are partitioned across seeds and map layouts to evaluate genuine generalization.

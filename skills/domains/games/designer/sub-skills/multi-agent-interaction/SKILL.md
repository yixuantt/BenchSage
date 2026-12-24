---
name: design-multi-agent-game-benchmark
description: Designs controlled evaluations of coordination, partner generalization, strategic play, and robustness to changing agent populations.
---

# Design Multi-Agent Interaction Benchmarks

The multi-agent interaction benchmark designer specifies multi-agent environments, partner population distributions, simultaneous turn protocols, and cross-play evaluation schemes to measure coordination, strategic response, and partner generalization.

- **References**: [method-comparison](../../references/method-comparison.md), [source-provenance](../../references/source-provenance.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Behavioral research hypotheses regarding multi-agent coordination, ad-hoc teamwork, strategic negotiation, and partner generalization; multi-player game mechanics (Hanabi, Overcooked, resource grids); partner agent profiles; communication channel constraints.

### Output Artifacts
- **Output Artifacts**: Multi-agent task specifications (`relay-coop-v1`), simultaneous action resolution schemas, partner population registries, cross-play evaluation matrices, and builder handoffs ([build-multi-agent-suite](../../../builder/sub-skills/build-multi-agent-suite/SKILL.md)).

### Role Boundary
- **Role Boundary**: Defines multi-agent game rules, interaction protocols, and partner population distributions.
  - *Mandatory Duties*: Specify turn dynamics (simultaneous vs sequential) with pre-turn state isolation; define versioned, behavioral partner populations (familiar, held-out, random controls); balance seats and roles; enforce objective team reward or outcome metrics rather than message sentiment.
  - *Strict Prohibitions*: Prohibited from presenting self-play win rates as general coordination capability. Prohibited from building distributed execution servers (reserved for Builder). Prohibited from certifying verification admission (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate autonomous agent capabilities in coordinating with diverse partners, establishing conventions, adapting to partner behaviors, and achieving joint objectives.

### Observable Evidence
- **Observable Evidence**: Objective joint task completion rates, package deliveries or scores achieved across diverse partner profiles, valid action execution, and balanced performance across player seats.

### Construct Smells
- **Construct Smells**:
  - *Self-Play Echo Chambers*: Evaluating coordination exclusively via self-play between identical model checkpoints, ignoring partner generalization.
  - *Turn Order Information Leakage*: Resolving simultaneous moves sequentially in a way that allows the second agent to observe the first agent's action before committing its own.
  - *Subjective Communication Scoring*: Judging coordination by LLM evaluation of chat messages rather than verifying whether physical joint tasks were completed.
  - *Post-Hoc Partner Cherry-Picking*: Selecting partner bots or opponent policies after observing initial evaluation results.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Define game rules, player seats, and physical environment layout (e.g. 4x4 resource grid with depot).
- Establish partner population registry:
  - `P0`: Scripted greedy partner (familiar training baseline).
  - `P1`: Shortest-path planner (held-out partner for generalization).
  - `P2`: Random legal policy (control baseline).
- Define task unit as `(map_seed, seat, partner_id, communication_condition)`.

### Step 2: Observation & Interface Surface Mapping
- Define per-player observation spaces: player's own location, visible grid cells, held inventory, team score, and incoming messages received from the previous turn. Withhold private partner internal states.
- Define action space: movement (`N`, `S`, `E`, `W`, `stay`), `pickup(item_id)`, `deliver(depot_id)`, and `message(<= 80 tokens)`.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- In the reference `relay-coop-v1` multi-agent benchmark:
  - Setup: 4x4 grid, 2 packages, 1 depot. 2 players (evaluated policy + frozen partner).
  - Turn resolution: 30 simultaneous turns. Both players submit actions simultaneously.
  - Transition logic:
    1. Validate pickup actions against the identical pre-turn environment state.
    2. Commit valid pickups and movements simultaneously.
    3. Validate deliveries at post-move locations.
    4. Deliver outgoing messages to partner queues for the subsequent turn.
  - Objective score: +1 per package delivered; team score in `[0, 2]`.
  - Boundary test: Player attempts to pick up a package from an adjacent non-coincident cell. Action is logged as invalid, player remains stationary, while partner's valid action executes normally.

### Step 4: Package Validation & Downstream Handoff
- Partition evaluation splits: 100 training maps, 40 public validation maps, and 100 held-out test maps with frozen partner policies.
- Assemble evaluation package with turn schedulers, partner bot binaries, and cross-play scoring matrices.
- Handoff specification to builder ([build-multi-agent-suite](../../../builder/sub-skills/build-multi-agent-suite/SKILL.md)).

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Simultaneous Action Independence)*: Simultaneous turn actions must be evaluated from an identical pre-turn state snapshot without turn-order bias.
- *Invariant 2 (Frozen Partner Populations)*: Partner and opponent populations must be fixed and versioned prior to benchmark evaluation.
- *Invariant 3 (Objective Outcome Metrics)*: Coordination must be measured by physical task completion or objective team reward, never by chat text similarity.
- *Invariant 4 (Per-Player Failure Isolation)*: An invalid action by one agent must be penalized individually without crashing the environment or invalidating valid partner actions.

## 5. Decision Heuristics & Trade-offs

| Coordination Protocol | Communication Channel | Key Strengths | Operational Risks | Recommended Scope |
|:---|:---|:---|:---|:---|
| **Simultaneous Grounded Grid** | Delayed natural language messages | Realistic ad-hoc coordination; explicit communication latency | High action collision variance | Multi-agent logistics and cooperative puzzle solving |
| **Sequential Turn-Based Games** | Perfect information public board | Clean game-theoretic modeling; zero simultaneous conflict | Does not measure real-time coordination | Board games, card games, and formal negotiations |
| **Silent Implicit Coordination** | No communication channel (actions only) | Tests pure partner behavioral modeling and theory of mind | Lower task completion ceiling | Pure ad-hoc coordination benchmarks (Overcooked) |

## 6. Self-Verification Checklist

- [ ] Simultaneous turn actions are validated against the same pre-turn environment state snapshot.
- [ ] Partner populations include both familiar and held-out profiles frozen prior to evaluation.
- [ ] Evaluation metrics measure objective task outcomes rather than subjective dialogue quality.
- [ ] Invalid actions by one agent are logged individually without halting execution for valid teammates.
- [ ] Test splits evaluate across both seat assignments and distinct map seeds.

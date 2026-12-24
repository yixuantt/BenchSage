---
name: build-multi-agent-game-suite
description: Implements synchronized multi-agent game episodes with registered partners, role controls, cross-play logs, and population-aware scores.
---

# Build Multi-Agent Interaction Suites

The multi-agent interaction suite builder implements synchronized multi-agent game environments, turn schedulers, pre-turn observation snapshots, simultaneous action resolvers, and cross-play evaluation matrices.

- **References**: [repository-patterns](../../references/repository-patterns.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Designer multi-agent task specifications (`relay-coop-v1`), partner population profiles (familiar, held-out, baseline bots), player seat definitions, simultaneous turn rules, and team scoring contracts.

### Output Artifacts
- **Output Artifacts**: Registered population manifests (`population_manifest.json`), synchronized game runner environments, cross-play episode traces, joint-turn evaluation logs, and builder handoffs ([verify-multi-agent-suite](../../../verifier/sub-skills/verify-multi-agent-suite/SKILL.md)).

### Role Boundary
- **Role Boundary**: Implements multi-agent simulation runners and executes balanced cross-play evaluations.
  - *Mandatory Duties*: Register immutable partner policies; enforce balanced scheduling across seats and partners; resolve simultaneous turns against an identical pre-turn state snapshot; isolate per-player invalid actions; record complete synchronized episode traces; compute disaggregated partner scores.
  - *Strict Prohibitions*: Prohibited from updating partner policies during evaluation episodes. Prohibited from resolving simultaneous turns sequentially with leaked intermediate states. Prohibited from certifying verification admission (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate autonomous agent capabilities in ad-hoc teamwork, partner coordination, convention establishment, and robust play across diverse teammate populations.

### Observable Evidence
- **Observable Evidence**: Objective team task completions across partner profiles, balanced performance across player seats, deterministic simultaneous turn resolutions, and complete synchronized action logs.

### Construct Smells
- **Construct Smells**:
  - *Turn Order Dependency*: Resolving simultaneous moves using arbitrary dictionary iteration order that grants advantages to specific agent keys.
  - *Teammate Failure Contamination*: Halting execution or invalidating an entire joint turn when a single partner submits an invalid action.
  - *Dynamically Adjusted Partners*: Retraining or adjusting partner bot checkpoints based on performance observed during evaluation runs.
  - *Unbalanced Seat Allocation*: Evaluating candidate agents predominantly in favorable seat positions.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Register frozen partner population manifest:
  ```json
  [
    {"agent_id": "P0_greedy", "role": "partner", "hash": "sha256:p0_hash", "frozen": true, "split": "familiar"},
    {"agent_id": "P1_shortest_path", "role": "partner", "hash": "sha256:p1_hash", "frozen": true, "split": "held_out"},
    {"agent_id": "P2_random", "role": "partner", "hash": "sha256:p2_hash", "frozen": true, "split": "control"}
  ]
  ```
- Deploy multi-agent grid simulator with balanced player seat scheduling.

### Step 2: Observation & Interface Surface Mapping
- Expose player-specific observation adapters: deliver per-player views derived from a shared pre-turn state snapshot `s0`.
- Deliver incoming communication messages with explicit 1-turn latency: messages sent at turn `t` are delivered to partner queues at turn `t + 1`.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- In the reference `relay-coop-v1` multi-agent coordination suite:
  - Initial state `s0`: Agent A at `(1, 0)`, Agent B at `(2, 3)`. Package X at `(1, 0)`, Package Y at `(2, 3)`. Depot at `(0, 3)`.
  - Turn 1 actions: A submits `pickup(X)`, B submits `pickup(Y)`.
  - Resolution: Both actions validated against `s0`. Committed simultaneously -> state `s1`: A holds X, B holds Y.
  - Delivery: Agents navigate to depot `(0, 3)` and deliver packages -> score = 2.0.
  - Boundary test 1 (Invalid action isolation): Agent A requests remote pickup of Y; Agent B requests legal pickup of Y. A's invalid action is resolved as `stay`, while B's legal pickup commits successfully.
  - Boundary test 2 (Action conflict): Both agents target the same resource cell simultaneously; tie-breaking follows a deterministic, declared player priority rule.

### Step 4: Package Validation & Downstream Handoff
- Execute offline tests: verify simultaneous order invariance (reversing evaluation loop order yields identical state transitions), verify seat balancing, and check cross-play matrix generation.
- Export episode logs and partner-stratified score tables.
- Handoff package to verifier ([verify-multi-agent-suite](../../../verifier/sub-skills/verify-multi-agent-suite/SKILL.md)).

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Pre-Turn State Snapshot Isolation)*: Simultaneous player actions must be validated against the identical pre-turn state snapshot before committing transitions.
- *Invariant 2 (Order-Independent Resolution)*: Resolving simultaneous actions must produce deterministic outcomes independent of data structure iteration order.
- *Invariant 3 (Isolated Player Error Handling)*: An invalid action by one player must be penalized locally without invalidating valid teammate actions.
- *Invariant 4 (Disaggregated Partner Reporting)*: Report team performance stratified by partner profile (P0, P1, P2) before computing cross-play averages.

## 5. Decision Heuristics & Trade-offs

| Coordination Mechanism | Turn Resolution | Fairness Assurance | Complexity | Target Application |
|:---|:---|:---|:---|:---|
| **Simultaneous Grid Commit** | Snapshot validation -> joint state commit | Order-invariant conflict tie-breaking | Medium | Cooperative grid logistics and puzzle environments |
| **Strict Alternating Turns** | Sequential turns with alternating initiative | Inherent sequential causality | Low | Strategic turn-based board and card games |
| **Continuous Real-Time Stepping** | Asynchronous action queues at fixed Hz | Server tick locks state during execution | High | Action team sports and competitive arena games |

## 6. Self-Verification Checklist

- [ ] Partner populations are frozen and registered in an immutable manifest.
- [ ] Simultaneous turn actions are validated against an identical pre-turn state snapshot.
- [ ] Turn resolution is verified order-invariant across player iteration permutations.
- [ ] Invalid actions by one player do not interrupt or invalidate valid partner actions.
- [ ] Performance metrics are disaggregated and reported per partner profile and seat assignment.

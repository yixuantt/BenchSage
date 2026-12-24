---
name: games-verify-multi-agent-suite
description: Verifies simultaneous turns, cross-play and population controls in games benchmark packages using production-path controls and mechanism-specific failure probes.
---

# Verify Multi-Agent Interaction Game Suites

The multi-agent interaction game suite verifier certifies multi-agent benchmarks by validating simultaneous turn independence, pre-turn observation snapshots, conflict tie-breaking determinism, and population cross-play evaluation matrices.

## 1. Scope & Contracts

### Input Context
- **Input Context**: Builder multi-agent packages ([builder procedure](../../../builder/sub-skills/build-multi-agent-suite/SKILL.md)), designer contracts ([designer contract](../../../designer/sub-skills/multi-agent-interaction/SKILL.md)), provenance manifests ([domain provenance map](../../../designer/references/source-provenance.md)), spine verifier protocols ([spine verifier](../../../../../verifier/SKILL.md)), and the [state-check oracle reference](../../../../../verifier/references/oracles/state-check-oracle.md).

### Output Artifacts
- **Output Artifacts**: Multi-agent verification audit certificates (`multi_agent_verification.json`), turn-order invariance attestations, cross-play matrix validation summaries, and compliance reports adhering to the [task package contract](../../../../../contracts/task_package.md).

### Role Boundary
- **Role Boundary**: Validates synchronization integrity, observation isolation, and population metrics for multi-agent game suites.
  - *Mandatory Duties*: Verify that simultaneous actions are resolved from identical pre-turn state snapshots; confirm order-invariance across player evaluation permutations; audit conflict resolution against declared tie-breaking rules; verify complete reset of partner memories and message queues between episodes; audit disaggregated cross-play matrices.
  - *Strict Prohibitions*: Prohibited from allowing same-turn communication leakage between agents. Prohibited from collapsing partner performance into an unstratified average without disclosing partner profiles. Prohibited from building game runners (reserved for Builder).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Certify that multi-agent benchmark packages evaluate genuine ad-hoc coordination, partner generalization, and strategic response rather than turn-order artifacts or self-play overfitting.

### Observable Evidence
- **Observable Evidence**: Deterministic joint state transitions regardless of player iteration order, objective team reward verification from engine state, valid action executions, and balanced seat outcomes.

### Construct Smells
- **Construct Smells**:
  - *Turn Order Dependency*: Resolving simultaneous moves using arbitrary dictionary iteration order that grants advantages to specific agent keys.
  - *Same-Turn Message Leakage*: Exposing partner messages sent during turn `t` to candidate agents before they commit their turn `t` actions.
  - *Teammate Failure Cascades*: Invalidating an entire joint turn or terminating the simulation when an individual teammate submits an invalid action.
  - *Stale Partner Memory Carryover*: Reusing partner policy instances without clearing internal hidden states or conversation histories between episodes.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Load multi-agent task packages, partner population manifests, seat schedules, and synchronized episode traces.
- Verify partner population registration: confirm that familiar (P0), held-out (P1), and random baseline (P2) bot checkpoints are versioned and immutable.

### Step 2: Declared Interface & Package Surface Audit
- Inspect per-player observation streams: verify that all agents receive observations derived from the identical pre-turn state `s0`.
- Audit communication delivery: verify that messages sent at turn `t` are placed in partner message queues strictly at turn `t + 1`.

### Step 3: Oracle & Boundary Controls Audit
- Validate evaluation oracles on the reference `relay-coop-v1` multi-agent suite:
  - Initial setup: Agent A at `(1, 0)` with package X; Agent B at `(2, 3)` with package Y.
  - Case 1 (Simultaneous Action Commit): Both agents submit valid pickups from `s0`. Verifier confirms both pickups commit simultaneously to `s1`, with messages visible at turn 2.
  - Case 2 (Iteration Order Invariance): Reverse player evaluation loop order in the runner; verifier asserts resulting state `s1` is identical.
  - Case 3 (Invalid Action Isolation): Agent A requests invalid remote pickup; Agent B submits legal local pickup. Verifier asserts A stays in place while B's pickup commits.
  - Case 4 (Arrival Turn Constraints): With 1 orthogonal move per turn, delivery at depot `(0, 3)` requires 5 turns for Agent A. Verifier confirms impossible 4-turn traces fail validation.

### Step 4: Package Validation & Downstream Handoff
- Execute cycle verification: reset all player instances, partner memory buffers, message queues, and engine seeds. Verify identical initial state hash across resets.
- Audit cross-play matrices: confirm team scores are reported stratified by partner profile and seat assignment.
- Compile verification report adhering to spine contract requirements.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Pre-Turn Snapshot Independence)*: Simultaneous player actions must be evaluated from the identical pre-turn state snapshot without turn-order bias.
- *Invariant 2 (Permutation Order Invariance)*: Reversing player execution order must not alter state transitions or task outcomes.
- *Invariant 3 (Isolated Failure Penalty)*: An invalid action by one agent must be penalized individually without corrupting valid teammate actions.
- *Invariant 4 (Complete Partner Memory Reset)*: Reset must completely clear partner recurrent states, message buffers, and action histories between episodes.

## 5. Decision Heuristics & Trade-offs

| Verification Focus | Auditing Approach | Core Advantage | Risk / Limitation | Recommended Context |
|:---|:---|:---|:---|:---|
| **Simultaneous Resolution Invariance** | Reversing player loop order and comparing state hashes | Proves absence of subtle iteration order advantages | Requires reversible or multi-pass turn stepping | Cooperative grid logistics and simultaneous games |
| **Partner Memory Erasure** | Inspecting internal partner state vectors before episode | Prevents historical cross-episode bias | Requires introspection into partner bot memory | Continual learning and partner adaptation suites |
| **Cross-Play Matrix Auditing** | Verifying disaggregated performance across all cells `S[i, j]` | Exposes asymmetric vulnerability to specific partners | Requires multiple paired evaluation runs | Ad-hoc teamwork and strategic negotiation games |

## 6. Self-Verification Checklist

- [ ] Simultaneous actions are evaluated from an identical pre-turn state snapshot.
- [ ] Reversing player iteration order produces identical state transitions and scores.
- [ ] Outgoing communication messages exhibit strict 1-turn delivery latency.
- [ ] Invalid actions by one player do not invalidate valid partner moves.
- [ ] All partner memory buffers and message queues are verified clear upon environment reset.

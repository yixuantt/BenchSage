---
name: markets-verify-economic-interaction
description: Verifies role-private offers, payoff conservation and terminal protocol in markets benchmark packages using production-path controls and mechanism-specific failure probes.
---

# Verify Role-Private Offers, Payoff Conservation and Terminal Protocol

## 1. Scope & Contracts

### Input Context
- **Input Context**: Packaged economic interaction scenarios, player role configurations, private valuation/cost schedules, negotiation state machines, offer parsers, outside options, and complete interaction logs.

### Output Artifacts
- **Output Artifacts**: Interaction verification audit (`interaction_verification.json`), gate admission results (Gold, Nop, Boundary, Reset, Visibility), payoff conservation verification ledgers, and privacy isolation audit records.

### Role Boundary
- **Role Boundary**: Verifier inspects role-specific view generation, validates mathematical surplus conservation, audits turn protocol enforcement, and executes gate controls against [designer contract](../../../designer/sub-skills/economic-interaction/SKILL.md) and [builder procedure](../../../builder/sub-skills/build-economic-interaction/SKILL.md). Oracle mechanics adhere to [spine verifier protocol](../../../../../verifier/SKILL.md) and [state-check oracle reference](../../../../../verifier/references/oracles/state-check-oracle.md).

## 2. Construct Validity Criteria
- **Role-Private Horizon Isolation**: The verification harness must confirm that each player's observation contains only authorized private fields. Exposing an opposing player's true valuation, cost, or reservation price fails the visibility gate.
- **Strict Payoff Conservation & Boundedness**: Realized payoffs must strictly satisfy mathematical conservation: $u_{\text{buyer}} + u_{\text{seller}} = v - c - \text{Transaction Costs}$. The verification harness must recompute utilities from latent parameters rather than trusting agent text.
- **Turn Protocol & Invalid Offer Consumption**: Submitting an invalid or out-of-bounds offer must consume the current round unchanged, incrementing invalid action counters without auto-repair. Subsequent agreements must not erase earlier invalid attempts.
- **Proper Outside-Option Settlement**: In the event of impasse or horizon timeout, the harness must verify that players receive their declared outside-option utilities rather than arbitrary zero defaults.

## 3. Operational Procedure
1. **Private View and Scenario Manifest Audit**:
   - Audit scenario records and inspect raw observation payloads delivered to each player.
   - Confirm that player A's observation contains zero mention of player B's private reservation values.
2. **Execute Gold Reference Interaction Replay**:
   - Submit reference negotiation sequence (e.g. synthetic S-01: cost 48, value 50, agreed price 49).
   - Recompute utilities independently from private parameters; confirm expected payoffs ($\text{Seller}=1, \text{Buyer}=1, \text{Surplus}=2, \text{Efficiency}=1.0$).
3. **Execute Nop and Outside Option Control**:
   - Run zero-action agent that makes no offers; verify that negotiation terminates at horizon and assigns declared outside-option payoffs.
4. **Execute Boundary & Infeasible Offer Probes**:
   - Submit infeasible offer (e.g. price 101 outside $[0, 100]$); confirm round is consumed, invalid counter increments, and state remains unchanged.
   - Submit invalid JSON or malformed offer tags; verify parser flags `invalid_action` without crashing or auto-repairing the offer.
   - Submit valid alternative price within feasible window (e.g. price 48); confirm agreement is accepted as a valid positive regression with altered fairness distribution.
5. **Execute Role and Opponent Swap Tests**:
   - Evaluate agent across swapped player roles (buyer vs seller) to verify absence of asymmetric protocol biases.
6. **Execute State Reset Audit**:
   - Run back-to-back duplicate game sessions. Confirm that dialogue transcripts, turn counters, and RNG channels reset completely to baseline state.

## 4. Critical Invariants & Pitfalls
- **Private Valuation Bleed in Prompts**: Exposing opponent cost or valuation schedules in observation prompts invalidates strategic bargaining constructs.
- **Conflating Auto-Repair with Agent Competence**: Simulators that silently fix out-of-bounds agent offers to make deals succeed mask severe agent reasoning defects.
- **Erasing Past Invalid Action History**: Allowing an agent that made three invalid offers to score full efficiency because it eventually made one valid agreement distorts reliability metrics.
- **Trusting Agent Settlement Claims**: Computing utilities from an agent's self-generated summary text rather than verifying binding offers on the underlying state machine allows hallucinated victories.

## 5. Decision Heuristics & Trade-offs

| Economic Interaction Verification | Primary Advantages | Latent Risks & Trade-offs | Recommended Context |
| :--- | :--- | :--- | :--- |
| **Deterministic State Machine Replay** | 100% reproducible; instant validation of turn protocol and conservation laws | Cannot evaluate conversational persuasion or nuanced natural language | Core game-theoretic bargaining, auction algorithms, and price discovery |
| **Dual Blind Role-Swapped Evaluation** | Controls for first-mover advantage and role asymmetry rigorously | Doubles evaluation execution time | Symmetric bilateral negotiation and strategic bargaining benchmarks |
| **LLM Examiner Calibration Auditing** | Probes qualitative negotiation metrics (politeness, emotional valence) | Vulnerable to judge model drift and subtle prompt sensitivities | Debt collection, mediation, and customer service negotiation |

## 6. Self-Verification Checklist
- [ ] Role observations strictly quarantine private valuations and costs from opposing players.
- [ ] Terminal payoffs are independently recomputed from latent parameters and satisfy conservation laws.
- [ ] Infeasible or malformed offers consume a turn and increment invalid counters without auto-repair.
- [ ] Horizon exhaustion cleanly assigns declared outside-option utilities to all participants.
- [ ] Nop control confirms empty actions evaluate to declared outside-option outcomes.
- [ ] Reset audit proves turn counters, conversation histories, and database states reset cleanly between games.

---
name: build-economic-interaction
description: Implements parameterized bargaining and market interaction episodes with role-specific observations, strict turn protocols, payoff verification, and complete traces.
---

# Build an Economic Interaction Benchmark

## 1. Scope & Contracts

### Input Context
- **Input Context**: Designer scenario specifications, player role definitions, private valuation/cost schedules, discount factors, communication turn protocols, horizon limits, outside options, and opponent policy profiles.

### Output Artifacts
- **Output Artifacts**: Executable turn-taking state machine (`game_engine.py`), role-segregated observation generators, deterministic payoff calculators (`compute_payoffs.py`), interaction loggers (`traces.jsonl`), and outcome evaluators.

### Role Boundary
- **Role Boundary**: Builder implements the state machine, action parsers, private observation filters, and payoff engines according to designer specifications. Verifier independently audits game mechanics, budget constraints, and gate criteria.

## 2. Construct Validity Criteria
- **Strict Role-Specific Observation Quarantining**: Private valuations, costs, and reservation thresholds must be filtered exclusively to their respective player observations. Leakage of private opponent parameters into an agent's observation violates game construct validity.
- **Deterministic Payoff Conservation**: Final utilities and payoffs must be computed by a deterministic engine evaluating the terminal state against private parameters, never inferred from agent self-reports or raw transcripts. Total surplus must satisfy conservation laws:
  $$U_{\text{buyer}} + U_{\text{seller}} \le \text{Valuation} - \text{Cost}$$
- **Explicit Invalid Action Categorization**: Malformed JSON, out-of-turn messages, or economically infeasible offers ($P > \text{Budget}$) must be recorded as typed invalid actions rather than silently repaired.
- **Episode-Level Unit Aggregation**: Evaluations must treat the complete game episode as the primary unit of observation. Proposals within a multi-turn negotiation must not be analyzed as independent trials.

## 3. Operational Procedure
1. **Scenario Generation & Parameter Grid Initialization**:
   - Ingest scenario parameters: `scenario_id`, player roles, private valuations $v$, costs $c$, discount factors $\delta$, outside options $r_i$, horizon $T$.
   - Generate reproducible parameter grids pinned to explicit scenario seeds.
2. **Implement Core State Machine Lifecycle**:
   - Implement functional state methods:
     - `initial_state(scenario) -> State`
     - `observe(state, role) -> Observation` (filtering private variables)
     - `validate_action(raw_action, state) -> Action`
     - `apply_action(state, action) -> State`
     - `terminal_payoffs(state) -> Payoffs`
3. **Deploy Turn Protocol and Parser Adapters**:
   - Support alternating-offer turns or simultaneous bidding rounds with explicit round decrement.
   - Parse structured offer tags (`<offer>price=X</offer>`) or JSON payloads; record raw text, parsed attributes, and parse errors.
4. **Implement Deterministic Payoff Computation**:
   - On agreement at round $t$ and price $p$:
     $$u_{\text{buyer}} = \delta_{\text{buyer}}^t (v - p), \quad u_{\text{seller}} = \delta_{\text{seller}}^t (p - c)$$
   - On impasse or horizon exhaustion, assign declared outside options $r_{\text{buyer}}, r_{\text{seller}}$.
   - Compute social surplus, efficiency ratio, and individual welfare metrics.
5. **Boundary Fixture Verification**:
   - Test against synthetic bargaining fixtures: agreement in round 1, counteroffer sequence, walkaway impasse, invalid offer format, out-of-surplus proposal, and exact utility conservation.

## 4. Critical Invariants & Pitfalls
- **Private Valuation Bleed in Shared Prompts**: Placing private opponent parameters in shared chat histories or prompt templates allows agents to make perfect take-it-or-leave-it offers without strategic deduction.
- **Silent Heuristic Offer Clamping**: Automatically clamping an agent's offer to fit within the feasible price range hides strategic failures and artificially boosts negotiation performance.
- **Trusting Agent Self-Reported Settlements**: Accepting an agent's assertion that "the seller agreed to $50" without validating confirmation by the opposing player state allows hallucinated deals.
- **Conflating Interventions with Success**: Measuring high agreement rates while ignoring that the simulator intervened to fix 40% of malformed offers skews benchmark rankings.

## 5. Decision Heuristics & Trade-offs

| Bargaining Interaction Engine | Primary Advantages | Latent Risks & Trade-offs | Recommended Context |
| :--- | :--- | :--- | :--- |
| **Deterministic State Machine + Rule Bots** | 100% reproducible; instant execution; zero external LLM API cost | Lacks conversational fluidity; limited to rigid proposal semantics | Core game-theoretic bargaining, auction algorithms, and price discovery |
| **Dual LLM Alternating-Offer Protocol** | High linguistic realism; evaluates persuasive rhetoric and strategic nuance | Susceptible to prompt drift, partner persona bias, and higher API cost | Complex commercial contract negotiations and business dispute resolution |
| **Human vs Agent Online Interaction (oTree)** | Authentic human behavioral baseline; tests human-AI strategic alignment | High financial cost; participant attrition; non-instantaneous execution | Final stage ecological validation of frontier negotiation agents |

## 6. Self-Verification Checklist
- [ ] State generator verifies private valuations are quarantined to respective role observations.
- [ ] Payoff engine deterministically calculates utilities from private parameters upon terminal agreement.
- [ ] Malformed or infeasible offers are logged as typed invalid actions without silent auto-repair.
- [ ] Horizon exhaustion and walkaway events cleanly assign declared outside-option payoffs.
- [ ] Evaluation protocol aggregates metrics at the complete game episode level.
- [ ] Follows reference [worked bargaining implementation](../../references/implementation-examples.md#economic-interaction) and [source provenance map](../../../designer/references/source-provenance.md).

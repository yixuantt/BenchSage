---
name: economic-interaction-design
description: Designs bargaining, negotiation, persuasion, and competitive-market experiments with explicit roles, information, payoffs, game lifecycle, and opponent controls.
---

# Design an Economic Interaction Benchmark

## 1. Scope & Contracts

### Input Context
- **Input Context**: Strategic interaction hypotheses, game theoretic structures (alternating-offer bargaining, bilateral trade, multi-agent auctions, creditor-debtor debt workouts), private valuation schedules, reservation values, outside options, and opponent ecology models.

### Output Artifacts
- **Output Artifacts**: Structured game scenario definitions (`scenario_spec.json`), private player view specifications, state-transition rules, deterministic payoff calculators (`payoff_engine.py`), baseline opponent profiles, and evaluation metric scorecards.

### Role Boundary
- **Role Boundary**: Designer defines the game rules, role asymmetry, private information horizons, utility functions, and opponent cohorts. Builder implements the state machine, dialogue protocol, and score aggregator; verifier audits game invariants and admission gates.

## 2. Construct Validity Criteria
- **Rigorous Private Information Asymmetry**: Private valuations, production costs, and discount factors must be quarantined to each participant's observation. Leaking an opponent's true reservation price to the agent destroys the strategic negotiation construct.
- **Feasible Surplus Realization Constraints**: Transactions must obey budget and feasibility limits. An agreement where price falls outside the buyer-seller surplus window ($P < \text{Cost}$ or $P > \text{Valuation}$) violates individual rationality and must be rejected.
- **Explicit Opponent Ecology Calibration**: Performance must be evaluated against a frozen, explicit cohort of opponents (e.g. game-theoretic equilibrium, tit-for-tat, behavioral heuristics). Comparing scores across unstandardized LLM opponents is invalid.
- **Multidimensional Outcome Reporting**: Evaluations must decouple deal agreement rate, round duration, individual realized utility, social efficiency ($\text{Realized Surplus} / \text{Maximum Feasible Surplus}$), and fairness metrics.

## 3. Operational Procedure
1. **Game Mechanism and Payoff Formulation**:
   - Define player roles (proposer, acceptor, buyer, seller, mediator).
   - Formulate private valuations $v_i$, costs $c_i$, discount factors $\delta_i$, and reservation outside options $r_i$.
   - Specify utility functions $u_{\text{buyer}} = v - p$, $u_{\text{seller}} = p - c$, with discount penalties per round $t$: $U_i(t) = \delta_i^t u_i$.
2. **Turn State Machine and Communication Protocol**:
   - Establish turn order: alternating offers, simultaneous bids, or free-form natural language negotiation with formal offer tags (`<offer>price=X</offer>`).
   - Define termination conditions: explicit acceptance, impasse/walkaway, or timeout at round cap $T$.
3. **Calibrate Opponent Ecologies and Baselines**:
   - Deploy standard baseline strategies: split-the-surplus, concession-curve bot, hardball refusal bot, and random feasible proposer.
   - For symmetric evaluation, execute role-swapped matches across identical valuation seeds.
4. **Enforce Feasibility and Repair Logging**:
   - Implement strict validator for proposed transactions: check budget sufficiency and surplus feasibility.
   - If a harness implements heuristic repair on malformed offers, log every repair event as a format intervention penalty.
5. **Stratify Difficulty and Scenario Scaffolding**:
   - Stratify difficulty by surplus tightness ($v - c$), information asymmetry degree, and opponent stubbornness.
   - Assemble paired test sets to evaluate out-of-distribution concession behavior.

## 4. Critical Invariants & Pitfalls
- **Private Valuation Leakage**: Printing opponent reservation prices in system prompts or shared tool history turns strategic negotiation into a trivial arithmetic split.
- **Silent Deal Repair Conflation**: Automatically fixing out-of-bounds agent offers obscures strategic incompetence and inflates negotiation success rates.
- **Opponent Variance Attribution**: Attributing a high score to an agent when it played against a compliant, hyper-concessionary opponent invalidates benchmark ranking.
- **Ignoring Opportunity Cost / Outside Options**: Failing to penalize deals made below a player's outside reservation option rewards irrational agreements.

## 5. Decision Heuristics & Trade-offs

| Economic Interaction Framework | Primary Advantages | Latent Risks & Trade-offs | Recommended Context |
| :--- | :--- | :--- | :--- |
| **Alternating-Offer Structured Game** | Mathematically rigorous equilibrium; unambiguous offer states; exact Pareto efficiency | Lacks natural language persuasion, rhetorical nuance, or bluffing | Core strategic reasoning and game-theoretic concession benchmarks |
| **Natural Language Negotiation with Formal Offer Tags** | High realism; evaluates persuasive rhetoric and conversational discovery | Requires dual parsing for conversational tone and binding offer values | Bilateral commercial negotiation, supplier contracts, and consumer bargaining |
| **Multi-Agent Marketplace Ecology** | Models emergent market price discovery and competitive pricing dynamics | High variance; emergent collusion or chaos difficult to calibrate | Continuous double auctions, merchant competition, and platform economics |

## 6. Self-Verification Checklist
- [ ] Private valuation schedules and reservation prices are strictly hidden from opposing players.
- [ ] Turn-taking state machine enforces maximum rounds, timeout breakdowns, and outside options.
- [ ] Deterministic payoff engine calculates individual utility, Pareto efficiency, and equity metrics.
- [ ] Opponent ecologies include standardized rule-based baselines alongside LLM counterparts.
- [ ] Evaluation protocol incorporates role-swapped matches to control for first-mover advantage.
- [ ] References [worked bilateral bargaining design](../../references/worked-designs.md#economic-interaction) and [source provenance map](../../references/source-provenance.md).

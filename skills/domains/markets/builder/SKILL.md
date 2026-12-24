---
name: market-and-business-benchmark-builder
description: Implements paired market, economic interaction, enterprise operation, population simulation, and finance work-product specifications as auditable benchmark artifacts.
---

# Build Markets Benchmarks

- **Additional references**: [source-specific-patterns](references/source-specific-patterns.md), [implementation-examples](references/implementation-examples.md).
- **Scripts**: [mini_examples.py](scripts/mini_examples.py).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Designer market specifications, financial time-series datasets, limit order book event logs, economic game rules, enterprise database schemas, population network configurations, and evaluation formulas.

### Output Artifacts
- **Output Artifacts**: Executable market simulation harnesses, order matching engines, multi-turn bargaining state machines, persistent enterprise database environments, and automated metric evaluators (`score_markets.py`).

### Role Boundary
- **Role Boundary**: Builder constructs the simulation runtimes, order matching engines, double-entry ledger wrappers, game state machines, and scoring routines. Designer provides conceptual models; verifier validates gate controls.

## 2. Construct Validity Criteria
- **Microstructure Friction and Execution Realism**: Environments must model authentic market frictions: order book queues, volume-weighted slippage, bid-ask spread costs, and transaction fees. Linear pricing models with zero execution risk fail construct validity.
- **Strict Conservation & Accounting Invariants**: All asset exchanges, cash movements, and enterprise operations must enforce mathematical conservation ($\sum \Delta \text{Wealth} = \text{P\&L} - \text{Fees}$). Phantom cash generation or unbacked asset creation is prohibited.
- **Point-in-Time Temporal Hermeticity**: Market observation feeds must strictly hide post-cutoff pricing and news data during backtest evaluation intervals.
- **Deterministic Randomness & Seed Pinning**: All stochastic components (noise trader orders, shock arrivals, customer arrival queues) must be strictly pinned to reproducible seeds.

## 3. Operational Procedure
1. **Sub-Skill Workflow Routing**:
   - Align designer plan to the appropriate builder sub-skill implementation:
     | Domain Workflow | Builder Sub-Skill | Implementation Example |
     | :--- | :--- | :--- |
     | Timestamped forecast, replay, trading, clearing | [Build sequential market outcomes](sub-skills/build-sequential-market-outcomes/SKILL.md) | [forecast fixture](references/implementation-examples.md#sequential-market-outcomes) |
     | Bilateral offers, bargaining, strategic interaction | [Build economic interaction](sub-skills/build-economic-interaction/SKILL.md) | [bargaining trace](references/implementation-examples.md#economic-interaction) |
     | Stateful ERP/shop/workflow tools and hidden state | [Build persistent enterprise operations](sub-skills/build-persistent-enterprise-operations/SKILL.md) | [shop episode](references/implementation-examples.md#persistent-enterprise-operations) |
     | Seeded population/intervention trials | [Build population simulation](sub-skills/build-population-simulation/SKILL.md) | [paired rumor trials](references/implementation-examples.md#population-simulation) |
     | Fixed finance QA, filing tools, spreadsheet tasks | [Build finance work products](sub-skills/build-finance-work-products/SKILL.md) | [filing calculation](references/implementation-examples.md#finance-work-products) |
2. **Build Market Matching & State Engines**:
   - Implement continuous double auction matching engine enforcing price-time priority.
   - For enterprise operations, provision isolated SQLite database sandboxes enforcing foreign keys and double-entry accounting.
3. **Assemble Task and Protected State Records**:
   - Construct schema-compliant task records containing point-in-time observations and allowed action interfaces.
   - Quarantining private ground truth (future prices, opponent reservation values, hidden fraud labels) in protected stores.
4. **Implement Execution Interfaces and Budgets**:
   - Expose explicit tool wrappers (`place_limit_order`, `submit_bid`, `query_ledger`, `issue_po`).
   - Enforce hard external bounds on maximum actions, capital budgets, and execution latency.
5. **Construct Scoring Engines**:
   - Compute domain-specific outcome metrics: Sharpe ratio, maximum drawdown, realized surplus, inventory turnover, and Brier score.
   - Ensure scoring scripts handle empty submissions, margin breaches, and syntax errors deterministically.
6. **Boundary Fixture Verification**:
   - Test against synthetic boundary fixtures: zero-action trader, insolvent leverage order, out-of-surplus negotiation bid, and malformed database query.

## 4. Critical Invariants & Pitfalls
- **Frictionless Clearing Fallacy**: Assuming infinite liquidity at mid-price without order book slippage, execution delays, or transaction costs completely misrepresents trading agent performance.
- **Future Pricing Leakage**: Exposing post-decision market quotes or future corporate earnings releases allows models to achieve unrealistic trading returns.
- **Uncontrolled Randomness**: Failing to pin seeds for noise traders or stochastic customer demand makes benchmark scores unrepeatable across runs.
- **Unchecked Balance Sheet Inconsistency**: Permitting an agent to trade with negative cash balances without margin interest or liquidation penalties violates financial reality.

## 5. Decision Heuristics & Trade-offs

| Implementation Strategy | How It Materializes the Task | Key Strengths | Limitations & Risks | Recommended Context |
| :--- | :--- | :--- | :--- | :--- |
| **Event-Driven Matching Engine (in-process)** | Implement price-time-priority LOB matching as a deterministic library inside the grading container | Microsecond-order fills, exact replay, cheap reset via state snapshots | Must emulate queue position and partial fills carefully or slippage realism is lost | Algorithmic execution and market-making tasks with tight budgets |
| **Recorded Order-Book Replay** | Ship a pinned tick/event log and grade candidate actions against a replayed book | Fully deterministic, no calibration drift, small artifact footprint | No endogenous reaction of the book to candidate orders (no market impact) | Backtesting and policy-evaluation tasks on historical regimes |
| **Procedural Market Generator (seeded)** | Synthesize quotes, arrivals, and noise traders from pinned seeds at build time | Infinite paired trials; controllable liquidity/volatility regimes | Calibration burden; emergent equilibria may differ from real markets | Population simulation and stress-regime studies |
| **SQLite Ledger Sandbox** | Provision per-task SQLite with double-entry triggers and foreign keys | Auditable conservation, exact state hashing for reset gates | Static periodic model; no sub-second microstructure semantics | ERP operations, filings, and financial work-product tasks |

## 6. Self-Verification Checklist
- [ ] Builder implementation adheres to declared design workflow and sub-skill specifications.
- [ ] Market environment incorporates authentic microstructure frictions (order book queue, slippage, fees).
- [ ] Financial balance sheet conservation is mathematically verified across all state transitions.
- [ ] Observations strictly respect point-in-time temporal boundaries without future lookahead.
- [ ] Stochastic generators and simulation environments are pinned to reproducible random seeds.
- [ ] Reference implementation fixtures pass offline tests across all boundary edge cases.

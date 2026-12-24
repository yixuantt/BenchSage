---
name: market-and-business-benchmark-designer
description: Selects and specifies measurable benchmarks for market decisions, economic interaction, persistent business operations, finance work, and population-level simulations.
---

# Market and Business Benchmark Design

- **Additional references**: [worked-designs](references/worked-designs.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Financial research hypotheses, market microstructure models, economic game specifications, enterprise ERP environments, multi-agent population dynamics, temporal financial time-series, and business reporting contracts.

### Output Artifacts
- **Output Artifacts**: Structured benchmark design blueprint (`design_plan.json`), market simulation environment configurations, game-theoretic payoff matrices, enterprise state transition rules, baseline policies, and builder handoff specifications.

### Role Boundary
- **Role Boundary**: Designer defines the market mechanisms, payoff structures, construct validity criteria, and evaluation rules. Builder implements the simulation engines, order books, and evaluators; verifier validates execution gates.

## 2. Construct Validity Criteria
- **Dynamic Market Microstructure Realism**: Market benchmarks must incorporate authentic friction: continuous double auction limit order books, slippage, bid-ask spread liquidity, inventory holding risk, transaction fees, and market impact. Frictionless clearing with zero inventory risk fails construct validity.
- **Strict Conservation & Settlement Invariants**: Environments must enforce budget constraints, double-entry balance sheet conservation, order queue price-time priority, and margin settlement invariants. Cash or asset creation out of thin air is prohibited.
- **Explicit Information Horizon Isolation**: Decision-time information must be strictly separated from future realization data. Truncating chronological history or allowing lookahead into post-decision prices destroys benchmark validity.
- **Independent Statistical Trial Units**: Correlated sequential steps within a single trading trajectory or multi-turn game must not be treated as independent statistical trials. Episode-level aggregation must be enforced.

## 3. Operational Procedure
1. **Identify Market Construct and Select Domain Method**:
   - Align target research question to the corresponding design sub-skill:
     | Research Construct | Design Sub-Skill | Primary Evaluation Unit |
     | :--- | :--- | :--- |
     | Time-series forecasting, trading, market clearing | [Sequential market outcomes](sub-skills/sequential-market-outcomes/SKILL.md) | Timestamped trade episode, portfolio Sharpe/drawdown, clearing price |
     | Bargaining, bilateral negotiation, strategic games | [Economic interaction](sub-skills/economic-interaction/SKILL.md) | Complete multi-agent game, realized utility, Pareto efficiency |
     | ERP operations, supply chain, store management | [Persistent enterprise operations](sub-skills/persistent-enterprise-operations/SKILL.md) | Seeded firm episode, inventory turnover, quarterly ledger state |
     | Population dynamics, network contagion, consumer choice | [Population simulation](sub-skills/population-simulation/SKILL.md) | Seeded multi-agent trial, distribution shift, treatment contrast |
     | Financial document analysis, spreadsheets, SEC filings | [Finance work products](sub-skills/finance-work-products/SKILL.md) | Financial question, balance sheet audit, numerical spreadsheet model |
   - Review source patterns in [source provenance](references/source-provenance.md).
2. **Define State Space, Action Space, and Microstructure**:
   - Specify visible observation fields, quote arrival timestamps, order book depth, and private balance state.
   - Enforce discrete action schemas (e.g. limit order, cancel order, market order, negotiate bid) with explicit boundary validation.
3. **Formulate Conservation Laws & Clearing Mechanics**:
   - Define exact matching engine algorithms (price-time priority, pro-rata, discrete batch clearing).
   - Enforce balance sheet conservation: $\Delta \text{Cash} + \Delta (\text{Asset} \times \text{Price}) - \text{Fees} = 0$.
4. **Establish Difficulty Stratification and Opponent Ecologies**:
   - Vary liquidity density, volatility regimes, information asymmetry, and strategic opponent types (e.g. zero-intelligence traders, trend-followers, equilibrium players).
   - Isolate test splits across time periods or market regimes to test out-of-distribution generalization.
5. **Construct Verification Oracle and Baseline Protocols**:
   - Establish passive benchmarks (buy-and-hold, random trader, fixed rule baseline).
   - Formulate deterministic grading oracles for financial metrics (Sharpe ratio, max drawdown, inventory stockout rate, net profit).

## 4. Critical Invariants & Pitfalls
- **Lookahead Bias and Temporal Leakage**: Exposing post-decision market quotes or future corporate earnings releases allows models to achieve unrealistic trading returns.
- **Frictionless Market Fallacy**: Assuming infinite liquidity at mid-price without order book slippage, execution delays, or transaction costs completely misrepresents trading agent performance.
- **Unbounded Balance Sheet Violations**: Failing to enforce cash constraints or margin requirements permits insolvent agents to execute arbitrary leverage.
- **Conflating In-Episode Steps with Independent Samples**: Calculating sample sizes from individual minute-by-minute order actions in a single trading session inflates statistical confidence.

## 5. Decision Heuristics & Trade-offs

| Market Simulation Paradigm | Primary Advantages | Latent Risks & Trade-offs | Recommended Context |
| :--- | :--- | :--- | :--- |
| **Limit Order Book (LOB) Matching Simulator** | High-frequency microstructure fidelity; realistic slippage, queue priority, and execution latency | Computationally demanding; sensitive to tick-level order flow assumptions | Algorithmic execution, market making, and quantitative trading benchmarks |
| **Discrete-Event Market Economy Simulation** | Captures multi-agent supply-demand interaction, bargaining dynamics, and macro equilibria | High variance from multi-agent emergent behavior; difficult equilibrium calibration | Multi-agent economic games, supply-chain negotiation, and policy simulations |
| **Corporate Financial Statement / Balance Sheet Ledger Model** | Auditable accounting ground truth; double-entry mathematical conservation; stable historical data | Static periodic discrete reporting; does not model sub-second market microstructure | Equity research, SEC 10-K audit, financial statement analysis, and ERP operations |

## 6. Self-Verification Checklist
- [ ] Market environment incorporates authentic microstructure frictions (order book queue, slippage, holding fees).
- [ ] Balance sheet and cash conservation laws are strictly enforced across all market transitions.
- [ ] Temporal information boundaries prevent any leakage of future post-decision market data.
- [ ] Evaluation units treat full trading/operational episodes as the primary statistical unit.
- [ ] Standard baseline policies (passive buy-and-hold, zero-intelligence trader) are explicitly specified.
- [ ] Sub-skill routing accurately directs design constructs to their corresponding specialized implementations.

---
name: sequential-market-outcome-design
description: Designs replay, forecast, live-trading, and market-clearing benchmarks with explicit time, information, action, settlement, and comparison contracts.
---

# Design a Sequential Market Outcome Benchmark

## 1. Scope & Contracts

### Input Context
- **Input Context**: Financial time-series data (tick quotes, order book depth, OHLCV bars, macroeconomic releases), point-in-time publication records, trading universe definitions, fee schedules, borrowing/margin rules, and settlement criteria.

### Output Artifacts
- **Output Artifacts**: Sequential market task definitions (`market_task.json`), chronologically partitioned test sets, point-in-time observation schemas, deterministic execution/clearing engines (`clearing_kernel.py`), and multi-metric performance scorecards.

### Role Boundary
- **Role Boundary**: Designer defines the chronological horizon, observation allowlists, action representation, transaction fee models, and settlement oracles. Builder implements the historical replay harness, order matcher, and metric evaluators; verifier validates gate controls.

## 2. Construct Validity Criteria
- **Point-in-Time Information Hermeticity**: Observations available at decision timestamp $T$ must contain only data verifiably published prior to $T$. Point-in-time fundamental databases must be used; retrospective revisions or survivor-biased universe selections fail construct validity.
- **Frictional Execution Realism**: Simulated trading must incorporate realistic market microstructure: bid-ask spread crossing costs, volume-dependent market impact/slippage, exchange transaction fees, and overnight borrow costs.
- **Strict Conservation & Solvency Enforcement**: Portfolios must enforce self-financing constraints ($\text{Cash}_{t+1} + \text{Holdings}_{t+1} = \text{Cash}_t + \text{Holdings}_t + \text{P\&L} - \text{Costs}$). Leverage limits and margin calls must be strictly enforced.
- **Statistical Independence of Episode Units**: Multi-day or multi-step trading sessions must be evaluated as single contiguous trajectory episodes. Inflating degrees of freedom by treating intra-episode timesteps as independent samples is prohibited.

## 3. Operational Procedure
1. **Define Task Mechanism & Action Schema**:
   - Align action representation to research objective:
     - *Forecasting*: Calibrated probability distributions over binary/multiclass outcomes or numeric interval bounds.
     - *Portfolio Allocation*: Target asset weight vectors $\mathbf{w} \in \mathbb{R}^N$ with $\sum |w_i| \le \text{Max Leverage}$.
     - *Order Execution*: Discrete limit or market orders specifying price, quantity, direction, and time-in-force.
2. **Freeze the Decision Clock & Information Horizon**:
   - Establish explicit timeline per decision step: `observed_through`, `issued_at`, `execution_at`, and `settled_at`.
   - Ensure latency between decision generation and simulated order execution is enforced.
3. **Calibrate Microstructure and Frictions**:
   - Implement realistic slippage model:
     $$\text{Fill Price} = P_{\text{mid}} \pm \frac{\text{Spread}}{2} \pm \gamma \cdot \left(\frac{\text{Order Size}}{\text{Average Volume}}\right)^{\alpha}$$
   - Deduct transaction fees (e.g. 5 bps) and borrowing costs for short positions.
4. **Implement Deterministic Clearing and Settlement**:
   - For order books, match trades against historical limit order book snapshots using price-time priority.
   - For forecasts, score predictions using proper scoring rules (Brier score, log loss, Winkler interval score).
5. **Compute Risk-Adjusted and Econometric Metrics**:
   - Decouple gross return, net return (after costs), annualized Sharpe ratio, Maximum Drawdown (MDD), turnover, and market-neutral alpha.
   - Compare performance against standard passive benchmarks (buy-and-hold, equal-weight index, market consensus).

## 4. Critical Invariants & Pitfalls
- **Lookahead Bias in Data Feeds**: Exposing closing prices or subsequent corporate earnings announcements before the trading execution timestamp destroys benchmark validity.
- **Frictionless Mid-Price Fill Fantasy**: Assuming that large limit or market orders execute instantly at zero cost with zero market impact grossly overstates trading profitability.
- **Survivorship Bias in Asset Universes**: Selecting backtest assets using modern index constituents ignores companies that were delisted, acquired, or went bankrupt during the backtest period.
- **Silent Clamping of Infeasible Actions**: Automatically normalizing out-of-bounds weight vectors or financing orders without cash hides risk management failures.

## 5. Decision Heuristics & Trade-offs

| Market Execution Paradigm | Primary Advantages | Latent Risks & Trade-offs | Recommended Context |
| :--- | :--- | :--- | :--- |
| **Historical LOB Replay Simulator** | Exact historical price paths and liquidity; fully reproducible | Cannot simulate market impact of large agent orders on price trajectories | Quantitative execution strategies and market-making benchmarks |
| **Endogenous Synthetic Market Game** | Real-time market impact and feedback; agent orders dynamically move prices | Synthetic market dynamics can diverge from authentic macroeconomic reality | Multi-agent trading arenas and strategic manipulation benchmarks |
| **Paper-Trading Forward Walk** | Evaluates real-time live market conditions without capital risk | Non-reproducible over time; forward test results cannot be replayed identically | Staging validation of production algorithmic trading agents |

## 6. Self-Verification Checklist
- [ ] Data feed strictly enforces point-in-time publication cutoffs without lookahead bias.
- [ ] Execution simulator models bid-ask spread, transaction fees, and market impact slippage.
- [ ] Portfolio transitions strictly satisfy double-entry cash conservation and leverage limits.
- [ ] Primary evaluation treats contiguous trading episodes as the primary statistical unit.
- [ ] Forecast tasks are evaluated using proper scoring rules (Brier score or log loss).
- [ ] References [worked forecast design](../../references/worked-designs.md#sequential-market-outcomes) and [source provenance map](../../references/source-provenance.md).

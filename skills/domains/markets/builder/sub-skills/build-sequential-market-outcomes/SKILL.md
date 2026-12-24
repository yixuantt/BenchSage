---
name: build-sequential-market-outcomes
description: Builds event forecasts, time-causal market replays, prospective trading comparisons, and clearing environments with auditable timing and settlement.
---

# Build a Sequential Market Benchmark

## 1. Scope & Contracts

### Input Context
- **Input Context**: Designer specifications for market sequences, time-series quote feeds, limit order book event streams, macroeconomic event calendars, trading universe rosters, fee schedules, and settlement outcome ground truth.

### Output Artifacts
- **Output Artifacts**: Time-causal observation generators (`market_feed.py`), order action parsers, execution matching engines, portfolio accounting ledgers (`portfolio_ledger.jsonl`), and metric scorecards (`score_sequential.py`).

### Role Boundary
- **Role Boundary**: Builder constructs chronological data loaders, order execution simulators, settlement kernels, and risk-adjusted evaluators according to designer specifications. Verifier independently audits temporal hermeticity, cash conservation, and admission gates.

## 2. Construct Validity Criteria
- **Strict Time-Causal Observation Hermeticity**: At any simulated timestamp $T$, the observation feed must include only data published before $T$ ($\max(\text{Available At}) \le T$). Post-cutoff prices, earnings releases, or revised restatements must be strictly unreachable.
- **Frictional Microstructure Realism**: Execution simulators must enforce realistic market frictions: bid-ask spread crossing, slippage curves based on order size vs market volume, exchange transaction fees, and borrow financing costs.
- **Strict Conservation & Self-Financing Invariants**: Portfolio value transitions must obey double-entry conservation laws ($\Delta \text{Wealth} = \text{Trading P\&L} - \text{Transaction Fees} - \text{Borrow Costs}$). Cash balances cannot become arbitrarily negative without margin enforcement.
- **Proper Scoring Rules for Forecasts**: Probability forecast outputs must be evaluated using strictly proper scoring rules (Brier score, log loss, spherical scoring) to ensure honest probabilistic calibration.

## 3. Operational Procedure
1. **Acquire & Normalize Chronological Market Data**:
   - Ingest historical tick or OHLCV bars, validating timestamp consistency and timezone normalization to UTC.
   - For event forecasting, structure records with explicit `cutoff`, `resolution_source`, and verified `outcome`.
2. **Build Time-Causal Observation Constructor**:
   - Filter records dynamically: assert $\max(\text{available\_at}) \le \text{cutoff}$.
   - Exclude outcome labels, future prices, and closing statistics from candidate observations.
3. **Deploy Action Parsers and Execution Simulators**:
   - Implement action parsers for target formats: probability vectors, target portfolio weights $\mathbf{w}$, or discrete limit orders.
   - Validate probability distributions sum to $1.0 \pm \epsilon$; reject non-finite or negative values without silent auto-normalization.
   - Simulate execution against historical LOB or bar data, deducting spread, slippage, and fees.
4. **Implement Deterministic Portfolio Ledger**:
   - Track portfolio NAV step-by-step:
     $$\text{NAV}_{t} = \text{Cash}_{t} + \sum_{i=1}^N \text{Positions}_{i,t} \times P_{i,t}$$
   - Record fill timestamps, executed quantities, slippage costs, and transaction fees in an immutable ledger.
5. **Compute Risk-Adjusted Outcomes and Proper Scores**:
   - For forecasting: calculate Brier score $\text{BS} = \frac{1}{N} \sum (p_i - y_i)^2$, log loss, and expected calibration error.
   - For portfolios: calculate annualized return, annualized volatility, Sharpe ratio, Maximum Drawdown (MDD), and turnover.
6. **Boundary Fixture Verification**:
   - Validate against offline fixtures: valid trade execution, post-cutoff information leakage rejection, unrenormalized probability handling, and exact cash balance conservation.

## 4. Critical Invariants & Pitfalls
- **Post-Cutoff Data Bleed**: Exposing closing prices or subsequent corporate announcements before the trade execution timestamp produces artificially inflated trading returns.
- **Frictionless Zero-Cost Execution**: Simulating orders that fill instantly at mid-price without fees or slippage rewards high-turnover strategies that are completely unviable in real markets.
- **Survivorship Bias in Asset Selection**: Building a backtest universe consisting only of companies currently listed today ignores companies that failed or went bankrupt during the backtest window.
- **Silent Auto-Renormalization of Probabilities**: Automatically renormalizing candidate predictions summing to 0.7 or 1.5 hides model probability calibration defects.

## 5. Decision Heuristics & Trade-offs

| Market Execution Engine | Primary Advantages | Latent Risks & Trade-offs | Recommended Context |
| :--- | :--- | :--- | :--- |
| **Historical Replay + Slippage Model** | 100% deterministic; reproducible backtesting; zero live market risk | Cannot model price impact of large agent orders altering historical paths | Quantitative trading strategies, risk management, and factor allocation |
| **Simulated Continuous Double Auction (CDA)** | Models dynamic order book queues, cancellations, and order-flow feedback | Requires calibrating synthetic background order flow and agent ecologies | High-frequency market-making, algorithmic execution, and auction design |
| **Prospective Forward Walk (Paper Trading)** | Captures authentic real-time live data feeds, latency, and exchange quirks | Non-reproducible over time; forward test results cannot be replayed identically | Final qualification of live autonomous execution agents |

## 6. Self-Verification Checklist
- [ ] Observation constructor verifies $\max(\text{available\_at}) \le \text{cutoff}$ at every step.
- [ ] Execution simulator applies bid-ask spreads, transaction fees, and volume-weighted slippage.
- [ ] Portfolio transitions strictly satisfy double-entry accounting conservation laws.
- [ ] Probability forecast outputs are evaluated using strictly proper scoring rules.
- [ ] Non-finite or unnormalized probability distributions trigger explicit format errors.
- [ ] Follows reference [forecast implementation example](../../references/implementation-examples.md#sequential-market-outcomes) and [source provenance](../../../designer/references/source-provenance.md).

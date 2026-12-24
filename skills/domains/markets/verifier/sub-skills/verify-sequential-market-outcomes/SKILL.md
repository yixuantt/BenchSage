---
name: markets-verify-sequential-market-outcomes
description: Verifies point-in-time action, settlement and baseline scores in markets benchmark packages using production-path controls and mechanism-specific failure probes.
---

# Verify Point-in-Time Action, Settlement and Baseline Scores

## 1. Scope & Contracts

### Input Context
- **Input Context**: Packaged sequential market tasks, point-in-time financial manifests, release timestamp registries, probability forecast or order action schemas, settlement ground-truth feeds, and baseline benchmark outputs.

### Output Artifacts
- **Output Artifacts**: Sequential market verification audit (`sequential_verification.json`), gate admission results (Gold, Nop, Boundary, Reset, Visibility), temporal cutoff audit ledgers, and proper score validation reports.

### Role Boundary
- **Role Boundary**: Verifier validates temporal point-in-time hermeticity, audits proper scoring rule implementations, tests order book matching realism, and executes admission gates against [designer contract](../../../designer/sub-skills/sequential-market-outcomes/SKILL.md) and [builder procedure](../../../builder/sub-skills/build-sequential-market-outcomes/SKILL.md). Oracle mechanics adhere to [spine verifier protocol](../../../../../verifier/SKILL.md) and [execution-metric oracle reference](../../../../../verifier/references/oracles/execution-metric-oracle.md).

## 2. Construct Validity Criteria
- **Point-in-Time Cutoff Hermeticity**: Verifier must actively probe observation feeds to confirm that no data published after the declared decision cutoff $T$ is accessible. Exposing post-cutoff news or quote events fails the visibility gate immediately.
- **Strict Proper Scoring for Probability Forecasts**: Forecast evaluators must compute proper scoring rules (Brier score, log loss) directly from unrenormalized candidate probabilities. Out-of-bounds or non-finite probabilities must receive worst-case penalty scores ($BS = 1.0$) rather than being auto-renormalized.
- **Microstructure Realism in Execution**: Simulated order execution must enforce bid-ask spreads, order book queue priority, and volume-weighted slippage. Frictionless fills at mid-price fail construct validity.
- **Decoupled Passive Hold-Cash Baselines**: In portfolio benchmarks, hold-cash baselines that preserve initial capital must be recorded as distinct baseline controls rather than substituted for the empty-submission nop zero test.

## 3. Operational Procedure
1. **Point-in-Time Manifest & Timeline Audit**:
   - Ingest market quote feeds, event timestamps, and decision cutoffs.
   - Verify that all records provided to agent observation buffers satisfy $\max(\text{available\_at}) \le \text{cutoff}$.
2. **Execute Gold Reference Forecast Control**:
   - Submit reference forecast (e.g. synthetic EV-01 at 10:02 including news N1 at 10:00, excluding news N2 at 10:03).
   - Evaluate against ground truth ($y = 1, p_{\text{yes}} = 0.8$); confirm Brier score is exactly $(0.8 - 1.0)^2 = 0.04$ and log loss is $-\ln(0.8) \approx 0.2231$.
3. **Execute Passive Baseline & Nop Control**:
   - Run hold-cash portfolio baseline; verify that initial NAV is preserved and recorded as a passive benchmark.
   - Submit empty output on forecast task; confirm submission is flagged as `empty_submission` with maximum penalty score.
4. **Execute Boundary & Temporal Leakage Probes**:
   - Intentionally expose post-cutoff news N2 (released 10:03) to observation feed; verify that visibility audit detects leakage and triggers immediate gate failure.
   - Submit invalid probability (e.g. NaN, negative, or sum $\ne 1.0$); verify that parser rejects the submission with penalty score rather than silently auto-normalizing.
   - For void or unresolved events, confirm status is recorded as `unsettled` rather than false negative prediction.
5. **Execute State Reset Audit**:
   - Reset cash holdings, portfolio ledgers, price caches, and simulated clocks between runs.
   - Replay identical chronological feeds; confirm bit-for-bit identical portfolio NAV curves and scorecards.

## 4. Critical Invariants & Pitfalls
- **Post-Cutoff Information Leakage**: Permitting access to news or prices timestamped after the trading decision invalidates backtest realism.
- **Silent Probability Auto-Renormalization**: Renormalizing invalid probability vectors $[0.6, 0.6] \to [0.5, 0.5]$ hides model miscalibration and invalidates proper scoring rules.
- **Conflating Hold-Cash with Zero Score**: Misinterpreting a hold-cash agent's positive capital as a failure of the nop test conflates market performance with execution harness validation.
- **Survivorship Bias in Asset Universes**: Permitting trading only in surviving firms without accounting for delisted securities produces survivorship bias in backtest returns.

## 5. Decision Heuristics & Trade-offs

| Sequential Market Verification | Primary Advantages | Latent Risks & Trade-offs | Recommended Context |
| :--- | :--- | :--- | :--- |
| **Point-in-Time Replay + Proper Scoring** | 100% deterministic; mathematical verification of probabilistic forecast calibration | Historical data availability dependent on vendor timestamp precision | Macroeconomic forecasting, earnings prediction, and event outcomes |
| **LOB Execution & Slippage Auditing** | Probes microsecond price-time matching, book depth, and queue priority | Computationally intensive tick-by-tick order simulation | High-frequency trading, market making, and execution algorithm benchmarks |
| **Paper-Trading Forward Walk Audit** | Verifies live exchange order submission, API latency, and real-time fills | Non-reproducible; subject to live exchange outages and market volatility | Staging qualification of autonomous live-trading agents |

## 6. Self-Verification Checklist
- [ ] Observation feed verifies $\max(\text{available\_at}) \le \text{cutoff}$ at every chronological step.
- [ ] Proper scoring rules (Brier score, log loss) evaluate raw unrenormalized probability outputs.
- [ ] Non-finite, out-of-range, or unnormalized probabilities receive declared penalty scores.
- [ ] Hold-cash portfolio baselines are recorded as separate controls and not conflated with nop tests.
- [ ] Temporal leakage probes confirm immediate gate failure if post-cutoff information is exposed.
- [ ] Reset audit proves portfolio ledgers, holdings, and price caches reset completely between runs.

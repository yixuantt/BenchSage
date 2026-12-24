---
name: markets-benchmark-verifier
description: Routes verification of markets benchmark packages to domain methods for production-path controls, known-wrong boundaries, reset and visibility evidence.
---

# Verify Markets Benchmark Packages

## 1. Scope & Contracts

### Input Context
- **Input Context**: Packaged markets benchmark suites from builder, historical financial quote feeds, order book replay environments, economic game state machines, persistent enterprise database images, population simulation configurations, and evaluation scorecards.

### Output Artifacts
- **Output Artifacts**: Comprehensive verification report (`verification_report.json`), gate admission decisions (Gold, Nop, Boundary, Reset, Visibility, Construct Validity), conservation invariant audit logs, and domain method routing records.

### Role Boundary
- **Role Boundary**: Verifier independently validates market mechanics, tests mathematical conservation laws, probes information visibility boundaries, and executes admission gates against [task package contract](../../../contracts/task_package.md) and [spine verifier protocol](../../../verifier/SKILL.md).

## 2. Construct Validity Criteria
- **Construct Validity & Observability Gate**: Market environments must model realistic market microstructure frictions: volume-weighted market impact, limit order queues, slippage, and inventory holding risks. Frictionless linear pricing formulas or instant clearing mocks fail construct validity.
- **Executed Gold Standard Control**: Reference order, trade, or enterprise trajectories must be executed through the identical parser, matching engine, and ledger as candidate submissions. Stored return series or hand-replayed proofs cannot pass without execution.
- **Executed Nop Boundary Control**: Empty or absent submissions must evaluate to an exact score of 0.0. Passive hold-cash baselines (which may preserve positive NAV) must be recorded as distinct benchmark controls, not substituted for the nop zero.
- **Discriminative Boundary Probes**: The verification harness must inject negative boundary cases (e.g. out-of-surplus bids, unsupported filing citations, numeric guesses on unanswerable queries, and balance-sheet-violating trades) to confirm penalty sensitivity.
- **Idempotent Reset Isolation**: Multiple sequential evaluations must produce identical aggregate metrics. Holdings, cash balances, simulation clocks, order books, and RNG seeds must reset completely between runs.
- **Strict Information Horizon Visibility**: Future prices, earnings release outcomes, and private opponent valuations must be completely inaccessible to agent tools and sandboxes.

## 3. Operational Procedure
1. **Method Routing and Package Structure Inspection**:
   - Inspect package structure and route to domain sub-skill using the method routing map:
     | Task Mechanism | Domain Sub-Skill | Method Alignment |
     | :--- | :--- | :--- |
     | Point-in-time action, settlement and baseline scores | [verify-sequential-market-outcomes](sub-skills/verify-sequential-market-outcomes/SKILL.md) | `sequential-market-outcomes` / `build-sequential-market-outcomes` |
     | Role-private offers, payoff conservation and terminal protocol | [verify-economic-interaction](sub-skills/verify-economic-interaction/SKILL.md) | `economic-interaction` / `build-economic-interaction` |
     | Ledger settlement, filings, simulated clock and reset | [verify-persistent-enterprise-operations](sub-skills/verify-persistent-enterprise-operations/SKILL.md) | `persistent-enterprise-operations` / `build-persistent-enterprise-operations` |
     | Paired trial units, exposure and fixed denominators | [verify-population-simulation](sub-skills/verify-population-simulation/SKILL.md) | `population-simulation` / `build-population-simulation` |
     | Numeric units, evidence and no-answer boundaries | [verify-finance-work-products](sub-skills/verify-finance-work-products/SKILL.md) | `finance-work-products` / `build-finance-work-products` |
   - Reference shared oracles: [execution-metric](../../../verifier/references/oracles/execution-metric-oracle.md), [state-check](../../../verifier/references/oracles/state-check-oracle.md), [hybrid](../../../verifier/references/oracles/hybrid-oracle.md).
2. **Execute Canary & Nop Probes**:
   - Run known positive canary to verify simulator and database engine liveness.
   - Run empty submission (nop) through scoring pipeline; verify output score is exactly 0.0.
3. **Execute Gold Reference Trajectory**:
   - Execute gold reference submission through the full simulation and matching engine. Confirm upper bound metric achievement.
4. **Execute Boundary & Error Injections**:
   - Submit candidate with an out-of-bounds bid; verify offer rejection and round decrement.
   - Submit candidate query attempting to access future database rows; verify SQL engine blocks access.
5. **Execute Reset & Isolation Audit**:
   - Run back-to-back duplicate executions. Confirm portfolio values, cash ledgers, and database hashes return to identical initial values.
   - Audit tool wrappers for path traversal or query leakage into protected ground-truth directories.
6. **Execute Construct Validity Audit**:
   - Re-run the designer's construct checks against the built package: confirm the environment models authentic microstructure frictions (market impact, queue priority, fees), enforces conservation and information-horizon invariants, and is not a frictionless linear-pricing mock; record pass/fail per check.
7. **Compile Verification Report**:
   - Generate structured audit summary documenting all gate admission outcomes and error categories.

## 4. Critical Invariants & Pitfalls
- **Frictionless Market Fallacy**: Assuming infinite liquidity at mid-price without order book slippage, execution delays, or transaction costs completely misrepresents trading agent performance.
- **Conflating Hold-Cash with Nop**: A passive agent holding cash might preserve initial capital and outperform a volatile market; recording this positive NAV as a passing nop test conceals evaluator failure.
- **Future Pricing Leakage**: Exposing post-decision market quotes or future corporate earnings releases allows models to achieve unrealistic trading returns.
- **Unbounded Balance Sheet Violations**: Failing to enforce cash constraints or margin requirements permits insolvent agents to execute arbitrary leverage.
- **Harness Error Misclassification**: Infrastructure failures (matching-engine crashes, database corruption, container timeouts, scorer exceptions) must be recorded as `harness_error` with no reward; reward 0.0 is reserved for genuine agent failure demonstrated through the public trading/interface surface.

## 5. Decision Heuristics & Trade-offs

| Audit Scope Decision | Verify Statically | Verify by Execution | Trade-off |
| :--- | :--- | :--- | :--- |
| **Depth vs Coverage** | Package metadata, oracle declarations, friction parameter tables | Full gate battery on sampled episodes per sub-skill | Deep per-episode audits catch state and reset bugs; sampling catches distribution-wide defects across many tasks |
| **Isolated Gate Reruns vs End-to-End** | — | Rerun Gold/Nop/Boundary in isolation on fresh state, then one end-to-end pass with the production matcher | Isolated reruns localize failures cheaply; end-to-end exposes matching-ledger-scoring interaction defects |
| **Conservation Auditing Depth** | Declared conservation formulas | Execute trades and reconcile double-entry ledgers and cash flows per episode | Formula review is cheap but only executed reconciliation proves no phantom cash |
| **Visibility Audit Surface** | Mount and permission declarations | Exercise agent tools for path traversal and future-row access | Declared isolation can diverge from runtime behavior; executed probes are decisive but cost setup time |

## 6. Self-Verification Checklist
- [ ] Verification routing accurately maps the declared design method to its corresponding verifier sub-skill.
- [ ] Market environment incorporates authentic microstructure frictions (order queues, slippage, holding fees).
- [ ] Gold reference trajectory is executed through production matching engines and achieves expected upper bound.
- [ ] Nop control confirms empty submissions evaluate to exactly 0.0 score, distinguished from hold-cash baselines.
- [ ] Boundary injections verify that out-of-surplus bids and invalid financial actions are penalized.
- [ ] Reset audit proves back-to-back runs produce identical scores without ledger double-counting.
- [ ] Visibility audit proves future price histories and private player parameters remain strictly quarantined.

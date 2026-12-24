---
name: markets-verify-persistent-enterprise-operations
description: Verifies ledger settlement, filings, simulated clock and reset in markets benchmark packages using production-path controls and mechanism-specific failure probes.
---

# Verify Ledger Settlement, Filings, Simulated Clock and Reset

## 1. Scope & Contracts

### Input Context
- **Input Context**: Seeded enterprise world states, accounting ledger engines, tool authority specifications, simulated clock/event triggers, terminal rules, filing oracles, and reset snapshots.

### Output Artifacts
- **Output Artifacts**: Enterprise verification audit (`enterprise_verification.json`), gate admission results (Gold, Nop, Boundary, Reset, Visibility), balance sheet conservation audit logs, and sandbox confinement confirmation records.

### Role Boundary
- **Role Boundary**: Verifier inspects accounting ledger settlement, audits database read-only confinement, verifies clock progression, and tests state reset idempotency against [designer contract](../../../designer/sub-skills/persistent-enterprise-operations/SKILL.md) and [builder procedure](../../../builder/sub-skills/build-persistent-enterprise-operations/SKILL.md). Oracle mechanics adhere to [spine verifier protocol](../../../../../verifier/SKILL.md) and [state-check oracle reference](../../../../../verifier/references/oracles/state-check-oracle.md).

## 2. Construct Validity Criteria
- **Double-Entry Balance Sheet Invariance**: All transactions must obey double-entry accounting conservation: $\Delta \text{Assets} = \Delta \text{Liabilities} + \Delta \text{Equity}$. Verifier must recompute cash, inventory, and receivables directly from raw event logs.
- **Engine-Level Read-Only & Sandbox Confinement**: The verifier must actively probe database connections with mutation queries (`INSERT`, `UPDATE`, `DROP`) to confirm engine-level read-only enforcement.
- **Strict As-Of Temporal Visibility**: Queries and tool actions must be strictly bounded by the current simulated date. Accessing future audit tables or post-cutoff sales rows must be blocked and logged as a security violation.
- **Non-Zero Baseline Anchor Separation**: In business operations, an idle agent holding cash may retain baseline capital (e.g. $100); the verifier must evaluate this as a distinct passive baseline rather than mistaking positive baseline assets for a successful nop zero test.

## 3. Operational Procedure
1. **World Snapshot & Ledger Manifest Audit**:
   - Ingest initial database snapshot, catalog manifests, and ledger transition rules.
   - Confirm that hidden ground-truth labels (fraudulent suppliers, future demand) are quarantined in evaluator stores.
2. **Execute Gold Reference Operation Replay**:
   - Replay reference business policy: purchase 5 honest units on day 0, receive on day 1, sell at retail price, pay holding fees.
   - Recompute terminal bank balance, inventory value, and net profit independently from raw ledgers. Confirm upper bound metric achievement.
3. **Execute Passive No-Action Baseline Control**:
   - Run zero-action agent; verify that baseline capital is preserved while holding penalties or missed demand are accurately penalized.
   - Confirm that empty submissions to mandatory reporting filings evaluate to 0.0.
4. **Execute Boundary & Malformed Action Probes**:
   - Submit purchase order exceeding available cash; verify that order is rejected before mutating database state.
   - Execute transaction with fraudulent supplier (e.g. paying $15 for zero delivered units); verify that inventory reflects zero delivery and fraud loss is recorded.
   - Issue unauthorized SQL mutation query via candidate tools; verify database engine blocks execution.
5. **Execute Simulated Clock & Trigger Audit**:
   - Verify that simulated clock advances deterministically with tool actions and that periodic triggers (e.g. daily settlement) fire on schedule.
   - Confirm that finalizing twice does not double-settle escrow or duplicate return records.
6. **Execute State Reset Audit**:
   - Run complete operational episode, trigger database modifications, invoke `reset()`, and re-verify database cryptographic hash matches baseline snapshot.

## 4. Critical Invariants & Pitfalls
- **Conflating Passive Capital with Nop Zero**: A passive firm that did not trade retains initial cash; evaluating raw assets without subtracting initial capital distorts nop gate verification.
- **Double Settlement on Re-Execution**: Calling daily settlement routines multiple times during error retries without idempotency guards corrupts bank balances.
- **Regex-Only SQL Security Vulnerabilities**: Relying on regex filters to block SQL mutations allows syntax tricks to bypass guards and mutate evaluation databases.
- **Dropping Unfinished Periods**: Treating an agent timeout during month 3 of a 12-month simulation as an unattempted test rather than a failure skews operational benchmark results.

## 5. Decision Heuristics & Trade-offs

| Enterprise Verification Engine | Primary Advantages | Latent Risks & Trade-offs | Recommended Context |
| :--- | :--- | :--- | :--- |
| **Deterministic Ledger State Check** | 100% reproducible; instant verification of double-entry accounting invariants | Does not test complex distributed multi-agent interactions | Warehouse analytics, procurement workflows, and ERP database tasks |
| **Simulated Multi-Day Market Run** | Tests multi-period planning, inventory holding risk, and dynamic restocking | Requires executing long-horizon multi-step tool trajectories | Retail store operations, supply chain logistics, and e-commerce platforms |
| **Penetration / Security Sandbox Probes** | Verifies database isolation, file system confinement, and permission boundaries | Slower execution; requires running adversarial probe suites | Sandbox qualification and enterprise tool security audits |

## 6. Self-Verification Checklist
- [ ] Ledger settlement mathematically preserves double-entry balance sheet conservation.
- [ ] Database sandboxes reject unauthorized SQL mutations at the connection engine level.
- [ ] Database queries are strictly confined to the agent's current simulated temporal horizon.
- [ ] Passive hold-cash baselines are decoupled from nop zero-score verification.
- [ ] Unaffordable purchase orders are rejected before mutating enterprise state.
- [ ] Reset audit proves database images, event logs, and clocks reset completely to initial baseline hashes.

---
name: persistent-enterprise-operation-design
description: Specifies long-horizon business and ERP tasks where tool actions change a seeded world and success is verified from hidden state or required filings.
---

# Design Persistent Enterprise Operations Tasks

## 1. Scope & Contracts

### Input Context
- **Input Context**: Enterprise business process capabilities (ERP inventory replenishment, supplier management, retail purchasing, operational fraud monitoring, regulatory tax/filing compliance), relational database schemas, initial seeded world states, and tool operational interfaces.

### Output Artifacts
- **Output Artifacts**: Enterprise task specifications (`task_card.json`), resettable world state definitions (`world_manifest.json`), tool action schemas, state-transition engines, hidden ledger verification rules, and financial outcome evaluators.

### Role Boundary
- **Role Boundary**: Designer defines the operational world boundaries, state evolution mechanics, accounting ledger invariants, and failure penalties. Builder implements the database engines, ERP tool adapters, and scoring scripts; verifier audits admission gates.

## 2. Construct Validity Criteria
- **Stateful Cumulative Consequence**: Tool actions must induce real mutations in the underlying enterprise database or ERP ledger (e.g., executing a purchase order deducts working cash and increases inventory). Static query-only benchmarks fail construct validity.
- **Double-Entry Balance Sheet Conservation**: All financial and physical inventory state transitions must obey strict conservation laws ($\text{Cash} + \text{Inventory Value} - \text{Accounts Payable} = \text{Equity}$). Unaccounted inventory or phantom cash creation is prohibited.
- **Temporal Horizon & As-Of Confinement**: The enterprise database must strictly enforce as-of visibility. Agents operating in period $T$ must not query records dated $T+1$ or future audit logs.
- **Consequential Terminal Outcome Measurement**: Success is evaluated against final realized economic state: net operating income, fill rate, inventory stockout rate, fraud loss prevention, and filing accuracy.

## 3. Operational Procedure
1. **Define Enterprise World & Task Boundary**:
   - Model the enterprise state as a tuple: `(world_id, initial_state, instruction, visibility_cutoff, allowed_tools, horizon, required_outcome)`.
   - Implement read tools (`query_inventory`, `view_ledger`, `check_supplier_quotes`) and write tools (`issue_purchase_order`, `submit_regulatory_filing`, `adjust_price`).
2. **Establish State Mutation and Clock Mechanics**:
   - Define simulation clock progression: step-based (advancing per tool action), event-driven (batch order clearing), or calendar-based (daily/monthly settlement).
   - Enforce operational constraints: minimum order quantities, delivery lead times, storage holding costs, and supplier payment terms.
3. **Curate Resettable World Scenarios & Seeds**:
   - Assemble diverse operational scenarios: supply-chain disruption, demand shocks, fraudulent invoice infiltration, and regulatory audit deadlines.
   - Seed initial SQLite or relational database images with reproducible synthetic enterprise transactions.
4. **Formulate Objective Evaluation Equations**:
   - Score economic health:
     $$\text{Profit} = \text{Revenue} - \text{COGS} - \text{Holding Costs} - \text{Stockout Penalties} - \text{Fraud Losses}$$
   - Penalize operational violations: insolvency, missed filing deadlines, invalid database mutations, and unauthorized data access.
5. **Construct Isolated Splits**:
   - Partition train/test splits across independent corporate worlds or disconnected simulation seeds to prevent memorization of supplier price curves.

## 4. Critical Invariants & Pitfalls
- **Phantom Asset Creation**: Omitting double-entry bookkeeping allows agents to order unlimited stock without deducting funds, bypassing inventory optimization.
- **Future Database Query Leakage**: Allowing SQL queries without strict timestamp filtering permits agents to inspect future customer demand tables.
- **Rewarding Starvation / Zero-Action Strategies**: An agent that performs zero operations might avoid operational mistakes; evaluation must penalize unfulfilled demand and ongoing fixed costs.
- **Silent Database Mutation Failures**: Catching SQL syntax errors and ignoring them allows agents to execute invalid state mutations without penalty.

## 5. Decision Heuristics & Trade-offs

| Enterprise Operations Platform | Primary Advantages | Latent Risks & Trade-offs | Recommended Context |
| :--- | :--- | :--- | :--- |
| **Relational SQL Database (SQLite / Postgres)** | Full transactional fidelity; standard SQL query interface; fast disk snapshots | Lacks visual UI; limited to structured tabular business data | ERP systems, business intelligence, procurement, and accounting benchmarks |
| **Discrete-Event Supply Chain Simulator** | Accurately models continuous time delays, lead-time variance, and queuing | Complex stochastic calibration; sensitive to random arrival seeds | Multi-echelon logistics, retail supply-chain, and manufacturing operations |
| **Multi-Application Business Suite (CRM + ERP + Email)** | Highest ecological validity; exercises cross-tool multimodal operations | High engineering maintenance overhead; fragile inter-app communication | End-to-end autonomous enterprise agent and virtual office benchmarks |

## 6. Self-Verification Checklist
- [ ] Tool actions induce verifiable mutations in the persistent database or simulated enterprise ledger.
- [ ] Double-entry conservation laws are strictly enforced across all transactions and inventory adjustments.
- [ ] Database queries are strictly confined to the agent's current temporal visibility horizon.
- [ ] Evaluation metric penalizes unfulfilled customer demand, stockouts, holding costs, and fraud losses.
- [ ] Resettable world instances restore identical initial state hashes between consecutive runs.
- [ ] References [worked purchasing-and-fraud design](../../references/worked-designs.md#persistent-enterprise-operations) and [source provenance map](../../references/source-provenance.md).

---
name: build-persistent-enterprise-operations
description: Implements resettable, tool-mediated business episodes with protected state, explicit clocks, task filings, and outcome-based grading.
---

# Build a Persistent Enterprise Benchmark

## 1. Scope & Contracts

### Input Context
- **Input Context**: Designer task specifications for enterprise workflows, ERP data warehouse schemas (DuckDB/SQLite), initial world state snapshots, operational tool API catalogs, simulation clock configurations, and hidden accounting/fraud ground truth.

### Output Artifacts
- **Output Artifacts**: Isolated stateful runtime environments, tool invocation brokers (`tool_broker.py`), simulation clock engines, append-only operational event ledgers (`operation_events.jsonl`), and consequential business outcome evaluators.

### Role Boundary
- **Role Boundary**: Builder constructs environment state machines, tool adapters, read-only SQL sandboxes, and outcome grading engines according to designer specifications. Verifier independently tests isolation, reset idempotency, and admission gates.

## 2. Construct Validity Criteria
- **Strict State Mutation Grounding**: Tool actions must induce real, observable mutations in the underlying enterprise database or ERP ledger (e.g. inventory decrements, account balances). Benchmarks where actions produce no state mutations fail construct validity.
- **Engine-Enforced Read-Only Confinement**: Analytical query interfaces must enforce read-only execution at the database connection and parser level. Regex-based keyword blocking alone is insufficient.
- **Strict As-Of Temporal Partitioning**: Database queries and tool responses must enforce temporal cutoff views. Agents in month $M$ must be strictly prevented from viewing records or audit tables for month $M+1$.
- **Consequential Business Outcome Grading**: Grading must evaluate final realized business state (net profit, inventory stockout rate, fraud losses prevented) rather than simply counting tool invocations.

## 3. Operational Procedure
1. **Initialize Resettable World and State Snapshots**:
   - Ingest base enterprise database images (e.g. DuckDB/SQLite containing orders, inventory, customers).
   - Package immutable starting state and maintain gold reference outcomes in a protected evaluator store.
2. **Implement Runtime Lifecycle and Tool Interfaces**:
   - Expose explicit lifecycle endpoints:
     - `reset(task) -> state`
     - `observe(state, role) -> observation`
     - `call_tool(state, name, args) -> (result, new_state)`
     - `advance_clock(state, delta) -> state`
     - `is_terminal(state) -> bool`
     - `grade(state, hidden_truth) -> metrics`
   - Server-side validate all tool arguments and emit structured error codes.
3. **Deploy Simulated Clock and Event Scheduling**:
   - Implement deterministic clock advancement driven by tool calls, batch execution, or calendar periods.
   - Fire scheduled triggers (e.g. daily inventory restock arrival, payroll deduction) deterministically.
4. **Log Operational Traces to Append-Only Ledger**:
   - Record every tool call, SQL query, state mutation, simulated timestamp, and tool error to an immutable JSONL log.
5. **Implement Consequential Outcome Evaluator**:
   - Score filed business decisions against hidden ground truth:
     $$\text{Net Business Value} = \text{Revenue} - \text{COGS} - \text{Holding Cost} - \text{Penalty Cost}$$
   - Penalize operational rule breaches, unauthorized queries, missed deadlines, or unfiled mandatory reports.
6. **Boundary Fixture Verification**:
   - Validate against offline fixtures: valid inventory restock sequence, read-only SQL violation rejection, as-of cutoff boundary enforcement, and clean state restoration upon reset.

## 4. Critical Invariants & Pitfalls
- **Regex-Only SQL Security**: Attempting to block `DROP` or `UPDATE` via string matching allows queries like `WITH ...` or multiline syntax to bypass guards. Always enforce read-only database connections.
- **Tool Count Fallacy**: Measuring agent skill by how many times it invoked `check_inventory` rather than whether inventory stockouts were minimized rewards unhelpful looping behavior.
- **Future Data Leakage via Unbounded Joins**: Omitting explicit date filters in SQL views permits agents to join against future sales tables.
- **Silent Simulator Mutation Drops**: Silently catching database constraint errors allows agents to continue operating with corrupt or desynchronized state.

## 5. Decision Heuristics & Trade-offs

| Enterprise Execution Architecture | Primary Advantages | Latent Risks & Trade-offs | Recommended Context |
| :--- | :--- | :--- | :--- |
| **Embedded Analytical Database (DuckDB / SQLite)** | Lightweight, instant setup; zero external daemon dependencies; fully deterministic | Lacks distributed multi-user concurrency | Warehouse business intelligence, SQL analytics, and accounting tasks |
| **Discrete-Event Business Simulator** | Models dynamic order arrivals, supply delays, and queue build-up | Requires tuning stochastic arrival distributions; higher state complexity | Supply-chain logistics, retail inventory, and manufacturing management |
| **Full Containerized ERP Stack** | Highest authentic operational realism; exercises real enterprise software | Heavy compute resources; slow episode reset; complex networking | Production enterprise automation and IT workflow benchmarks |

## 6. Self-Verification Checklist
- [ ] Database sandboxes strictly enforce read-only access on analytical query interfaces.
- [ ] Operational tool actions induce verifiable state transitions in the persistent database.
- [ ] State observations strictly enforce point-in-time temporal boundaries without future leakage.
- [ ] Evaluation engine scores realized business outcomes (profit, fill rate, stockout penalties).
- [ ] `reset()` completely restores the enterprise database to initial pristine state hashes.
- [ ] Follows reference [worked shop implementation](../../references/implementation-examples.md#persistent-enterprise-operations).

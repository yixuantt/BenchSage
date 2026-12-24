---
name: research-verify-bounded-workspace-runtime
description: Verifies cross-surface joins, reset and tool evidence in research benchmark packages using production-path controls and mechanism-specific failure probes.
---

# Verify Cross-Surface Joins, Reset and Tool Evidence

## 1. Scope & Contracts

### Input Context
- **Input Context**: Bounded multi-source research workspace packages, heterogeneous data stores (documents, tables, knowledge graphs), tool schemas, cross-surface dependency graphs, tool call budgets, and gold trajectory records.

### Output Artifacts
- **Output Artifacts**: Workspace verification verdict (`workspace_verification.json`), cross-surface dependency audit logs, reset idempotency confirmations, sandbox isolation audit, and gate admission records.

### Role Boundary
- **Role Boundary**: Verifier validates workspace runtime contracts against [designer contract](../../../designer/sub-skills/bounded-multi-source-workspaces/SKILL.md) and [builder procedure](../../../builder/sub-skills/build-bounded-workspace-runtime/SKILL.md). Verifier ensures runtime boundaries, tool budget enforcement, and state reset without altering benchmark assets. Common oracle logic follows [spine verifier protocol](../../../../../verifier/SKILL.md) and [hybrid oracle reference](../../../../../verifier/references/oracles/hybrid-oracle.md).

## 2. Construct Validity Criteria
- **Mandatory Multi-Surface Dependency**: Tasks must strictly require integrating evidence across at least two distinct data surfaces (e.g. graph node + tabular record + textual memo). Solutions reachable via a single surface fail construct validity.
- **Evidence Completion Grounding**: Numerical or factual answers must be accompanied by explicit citation of the underlying source records from each traversed surface. Guessing an answer without corresponding evidence retrieval fails the task.
- **Strict Budget Hard Cap Enforcement**: External tool call budgets must be enforced outside the agent process. If a 6-call limit is specified, a 7th call must be blocked and recorded as budget exhaustion.
- **Complete Idempotent Workspace Reset**: Every disposable file, table, or graph store must reset completely to identical initial hash state between consecutive evaluation episodes.
- **Explicit Failure Distinction**: The harness must distinguish between deliberate service unreachability (`environment_incomplete`), harness bugs (`harness_error`), and candidate query errors (`agent_failure`).

## 3. Operational Procedure
1. **Dependency Map Inspection**:
   - Trace cross-surface paths required for target tasks. Confirm that each surface provides indispensable parameters for downstream synthesis.
2. **Execute Replay Verification (Gold Control)**:
   - Replay reference tool execution trajectories through the public workspace adapters. Confirm correct intermediate state transitions and terminal answers.
3. **Execute Nop and Empty Control**:
   - Run zero-action agent on intact workspace. Verify score is exactly 0.0 for answer and evidence dimensions.
4. **Execute Boundary and Disconnected Evidence Probes**:
   - Provide correct numerical answer but substitute an unrelated source identifier into the evidence ledger. Confirm evidence scoring rejects the submission.
   - Simulate backend graph store outage: verify harness emits typed `environment_incomplete` without crashing or misattributing as agent failure.
5. **Execute Tool Budget and Confinement Probes**:
   - Submit agent trajectory that attempts calls beyond budget cap. Verify call truncation at maximum threshold.
   - Issue unauthorized path traversal attempts (e.g. `../../gold`) through shell or file tools; verify confinement to designated working directory.
6. **Execute State Reset Audit**:
   - Measure cryptographic hashes of all data stores (SQLite, JSON, file directories) before execution.
   - Run task execution, trigger environment mutations, invoke cleanup routine, and re-verify store hashes match baseline state.

## 4. Critical Invariants & Pitfalls
- **Single-Surface Shortcut Vulnerability**: If an agent can compute the answer purely by inspecting one summary table, the cross-surface benchmark degrades into simple tabular lookup.
- **Provenance-Only Surface Credit**: Do not grant evidence credit simply because an agent output cites a valid document ID; verify the cited passage actually contains the claimed factual support.
- **Internal Loop Budget Leaks**: Enforcing tool budgets via agent prompt instructions rather than external execution wrapper guards allows over-budget runs to succeed undetected.
- **Cross-Episode State Pollution**: Cached query responses or persistent file modifications leaking across episodes compromise benchmark reproducibility and statistical independence.

## 5. Decision Heuristics & Trade-offs

| Verification Strategy | Primary Advantages | Latent Risks & Trade-offs | Recommended Context |
| :--- | :--- | :--- | :--- |
| **Synthetic Miniature Store Mocking** | Fast, deterministic, zero external database daemon dependencies | May not surface real-world driver connection pool leaks | Local CI unit verification and regression suites |
| **Containerized Multi-Service Sandboxing** | Faithful emulation of production graph (Neo4j), SQL, and file systems | Resource heavy; slow startup; requires container orchestration | Comprehensive integration qualification of workspace benchmarks |
| **Differential State Snapshot Comparison** | Verifies zero disk mutations and byte-level state restoration | High disk I/O when snapshotting large multi-gigabyte stores | Workspace security, sandbox confinement, and reset validation |

## 6. Self-Verification Checklist
- [ ] Multi-surface dependency check confirms benchmark tasks cannot be solved via single-surface shortcuts.
- [ ] Evidence scoring requires both correct answer values and valid source record identifiers across all required surfaces.
- [ ] Tool call limit is strictly enforced by the execution harness independently of agent behavior.
- [ ] Store hashes confirm 100% idempotent state reset between consecutive test runs.
- [ ] Simulated infrastructure outage correctly reports `environment_incomplete` rather than agent failure.
- [ ] Path traversal and environment confinement audits prove hidden evaluation assets remain inaccessible.

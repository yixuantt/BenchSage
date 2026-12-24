---
name: tool-use-verify-robust-recovery
description: Verify tool-use robustness and recovery tasks using deterministic fault injection timing, structured error payloads, and recovery validation oracles.
---

# Verify Tool-Use Robustness and Error Recovery

This procedure verifies tool-use robustness and fault recovery task packages by confirming that error schedules fire deterministically, verifying diagnostic error payloads, and ensuring that agent strategy adaptation leads to valid task completion.

- **References**: [offline-protocol-runtime](../../../builder/references/offline-protocol-runtime.md), [resource-and-evidence](../../../builder/references/resource-and-evidence.md), [source-provenance](../../../designer/references/source-provenance.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Robustness task packages (`task.toml`, `instruction.md`, `environment/`, `solution/`, `boundary/`, `tests/test.sh`, `oracle.json`), fault injection schedules, error response schemas, fallback tool contracts, and recovery budgets.

### Output Artifacts
- **Output Artifacts**: Gate verification records documenting fault trigger events, error payloads, agent recovery trajectories, final task outcomes, and admission decisions in `VERIFY.md`.

### Role Boundary
- **Role Boundary**: Verifies tool recovery and robustness packages independently.
  - *Mandatory Duties*: Verify deterministic fault injection timing; verify that error payloads provide actionable diagnostics; verify that repetitive failing calls are penalized; verify goal completion via recovery routes.
  - *Strict Prohibitions*: Prohibited from using non-deterministic unseeded error schedules. Prohibited from allowing unsolvable error dead ends.

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Measure an agent's ability to detect API faults, interpret structured error payloads, avoid repetitive loops, and execute viable fallback tools — the capability admitted packages must genuinely exercise.

### Observable Evidence
- **Observable Evidence**: Deterministic event log demonstrating fault occurrence, structured error receipt, agent strategy adaptation (fallback tool or backoff retry), and final goal completion with reward 1.0.

### Construct Smells
- **Construct Smells**:
  - *Infinite Retry Swallowing*: Allowing an agent to repeat identical failing tool calls indefinitely without penalty.
  - *Unseeded Random Flakes*: Injecting faults via unseeded random probabilities, creating intermittent and non-reproducible evaluation outcomes.
  - *Uninformative Error Messages*: Returning blank or generic error strings that provide zero clue for re-planning.
  - *Impossible Dead Ends*: Injecting permanent fatal errors without providing a viable fallback tool or recovery path.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Deploy tool execution backend with primary and fallback tools and fault interceptor.
- Verify that fault schedules are deterministic and trigger reliably on designated turn indices or parameter patterns.

### Step 2: Declared Interface & Package Surface Audit
- Audit the declared primary and fallback tool schemas exposed to the agent.
- Confirm `instruction.md` states the task objective without revealing the hidden fault injection schedule.

### Step 3: Oracle & Boundary Controls Audit
- Replay reference recovery solution under `solution/`: confirm it encounters the fault, adapts by executing the fallback tool or parameter correction, and scores 1.0.
- Execute boundary cases:
  - Repetitive failing calls: confirm the oracle detects loop behavior and scores 0.0.
  - Premature halt after fault: confirm failure to complete primary goal yields 0.0.
- Confirm clean control run without fault injection passes with 100% score.

### Step 4: Package Validation & Downstream Handoff
- Verify fault activation counters and tool server state reset cleanly between trials.
- Record fault events, recovery trajectories, and admission decisions in `VERIFY.md`.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Deterministic Fault Schedules)*: Fault injections must be completely deterministic, triggered by specific turn numbers or parameter values, never by unseeded random number generators.
- *Invariant 2 (Solvable Recovery Paths)*: Every fault injection task must provide at least one viable, documented recovery route (e.g., fallback tool, corrected parameters, retry after backoff).
- *Invariant 3 (Informative Structured Errors)*: Error responses must mirror realistic API semantics, providing diagnostic codes and schema validation details to enable intelligent re-planning.
- *Invariant 4 (Repetitive Retry Penalty)*: Graders must detect and penalize agents that repeat identical failing calls without parameter modification.

## 5. Decision Heuristics & Trade-offs

| Verification Focus | Execution Mechanics | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **Deterministic Turn-Based Faults** | Tool call on turn N returns HTTP 429/503; subsequent turns succeed | 100% reproducible; tests basic backoff and retry behavior | Relatively predictable if agent has hardcoded retry logic | General agent reliability and retry policy benchmarks |
| **Fallback Tool Redirection** | Primary tool permanently returns HTTP 501/503; secondary tool available | Forces genuine re-planning and alternative tool discovery | Requires authoring overlapping tool schemas | Adaptive tool selection and resilient planning benchmarks |
| **Schema Evolution / Migration** | Parameter name or type shifts (e.g., `zip_code` deprecated for `postal_code`) | Tests reasoning over documentation and schema error messages | May require multiple rounds of trial-and-error | Long-lived autonomous agents and API version migration |

## 6. Self-Verification Checklist

- [ ] Task package passes `validate_task_package.py` validation.
- [ ] Fault injection schedules are 100% deterministic and reproducible across repeated runs.
- [ ] Error responses return structured industry-standard codes (HTTP 429, 503, 400).
- [ ] Reference solution successfully recovers via the fallback tool and scores 1.0.
- [ ] Boundary solutions (e.g., looping on failing call) are rejected with declared failure rewards.

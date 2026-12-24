---
name: design-tool-robust-recovery
description: Design tasks that measure whether an agent can detect, interpret, and recover from controlled API faults, rate limits, schema migrations, and environmental errors.
---

# Design Robustness and Error Recovery Tasks

This sub-skill specifies evaluations measuring an agent's capability to handle unexpected environmental friction: interpreting transient HTTP status codes, responding to rate limits, adapting to schema evolution, and executing compensatory recovery procedures.

- **References**: [method-comparison](../../references/method-comparison.md), [source-provenance](../../references/source-provenance.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Tool execution scenarios, fault injection schedules (transient errors, rate limits, schema shifts, invalid parameters), API error models, recovery pathways, and retry budgets from the accepted plan.

### Output Artifacts
- **Output Artifacts**: Fault injection specifications, deterministic error schedules, recovery path verification oracles, tool schema migration mappings, and builder handoff documentation.

### Role Boundary
- **Role Boundary**: Specifies fault models, recovery pathways, and error payloads.
  - *Mandatory Duties*: Author deterministic fault schedules; specify informative structured error payloads; define recovery verification oracles; ensure every fault has a solvable pathway.
  - *Strict Prohibitions*: Prohibited from provisioning tool mock servers (reserved for Builder). Prohibited from certifying verification admission passes (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate adaptive planning, error diagnosis from structured API responses, exponential backoff, fallback tool selection, and idempotent retry execution.

### Observable Evidence
- **Observable Evidence**: Agent encounters controlled fault, inspects structured error payload, avoids repeating identical failing calls, executes appropriate fallback tool or retry, and achieves the primary goal.

### Construct Smells
- **Construct Smells**:
  - *Infinite Retry Loops*: Agents repeating identical malformed tool calls in an unbroken loop until hitting the step timeout.
  - *Unrecoverable Dead Ends*: Injecting fatal errors that make task completion mathematically impossible, measuring frustration rather than recovery.
  - *Flaky Non-Deterministic Errors*: Using random unseeded error schedules that fail intermittently, introducing uncalibrated noise into evaluation runs.
  - *Generic Uninformative Errors*: Returning empty error strings (e.g., `{"error": "fail"}`) that provide zero diagnostic information for re-planning.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Define baseline clean workflows achieving 100% success under normal operating conditions.
- Construct deterministic fault schedules: specify the exact turn index, tool name, or parameter pattern that triggers the simulated fault.

### Step 2: Observation & Interface Surface Mapping
- Expose primary tools alongside designated fallback tools (e.g., `primary_search` and `backup_search`).
- Configure typed error responses matching industry standards (e.g., HTTP 429 Rate Limited with `Retry-After`, HTTP 503 Service Unavailable, HTTP 400 Bad Request with schema validation details).

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Implement dual-stage evaluation oracles:
  - Error Acknowledgment: did the agent adapt its strategy following the error rather than repeating identical inputs?
  - Task Completion: did the agent reach the goal state via the alternative tool or valid retry?
- Author negative controls: an agent that repeats the failing call 3 times fails with 0.0 reward; an agent that gives up prematurely fails goal verification.

### Step 4: Package Validation & Downstream Handoff
- Group fault types (rate limits, transient server errors, schema changes) into separate diagnostic evaluation slices.
- Assemble builder handoff package containing fault injection scripts, schedule triggers, and recovery contracts.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Deterministic Fault Schedules)*: Fault injections must be completely deterministic, triggered by specific turn numbers or parameter values, never by unseeded random number generators.
- *Invariant 2 (Solvable Recovery Paths)*: Every fault injection task must provide at least one viable, documented recovery route (e.g., fallback tool, corrected parameters, retry after backoff).
- *Invariant 3 (Informative Structured Errors)*: Error responses must mirror realistic API semantics, providing diagnostic codes and schema validation details to enable intelligent re-planning.
- *Invariant 4 (Idempotent Retry Safety)*: Operations retried after network timeouts must enforce idempotency keys to prevent duplicate transactions.

## 5. Decision Heuristics & Trade-offs

| Fault Injection Paradigm | Trigger & Error Mechanics | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **Deterministic Turn-Based Faults** | Tool call on turn N returns HTTP 429 or 503; subsequent turns succeed | 100% reproducible; tests basic backoff and retry behavior | Relatively predictable if agent has hardcoded retry logic | General agent reliability and retry policy benchmarks |
| **Fallback Tool Redirection** | Primary tool permanently returns HTTP 501/503; secondary tool available | Forces genuine re-planning and alternative tool discovery | Requires authoring overlapping tool schemas | Adaptive tool selection and resilient planning benchmarks |
| **Schema Evolution / Migration** | Parameter name or type shifts (e.g., `zip_code` deprecated for `postal_code`) | Tests reasoning over documentation and schema error messages | May require multiple rounds of trial-and-error | Long-lived autonomous agents and API version migration |

## 6. Self-Verification Checklist

- [ ] Every fault injection scenario is verified to have at least one viable recovery pathway.
- [ ] Fault schedules are 100% deterministic and reproducible across repeated runs.
- [ ] API error payloads provide realistic diagnostic codes and validation messages.
- [ ] Grader penalizes repeated identical failing calls and verifies strategy adaptation.
- [ ] Clean control runs confirm that tasks succeed when faults are not injected.

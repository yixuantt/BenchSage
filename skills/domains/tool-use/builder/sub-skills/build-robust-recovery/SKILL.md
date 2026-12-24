---
name: build-tool-robust-recovery
description: Build robustness and recovery tasks with deterministic fault-injection schedules, realistic error payloads, retry trackers, and recovery verification oracles.
---

# Build Robustness and Recovery Tasks

This sub-skill implements deterministic API fault injection schedules, structured error response generators, retry trackers, and recovery verification oracles for tool-use resilience benchmarks.

- **References**: [offline-protocol-runtime](../../references/offline-protocol-runtime.md), [resource-and-evidence](../../references/resource-and-evidence.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Base tool execution workflows, deterministic fault injection schedules, error status codes (HTTP 429, 503, 400), fallback tool schemas, and retry policies from the designer handoff.

### Output Artifacts
- **Output Artifacts**: Self-contained task packages containing fault-injecting tool dispatchers, mock server adapters, recovery evaluation scripts (`tests/test.sh`), reference recovery traces (`solution/`), and `oracle.json`.

### Role Boundary
- **Role Boundary**: Implements fault injection engines, error payload generators, and recovery evaluators.
  - *Mandatory Duties*: Deploy deterministic fault dispatchers triggered by turn counts or parameters; return realistic structured error payloads; track retry counts and backoff intervals; verify goal completion via recovery routes.
  - *Strict Prohibitions*: Prohibited from using non-deterministic random error triggers. Prohibited from certifying verification admission decisions.

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Measure whether an agent detects API faults, interprets diagnostic error payloads, avoids repetitive failing retries, and executes appropriate fallback tools, as exercised by the built fault-injection tasks.

### Observable Evidence
- **Observable Evidence**: Monotonic event trace showing fault occurrence, structured error response, agent strategy adaptation (fallback tool or backoff retry), and final goal completion.

### Construct Smells
- **Construct Smells**:
  - *Infinite Loop Swallowing*: Allowing an agent to repeat identical failing tool calls indefinitely without penalty.
  - *Randomized Unseeded Flakes*: Injecting faults via unseeded random probabilities, creating intermittent and non-reproducible evaluation outcomes.
  - *Uninformative Error Messages*: Returning blank or generic error strings that provide zero clue for re-planning.
  - *Impossible Dead Ends*: Injecting permanent fatal errors without providing a viable fallback tool or recovery path.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Deploy tool execution backend with primary and fallback tools.
- Configure deterministic fault interceptor programmed with exact turn-based or parameter-based error schedules.

### Step 2: Observation & Interface Surface Mapping
- Expose primary and fallback tool schemas to the agent.
- Author `instruction.md` detailing the task objective without revealing the fault injection schedule.
- Set budget limits: maximum turns, error allowances, and execution timeouts.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Implement `tests/test.sh` that checks both response adaptation (agent did not repeat identical failing call 3+ times) and final task success.
- Author reference solution under `solution/` that encounters the fault, reads the error payload, executes the fallback tool, and scores 1.0.
- Author negative controls under `boundary/` (e.g., solution repeating identical failing call, solution halting prematurely) and declare expected failure in `oracle.json`.

### Step 4: Package Validation & Downstream Handoff
- Validate static structure: `python3 contracts/validate_task_package.py <package>`.
- Confirm reference recovery passes with score 1.0 and repetitive failure fails as declared.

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

- [ ] Task package passes `validate_task_package.py` validation.
- [ ] Fault injection schedules are 100% deterministic and reproducible across repeated runs.
- [ ] Error responses return structured industry-standard codes (HTTP 429, 503, 400).
- [ ] Reference solution successfully recovers via the fallback tool and scores 1.0.
- [ ] Boundary solutions (e.g., looping on failing call) are rejected with declared failure rewards.

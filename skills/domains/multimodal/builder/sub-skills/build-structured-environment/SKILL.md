---
name: build-structured-visual-environment-benchmark
description: Implements resettable visual environments, action validation, agent adapters, state predicates, and process/final-state grading.
---

# Build Structured Visual Environments

The structured visual environment benchmark builder implements resettable interactive dashboard runtimes, typed action executors, and path-independent state evaluators that grade both verbal analytical findings and persistent widget states.

## 1. Scope & Contracts

### Input Context
- **Input Context**: Designer environment specifications (`va-01`), visual widget configurations, legal action schemas, reset policies, gold final states, and reference notes ([source-implementation-notes](../../references/source-implementation-notes.md), [source-provenance](../../../designer/references/source-provenance.md)).

### Output Artifacts
- **Output Artifacts**: Resettable visual environment runtimes, typed action executors, state snapshot verifiers, process trace loggers, independent state graders, and verifier handoffs ([verify-structured-environment](../../../verifier/sub-skills/verify-structured-environment/SKILL.md)).

### Role Boundary
- **Role Boundary**: Implements runtime visual environments and decoupled final-state scoring engines.
  - *Mandatory Duties*: Implement `reset`, `step`, `snapshot`, and `close` environment lifecycles; strictly validate actions against schemas before execution; restore clean fixtures on reset rather than undoing actions; evaluate state predicates as pure functions over protected snapshots; decouple verbal answers from final interface state.
  - *Strict Prohibitions*: Prohibited from allowing invalid actions to partially mutate state. Prohibited from exposing evaluator snapshot state in agent observation views. Prohibited from penalizing harmless exploratory actions (e.g. zooming) that preserve gold state predicates. Prohibited from certifying verification admission (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate autonomous agent capabilities in interacting with stateful visual widgets (dashboards, charts, tables), executing structured actions, and leaving interfaces in designated target states.

### Observable Evidence
- **Observable Evidence**: Clean satisfaction of gold state predicates (e.g. selected element, applied filter), correct normalized verbal answers, valid action execution traces, and identical snapshot hashes across repeated resets.

### Construct Smells
- **Construct Smells**:
  - *Partial State Mutation*: Allowing failed or invalid action calls to leave half-mutated visual widgets.
  - *Snapshot Leakage*: Exposing evaluator snapshot data or hidden gold rows in agent observations.
  - *Path-Rigidity Bias*: Penalizing agents for executing harmless exploratory actions (e.g. zooming, hovering) when the final state is correct.
  - *Answer-Only Masking*: Awarding full credit when the verbal answer is correct but the interface was never manipulated into the target state.

## 3. Operational Procedure

### Step 1: Specify Environment Contract and Lifecycle
- Implement the standard environment interface:
  ```python
  class StructuredVisualEnv:
      def reset(self, task) -> Observation: ...
      def step(self, action) -> StepResult: ...
      def snapshot(self) -> dict: ...
      def close(self) -> None: ...
  ```
- Deliver allowlisted visual views in `Observation`; preserve full internal widget trees in protected `snapshot()` for evaluator inspection only.
- Implement reset by reloading pristine, versioned fixture files rather than executing reverse undo operations.

### Step 2: Implement Runner and Action Execution
- Validate all agent action invocations strictly against schemas prior to execution.
- Enforce atomic mutations: if an action contains invalid arguments or violates preconditions, reject the action, record an error trace, and mutate zero environment properties.
- Track action order and before/after snapshot hashes for comprehensive trajectory replay.

### Step 3: Implement Decoupled Grader
- Evaluate outcomes across independent channels:
  1. Verbal Answer Score: Check normalized string equality or numerical tolerance against gold answer.
  2. Final State Score: Evaluate pure boolean predicates over protected snapshot properties (e.g. `snapshot["selected_month"] == "October"`).
  3. Action Validity & Trace: Compute valid action percentage and normalized LCS trajectory alignment.

### Step 4: Execute Worked Implementation (va-01)
- Environment initialized with monthly sales data: Jan-Dec = `[10, 9, 11, 10, 12, 11, 12, 10, 11, 6, 8, 9]`.
- Largest drop is September to October (`6 - 11 = -5`), so gold answer is "October" and gold state requires `selected_month: "October"` and `filter: {month: "October"}`.
- Execution Path 1: Agent calls `select_month("October")` -> verbal answer "October" -> Answer=1.0, State=1.0.
- Execution Path 2: Agent calls `zoom(chart="bar", factor=1.1)`, then `select_month("October")` -> zoom is a harmless exploratory action; final predicates satisfied -> Answer=1.0, State=1.0.
- Execution Path 3: Agent provides verbal answer "October" but leaves "September" selected -> Answer=1.0, State=0.0.
- Fixture Validation: If November data is missing from the dataset, the environment aborts during reset before any agent evaluation occurs.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (State Predicate Independence)*: State verification must evaluate properties of the terminal snapshot, not depend on a specific execution path.
- *Invariant 2 (Decoupled Answer and State Channels)*: Verbal answers and interface states must be scored independently.
- *Invariant 3 (Atomic Action Execution)*: Actions failing validation or raising errors must cause zero state mutation.
- *Invariant 4 (Deterministic Fixture Reset)*: Resetting the environment must reload the pristine dataset fixture, producing identical snapshot hashes.

## 5. Decision Heuristics & Trade-offs

| Environment Architecture | State Verification Mechanism | Action Dispatch Mode | Reset Latency | Recommended Scope |
|:---|:---|:---|:---|:---|
| **In-Memory Widget Model** | Direct state object diffing | Typed Python API (`filter`, `select`) | Minimal (<5 ms) | Tabular visual analytics, chart comprehension |
| **Sandboxed Headless DOM** | Programmatic DOM property inspection | Element locator events (`click`, `type`) | Low (~50 ms) | Interactive web dashboards, BI tools |
| **Virtual OS Canvas** | Pixel diff + accessibility tree query | OS-level mouse/keyboard coordinates | Moderate (~500 ms) | Desktop CAD, spreadsheet applications |
| **Containerized Workspace** | File system diff + app database query | High-level CLI / API commands | High (~2 s) | Multi-application productivity workflows |

## 6. Self-Verification Checklist

- [ ] Environment implements standard `reset`, `step`, `snapshot`, and `close` lifecycles.
- [ ] Reset restores pristine fixture files and yields identical initial snapshot hashes.
- [ ] Action invocations are strictly validated before execution, preventing partial mutations.
- [ ] State evaluation is path-independent, tolerating harmless exploratory actions.
- [ ] Verbal answers and final state predicates are evaluated as separate metric channels.

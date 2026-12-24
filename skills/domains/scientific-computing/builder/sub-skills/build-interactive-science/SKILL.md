---
name: build-interactive-science
description: Implements resettable scientific environments and tool adapters with explicit state/action contracts, trajectory capture, independent oracles, and boundary checks.
---

# Build interactive scientific environments

## 1. Scope & Contracts
### Input Context
- **Input Context**: Interactive simulation specifications, tool interfaces, container images, step budgets, and private state oracles.

### Output Artifacts
- **Output Artifacts**: Resettable environment adapters (`reset`/`step`/`collect`/`grade`), trajectory recorders, deterministic evaluation harnesses, and rubric records.

### Role Boundary
- **Role Boundary**: Implement and package interactive simulation environments and lifecycle adapters; do not modify scientific experiment design or grading contracts without designer coordination.

## 2. Construct Validity Criteria
### Target Capability
- **Target Capability**: Evaluate hypothesis-driven experimentation inside interactive scientific simulations, including action-schema compliance, budget adherence, and trajectory-based analysis.

### Observable Evidence
- **Observable Evidence**: Deterministic environment reset behavior, reproducible state transition traces, complete action budget enforcement, and robust separation between agent observations and grading ground truth.

### Construct Smells
- **Construct Smells**:
  - *State Leakage in Info Dictionaries*: Exposing private simulation ground truth, optimal parameters, or gold solutions inside `step(action)` info payloads.
  - *Dirty Reset States*: Failing to purge lingering scratch files, open background processes, or memory caches across consecutive episode resets.
  - *Permissive Step Caps*: Allowing infinite interaction loops without bounded step counts or timeouts.
  - *Host OS Contamination*: Modifying host system state rather than isolating interactive tool execution in ephemeral containers or VM sandboxes.

## 3. Operational Procedure
### Step 1: Pin Runtime Resources and Base Images
- Record simulator and tool versions, data digests, container/VM images, hardware prerequisites, seed policies, and license requirements.
- Verify download links, package revisions, and minimal sanity smoke tests before packaging acquisition scripts.
- Isolate execution using immutable container images or VM snapshots to minimize environment drift across runs.

### Step 2: Implement Adapter Lifecycle Interface
- Implement standard interactive lifecycle methods:
  ```python
  reset(task_id, seed) -> observation
  step(action) -> (observation, done, info)
  collect() -> declared_artifacts
  grade(artifacts, private_reference) -> score_record
  ```
- Validate inbound action schemas strictly prior to executing state mutations; return informative error diagnostics on malformed calls without crashing the environment.

### Step 3: Enforce Action Budgets and Trajectory Capture
- Log timestamped actions, observation hashes, state transitions, tool invocations, and resource consumption.
- Explicitly differentiate between task success (`done=True`), step budget exhaustion, execution timeout, agent error, and environment failure.
- Reference [implementation D: curve reset/measure/submit state machine](../../references/implementation-examples.md) for deterministic state transitions and budget-exhaustion semantics.

### Step 4: Construct Independent State Grading Oracle
- Evaluate collected agent artifacts against private reference states using tolerance formulas and weighted sub-check rubrics.
- Ensure private ground-truth attributes remain strictly inaccessible from agent observation logs, environment exceptions, or metadata inspection.
- Report granular per-check outcomes, ensuring missing deliverables are marked as task failures while missing reference assets trigger harness alarms.

## 4. Critical Invariants & Pitfalls
- **Hidden State Isolation**: Never leak unperturbed ground-truth parameters, physical constants, or analytical solution points through `step()` return objects or error tracebacks.
- **Deterministic Reset**: A call to `reset(seed=S)` must restore identical numerical states, clearing temporary files, processes, and memory buffers.
- **Budget Exhaustion**: When the interaction budget is reached, the environment must immediately terminate execution and proceed to evaluation.
- **Zero Host Mutation**: Never execute interactive agent experiments directly on the host file system without containerization or VM boundaries.

## 5. Decision Heuristics & Trade-offs
| Architectural Paradigm | Best Suited For | Strengths | Trade-offs & Limitations |
| --- | --- | --- | --- |
| **Discrete Turn-Based Action Protocol** | Scientific tool-use, parameter exploration, lab protocols | Reproducible step traces, low latency, fine-grained control | Lacks real-time asynchronous physics dynamics |
| **Continuous ODE/PDE Solver Environment** | Trajectory optimization, physical modeling, dynamic control | Realistic time-stepping and continuous physics integration | Requires bounded simulation timesteps and tight numerical tolerances |
| **Full OS/VM Simulation Sandbox** | Multi-tool GUI scientific packages, legacy bioinformatics | Complete native desktop and software fidelity | High startup overhead, heavy storage footprint, slower resets |

## 6. Self-Verification Checklist
- [ ] `reset(task_id, seed)` restores identical simulator state and clears temporary files, processes, and buffers.
- [ ] `step(action)` validates action schemas strictly and never exposes hidden parameters or gold targets in `info`.
- [ ] Reference trajectory completes within the action budget and triggers an explicit terminal submission check.
- [ ] Invalid or out-of-range actions return typed diagnostics without mutating hidden state or silently crashing.
- [ ] Container or VM boundaries isolate execution from the host filesystem and enforce wall-clock and memory caps.

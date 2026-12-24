---
name: build-interactive-environment-and-trace
description: Implements seeded workplace interactions with explicit tools, reset/termination contracts, trace capture, final-state grading and replayable failures.
---

# Build Interactive Environments and Traces

This procedure guides builders in constructing stateful workplace task environments with explicit tool interfaces, deterministic lifecycle adapters, comprehensive execution trace logging, and multi-tier state/process evaluation oracles.

- **References**: [interactive-builder-run](../../references/interactive-builder-run.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Designer declarative scenarios, initial workspace seed directories, target enterprise service configurations (database schemas, mock REST servers), tool definitions, step/time limits, and checkpoint scoring formulas.

### Output Artifacts
- **Output Artifacts**: Packaged interactive environments conforming to `contracts/task_package.md`, environment lifecycle adapters (`prepare`, `observe`, `step`, `reset`, `close`), trace logging infrastructure, evaluation scripts (`tests/test.sh`), reference trajectories, and boundary controls.

### Role Boundary
- **Role Boundary**: Implements containerized services, runtime interaction adapters, trace recorders, and state oracles.
  - *Mandatory Duties*: Encapsulate environment lifecycle methods; enforce network and permission boundaries; capture detailed interaction traces (actions, arguments, outputs, timestamps); implement atomic reset mechanisms.
  - *Strict Prohibitions*: Prohibited from altering designer scenario parameters, tool permissions, or scoring weights. Prohibited from certifying verification decisions (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Construct robust, interactive evaluation environments that test multi-step tool navigation, stateful error recovery, safe action selection, and system state mutation.

### Observable Evidence
- **Observable Evidence**: Grader scripts independently verify backend persistent state mutations, trace logs record valid structured tool calls, safety violations trigger declared penalties, and the environment returns to initial state upon reset.

### Construct Smells
- **Construct Smells**:
  - *Ungrounded In-Memory Stubs*: Replacing authentic databases and file systems with simplistic Python dictionaries that fail to model real file locks, latency, or schema constraints.
  - *Unlogged Agent Actions*: Omitting structured trace logging, preventing verifiers from differentiating correct procedures from lucky guesses.
  - *Missing Service Health Checks*: Launching mock services without polling readiness endpoints, causing race conditions and false infrastructure failures.
  - *Conflating Harness Crashes with Task Failure*: Recording agent score 0.0 when a local service crashes or times out due to container resource exhaustion.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Materialize target applications or services (e.g., SQLite/PostgreSQL instances, local mock ERP servers) inside container definitions.
- Pre-populate backend data with scenario seed fixtures and calculate initial state checksums.

### Step 2: Observation & Interface Surface Mapping
- Implement environment adapter interface:
  - `prepare(task, seed)`: boots services and verifies health endpoints.
  - `observe(session)`: exposes allowed observations (CLI output, UI screenshots, API responses).
  - `step(session, action)`: validates action schema, executes command, logs trace, and checks termination conditions.
  - `reset(session, fixture)`: atomically restores seed state.
- Ensure grader endpoints and hidden database tables remain strictly inaccessible to the agent.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Implement `tests/test.sh`:
  - Verify durable state: execute SQL assertions or file diffs on persistent storage.
  - Verify process fidelity: parse JSON trace logs for required checkpoints and absence of safety violations.
  - Compute composite score based on designer weights.
- Materialize reference trajectory under `solution/` achieving full credit.
- Author negative boundary controls under `boundary/` (e.g., omitted checkpoints, forbidden actions) and verify declared failure rewards in `oracle.json`.

### Step 4: Package Validation & Downstream Handoff
- Validate package structure with `python3 contracts/validate_task_package.py <package>`.
- Perform trial run verifying clean base falsification, gold passage, and boundary rejection.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Atomic Workspace Reset)*: Environments must restore clean seed state between runs using explicit snapshot restoration or fresh container reconstruction. Residual state leaks corrupt subsequent trials.
- *Invariant 2 (Dual State and Trace Verification)*: Final state checks must be coupled with execution trace inspection; achieving final file state without the corresponding tool actions indicates shortcutting.
- *Invariant 3 (Isolated Safety Gate)*: Actions violating safety policies (unauthorized data deletion, credential harvesting) must incur explicit negative penalties tracked independently of functional progress.
- *Invariant 4 (Harness Error Separation)*: Ensure that service startup timeouts and unhandled infrastructure crashes are trapped and logged as `harness_error`, never as candidate failures.

## 5. Decision Heuristics & Trade-offs

| Environment Paradigm | Execution Mechanics | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **Local Container Sandboxes** | Run local microservices and databases inside isolated Docker containers | Fast initialization, deterministic state reset, reproducible offline testing | Lacks desktop GUI application realism | CLI tools, REST API workflows, enterprise database management |
| **Full Virtual Machine Snapshots** | Run guest operating systems with desktop GUIs and window managers (QEMU/KVM) | High ecological validity for full-desktop workplace interactions | High compute/memory overhead; snapshot save/restore latency | Multi-window desktop apps, complex spreadsheet GUIs, proprietary suites |
| **Seeded Mock Service Sandboxes** | Run specialized Python/Node mock daemons simulating enterprise cloud APIs | Lightweight, highly controllable fault injection, zero external network dependency | May not model subtle API protocol quirks or concurrency limits | Cloud service integration, webhook automation, incident response |

## 6. Self-Verification Checklist

- [ ] Task packaging conforms strictly to `contracts/task_package.md`.
- [ ] Environment adapter encapsulates full lifecycle (`prepare`, `observe`, `step`, `reset`, `close`).
- [ ] Evaluation harness independently validates backend persistent state mutations and execution traces.
- [ ] Health check probes verify service readiness before exposing the environment to the agent.
- [ ] Reference trajectory passes cleanly, no-op fails, and boundary controls produce expected failure rewards.

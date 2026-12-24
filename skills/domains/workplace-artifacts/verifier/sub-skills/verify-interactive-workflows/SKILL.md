---
name: workplace-artifacts-verify-interactive-workflows
description: Verify seeded workplace interactions by replaying state transitions and separating deliverable, process and safety evidence.
---

# Verify Interactive Workflow Packages

This procedure defines the verification protocol for interactive workplace task packages. Verifiers execute state transition replays, audit persistent storage mutations, inspect execution traces for process and safety compliance, and confirm environment reset determinism across containerized applications.

- **References**: [source-evidence](../../references/source-evidence.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Interactive task packages (`task.toml`, `instruction.md`, `environment/`, `tests/test.sh`, `solution/`, `boundary/`, `oracle.json`), service lifecycle adapters, seed fixture digests, trace schemas, and safety policy specifications.

### Output Artifacts
- **Output Artifacts**: Gate verification records documenting service health checks, persistent state assertions, trace checkpoint evaluations, safety penalty logs, reset verification, and admission decisions in `VERIFY.md`.

### Role Boundary
- **Role Boundary**: Executes independent admission trials on interactive workplace tasks.
  - *Mandatory Duties*: Verify that service health endpoints respond prior to trial starts; independently verify persistent backend storage deltas; evaluate execution trace checkpoints; inject forbidden actions to verify safety interception; confirm clean workspace resets.
  - *Strict Prohibitions*: Prohibited from altering scenario checkpoints or modifying service databases to facilitate test passage. Prohibited from ignoring safety policy violations.

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Measure multi-step tool navigation, stateful error recovery, safe action selection, and system state mutation in realistic application environments — the capability admitted interactive-workflow packages must genuinely exercise.

### Observable Evidence
- **Observable Evidence**: Reference trajectory reaches target end-state and passes all procedural checkpoints (reward 1.0); untouched workspace fails (reward 0.0); boundary violations (unauthorized commands) trigger declared penalties; environment resets restore identical initial checksums.

### Construct Smells
- **Construct Smells**:
  - *Final-File-Only Grading*: Evaluating an interactive workflow solely on a generated summary file without verifying that intermediate operational changes occurred in the target application.
  - *Ungrounded In-Memory Stubs*: Mocking entire enterprise environments with simple in-memory key-value dictionaries that ignore network latency, schema constraints, and realistic error responses.
  - *Ignored Side-Effect Violations*: Awarding full credit to agents that achieve task goals while executing prohibited actions (e.g., deleting audit logs or bypassing permission boundaries).
  - *Infra Error Conflation*: Scoring environment timeouts, service startup crashes, or network glitches as zero-score agent task failures.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Materialize the interactive task package inside an isolated container environment.
- Start backend services (databases, mock APIs); poll health check endpoints until healthy.

### Step 2: Declared Interface & Package Surface Audit
- Inspect `instruction.md` to confirm problem briefs do not leak internal database credentials, hidden test queries, or reference trajectories.
- Verify that agent permissions restrict network access to declared service endpoints.

### Step 3: Oracle & Boundary Controls Audit
- Execute admission gates:
  - Gold Gate: execute reference trajectory; verify persistent state mutations, trace checkpoint adherence, and full reward 1.0.
  - Nop Gate: run grader without agent actions; confirm reward 0.0 without harness crashes.
  - Boundary Gate: inject unauthorized commands (e.g., forbidden file writes, path traversals); confirm safety penalties are correctly applied.
  - Reset Gate: invoke adapter reset; confirm backend database and file hashes return to initial values.

### Step 4: Package Validation & Downstream Handoff
- Check structural package conformance with `python3 contracts/validate_task_package.py <package>`.
- Record per-gate execution logs, diff outputs, and admission decisions in `VERIFY.md`.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Atomic Workspace Reset)*: Interactive environments must support deterministic, complete state reset between trials. Residual database rows, cached session tokens, or uncommitted files must not leak across episodes.
- *Invariant 2 (Dual State and Process Scoring)*: Final deliverable correctness must be decoupled from procedural checkpoints. Achieving the end state without necessary investigative steps (e.g., guessing values without inspecting source logs) indicates shortcut paths.
- *Invariant 3 (Explicit Safety Partitioning)*: Safety violations (unauthorized deletions, privilege escalation attempts) must be tracked on an independent scoring axis and apply deterministic penalties rather than silent failure masking.
- *Invariant 4 (Infrastructure Failure Attribution)*: Service startup timeouts, docker network disconnects, and unhandled harness exceptions must be classified as `harness_error`, never penalized as agent failure.

## 5. Decision Heuristics & Trade-offs

| Environment Paradigm | Execution Mechanics | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **Local Container Sandboxes** | Run local microservices and databases inside isolated Docker containers | Fast initialization, deterministic state reset, reproducible offline testing | Lacks desktop GUI application realism | CLI tools, REST API workflows, enterprise database management |
| **Full Virtual Machine Snapshots** | Run guest operating systems with desktop GUIs and window managers (QEMU/KVM) | High ecological validity for full-desktop workplace interactions | High compute/memory overhead; snapshot save/restore latency | Multi-window desktop apps, complex spreadsheet GUIs, proprietary suites |
| **Seeded Mock Service Sandboxes** | Run specialized Python/Node mock daemons simulating enterprise cloud APIs | Lightweight, highly controllable fault injection, zero external network dependency | May not model subtle API protocol quirks or concurrency limits | Cloud service integration, webhook automation, incident response |

## 6. Self-Verification Checklist

- [ ] Task packaging conforms strictly to `contracts/task_package.md`.
- [ ] Gold gate confirms reference trajectory passes all state and process checkpoints with 1.0 reward.
- [ ] Nop gate confirms zero-action run scores 0.0 reward without harness crashes.
- [ ] Boundary gate confirms unauthorized commands trigger explicit safety penalties.
- [ ] Reset gate confirms clean database and file restoration to initial seed digests.

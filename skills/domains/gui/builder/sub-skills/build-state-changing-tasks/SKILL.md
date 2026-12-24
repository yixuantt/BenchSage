---
name: build-state-changing-gui-tasks
description: Materializes a GUI task handoff as versioned task records, deterministic setup/reset, an isolated action loop, state-based grading, and replayable results.
---

# Build State-Changing GUI Tasks

The state-changing GUI task builder operationalizes interactive desktop and mobile benchmarks into executable environments, sandbox runner harnesses, deterministic reset lifecycles, and backend state evaluation oracles.

- **References**: [source-provenance](../../references/source-provenance.md), [upstream-adaptation](../../references/upstream-adaptation.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Designer task specifications, target environment requirements (OSWorld VM, AndroidWorld emulator, mock desktop environments), application seed states, observation/action schema definitions, and state predicate specifications.

### Output Artifacts
- **Output Artifacts**: Executable environment runner harnesses, versioned task definition bundles (`task_manifest.json`), container/VM configuration scripts, isolated action loops, database/filesystem state evaluators, and episode execution traces.

### Role Boundary
- **Role Boundary**: Materializes sandbox environments and executes agent evaluation loops.
  - *Mandatory Duties*: Freeze immutable task records with separated public and private fields; configure reproducible VM or mock application environments; enforce strict action schemas; guarantee idempotent state resets; evaluate final state via independent backend inspection; record complete replayable execution traces.
  - *Strict Prohibitions*: Prohibited from altering designer construct criteria or relaxing predicate thresholds to pass failing runs. Prohibited from granting agents unauthorized shell or backdoor access. Prohibited from certifying verification admission (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate autonomous agent capabilities in interacting with graphical applications via public display and input interfaces to accomplish state-mutating workflows.

### Observable Evidence
- **Observable Evidence**: Verified postcondition application state in persistent storage (e.g., SQLite row inserted, file written, calendar event saved), bounded action execution within budget, deterministic reset hashes, and complete structured execution logs.

### Construct Smells
- **Construct Smells**:
  - *Silent Action Sanitization*: Clamping out-of-bounds coordinates or converting malformed JSON actions into clicks rather than scoring them as invalid actions.
  - *Leaky Oracle Storage*: Storing gold target data or verifier code in filesystem locations accessible to the candidate agent inside the sandbox.
  - *Flaky Reset Lifecycles*: Reusing environments across episodes without verifying that background processes, window layouts, and persistent caches have been restored to initial state.
  - *Screenshot-Only Evaluation*: Judging task completion solely by final screen image similarity without verifying that underlying application databases or files changed.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Retrieve exact OS VM images, Android emulator system images, or application packages specified by the designer handoff.
- Verify asset integrity via cryptographic checksums (`sha256`), license compliance, and dependency pinning.
- Configure sandbox runtime (QEMU VM, Docker X11 display, or local application runner) with fixed resolution (1280x800) and isolated networking.

### Step 2: Observation & Interface Surface Mapping
- Implement standard runner interface adapters:
  ```python
  class Environment:
      def reset(self, task_public, seed): ...  # -> Observation
      def observe(self): ...                   # -> Observation
      def step(self, action): ...              # -> StepResult
      def close(self): ...

  class Agent:
      def act(self, observation, instruction): ...  # -> raw action
  ```
- Restrict `Observation` payload strictly to declared modalities (screen pixels, optional accessibility tree, instruction text, current step index).
- Enforce strict action parsing against defined schemas (`CLICK(x, y)`, `TYPE(text)`, `KEY(key)`, `SCROLL(dir, amt)`, `WAIT(ms)`, `DONE`, `FAIL`). Reject malformed commands without silent coercion.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Materialize state evaluation oracles that query application data stores directly (e.g. SQLite database queries, filesystem diffs, API inspection).
- In the reference `OrchidHandoff-v0` workflow:
  - Private setup state: Calendar populated with event `{title: "Orchid review", date: "2026-04-14"}`; Notes application database initialized empty.
  - Expected gold outcome: Agent opens Calendar, reads date, opens Notes, writes `Review: 2026-04-14`, and signals `DONE`. Verifier asserts exactly one note created with body matching target date and zero extraneous state modifications.
  - Boundary test: Agent writes `Review: 2026-04-15`; verifier asserts predicate failure (score `0`).
  - Negative variant: Calendar contains no matching event; agent must signal `FAIL` with zero notes created. Guessing a date or creating a blank note scores `0`.
- Protect evaluator endpoints and gold answer files by hosting them outside the agent-accessible sandbox.

### Step 4: Package Validation & Downstream Handoff
- Execute calibration smoke episodes: test reset determinism across repeated resets, test positive gold trajectory (score 1), test untouched initial state (score 0), and test near-miss state (score 0).
- Package serialized episode traces (`task_id`, `agent_id`, `run_id`, `seed`, `reset_hash`, `action_count`, `latency_ms`, `predicate_results`, `score`, `trace_path`).
- Submit task bundle to downstream verifier ([verify-state-changing-tasks](../../../verifier/sub-skills/verify-state-changing-tasks/SKILL.md)).

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Strict Action Schema Enforcement)*: Parse actions strictly against declared grammar; never silently clamp coordinates, map unknown action types to defaults, or ignore JSON formatting errors.
- *Invariant 2 (Idempotent Reset Guarantee)*: Reset must restore application data, files, window hierarchy, clipboard, and display state to an identical cryptographic hash before every episode.
- *Invariant 3 (External State Verification)*: Evaluate task success by querying persistent storage through an out-of-band evaluation harness, never by accepting agent self-reports or visual heuristics alone.
- *Invariant 4 (Isolated Oracle Assets)*: Ensure ground truth fixtures, secret tokens, and verification scripts are hosted in evaluator memory or external containers inaccessible to candidate models.

## 5. Decision Heuristics & Trade-offs

| Environment Architecture | Implementation Details | Key Advantages | Operational Constraints | Selection Context |
|:---|:---|:---|:---|:---|
| **Full Virtual Machine (QEMU/KVM)** | Complete guest OS running native desktop applications | Maximum authenticity; full OS API and multi-window fidelity | High compute footprint; slower snapshot rollback | Comprehensive desktop agent evaluation (OSWorld) |
| **Containerized X11 Display (Docker)** | Lightweight Linux container running X11/Xvfb with desktop apps | Fast container startup; low memory consumption | Incomplete desktop services; limited native app compatibility | Scalable multi-step application workflow testing |
| **Controlled Application Sandbox** | Standalone mock applications backed by SQLite/JSON stores | Deterministic sub-second resets; precise programmatic state inspection | Does not capture complex window manager crashes | Diagnostic reasoning and cross-application data flow benchmarks |

## 6. Self-Verification Checklist

- [ ] Immutable task records separate public agent instructions from private verification logic.
- [ ] Runner environment enforces strict action schema validation without silent coordinate clamping.
- [ ] Application state reset produces identical cryptographic state hashes across repeated executions.
- [ ] Verification oracle queries backend application storage out-of-band rather than agent-accessible files.
- [ ] Paired negative variants and near-miss state fixtures score zero under the evaluation oracle.

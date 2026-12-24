---
name: gui-benchmark-builder
description: Implement GUI benchmark specifications into reproducible virtual desktop environments, accessibility adapters, oracles, and task packages.
---

# Build GUI Benchmarks

The GUI benchmark builder materializes accepted interface design specifications into self-contained, reproducible task packages conforming to `contracts/task_package.md`. Builders instantiate realistic desktop operating system environments, implement mouse and keyboard automation adapters, construct robust state oracles, and package verification evidence.

- **References**: [source-provenance](references/source-provenance.md), [upstream-adaptation](references/upstream-adaptation.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Designer handoff specifications, OS container images, application deb/rpm packages, document fixtures, coordinate normalization schemes, and resource budgets from the accepted plan.

### Output Artifacts
- **Output Artifacts**: Self-contained task packages structured according to `contracts/task_package.md` (`task.toml`, `instruction.md`, `environment/`, `solution/`, `tests/`, `oracle.json`, `provenance.json`), passing `python3 contracts/validate_task_package.py <package>`, and builder report `BUILD.md` across sub-skills ([build-state-changing-tasks](sub-skills/build-state-changing-tasks/SKILL.md), [build-offline-trajectories](sub-skills/build-offline-trajectories/SKILL.md), [build-synthesized-tasks](sub-skills/build-synthesized-tasks/SKILL.md), [build-controlled-interventions](sub-skills/build-controlled-interventions/SKILL.md)).

### Role Boundary
- **Role Boundary**: Builds virtualized desktop runtimes, input automation adapters, and postcondition verification oracles.
  - *Mandatory Duties*: Instantiate reproducible X11/VNC or VM environments; implement standard mouse/keyboard input adapters (e.g. PyAutoGUI/xdotool); author reference GUI solutions operating strictly via public input channels; construct boundary controls; ensure clean desktop teardown.
  - *Strict Prohibitions*: Prohibited from issuing verification admission decisions (reserved for Verifier). Prohibited from granting shell backdoor privileges to bypass GUI interaction. Prohibited from modifying task scopes or quotas.

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Measure autonomous GUI agents on desktop visual perception, multi-window navigation, menu and dialog interaction, keyboard and mouse coordinate manipulation, and persistent system state mutations, as exercised by the built task packages.

### Observable Evidence
- **Observable Evidence**: Deterministic input event streams, captured screen frame sequences, verified filesystem and database state deltas, and rewards written to `/logs/verifier/reward.txt`.

### Construct Smells
- **Construct Smells**:
  - *Synthetic Coordinate Lists*: Simulating GUI interaction with an authored Python list of fake coordinates without running an actual rendered application.
  - *Blind Sleep Timing*: Relying on arbitrary `sleep(5)` timers rather than actively polling window readiness or process event loops.
  - *Privileged Shell Bypass*: Allowing reference solutions or agents to execute direct CLI commands to alter files when testing GUI visual manipulation.
  - *Host Resource Leakage*: Failing to isolate desktop container processes, risking host system interaction or credential leaks.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Deploy containerized virtual desktop environments (e.g., Ubuntu X11 with Xfce/Openbox, Xvfb, VNC). Preload desktop applications (LibreOffice, VS Code, GIMP) and document fixtures.
- Verify virtual display readiness (`xdpyinfo`) and window manager initialization before exposing interaction ports.

### Step 2: Observation & Interface Surface Mapping
- Expose standardized desktop interaction hooks: provide screenshot observation (via `scrot` or `mss`), accessibility tree dumps (via AT-SPI), and mouse/keyboard tools (`click`, `double_click`, `drag`, `type`, `hotkey`).
- Author `instruction.md` detailing user objectives, working file paths, and submission contracts without leaking target coordinate bounds.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Implement `tests/test.sh` to execute postcondition verifiers: inspect filesystem modifications, document hashes, SQLite databases, or application settings, capturing exit codes and writing the oracle-defined reward to `/logs/verifier/reward.txt`: gold `1.0`, nop `0.0`, boundary rewards as declared in `oracle.json` (partial credit allowed).
- Author reference solution under `solution/` executing clean GUI actions through the public input adapter.
- Author known-wrong boundary implementations under `boundary/` (e.g., clicking outside target widget bounds or omitting final save actions) and declare expected rewards in `oracle.json`.

### Step 4: Package Validation & Downstream Handoff
- Execute static package validation via `python3 contracts/validate_task_package.py <package>`.
- Run internal trial runs validating clean base failure, reference solution success, and boundary rejection. Compile `BUILD.md` and hand off to the Verifier.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Display Server Readiness Polling)*: Virtual displays (Xvfb/VNC) and desktop window managers must be polled for readiness (e.g. `xdpyinfo`, `xdotool getactivewindow`) before initiating agent interaction.
- *Invariant 2 (Public Input Adapter Parity)*: The reference solution must interact with the application strictly through public mouse and keyboard events without privileged shell shortcuts.
- *Invariant 3 (Spatial Coordinate Bounding)*: Graders must evaluate target widget bounding boxes with declared Euclidean or rectangular tolerance rather than single-pixel exactness.
- *Invariant 4 (Complete Environment Teardown)*: Kill all orphan application processes, background daemons, and virtual display servers between trials to prevent state contamination.

## 5. Decision Heuristics & Trade-offs

| Implementation Paradigm | Architecture & Infrastructure | Key Strengths | Limitations & Risks | Recommended Context |
|:---|:---|:---|:---|:---|
| **Containerized X11 Virtual Desktop** | Docker + Xvfb / X11vnc + PyAutoGUI input adapter | High realism; supports native Linux GUI apps; moderate resource footprint | Requires careful X-server lifecycle and display polling | End-to-end desktop workflow automation (OSWorld, CUA-Gym) |
| **Accessibility Tree Stream (AT-SPI)** | OS accessibility daemon serializing structured widget hierarchy | Precise element bounding boxes and semantic roles | Some custom canvas or Qt apps fail to expose full accessibility trees | Structured productivity and accessibility agent benchmarks |
| **Offline Action Trajectory Replayer** | Cached screenshot sequences with coordinate action annotations | Fast, zero runtime container overhead; 100% reproducible | Cannot evaluate dynamic multi-step recovery or live state mutations | Element localization, action prediction, and trajectory imitation |

## 6. Self-Verification Checklist

- [ ] Virtual display server initializes deterministically and passes readiness checks.
- [ ] Task package passes `validate_task_package.py` with zero errors.
- [ ] Reference solution executes strictly through public mouse/keyboard actions and scores 1.0.
- [ ] Boundary action sequence landing outside target bounds fails with expected reward.
- [ ] Virtual display, child applications, and temporary files terminate cleanly on teardown.

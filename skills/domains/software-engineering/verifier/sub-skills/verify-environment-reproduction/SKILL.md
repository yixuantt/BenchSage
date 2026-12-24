---
name: software-engineering-verify-environment-reproduction
description: Verify environment reproduction by replaying setup artifacts on clean pinned repositories and inspecting every required build and runtime gate.
---

# Verify Environment Reproduction Tasks

This procedure verifies environment-reproduction task packages by executing setup scripts and Dockerfiles in fresh, unpolluted container sandboxes and inspecting each declared probe gate independently.

- **References**: [source-evidence](../../references/source-evidence.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Environment-reproduction task packages (`task.toml`, `environment/`, `solution/setup.sh`, `boundary/`, `tests/test.sh`, `oracle.json`), base image digests, and declared probe gate thresholds.

### Output Artifacts
- **Output Artifacts**: Gate verification records documenting setup execution, package import checks, build outputs, smoke test results, and admission decisions in `VERIFY.md`.

### Role Boundary
- **Role Boundary**: Verifies reproduction artifacts independently from a clean state.
  - *Mandatory Duties*: Execute submitted setup scripts in cold-cache sandboxes; verify strict gate hierarchy (bootstrap, import, compile, smoke); verify source immutability.
  - *Strict Prohibitions*: Prohibited from scoring warmed-cache containers or interactive shell histories without replay. Prohibited from repairing defective setup scripts.

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Validate that the package reliably assesses an agent's ability to configure dependencies, toolchains, and build systems on authentic codebases.

### Observable Evidence
- **Observable Evidence**: Deterministic success across all ordered probe gates executed from a fresh container, zero source file modifications, and verified exit codes.

### Construct Smells
- **Construct Smells**:
  - *Warmed-Cache Contamination*: Environments that pass only because package caches or pre-installed libraries survived from earlier trials.
  - *Silent Script Failures*: Setup scripts that fail intermediate installation steps but exit with code 0.
  - *Source Tree Modification*: Scripts that modify repository code to bypass compilation or import checks.
  - *Unpinned Network Fetching*: Graders that fetch unpinned remote packages during verification.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Initialize an isolated container sandbox from the pinned base image digest with cold package caches and disabled external network access.
- Verify repository files match the pinned commit hash and wheelhouse contents are intact.

### Step 2: Declared Interface & Package Surface Audit
- Verify `instruction.md` states the required setup artifact format and probe expectations without leaking evaluator probes.
- Confirm agent write permissions are restricted to declared setup files.

### Step 3: Oracle & Boundary Controls Audit
- Replay reference `solution/setup.sh` in the clean container; verify bootstrap completes, modules import, compilation succeeds, and smoke tests pass (reward 1.0).
- Run `boundary/no_op.sh`: verify it fails at the import gate with reward 0.0.
- Run boundary scripts that modify source files: verify they are rejected by file integrity diff checks.

### Step 4: Package Validation & Downstream Handoff
- Verify container and filesystem state are completely reset after teardown.
- Log per-gate execution durations and diagnostic outcomes into `VERIFY.md`.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Cold Replay Requirement)*: Always replay setup artifacts in a clean sandbox with cold caches; interactive shell history alone is insufficient evidence.
- *Invariant 2 (Source Code Immutability)*: Graders must verify git diff of repository source code before and after setup; any source modification triggers immediate rejection.
- *Invariant 3 (Ordered Gate Hierarchy)*: Grader must evaluate gates sequentially (bootstrap -> import -> compile -> smoke); downstream gates must not run if prerequisite gates fail.
- *Invariant 4 (Offline Mirror Verification)*: Verify that all required dependencies exist within the local offline wheelhouse or base image before beginning trials.

## 5. Decision Heuristics & Trade-offs

| Verification Strategy | Execution Mechanics | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **Multi-Gate Container Replay** | Replay script in clean container, testing imports and smoke tests | Comprehensive validation of cold-cache setup | Container initialization overhead per trial | Library and CLI repository reproduction |
| **Dockerfile Build Verification** | Build submitted Dockerfile from scratch, inspecting layer exit codes | Captures complete OS and toolchain state | Docker daemon required; slower build iterations | Service deployment and containerization tasks |
| **Differential Diff Audit** | Audit filesystem changes against permitted setup surfaces | Prevents tampering with tests or source files | Does not test runtime behavior without execution | Pre-execution sanity checks on submitted scripts |

## 6. Self-Verification Checklist

- [ ] Task package passes `validate_task_package.py` validation.
- [ ] Reference setup script passes all probe gates in a fresh container with cold caches.
- [ ] No-op setup script fails at the import gate with reward 0.0.
- [ ] Scripts modifying repository source files are rejected by integrity diff checks.
- [ ] Container sandbox and package caches reset cleanly between trials.

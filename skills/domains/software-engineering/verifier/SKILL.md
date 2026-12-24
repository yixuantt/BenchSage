---
name: software-engineering-benchmark-verifier
description: Verify software-engineering benchmark packages using task-specific execution, counterexamples and reset evidence; route by the declared task mechanism.
---

# Verify Software-Engineering Packages

The software-engineering verifier executes independent, objective admission gate verification across all task packages produced by the builder, ensuring task reproducibility, construct validity, and robust oracle behavior before benchmark release.

- **Sub-skills**: [verify-environment-reproduction](sub-skills/verify-environment-reproduction/SKILL.md), [verify-executable-tasks](sub-skills/verify-executable-tasks/SKILL.md), [verify-issue-patch](sub-skills/verify-issue-patch/SKILL.md), [verify-specialized-objectives](sub-skills/verify-specialized-objectives/SKILL.md), [verify-stateful-interaction](sub-skills/verify-stateful-interaction/SKILL.md).
- **References**: [source-evidence](references/source-evidence.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Materialized task packages conforming to `contracts/task_package.md` (`task.toml`, `instruction.md`, `environment/`, `solution/`, `tests/`, `oracle.json`, `provenance.json`), `BUILD.md` reports, and declared gate rewards from the Builder.

### Output Artifacts
- **Output Artifacts**: Comprehensive verification report `VERIFY.md` documenting trial outcomes across all gates (Static, Build, Gold, Nop, Boundary, Reset, Visibility, Construct Validity), gate transition logs, and final package admission decisions (PASS / REJECT).

### Role Boundary
- **Role Boundary**: Verifies packages independently and renders objective admission verdicts.
  - *Mandatory Duties*: Execute dual-gate verification; test clean base and gold patch; execute no-op and boundary controls; verify atomic worktree and container resets; enforce construct validity gates.
  - *Strict Prohibitions*: Prohibited from authoring missing test files or fixing broken reference solutions (reserved for Builder). Prohibited from granting discretionary waivers for failing admission gates.

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: The benchmark measures software engineering abilities including multi-module bug repair, execution-grounded code synthesis, long-horizon stateful tool interaction, and reproducible repository environment construction.

### Observable Evidence
- **Observable Evidence**: Differential gate evidence: (1) Static validation passes cleanly; (2) Container image builds offline; (3) Clean base fails `FAIL_TO_PASS` and passes `PASS_TO_PASS`; (4) Reference solution passes both suites scoring 1.0; (5) No-op submission scores 0.0; (6) Boundary case is rejected scoring in `[0.0, 1.0)`; (7) State resets cleanly between trials.

### Construct Smells
- **Construct Smells**:
  - *Synthetic In-Memory Mocks*: Packages structured around standalone single-file scripts lacking repository dependencies.
  - *Trivial or Always-Green Base*: Tasks where `FAIL_TO_PASS` tests already pass on the base checkout before applying any fix.
  - *Harness Error Masking*: Test runners that swallow nonzero exit codes or report crashes as legitimate zero-reward agent failures.
  - *Protected Path Leakage*: Worktrees allowing agents to edit `tests/`, `solution/`, or `oracle.json` directly.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Validate task package structure using `python3 contracts/validate_task_package.py <package>`.
- Build the task container image in an isolated network sandbox, confirming zero unexpected egress and complete offline reproducibility.

### Step 2: Declared Interface & Package Surface Audit
- Inspect `instruction.md` against `task.toml` to ensure strict visibility boundary compliance: no references to hidden test names, gold patches, or evaluator scripts.
- Verify that agent execution tools operate strictly within the declared workspace paths.

### Step 3: Oracle & Boundary Controls Audit
- Run the Gold Gate: start at clean base, verify base fails `FAIL_TO_PASS`, apply reference solution via the production interface, restore trusted tests, and verify tests pass with reward 1.0.
- Run the Nop Gate: supply an empty/no-op submission and verify it receives reward 0.0 without harness errors.
- Run the Boundary Gate: apply declared boundary solutions (e.g., symptom-only patch, naive clamp) and verify the oracle rejects them with reward matching `oracle.json`.

### Step 4: Package Validation & Downstream Handoff
- Run the Reset Gate: verify worktree and container state are completely reset between trials without persistent residue.
- Run the Construct Validity Gate: re-check the designer's construct criteria against the built package — confirm the task targets an authentic multi-module repository, that `FAIL_TO_PASS`/`PASS_TO_PASS` semantics match the designer's dual-gate specification, and that the reference solution exhibits participant-interface parity with the agent's public tool surface; record pass/fail for each criterion.
- Compile execution traces and admission decisions into `VERIFY.md` and render the final admission verdict.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Base Test Falsification)*: The base repository checkout must fail all `FAIL_TO_PASS` tests. An already-passing base fails the Gold Gate immediately.
- *Invariant 2 (Trusted Test Restoration)*: Trusted test files must be dynamically restored from protected storage immediately before running grading commands.
- *Invariant 3 (Grader Exit Code Discipline)*: Grader crashes, container launch failures, and missing binaries must be classified as `harness_error`, never as candidate 0.0 score.
- *Invariant 4 (Complete Worktree Reset)*: Git worktree, temporary build artifacts, and container daemons must reset completely between trials.

## 5. Decision Heuristics & Trade-offs

| Verification Focus | Procedure & Method | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **Repository Patch & Regression** | Dual-gate base/gold evaluation via `verify-issue-patch` | Rigorous mathematical verification of defect repair | Build environment must be perfectly reproducible | Bug-fix and code repair task admission |
| **Executable Behavior & SPJ** | Isolated worker invocation via `verify-executable-tasks` | Precise input/output type and exception checks | Does not measure multi-module repository navigation | Algorithmic and function synthesis task admission |
| **Stateful Application & Database** | Persistent state query via `verify-stateful-interaction` | Verifies cumulative durable mutations and safety invariants | Higher test suite execution duration per trial | Workflow and interactive tool task admission |

## 6. Self-Verification Checklist

- [ ] Static validation passes via `validate_task_package.py` with zero errors.
- [ ] Clean base checkout fails `FAIL_TO_PASS` tests and passes `PASS_TO_PASS` regression tests.
- [ ] Reference gold solution scores 1.0 without private backdoors or side-door API calls.
- [ ] No-op submission scores 0.0 and declared boundary case fails with expected reward.
- [ ] Worktree, database, and container processes reset cleanly between consecutive execution trials.

---
name: software-engineering-verify-issue-patch
description: Verify repository repair packages through base/gold differential tests, protected-test restoration and parser-complete regression evidence.
---

# Verify Repository Issue-Patch Packages

This procedure verifies repository issue-repair task packages by executing dual-gate tests (base falsification and gold resolution), ensuring trusted test restoration, and verifying regression suite integrity.

- **References**: [source-evidence](../../references/source-evidence.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Issue-patch task packages (`task.toml`, `instruction.md`, `environment/`, `solution/solve.diff`, `boundary/`, `tests/test.sh`, `oracle.json`), base repository commits, test partitions (`FAIL_TO_PASS` and `PASS_TO_PASS`), and log parsers.

### Output Artifacts
- **Output Artifacts**: Gate verification records documenting base test failures, reference patch test passes, regression preservation, boundary rejections, and admission decisions in `VERIFY.md`.

### Role Boundary
- **Role Boundary**: Verifies bug-fix packages independently on clean repository worktrees.
  - *Mandatory Duties*: Execute dual-gate verification on unmodified base and reference patch; verify trusted test file restoration; test boundary patches; verify clean git worktree reset.
  - *Strict Prohibitions*: Prohibited from modifying test files to make reference patches pass. Prohibited from skipping regression suites.

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Validate that the package accurately measures multi-file repository navigation, bug localization, patch authoring, and regression avoidance.

### Observable Evidence
- **Observable Evidence**: Clean base fails all `FAIL_TO_PASS` tests and passes `PASS_TO_PASS`; reference patch applies cleanly and passes all `FAIL_TO_PASS` and `PASS_TO_PASS` tests (reward 1.0); boundary patch fails with reward in `[0.0, 1.0)`.

### Construct Smells
- **Construct Smells**:
  - *Already-Passing Base*: `FAIL_TO_PASS` tests that pass on the unmodified base revision, demonstrating no diagnostic power.
  - *Missing Regression Suites*: Packages with empty `PASS_TO_PASS` partitions, failing to verify that patches do not cause regressions.
  - *Ungrounded In-Memory Scripts*: Packages built around standalone single-file scripts without authentic repository dependencies.
  - *Unrestored Test Worktrees*: Graders executing test files from an agent-modified worktree without restoring trusted test files.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Initialize clean repository checkout at the pinned base commit within the task container.
- Confirm base build passes and test runner functions deterministically.

### Step 2: Declared Interface & Package Surface Audit
- Inspect `instruction.md` to ensure problem description does not leak reference patch diffs, fixed checkout details, or failing test names.
- Verify agent write permissions are restricted to repository source files.

### Step 3: Oracle & Boundary Controls Audit
- Base Gate: run evaluation tests on clean base; confirm all `FAIL_TO_PASS` tests fail and all `PASS_TO_PASS` tests pass.
- Gold Gate: apply reference `solution/solve.diff`, restore trusted test files from protected storage, run all tests; confirm all `FAIL_TO_PASS` and `PASS_TO_PASS` tests pass (reward 1.0).
- Nop Gate: run grader with no patch applied; confirm reward 0.0 is logged without harness crashes.
- Boundary Gate: apply declared boundary patch (e.g., symptom clamp); confirm the oracle rejects it with expected reward.

### Step 4: Package Validation & Downstream Handoff
- Reset Gate: verify worktree returns to clean commit state (`git clean -fd && git checkout -f`).
- Record per-gate test IDs, execution logs, and admission decisions in `VERIFY.md`.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Base Test Falsification)*: Expected `FAIL_TO_PASS` tests must fail on the clean base revision. An already-green test suite on base invalidates the task.
- *Invariant 2 (Trusted Test Restoration)*: Evaluation harnesses must overwrite the worktree's test files with protected trusted test copies immediately before running test commands.
- *Invariant 3 (Parsed Test ID Verification)*: Verification must parse individual test IDs from the test framework output (e.g., JUnit XML or pytest JSON); never rely on exit code alone or presence of the word "PASS".
- *Invariant 4 (Complete Worktree Reset)*: Reset worktree and kill orphan background processes between trials to prevent side-effects from leaking.

## 5. Decision Heuristics & Trade-offs

| Verification Strategy | Execution Mechanics | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **Dual-Gate Test Execution** | Evaluate base state (F2P fails, P2P passes) and patched state (both pass) | Rigorous mathematical verification of defect fix and regression safety | Requires working test suite and build environment | Standard repository issue repair tasks |
| **Two-Axis Constraint Testing** | Evaluate functional fix alongside explicit architectural constraint tests | Verifies both behavioral correctness and coding style/architectural rules | Higher authoring cost for constraint oracles | Controlled refactoring and constraint-compliance benchmarks |
| **Crash Signature Verification** | Execute reproducer script and verify absence of kernel/process crash | Suitable for crashes and memory bugs without formal unit test suites | Crash signatures can be non-deterministic if timing-dependent | Systems programming, kernel, and driver bug benchmarks |

## 6. Self-Verification Checklist

- [ ] Task package passes `validate_task_package.py` validation.
- [ ] Clean base checkout fails `FAIL_TO_PASS` tests and passes `PASS_TO_PASS` regression tests.
- [ ] Reference patch `solution/solve.diff` cleanly resolves all tests and scores 1.0.
- [ ] Grader restores trusted test files from protected storage before running tests.
- [ ] Boundary patch is rejected by the test oracle with declared failure reward.

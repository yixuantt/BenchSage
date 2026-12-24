---
name: software-engineering-verify-executable-tasks
description: Verify executable program submissions using isolated runtime, declared type/exception semantics and independent special-judge controls.
---

# Verify Executable Code and Special Judge Tasks

This procedure verifies executable task packages by running candidate code through isolated worker processes, enforcing exact type signatures and exception specifications, and validating special judge checker logic.

- **References**: [source-evidence](../../references/source-evidence.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Executable task packages (`task.toml`, `instruction.md`, `environment/`, `solution/`, `boundary/`, `tests/test.sh`, `oracle.json`), test fixtures, special judge checkers, and declared resource limits.

### Output Artifacts
- **Output Artifacts**: Gate verification records documenting compilation status, runtime exceptions, typed return values, special judge verdicts, and admission decisions in `VERIFY.md`.

### Role Boundary
- **Role Boundary**: Verifies executable programs and special judge oracles independently.
  - *Mandatory Duties*: Execute candidates in isolated subprocesses; verify exact type and exception semantics; validate special judges against valid alternative solutions and known invalid outputs.
  - *Strict Prohibitions*: Prohibited from importing untrusted candidate code into the grader process. Prohibited from replacing special judges with naive string equality checks.

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Validate that the package accurately measures algorithmic problem solving, function synthesis, or repository operations without false passes or oracle escapes.

### Observable Evidence
- **Observable Evidence**: Clean compilation, zero exit code, exact typed value match across all hidden cases, expected exception raising on boundary inputs, and positive special judge verdicts.

### Construct Smells
- **Construct Smells**:
  - *Grader Process Contamination*: Importing candidate code directly into the verifier process where it can modify test variables.
  - *Loose Type Coercion*: Accepting int `3` when float `3.0` is required, or treating boolean `True` as integer `1`.
  - *Flaky Special Judges*: Checker scripts that reject valid alternative algorithms or fail on boundary inputs.
  - *Silent Failure Swallowing*: Test harnesses that treat missing output files as empty or passing cases.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Verify toolchain container environment and compiler/interpreter versions.
- Confirm read-only input mounts for hidden test fixtures and write isolation for candidate outputs.

### Step 2: Declared Interface & Package Surface Audit
- Verify `instruction.md` provides unambiguous specifications for function names, parameter types, return formats, and exception rules.
- Confirm hidden evaluation test cases remain strictly isolated from public documentation.

### Step 3: Oracle & Boundary Controls Audit
- Execute reference solution in an isolated subprocess; verify it passes 100% of test cases and scores 1.0 within declared resource limits.
- Execute known-wrong boundary cases (e.g., constant return, wrong exception type, loose numeric precision) and verify the oracle rejects them with declared failure rewards.
- Test special judge checkers on valid alternative solutions to ensure the checker does not overfit to the reference structure.

### Step 4: Package Validation & Downstream Handoff
- Confirm worker processes terminate cleanly and memory/CPU limits are enforced.
- Record case-level execution outcomes and admission decisions in `VERIFY.md`.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Subprocess Isolation)*: Never import candidate modules into the main grader process; execute all candidate invocations in ephemeral subprocesses.
- *Invariant 2 (Strict Type Invariant)*: Enforce exact type checks (e.g., `type(value) is float and value == expected`) to prevent unwanted type coercion.
- *Invariant 3 (Hard Timeout Termination)*: Enforce operating system timeouts on all candidate execution runs to prevent infinite loops from hanging the harness.
- *Invariant 4 (Special Judge Calibration)*: Every special judge checker must be tested against both a known-good alternative solution and a known-wrong counterexample.

## 5. Decision Heuristics & Trade-offs

| Verification Strategy | Execution Mechanics | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **Isolated Subprocess Unit Runner** | Launch ephemeral subprocess per test case with piped stdin/stdout | Fast, clean memory boundaries, stack trace capture | Process fork overhead across thousands of cases | Discrete function and algorithmic synthesis |
| **Compiled Special Judge Checker** | Grader runs trusted checker program against candidate output | Verifies complex structural properties and approximations | Authoring bugs in checker script can compromise oracle | Combinatorial problems and graph algorithms |
| **Differential Oracle Verification** | Grader runs candidate and reference against generated fuzzed inputs | Broad behavioral coverage; catches subtle edge bugs | Requires high-performance reference solver | Parsers, serializers, and mathematical engines |

## 6. Self-Verification Checklist

- [ ] Task package passes `validate_task_package.py` validation.
- [ ] Grader executes candidate code in an ephemeral subprocess with hard timeout caps.
- [ ] Reference solution passes 100% of hidden test cases within performance budgets.
- [ ] Boundary implementations (e.g., constant return, wrong exception type) fail with expected reward.
- [ ] Special judge checkers are verified against valid alternative implementations.

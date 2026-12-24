---
name: build-executable-software-tasks
description: Materialize executable code tasks with explicit input/output records, isolated toolchains, robust candidate parsing, meaningful tests, judge protocols, and reproducible result exports.
---

# Build Executable Code Tasks

The executable-tasks builder packages code synthesis, function implementation, and repository CLI tasks into self-contained packages with isolated compiler/interpreter toolchains, deterministic test harnesses, and robust special judges.

- **References**: [executable-source-formats](../../references/executable-source-formats.md), [specialized-oracles](../../references/specialized-oracles.md), [source-provenance](../../references/source-provenance.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Problem statements, input/output schemas, public test cases, hidden evaluation test suites, special judge algorithms, resource caps, and toolchain versions from the designer handoff.

### Output Artifacts
- **Output Artifacts**: Task package directory conforming to `contracts/task_package.md` containing `instruction.md`, `environment/` (pinned toolchain image), `tests/test.sh` (isolated runner and judge), `solution/` (reference code), `boundary/` (faulty implementations), and `oracle.json`.

### Role Boundary
- **Role Boundary**: Materializes execution toolchains, candidate import adapters, and special judge checkers.
  - *Mandatory Duties*: Execute candidates in ephemeral subprocesses/containers; enforce strict CPU, memory, and timeout limits; parse candidate outputs with type checking; record granular per-test results.
  - *Strict Prohibitions*: Prohibited from importing untrusted candidate code into the grader process. Prohibited from modifying test suites dynamically during evaluation.

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Reify algorithmic, functional, and repository execution tasks that objectively measure program synthesis, constraint satisfaction, and edge-case correctness.

### Observable Evidence
- **Observable Evidence**: Successful compilation/import, exact typed value matches across all hidden test cases, expected exception raising on boundary inputs, and affirmative checker verdicts.

### Construct Smells
- **Construct Smells**:
  - *In-Process Code Import*: Importing candidate modules directly into the grader process (`importlib.import_module`), allowing malicious code to alter test fixtures or access grader variables.
  - *Fuzzy String Matching*: Comparing numeric or structured outputs via substring matching (`str(expected) in output`) instead of strict type and value deserialization.
  - *Unbounded Execution*: Running candidate programs without memory and CPU limits, allowing infinite loops to hang the evaluation harness.
  - *Single-Case Overfitting*: Providing test harnesses that evaluate only a single test case, rewarding hardcoded solutions.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Construct container environment with pinned compiler/interpreter versions (e.g., Python 3.12, Rust 1.80, Node 20, OpenJDK 21).
- Set up isolated directory mounts: read-only input mount for test cases and isolated writable directory for candidate output.

### Step 2: Observation & Interface Surface Mapping
- Author `instruction.md` detailing the required function signature, file path, CLI arguments, return types, and example inputs/outputs.
- Provide public test fixtures in the agent workspace while keeping hidden evaluation suites mounted only at evaluation time.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Implement `tests/test.sh` invoking an isolated worker process that runs candidate code against the complete hidden test suite.
- Implement special judges for non-unique outputs (e.g., verifying graph properties, valid orderings, or numeric tolerance bands).
- Author reference solution under `solution/` verifying it passes 100% of test cases.
- Author negative controls under `boundary/` (e.g., solution returning constant value, solution failing negative zero handling) and record expected failure in `oracle.json`.

### Step 4: Package Validation & Downstream Handoff
- Validate task package using `python3 contracts/validate_task_package.py <package>`.
- Confirm reference solution scores 1.0 and boundary cases score within `[0.0, 1.0)`.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Subprocess Isolation)*: Untrusted candidate code must always execute in an ephemeral subprocess or sandbox; never execute user code within the main grader process.
- *Invariant 2 (Strict Type Deserialization)*: Compare outputs using strict typed deserialization (e.g., JSON or native type parsing). Do not accept `3` when `3.0` float is required.
- *Invariant 3 (Hard Timeout Enforcement)*: Enforce timeout at the operating system level (e.g., `timeout -s KILL 10s`) to prevent runaway processes from blocking harness workers.
- *Invariant 4 (Complete Failure Reporting)*: Distinguish syntax/compilation errors, runtime exceptions, timeouts, memory exhaustions, and assertion failures cleanly in telemetry logs.

## 5. Decision Heuristics & Trade-offs

| Runner Architecture | Execution Mechanics | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **Subprocess Test Runner** | Isolated Python/Node subprocess executing typed assertion script | Low latency, lightweight, language-native stack traces | OS-level isolation only; shared host kernel | Discrete algorithmic and unit function tasks |
| **Containerized Micro-Sandbox** | Ephemeral Docker container with restricted namespaces and cgroups | Complete filesystem and network isolation; robust security | Higher per-test container startup latency | Untrusted code execution and repository CLI tasks |
| **Special Judge Harness** | Dedicated compiled checker validating structural invariants | Supports arbitrary valid answers and approximation problems | Requires authoring robust trusted validator logic | Optimization, parsing, and graph theory tasks |

## 6. Self-Verification Checklist

- [ ] Task package passes `validate_task_package.py` with zero errors.
- [ ] Grader executes candidate code in an isolated subprocess with explicit resource and timeout limits.
- [ ] Reference solution passes 100% of hidden test cases within performance budgets.
- [ ] At least one boundary control is verified to fail expected edge cases.
- [ ] Oracles perform strict type and value comparisons without substring shortcuts.

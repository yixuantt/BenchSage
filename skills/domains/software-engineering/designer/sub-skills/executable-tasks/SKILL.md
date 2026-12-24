---
name: design-executable-software-tasks
description: Design code-generation and repository-operation tasks whose outputs are executed under a declared contract, with objective, semantic, or hybrid oracles selected to match the claim.
---

# Design Executable Code and Repository-Use Tasks

Executable code tasks evaluate an agent's capability to generate functional programs, implement functions, execute repository operations, or use domain-specific languages (SQL, HDL, DSL) where success is verified through program execution against deterministic test suites or special judges.

- **References**: [executable-worked-design](../../references/executable-worked-design.md), [source-provenance](../../references/source-provenance.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Capability claims covering code synthesis, algorithm implementation, or CLI tool execution; language and runtime specifications; problem descriptions; input/output constraints; and evaluation resource budgets.

### Output Artifacts
- **Output Artifacts**: Formal task specifications including input/output schemas, test fixture suites (public examples, hidden edge cases, adversarial inputs), execution contracts, special judge definitions, and builder handoff documents.

### Role Boundary
- **Role Boundary**: Specifies problem representations, execution boundaries, and evaluation oracles.
  - *Mandatory Duties*: Formulate precise input/output type contracts; design comprehensive hidden test suites; define resource limits (timeout, memory, process caps); specify special judge checkers where exact matching is insufficient.
  - *Strict Prohibitions*: Prohibited from implementing sandbox runners or container environments (reserved for Builder). Prohibited from evaluating submissions (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate functional correctness, boundary-case handling, algorithmic efficiency, and constraint compliance in executable programs and repository CLI invocations.

### Observable Evidence
- **Observable Evidence**: Clean compilation/import, zero exit code, exact match on typed output values, expected exception types on invalid inputs, and validation by domain-specific special judges.

### Construct Smells
- **Construct Smells**:
  - *Surface Syntax Grading*: Assessing code quality via raw string matching or AST similarity rather than behavioral execution against test cases.
  - *Missing Boundary Controls*: Test suites that test only happy paths, allowing incomplete implementations to score 100%.
  - *Unchecked Exceptions*: Accepting programs that crash or terminate abnormally without verifying that the required exception type was raised.
  - *Hidden Test Leakage*: Including evaluation test inputs or oracle references inside agent-visible instructions or examples.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Select programming problems or repository operations with disclosed provenance and licensing. Pin language runtime versions, compilers, and core dependencies.
- Define standard execution environments: memory limits, CPU quotas, process isolation, and filesystem boundaries.

### Step 2: Observation & Interface Surface Mapping
- Author complete problem statements specifying function signatures, parameter types, return contracts, and behavioral requirements.
- Provide public example test cases illustrating expected behavior while keeping comprehensive edge cases in hidden evaluation suites.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Construct layered test cases: standard valid cases, numeric boundaries, type invariants, scale/performance inputs, and adversarial inputs.
- Implement special judges for problems with multiple valid outputs (e.g., graph embeddings, valid topological sorts, mathematical approximations).
- Author reference implementations to validate that tests are solvable and author known-wrong negative controls (e.g., constant return, naive greedy solution) that fail boundary tests.

### Step 4: Package Validation & Downstream Handoff
- Verify reference solutions pass 100% of test cases within execution limits.
- Package problem specifications, test cases, and judge definitions into the builder handoff package.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Execution-Only Truth)*: Functional correctness must be established exclusively through sandboxed execution; never use static text similarity or model-based grading as a substitute for runnable code verification.
- *Invariant 2 (Strict Type Integrity)*: Oracles must verify exact return types (e.g., distinguishing integer `3` from float `3.0`, and rejecting boolean subclasses where integers are required).
- *Invariant 3 (Resource Limit Enforcement)*: Every execution must enforce hard CPU, memory, and timeout caps to detect infinite loops, memory leaks, and algorithmic inefficiencies.
- *Invariant 4 (Isolated Worker Execution)*: Never import or evaluate untrusted candidate submissions directly inside the grader process; execute submissions in ephemeral subprocesses.

## 5. Decision Heuristics & Trade-offs

| Oracle Architecture | Core Mechanism | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **Exact Unit Test Oracle** | Run isolated test suite comparing returned values against expected values | Deterministic, fast, language-native tooling | Cannot evaluate problems with multiple valid outputs | Algorithmic tasks, function synthesis, data transformation |
| **Special Judge / Property Checker** | Trusted checker script verifies validity of output properties | Supports arbitrary valid outputs, approximations, and heuristics | Checker bugs can invalidate results; higher authoring effort | Graph theory, combinatorial optimization, numerical math |
| **Differential Testing Oracle** | Compare candidate output against reference solution across seeded inputs | Broad coverage of input space; automated fuzzing | Requires high-performance trusted reference implementation | Compilers, parsers, cryptographic primitives |

## 6. Self-Verification Checklist

- [ ] Problem statement specifies complete input/output types, edge cases, and exception specifications.
- [ ] Hidden test suite contains standard cases, boundary limits, and adversarial inputs.
- [ ] Reference implementation solves 100% of test cases within declared memory and timeout budgets.
- [ ] Negative controls confirm that trivial or buggy solutions fail expected boundary cases.
- [ ] Grader executes submissions in isolated workers with strict timeout and process isolation.

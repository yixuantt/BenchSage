---
name: design-issue-to-patch-benchmark
description: Design repository issue-resolution tasks from pinned source states with an implementable patch interface, hidden regression oracle, defensible splits, and clear resolution metrics.
---

# Design Repository Issue-to-Patch Tasks

Issue-to-patch tasks evaluate an agent's capability to read natural language issue descriptions, localize defects across multi-module codebases, implement corrective patches, and preserve all existing repository behaviors without introducing regressions.

- **References**: [issue-patch-worked-design](../../references/issue-patch-worked-design.md), [source-provenance](../../references/source-provenance.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Real-world open-source repositories, historical bug reports, pull request threads, commit histories, build definitions, and regression test suites.

### Output Artifacts
- **Output Artifacts**: Structured issue instance specifications including canonical repository URL, immutable base commit hash, problem statement, fail-to-pass test specifications, pass-to-pass regression suites, reference patch, and builder handoff protocol.

### Role Boundary
- **Role Boundary**: Defines issue selection criteria, test partition contracts, and evaluation metrics.
  - *Mandatory Duties*: Ground tasks in authentic repositories with interacting invariants; define dual-gate test partitions (`FAIL_TO_PASS` and `PASS_TO_PASS`); ensure issue text does not leak the fix.
  - *Strict Prohibitions*: Prohibited from building container images or packaging task directories (reserved for Builder). Prohibited from running verification trials (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate real-world software engineering bug fixing: codebase exploration, root-cause localization, patch synthesis, and regression testing under realistic constraints.

### Observable Evidence
- **Observable Evidence**: Applied patch resolves all `FAIL_TO_PASS` tests (transitioning from failing to passing) while all `PASS_TO_PASS` regression tests remain passing.

### Construct Smells
- **Construct Smells**:
  - *Synthetic In-Memory Mocks*: Evaluating code repair on isolated single-file scripts without realistic dependencies or repository context.
  - *Already-Passing Base*: `FAIL_TO_PASS` tests that pass on the unmodified base revision, demonstrating no diagnostic power.
  - *Regressive Patches*: Fixes that resolve the reported issue but break existing functionality, scoring falsely high without regression gates.
  - *Solution Leaks in Problem Statement*: Problem descriptions that quote the exact fix commit, mention private test names, or include pre-written patch diffs.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Identify resolved defect instances in authentic repositories (e.g., `requests`, `flask`, `pydantic`, `httpx`). Pin repository URL and immutable base commit.
- Verify repository buildability and test execution determinism at the base commit.

### Step 2: Observation & Interface Surface Mapping
- Extract the problem description from the original issue or PR description, removing any references to the eventual fix commit, merged PR diff, or author solution.
- Define agent interface: workspace root, allowed git commands, file editing capabilities, and execution environment limits.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Partition test changes into `FAIL_TO_PASS` (tests demonstrating the bug and expected resolution) and `PASS_TO_PASS` (regression tests ensuring untouched features remain operational).
- Verify base revision: unmodified repository must fail `FAIL_TO_PASS` and pass `PASS_TO_PASS`.
- Apply reference gold patch: repository must pass both `FAIL_TO_PASS` and `PASS_TO_PASS`.
- Construct negative controls: no-op patch must fail `FAIL_TO_PASS`; symptom-only patch must fail regression checks.

### Step 4: Package Validation & Downstream Handoff
- Group instances by repository for train/test splits to ensure model generalization across unseen codebases.
- Hand off structured task specification to the Builder.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Base Test Falsification)*: The base commit must deterministically fail the `FAIL_TO_PASS` test suite. If base passes, discard the instance immediately.
- *Invariant 2 (Regression Suite Coverage)*: Never evaluate patches with empty `PASS_TO_PASS` suites; an empty regression suite cannot establish regression safety.
- *Invariant 3 (Test Restoration)*: Evaluation harnesses must restore trusted test files before running oracles to prevent agents from modifying test assertions to pass.
- *Invariant 4 (Isolated Worktree Execution)*: Worktree state, temporary build files, and container processes must be completely reset between evaluation trials.

## 5. Decision Heuristics & Trade-offs

| Mining Paradigm | Core Mechanism | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **Historical PR Extraction (SWE-bench)** | Mine merged bug-fix PRs and associated tests from GitHub | High realism, authentic developer discussions and code | High curation effort; environments may fail to build over time | Large-scale software engineering benchmark suites |
| **Controlled Bug Injection (SWE-smith)** | Procedurally mutate AST nodes to inject boundary and logic bugs | Highly controllable defect types and difficulty gradients | May not match human mistake distributions | Targeted language and compiler diagnostic benchmarks |
| **Multi-Language Cross-Porting** | Port verified issue patterns across programming languages | Enables cross-lingual capability comparisons | Requires deep idiom adaptation per target language | Multilingual software engineering benchmarks |

## 6. Self-Verification Checklist

- [ ] Problem statement describes the defect without leaking the solution patch or failing test names.
- [ ] Base revision is verified to fail `FAIL_TO_PASS` tests and pass `PASS_TO_PASS` regression suites.
- [ ] Reference patch cleanly resolves `FAIL_TO_PASS` tests with zero regression failures.
- [ ] Train/test splits cluster instances by repository to prevent data contamination.
- [ ] Task specification specifies immutable base commit and trusted test restoration requirements.

---
name: build-issue-to-patch-benchmark
description: Turn an issue-to-patch design into pinned task rows, reproducible repository images, protected tests, a patch runner, explicit resolution scores, and verified artifacts.
---

# Build Repository Issue-to-Patch Tasks

The issue-patch builder turns repository bug designs into reproducible task packages. Builders freeze authentic software codebases, extract dual-gate evaluation test partitions, implement git patch application runners, and configure regression test oracles conforming to `contracts/task_package.md`.

- **References**: [source-provenance](../../references/source-provenance.md), [specialized-oracles](../../references/specialized-oracles.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Canonical repository URL, pinned immutable base commit, natural language problem statement, `FAIL_TO_PASS` test additions, `PASS_TO_PASS` regression tests, reference fix patch, and licensing metadata.

### Output Artifacts
- **Output Artifacts**: Self-contained task package directory containing `task.toml`, `instruction.md`, `environment/` (Dockerfile and workspace checkout), `tests/test.sh` (git patch runner and test invoker), `solution/solve.diff` (reference patch), `boundary/` (faulty patches), and `oracle.json`.

### Role Boundary
- **Role Boundary**: Materializes repository files, executes patch application routines, and runs test oracles.
  - *Mandatory Duties*: Verify base revision determinism; package patch runner with git apply and fallback strategies; enforce dual-gate test execution; record source provenance.
  - *Strict Prohibitions*: Prohibited from altering the problem statement to include patch diffs or test names. Prohibited from certifying verification admission decisions.

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Reify codebase bug-repair tasks that evaluate multi-file navigation, code comprehension, targeted patch authoring, and regression avoidance.

### Observable Evidence
- **Observable Evidence**: Applied patch applies cleanly to base checkout via `git apply`, all `FAIL_TO_PASS` tests pass, all `PASS_TO_PASS` regression suites remain green, and reward 1.0 is logged to `/logs/verifier/reward.txt`.

### Construct Smells
- **Construct Smells**:
  - *Synthetic In-Memory Mocks*: Authoring tasks around 30-line standalone scripts without authentic repository context or dependencies.
  - *Symptom-Only Clamps*: Solutions that bypass the core logic defect by catching generic exceptions or clamping outputs at the surface level.
  - *Regressive Passes*: Awarding full credit to patches that resolve the target issue but fail existing repository regression tests.
  - *Unclean Worktree Residue*: Allowing test run artifacts or candidate changes to persist across evaluation trials, contaminating subsequent runs.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Materialize target repository at the pinned base commit within `environment/workspace`.
- Build the container environment with all runtime dependencies pre-installed and verify the repository build passes offline.

### Step 2: Observation & Interface Surface Mapping
- Author `instruction.md` presenting the issue description, repository layout, and instructions for producing a unified diff patch (`git diff > /workspace/patch.diff`).
- Keep evaluation test files and reference patch strictly outside the agent-visible workspace.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Implement `tests/test.sh`:
  - Reset git worktree to clean base commit (`git checkout -f && git clean -fd`).
  - Apply the submitted patch using `git apply --check` and `git apply`.
  - Dynamically mount trusted evaluation test files.
  - Run `FAIL_TO_PASS` and `PASS_TO_PASS` test suites using native test frameworks (e.g., `pytest`, `cargo test`, `mvn test`).
  - Safely capture test exit status and write reward `1.0` or `0.0` to `/logs/verifier/reward.txt`.
- Author reference solution under `solution/solve.diff` and verify full test resolution.
- Author negative controls under `boundary/` (e.g., empty patch, symptom-only clamp) and record expected failures in `oracle.json`.

### Step 4: Package Validation & Downstream Handoff
- Validate package structure with `python3 contracts/validate_task_package.py <package>`.
- Perform trial run verifying base fails, reference passes, and boundary fails as declared.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Base Test Falsification)*: The base repository checkout must fail all `FAIL_TO_PASS` tests before any patch is applied.
- *Invariant 2 (Trusted Test Restoration)*: Evaluation tests must be restored from trusted storage immediately before test execution; never execute tests from a worktree that the agent had write access to.
- *Invariant 3 (Atomic Worktree Reset)*: Ensure `git checkout -f` and `git clean -fd` execute prior to and following every trial to prevent residual build artifacts or file changes.
- *Invariant 4 (Patch Format Discipline)*: Graders must handle standard unified diffs cleanly, supporting whitespace adjustments while rejecting malformed or out-of-tree diff hunks.

## 5. Decision Heuristics & Trade-offs

| Mining Paradigm | Construction Workflow | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **Verified Fix Inversion (SWE-bench)** | Extract resolved PR diff and test diff from repository history | Authentic bugs and developer workflows; high ecological validity | Complex dependency setup per repo; historical build drift | General software engineering benchmark suites |
| **Semantic Defect Injection (SWE-smith)** | Inject boundary/logic mutations into clean pinned codebase | Highly controllable bug types; 100% buildable base state | Synthetic mutations may not reflect real user bug patterns | Focused diagnostic evaluation of reasoning limits |
| **Multi-Service Reproduction** | Package multi-service application with integration test harness | Measures distributed system bug repair and interaction | High resource footprint; container orchestration overhead | Complex microservice and backend debugging tasks |

## 6. Self-Verification Checklist

- [ ] Task package passes `validate_task_package.py` with zero errors.
- [ ] Base revision is verified to fail `FAIL_TO_PASS` tests and pass `PASS_TO_PASS` regression suites.
- [ ] Reference patch `solution/solve.diff` passes all tests cleanly and scores 1.0.
- [ ] Boundary patch `boundary/symptom_clamp.diff` is rejected by the test oracle.
- [ ] Evaluation script cleanly restores trusted tests and resets git worktree state.

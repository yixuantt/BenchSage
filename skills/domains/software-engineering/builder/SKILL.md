---
name: software-engineering-benchmark-builder
description: Materialize a software-engineering benchmark handoff as reproducible task data, isolated execution, trusted oracles, checked outputs, and an auditable release.
---

# Build Software-Engineering Benchmarks

The software-engineering builder materializes accepted design specifications into self-contained, reproducible task packages conforming to `contracts/task_package.md`. Builders instantiate realistic runtime environments, implement execution adapters, construct robust test oracles, and package verification evidence without privileged side-door shortcuts.

- **Sub-skills**: [build-environment-reproduction](sub-skills/build-environment-reproduction/SKILL.md), [build-executable-tasks](sub-skills/build-executable-tasks/SKILL.md), [build-issue-patch](sub-skills/build-issue-patch/SKILL.md), [build-stateful-interaction](sub-skills/build-stateful-interaction/SKILL.md).
- **References**: [environment-source-map](references/environment-source-map.md), [executable-source-formats](references/executable-source-formats.md), [source-provenance](references/source-provenance.md), [specialized-oracles](references/specialized-oracles.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Designer handoff specifications, repository URLs and pinned commits, environment recipes, problem statements, test partitions (`FAIL_TO_PASS` and `PASS_TO_PASS`), tool schemas, and resource budgets from the accepted plan.

### Output Artifacts
- **Output Artifacts**: Self-contained task packages structured according to `contracts/task_package.md` (`task.toml`, `instruction.md`, `environment/`, `solution/`, `tests/`, `oracle.json`, `provenance.json`), passing `python3 contracts/validate_task_package.py <package>`, and handoff report `BUILD.md`.

### Role Boundary
- **Role Boundary**: Materializes task instances, freezes dependencies, and implements execution hooks.
  - *Mandatory Duties*: Freeze deterministic Dockerfiles/images; author unambiguous participant instructions; implement reference solutions operating exclusively through the public interface; construct boundary cases; record cryptographic provenance.
  - *Strict Prohibitions*: Prohibited from issuing verification verdicts or certifying admission passes (reserved for Verifier). Prohibited from altering macro plan quotas or domain scopes. Prohibited from embedding solution hints or test files into agent-visible workspaces.

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: The benchmark measures software engineering abilities including multi-module bug repair, execution-grounded code synthesis, long-horizon stateful tool interaction, and reproducible repository environment construction.

### Observable Evidence
- **Observable Evidence**: Deterministic execution logs, test outputs captured through standard exit codes, state deltas in persistent stores, and verified reward files written to `/logs/verifier/reward.txt`.

### Construct Smells
- **Construct Smells**:
  - *Privileged Reference Bypass*: Gold solutions that read private verifier files, modify test assertions, or bypass standard submission APIs.
  - *Ungrounded In-Memory Mocks*: Replacing authentic multi-module repositories with standalone scripts to reduce packaging effort.
  - *Always-Zero or Always-Pass Oracles*: Test runners that exit with code 0 regardless of test failures, or crash and report false negatives.
  - *Unpinned Environment Drift*: Dockerfiles relying on floating package tags (e.g., `latest`) or pulling unpinned remote dependencies during grading.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Clone or materialize the target repository at the pinned immutable commit.
- Author reproducible container recipes in `environment/` with hard-pinned base images, package managers, and library dependencies. Verify offline buildability.

### Step 2: Observation & Interface Surface Mapping
- Author `instruction.md` providing unambiguous task requirements, working directory paths, tool conventions, and submission contracts. Ensure no references to private test names or hidden files leak into instructions.
- Configure `task.toml` declaring `agent_visible.paths` and security isolation rules (e.g., `--network=none`, CPU/memory limits).

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Implement `tests/test.sh` to execute evaluation suites within the sandbox, guarding `$?` to reliably capture exit codes and writing the oracle-defined reward to `/logs/verifier/reward.txt`: gold `1.0`, nop `0.0`, boundary rewards as the numeric values declared in `oracle.json` (partial credit allowed).
- Author reference solution under `solution/` operating strictly through the declared participant submission interface.
- Author known-wrong boundary implementations under `boundary/` (e.g., symptom-only patch, naive clamp) and record expected failure rewards in `oracle.json`.
- Record source licenses, commit hashes, and build metadata in `provenance.json`.

### Step 4: Package Validation & Downstream Handoff
- Execute static package validation: `python3 contracts/validate_task_package.py <package>`.
- Run internal trial runs validating that the clean base state fails, reference solution passes, and boundary controls fail as declared in `oracle.json`.
- Document build details in `BUILD.md` and hand off to the Verifier.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Verifier-Time Test Mount)*: Test suites and reference solutions must mount dynamically at verification time; never bake protected assets into the agent-facing container image.
- *Invariant 2 (Grader Exit Code Guarding)*: Capture `$?` immediately following test execution. A harness crash or missing binary must produce `harness_error`, never a synthetic 0.0 agent failure.
- *Invariant 3 (Participant Interface Parity)*: The reference gold solution must solve the task using the exact public interface, permissions, and tool surface provided to evaluated models.
- *Invariant 4 (Mandatory Boundary Cases)*: Every task package must declare at least one plausible known-wrong boundary case in `oracle.json` with an expected reward in `[0.0, 1.0)`.

## 5. Decision Heuristics & Trade-offs

| Implementation Paradigm | Structure & Workflow | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **Issue-Patch Package** | Pinned repo + `test_patch.diff` + `solution/solve.diff` | Authentic bug repair; clear dual-gate test partition | Requires complex build environment setup per repo | Repository defect repair benchmarks |
| **Executable Task Package** | Self-contained script/module + isolated runner + special judge | Low runtime footprint; fast evaluation cycles | Limited to discrete, algorithmic, or CLI operations | Code synthesis, algorithm, and unit tasks |
| **Stateful Interaction Package** | Persistent database/service + multi-turn API harness + state verifier | Measures end-to-end multi-step planning and tool recovery | High state reset overhead; service orchestration complexity | Workflow automation and interactive tool agents |

## 6. Self-Verification Checklist

- [ ] Task package passes `python3 contracts/validate_task_package.py <package>` with zero errors.
- [ ] Base revision fails `FAIL_TO_PASS` tests and passes `PASS_TO_PASS` regression tests.
- [ ] Reference solution executes strictly through the public participant interface and scores 1.0.
- [ ] At least one boundary control is implemented and scores within declared `[0.0, 1.0)` range.
- [ ] Container recipe builds completely offline without unpinned remote dependencies.

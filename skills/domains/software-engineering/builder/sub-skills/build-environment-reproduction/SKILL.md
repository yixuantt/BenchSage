---
name: build-environment-reproduction-benchmark
description: Turn pinned repositories and environment-design tasks into isolated setup workspaces, reproducible build probes, trajectory or artifact adapters, and layered environment scores.
---

# Build Repository Environment-Reproduction Tasks

The environment-reproduction builder constructs reproducible workspaces, base container images, and probe harnesses to evaluate whether an agent can configure, install, and bootstrap complex software repositories from raw source checkouts.

- **References**: [environment-source-map](../../references/environment-source-map.md), [source-provenance](../../references/source-provenance.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Repository source archives, pinned commit hashes, system prerequisite lists, base distribution requirements, installation documentation, and probe gate contracts from the designer handoff.

### Output Artifacts
- **Output Artifacts**: Self-contained task packages containing base container environments, offline package caches/wheelhouses, probe execution scripts (`tests/test.sh`), reference bootstrap solutions (`solution/setup.sh`), negative controls, and `oracle.json` gate declarations.

### Role Boundary
- **Role Boundary**: Implements container environments, package mirrors, and verification probe runners.
  - *Mandatory Duties*: Provision offline package mirrors; implement ordered probe checkers (bootstrap, import, compile, smoke); record exact file hashes; implement clean container teardown.
  - *Strict Prohibitions*: Prohibited from evaluating submissions interactively without fresh container replay. Prohibited from modifying repository source code to make builds pass.

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Reify environment reproduction tasks assessing system package management, compiler toolchain setup, dependency conflict resolution, and build automation.

### Observable Evidence
- **Observable Evidence**: Deterministic success across sequential probe gates executing in an ephemeral container, confirmed by exit code 0 and presence of compiled artifacts.

### Construct Smells
- **Construct Smells**:
  - *Ungrounded Trajectory Scoring*: Scoring interactive shell history without replaying the extracted bootstrap script in a completely fresh sandbox.
  - *Unpinned Network Downloads*: Fetching packages from live PyPI, npm, or GitHub releases during grading, introducing non-deterministic network flakes.
  - *False-Zero Exit Traps*: Build commands that fail or emit error messages but exit with code 0 due to missing shell error traps (`set -e`).
  - *Source Tree Contamination*: Allowing setup scripts to patch or rewrite repository source files instead of properly configuring build environments.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Materialize target repository at the pinned immutable commit in `environment/workspace`.
- Build base container image with necessary system compilers and tools. Populate offline dependency caches (e.g., local wheelhouse, vendored tarballs) and disable public network access.

### Step 2: Observation & Interface Surface Mapping
- Expose workspace files and setup documentation (README, INSTALL, pyproject.toml) to the agent.
- Author `instruction.md` stating the target installation outcome (e.g., compile library, make CLI executable, pass import probe) and the expected submission artifact (`setup.sh` or `Dockerfile`).

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Implement `tests/test.sh` that launches an ephemeral sandbox, executes the submitted setup script, and sequentially checks probe gates (bootstrap exit, module import, compile artifact existence, smoke test).
- Author reference solution (`solution/setup.sh`) that installs dependencies from the offline cache and successfully passes all probe gates.
- Author negative controls (`boundary/no_op.sh` failing import gate; `boundary/corrupt_source.sh` modifying source files and failing validation).

### Step 4: Package Validation & Downstream Handoff
- Run static package validation: `python3 contracts/validate_task_package.py <package>`.
- Validate that the reference solution passes in a clean container and boundary controls fail as declared.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Cold Cache Replay)*: Always evaluate the submitted setup artifact by executing it in a clean container with cold caches; never score the interactive exploration shell directly.
- *Invariant 2 (Offline Dependency Closure)*: Every required dependency must be present in the pinned base image or local offline wheelhouse; network access during grading is prohibited.
- *Invariant 3 (Ordered Probe Hierarchy)*: Probes must execute in strict order: bootstrap execution -> library import -> build output -> smoke test. If a prerequisite probe fails, grading halts immediately.
- *Invariant 4 (Exit Code Verification)*: Use `set -e` and explicit return code traps in `test.sh` to ensure commands that fail are not masked by trailing commands.

## 5. Decision Heuristics & Trade-offs

| Implementation Paradigm | Core Mechanism | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **Offline Wheelhouse Bootstrap** | Pre-downloaded package wheelhouse with local pip/conda install | 100% offline and deterministic; zero network dependency | Curating complete wheelhouses requires upfront build effort | Python/Node library setup benchmarks |
| **Dockerfile Image Synthesis** | Agent generates complete Dockerfile; grader builds and runs container | Comprehensive isolation; captures complete OS-level changes | Docker daemon build overhead; complex caching semantics | Systems engineering and service containerization |
| **Multi-Stage Script Replay** | Agent produces shell script; grader replays across ordered checkpoints | Granular per-stage failure attribution and timing diagnostics | Requires fine-grained checkpoint harness authoring | Multi-step build pipelines (configure, make, install) |

## 6. Self-Verification Checklist

- [ ] Task package passes `validate_task_package.py` validation.
- [ ] Base container image contains all required system tools and offline dependency mirrors.
- [ ] Reference setup script passes all probe gates in a fresh container.
- [ ] No-op setup script fails at the import probe gate with reward 0.0.
- [ ] Grading script safely captures exit codes and writes deterministic reward values.

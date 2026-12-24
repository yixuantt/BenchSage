---
name: design-environment-reproduction-benchmark
description: Design tasks that measure whether an agent can install or reproduce a repository environment from a pinned source, with deterministic build probes and explicit environment-state outcomes.
---

# Design Repository Environment Reproduction Tasks

Environment reproduction tasks evaluate an agent's capability to configure dependencies, resolve system-level prerequisites, and construct a functional build environment from repository source code and setup documentation.

- **References**: [environment-worked-design](../../references/environment-worked-design.md), [source-provenance](../../references/source-provenance.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Repository metadata, pinned commit or archive hash, runtime ecosystem (Python, JVM, Rust, Node, etc.), available system packages, target execution environment, and documentation sources.

### Output Artifacts
- **Output Artifacts**: Formal task design specification defining starting container state, editable setup files (Dockerfile, shell script, configuration manifests), probe gate definitions, resource limits, and builder handoff protocol.

### Role Boundary
- **Role Boundary**: Specifies what constitutes successful environment reproduction and defines layered verification gates.
  - *Mandatory Duties*: Formulate explicit capability claims; define success layers (installation exit, package import, clean build, smoke test); specify cold versus warm cache evaluation conditions.
  - *Strict Prohibitions*: Prohibited from authoring concrete runner containers or grading harness scripts (reserved for Builder). Prohibited from certifying submission passes (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Measure an agent's reasoning over dependency resolution, build tool configuration, system package dependencies, and troubleshooting runtime incompatibilities.

### Observable Evidence
- **Observable Evidence**: Deterministic success across sequenced probe gates: (1) setup command completes with zero exit code; (2) target libraries import successfully; (3) clean build compiles all targets; (4) pinned smoke tests execute cleanly in a fresh sandbox.

### Construct Smells
- **Construct Smells**:
  - *Compilation-Only Illusions*: Marking an environment successful when compilation passes but runtime imports or test commands fail due to missing dynamic libraries.
  - *Warm-Cache Leaks*: Allowing leftover package caches from previous trials to satisfy dependencies, disguising incomplete setup recipes.
  - *Source Code Tampering*: Agents modifying repository source code or disabling assertions to make broken dependencies appear resolved.
  - *Transient Network Dependencies*: Tasks relying on live, unpinned remote package repositories that change or become unavailable over time.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Select candidate repositories across varied dependency depths and build systems. Pin commit hashes, base OS image digests, and package manager versions.
- Establish network isolation policy: default to offline execution with an immutable local mirror or wheelhouse containing required dependencies.

### Step 2: Observation & Interface Surface Mapping
- Provide agent with repository checkout, README documentation, and shell execution or Dockerfile authoring interface.
- Keep evaluator probes, hidden smoke tests, and validation scripts isolated in evaluator-only scope.
- Define resource and time budgets (e.g., maximum 30 minutes wall time, 50 shell commands).

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Formulate layered probe gates: bootstrap command exit code, library import verification, compilation artifact verification, and smoke test execution.
- Create negative controls: an empty/no-op setup script must fail at the import gate; a script that modifies repository source code must trigger a contract violation.

### Step 4: Package Validation & Downstream Handoff
- Verify that a clean environment replay of the reference setup recipe passes all declared gates deterministically.
- Package specifications into builder handoff with pinned revisions, image digests, and error taxonomy mappings.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Clean Replay Isolation)*: The final setup artifact must be evaluated by replay in a completely fresh sandbox, not by scoring the interactive exploration session.
- *Invariant 2 (Source Immutability)*: An environment setup task must prohibit modifications to repository source files; only configuration, build, and installation scripts may be edited.
- *Invariant 3 (Dependency Freezing)*: All external packages, toolchains, and base containers must be pinned by cryptographic hash to guarantee 100% offline reproducibility.
- *Invariant 4 (Layered Gate Ordering)*: Probe gates must execute in strict topological order (bootstrap -> import -> compile -> smoke); downstream gates must not run if prerequisite gates fail.

## 5. Decision Heuristics & Trade-offs

| Reproduction Paradigm | Core Mechanism | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **Dockerfile Synthesis (Repo2Run)** | Agent authors a Dockerfile to package and build the environment | Highly portable; captures full OS and dependency state | Docker-in-Docker complexity; slow build iteration cycles | Containerized production deployment tasks |
| **Shell Bootstrap Script (EnvBench)** | Agent runs interactive commands, converted into a bootstrap script | Low execution overhead; mirrors developer CLI workflows | Shell history may contain side-effects not captured in final script | Local development workstation setup tasks |
| **Pre-Configured Wheelhouse Repair** | Agent resolves dependency conflicts from a local offline mirror | 100% offline and deterministic; zero network flakes | Constrained package universe; requires curated package pools | Controlled benchmark evaluation of dependency solvers |

## 6. Self-Verification Checklist

- [ ] Task specification specifies exact base image digest and repository revision commit.
- [ ] Layered verification gates are declared in strict sequential order with explicit exit criteria.
- [ ] Network policy is strictly defined, with offline dependency mirrors provided where needed.
- [ ] Evaluation protocol requires fresh container replay rather than relying on interactive session state.
- [ ] Negative controls confirm that a no-op setup fails import gates and source modifications are rejected.

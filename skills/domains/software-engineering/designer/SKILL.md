---
name: software-engineering-benchmark-designer
description: Select and specify software-engineering benchmark methods, transforming capability questions into rigorous task specifications, interaction contracts, oracles, comparisons, and builder handoffs.
---

# Design Software-Engineering Benchmarks

The software-engineering designer specifies benchmark items assessing models and autonomous agents operating on code, repositories, tools, applications, and runtime environments. Ground all designs in authentic software engineering complexity with interacting multi-module invariants and realistic execution semantics.

- **References**: [environment-worked-design](references/environment-worked-design.md), [executable-worked-design](references/executable-worked-design.md), [issue-patch-worked-design](references/issue-patch-worked-design.md), [source-provenance](references/source-provenance.md), [stateful-worked-design](references/stateful-worked-design.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Capability claim, target population of repositories or software problems, language and ecosystem requirements, evaluation budgets (steps, time, tokens), and macro quotas from `contracts/plan.schema.json`.

### Output Artifacts
- **Output Artifacts**: Formal plan specification with selected method sub-skills ([issue-to-patch](sub-skills/issue-to-patch/SKILL.md), [executable-tasks](sub-skills/executable-tasks/SKILL.md), [stateful-interaction](sub-skills/stateful-interaction/SKILL.md), or [environment-reproduction](sub-skills/environment-reproduction/SKILL.md)), task item schemas, source provenance mappings, reference solutions, oracle specifications, split manifests, and builder handoff documentation.

### Role Boundary
- **Role Boundary**: Defines macro constructs, interaction protocols, and admission contracts; specifies what constitutes valid observable evidence.
  - *Mandatory Duties*: Ground tasks in authentic repositories; define clear episode start and stop rules; specify fail-to-pass and pass-to-pass criteria; document deduplication and data contamination boundaries.
  - *Strict Prohibitions*: Prohibited from implementing concrete container images or packaging final task directories (reserved for Builder). Prohibited from certifying gate passes or running verifier trials (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate software engineering abilities including multi-module bug repair, execution-grounded code synthesis, long-horizon stateful tool interaction, and reproducible repository environment construction.

### Observable Evidence
- **Observable Evidence**: Differential unit/integration test results (`FAIL_TO_PASS` transitioning to pass while `PASS_TO_PASS` remains green), clean compilation and execution exit codes, verified state mutations in persistent stores, and deterministic build probe outcomes.

### Construct Smells
- **Construct Smells**:
  - *Synthetic In-Memory Mocks*: Evaluating code repair on standalone single-file scripts without repository context or dependency ecosystems.
  - *Trivial Assertion Bypasses*: Oracles accepting hardcoded return values, constant mocks, or superficial exception suppression without fixing underlying defects.
  - *Contaminated Regressions*: Test suites that pass on the unmodified buggy base state, failing to prove that the proposed patch caused the fix.
  - *Uncalibrated Flakiness*: Non-deterministic network dependencies or timing races disguised as model capability failures.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Select authentic target repositories exhibiting real-world ecosystem complexity (e.g., `requests`, `flask`, `express`, `click`, `pydantic`). Pin immutable commit hashes or archive checksums. Verify licensing terms and record repository provenance.
- Define initial environment state: base container image, runtime version, toolchain, and dependency isolation boundaries.

### Step 2: Observation & Interface Surface Mapping
- Define what the agent observes at turn zero (problem statement, allowed documentation, public repository files) and what remains strictly hidden (gold patch, private test implementations, evaluator probes).
- Establish legal interaction protocols: shell commands, file modifications, git operations, API calls, and step/time limits. Specify network access policies (defaulting to disabled network).

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Construct dual-gate test oracles: specify `FAIL_TO_PASS` tests that reliably fail on the clean base revision and pass after applying the reference repair, alongside `PASS_TO_PASS` regression tests that remain green across both states.
- Author negative controls: define expected outcomes for an empty/no-op submission (0.0 reward) and at least one plausible wrong boundary fix (symptom-only clamp or superficial patch).

### Step 4: Package Validation & Downstream Handoff
- Validate schema compliance against `contracts/plan.schema.json`. Verify that sub-skill routing aligns with the intended capability track.
- Assemble the builder handoff package: task metadata, pinned revisions, oracle algorithms, split groupings, and acceptance test fixtures.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Base State Falsification)*: The unmodified base repository must fail all designated `FAIL_TO_PASS` tests. An already-green test suite on base invalidates the evaluation item entirely.
- *Invariant 2 (Regression Preservation)*: All existing `PASS_TO_PASS` suites must pass on both the clean base and the reference repaired state. A patch that fixes a bug but introduces a regression must score 0.0.
- *Invariant 3 (Leakage Boundary Enforcement)*: Never expose gold patch diffs, hidden test files, or evaluator-only inspection scripts in the agent-visible workspace or environment prompt.
- *Invariant 4 (Split Grouping Integrity)*: Instances originating from the same repository or issue family must not cross train/evaluation splits, preventing memorization of repository-specific patterns.

## 5. Decision Heuristics & Trade-offs

| Design Paradigm | Core Mechanism | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **Verified Fix Inversion (SWE-bench)** | Mine historical resolved issues and PR patches from open-source repos | Authentic developer issues, natural language problem statements | Heavy mining and environment reproduction overhead; selection bias | Benchmarking real-world bug fixing at scale |
| **Semantic Defect Injection (SWE-smith)** | Procedurally inject controlled mutations and boundary bugs into clean repos | Precise control over bug type, difficulty, and failure modes | May produce synthetic failure signatures if not carefully filtered | Systematic diagnostic testing across language features |
| **Multi-Service Environment Reproduction** | Evaluate ability to configure, install, and bootstrap complex services | Measures practical DevOps and systems administration abilities | High compute cost per trial; container caching variance | Systems engineering and environment configuration tasks |

## 6. Self-Verification Checklist

- [ ] Target repositories possess authentic multi-module structure, existing build definitions, and comprehensive test suites.
- [ ] Task specifications cleanly separate agent-visible problem statements from hidden evaluation tests.
- [ ] Base revision is verified to fail `FAIL_TO_PASS` tests and pass `PASS_TO_PASS` regression suites.
- [ ] Planned splits group instances by repository to prevent cross-split data leakage.
- [ ] Builder handoff document contains pinned revisions, licenses, and deterministic evaluation contracts.

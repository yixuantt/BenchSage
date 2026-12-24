---
name: build-bounded-workspace-runtime
description: Implement reproducible agent workspaces with resettable data, explicit tool contracts, bounded rollouts, traces, and source-grounded scoring.
---

# Build Bounded Research Workspaces

This procedure guides builders in materializing bounded multi-source research workspace task packages conforming to `contracts/task_package.md`. Builders configure containerized multi-surface environments (scientific PDFs, SQLite databases, tabular spreadsheets, API mocks), implement typed tool interfaces, enforce execution and timeout budgets, and capture comprehensive interaction traces.

- **References**: [source-workflows](../../references/source-workflows.md), [worked-implementations](../../references/worked-implementations.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Designer workspace specifications (SurfaceJoin `S-03` schema), multi-surface file bundles (PDFs, database tables, knowledge graphs), tool schemas, step budgets, and evaluation rubrics.

### Output Artifacts
- **Output Artifacts**: Complete task package conforming to `contracts/task_package.md`, containing `task.toml`, `instruction.md`, `environment/` (Dockerfile, database seeding scripts, local tool services), `tests/test.sh` (multi-surface grader), `solution/` (reference multi-tool trajectory), `boundary/` (faulty or partial joins), and `oracle.json`.

### Role Boundary
- **Role Boundary**: Implements containerized workspace environments, tool adapters, and automated state/trace evaluation scripts.
  - *Mandatory Duties*: Encapsulate workspace lifecycle methods (`prepare`, `observe`, `step`, `reset`, `close`); enforce network and permission boundaries; capture detailed interaction traces (actions, arguments, outputs, timestamps); implement atomic reset mechanisms.
  - *Strict Prohibitions*: Prohibited from altering designer research hypotheses or modifying scenario scoring formulas. Prohibited from certifying verification admission decisions (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate cross-modal evidence joins, tool navigation, relational database queries, and document synthesis within bounded research workspaces.

### Observable Evidence
- **Observable Evidence**: Grader scripts independently verify that agent submissions provide correct answers joined from multiple surfaces, trace logs confirm execution of required tools, and the workspace resets to identical initial checksums.

### Construct Smells
- **Construct Smells**:
  - *Single-Surface Trivial Shortcuts*: Designing workspaces where the entire task can be solved by inspecting a single text file, rendering other surfaces superfluous.
  - *Uncalibrated Tool Zoo*: Flooding the environment with dozens of unneeded tools without clear schemas or error contracts, testing tool prompt parsing rather than research reasoning.
  - *Persistent State Contamination*: Permitting database tables or workspace files modified by an agent during one trial to persist into subsequent trials.
  - *Conflating Tool Crashes with Agent Mistakes*: Recording agent failure when a local mock service crashes or throws an unhandled server exception.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Materialize scientific documents, SQLite database files, and mock service daemons into `environment/workspace/`.
- Verify database integrity and record baseline pre-run cryptographic hashes of all workspace files.

### Step 2: Observation & Interface Surface Mapping
- Author `instruction.md` presenting the research question, required output format, and allowed tool endpoints (`query_db`, `read_paper`, `get_table`).
- Ensure reference answers, gold join mappings, and private evaluation scripts reside strictly in protected directories (`/solution/`, `/tests/`).

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Implement `tests/test.sh`:
  - Enforce `set -eo pipefail`.
  - Validate submitted answer against ground-truth cross-surface join.
  - Parse tool trace logs: verify queries were dispatched to required surfaces.
  - Write outcome reward (`1.0` or `0.0`) to `/logs/verifier/reward.txt`.
- Author reference solution under `solution/` achieving full credit.
- Author negative boundary controls under `boundary/` (e.g., omitting required database join, citing unverified values) and verify expected failure rewards in `oracle.json`.

### Step 4: Package Validation & Downstream Handoff
- Validate package structure with `python3 contracts/validate_task_package.py <package>`.
- Perform trial run verifying base falsification, reference passage, and boundary rejection.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Cross-Surface Join Necessity)*: Every task must require extracting and combining facts from at least two distinct evidence surfaces; tasks solvable through a single surface violate construct validity.
- *Invariant 2 (Atomic Workspace Reset)*: All modified files, database rows, and background daemon states must be completely reset to initial digests between evaluation episodes.
- *Invariant 3 (Structured Tool Error Handling)*: Mock tools must return structured error payloads upon malformed inputs; harness or daemon exceptions must be trapped and classified as `harness_error`, not agent failure.
- *Invariant 4 (Topic-Family Split Isolation)*: Workspaces derived from the same scientific domain, dataset family, or laboratory must remain within a single split partition.

## 5. Decision Heuristics & Trade-offs

| Research Benchmark Paradigm | Evidence Mechanics | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **Frozen Local Academic Corpus Retrieval** | Index curated papers locally with fixed document IDs and pre-computed qrels | 100% reproducible, zero web drift, deterministic ranking and aspect recall | Does not model dynamic web exploration or evolving scientific discovery | Systematic literature search, retrieval-augmented generation (RAG) |
| **Structured Systematic Comparison Synthesis** | Agents populate relational database tables from multi-paper comparisons | Exact schema/relational evaluation, deterministic field-level scoring | Requires structured schemas; does not evaluate long-form narrative prose | Meta-analyses, clinical trial comparisons, parameter extraction |
| **Fact-Checked Rubric with Grounded Citations** | Long-form report evaluated via atomic checklists and citation entailment checks | Evaluates deep scientific writing, nuance, and evidence attribution | Requires fine-grained rubric authoring and citation span resolution | Comprehensive literature reviews, scientific grant/report synthesis |

## 6. Self-Verification Checklist

- [ ] Task packaging conforms strictly to `contracts/task_package.md`.
- [ ] Task requires joining evidence across multiple distinct surfaces (documents, databases, tools).
- [ ] Tool error payloads and execution traces are captured in structured audit logs.
- [ ] Atomic reset procedures restore the environment completely between evaluation runs.
- [ ] Reference trajectory passes all checks with 1.0 reward and negative controls fail cleanly.

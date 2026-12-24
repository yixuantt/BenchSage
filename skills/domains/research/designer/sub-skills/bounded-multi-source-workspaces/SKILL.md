---
name: bounded-multi-source-workspace-design
description: Design reproducible research-agent tasks over controlled environments that combine files, documents, structured data, and tools.
---

# Design Bounded Multi-Source Research Workspaces

Bounded multi-source workspace tasks evaluate an agent's capability to orchestrate research workflows across heterogeneous evidence surfaces—combining raw scientific papers, relational databases, experimental spreadsheets, local API tools, and code execution environments. Tasks enforce explicit cross-surface evidence joins, tool boundaries, and reproducible environment resets.

- **References**: [source-provenance](../../references/source-provenance.md), [stress-test-extensions](../../references/stress-test-extensions.md), [worked-designs](../../references/worked-designs.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Research capability claims, heterogeneous source datasets (PDF document collections, SQLite databases, CSV tables, knowledge graphs), tool schemas, execution budgets, and evaluation quotas.

### Output Artifacts
- **Output Artifacts**: Workspace scenario specifications detailing initial filesystem snapshots, tool definitions, cross-surface join requirements, expected state assertions, scoring rubrics, and builder handoff documentation for [build-bounded-workspace-runtime](../../../builder/sub-skills/build-bounded-workspace-runtime/SKILL.md).

### Role Boundary
- **Role Boundary**: Defines workspace evidence dependencies, tool affordances, and evaluation metrics.
  - *Mandatory Duties*: Decompose research claims into necessary cross-surface joins; specify exact tool and API schemas; establish deterministic reset contracts; define negative controls for unavailable or distractor sources.
  - *Strict Prohibitions*: Prohibited from provisioning container images or implementing mock server daemons (reserved for Builder). Prohibited from certifying verification admission decisions (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate multi-source evidence routing, relational data extraction, synthesis across disparate scientific representations, and tool-mediated hypothesis testing.

### Observable Evidence
- **Observable Evidence**: Successful join of facts originating from multiple distinct evidence surfaces (e.g., matching a paper's experimental parameter to a database trial ID), verified state updates in persistent stores, valid tool call traces, and correct final structured deliverables.

### Construct Smells
- **Construct Smells**:
  - *Single-Surface Trivial Shortcuts*: Designing workspaces with multiple tools where the entire task can be solved by inspecting a single text file, rendering other surfaces superfluous.
  - *Uncalibrated Tool Zoo*: Flooding the environment with dozens of unneeded tools without clear schemas or error contracts, testing tool prompt parsing rather than research reasoning.
  - *Persistent State Contamination*: Permitting database tables or workspace files modified by an agent during one trial to persist into subsequent trials.
  - *Conflating Tool Crashes with Agent Mistakes*: Recording agent failure when a local mock service crashes or throws an unhandled server exception.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Curate multi-surface scientific assets: PDF papers, relational databases (SQLite), experimental datasets, and knowledge graphs.
- Record cryptographic hashes of all initial seed files and databases.

### Step 2: Observation & Interface Surface Mapping
- Define turn-zero observations: problem prompt, initial workspace files, and allowed tool endpoints (`query_database`, `search_papers`, `execute_script`).
- Ensure hidden gold answers and private verification scripts remain strictly outside the agent workspace.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Construct composite evaluation oracles:
  - Deliverable accuracy: exact field matching or numeric tolerance on the final synthesized report or data table.
  - Process fidelity: verify tool traces confirm queries were dispatched to required surfaces.
- Author negative controls: an empty submission scores 0.0; queries omitting required database joins must fail boundary checks.

### Step 4: Package Validation & Downstream Handoff
- Group workspaces by underlying research problem to prevent template leakage across splits.
- Hand off workspace manifests, tool contracts, and evaluation rubrics to the Builder.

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

- [ ] Task requires joining evidence across multiple distinct surfaces (documents, databases, tools).
- [ ] Initial workspace files, databases, and tool schemas have verified cryptographic checksums.
- [ ] Tool error payloads and execution traces are captured in structured audit logs.
- [ ] Atomic reset procedures restore the environment completely between evaluation runs.
- [ ] Reference trajectory passes all checks with 1.0 reward and negative controls fail cleanly.

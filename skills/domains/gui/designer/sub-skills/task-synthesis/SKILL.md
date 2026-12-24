---
name: design-generated-gui-tasks
description: Design composed and synthesized GUI task suites with verifier-first construction, DAG dependencies, and rejection rules.
---

# Design Synthesized and Composed GUI Tasks

The GUI task synthesis designer specifies methodologies for programmatically composing, generating, and scaling desktop and mobile benchmark suites using verifier-first principles, formal dependency grammars, and rigorous rejection filters.

- **References**: [method-comparisons](../../references/method-comparisons.md), [source-provenance](../../references/source-provenance.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: UI primitive operation libraries, environment grammars, initial state templates, composition DAG rules, and target distribution bounds.

### Output Artifacts
- **Output Artifacts**: Synthesized task specifications, primitive operation dependency graphs (`create-folder -> move -> rename`), verifier-first state predicates, rejection taxonomy manifests, and builder handoffs ([build-synthesized-tasks](../../../builder/sub-skills/build-synthesized-tasks/SKILL.md)).

### Role Boundary
- **Role Boundary**: Defines task generation grammars, composition DAGs, and programmatic rejection rules.
  - *Mandatory Duties*: Construct verifier-first primitives with explicit pre/postconditions; compose tasks into valid dependency DAGs; reject unsolvable, ambiguous, circular, or trivial candidate tasks; author negative controls; seal evaluation splits.
  - *Strict Prohibitions*: Prohibited from packaging runtime environments or running generator scripts (reserved for Builder). Prohibited from certifying verification admission passes (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate agent multi-step planning, sub-goal composition, parameter binding, and complex desktop manipulation across scaled procedural task spaces.

### Observable Evidence
- **Observable Evidence**: Deterministic fulfillment of all composed state predicates (e.g. `exists(Archive)`, `exists(Archive/Q2-report.txt)`, `not exists(Inbox/report.txt)`), file content integrity, and zero extraneous filesystem changes.

### Construct Smells
- **Construct Smells**:
  - *Ungrounded Model-to-Model Feedback*: Relying on LLM-generated instructions paired with LLM-generated judges without independent programmatic ground-truth checks.
  - *Unreachable Goal Inconsistencies*: Synthesizing tasks where prerequisite files or applications are absent from the initial environment.
  - *Zero-Depth Composition*: Producing tasks that collapse into single isolated clicks without compositional dependencies.
  - *Synthetic Task Contamination*: Allowing synthesized training trajectories or prompt variations to leak into the sealed test partition.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Author a library of atomic desktop UI primitives (e.g., create-folder, move-file, rename-file, edit-document, adjust-setting).
- Define pre-conditions, state transition mutations, post-conditions, and cleanup hooks for each primitive.

### Step 2: Observation & Interface Surface Mapping
- Construct task candidate instances: sample valid DAGs of primitives (e.g. `create-folder(Archive) -> move(report.txt, Archive) -> rename(Archive/report.txt, Q2-report.txt)`).
- Generate unambiguous natural language user instructions corresponding to terminal DAG goals while keeping authoring metadata hidden from the agent.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Programmatically construct conjunctive postcondition predicates: `exists(Archive) AND exists(Archive/Q2-report.txt) AND NOT exists(Inbox/report.txt) AND bytes_unchanged`.
- Execute automated sanity tests: unmodified initial state must fail; missing source file candidate must be rejected during generation rather than passed downstream.

### Step 4: Package Validation & Downstream Handoff
- Partition synthesized instances by primitive lineage, template family, and application state before benchmark release.
- Assemble builder handoff with generator parameters, DAG grammars, rejection logs, and acceptance verification fixtures.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Verifier-First State Construction)*: Every synthesized task must define independent, programmatic state predicates before generating natural language instructions.
- *Invariant 2 (Acyclic Dependency Composition)*: Task primitive graphs must be validated as directed acyclic graphs (DAGs) without conflicting state mutations or race conditions.
- *Invariant 3 (Rejection Filter Enforcement)*: Candidate tasks with unmet preconditions, ambiguous goals, or missing source assets must be rejected automatically during synthesis.
- *Invariant 4 (Conjunctive Goal Scoring)*: Composed goals must be scored as the strict conjunction of all required postconditions; intermediate partial credit must not pass incomplete workflows.

## 5. Decision Heuristics & Trade-offs

| Synthesis Paradigm | Composition Mechanism | Key Strengths | Limitations & Risks | Recommended Context |
|:---|:---|:---|:---|:---|
| **Verifier-First Primitive Composition (Crab)** | Composes verified subtask DAGs with formal pre/post conditions | 100% verifiable ground truth; mathematically tractable difficulty | Requires extensive authoring of verified primitive libraries | Large-scale multi-step desktop and office automation benchmarks |
| **Trajectory Mining & Perturbation (AgentSynth)** | Mines recorded human/agent traces and introduces localized edits | High realism; reflects authentic user interaction workflows | May inherit idiosyncratic human errors or ambiguous states | Workflow variation and trajectory-grounded task scaling |
| **Adaptive Difficulty Frontier Sampling (CUA-Gym)** | Dynamically samples tasks near agent capability thresholds (p~0.5) | Highly efficient for model training and boundary mapping | Alters evaluation distribution; requires frozen test sets for fair scoring | Model capability frontier exploration and diagnostic profiling |

## 6. Self-Verification Checklist

- [ ] All synthesized tasks are generated with verifier-first programmatic postconditions.
- [ ] Task primitive dependency graphs are verified acyclic without conflicting writes.
- [ ] Automated rejection filters discard ambiguous, unsolvable, or trivial candidates.
- [ ] Evaluation score enforces strict conjunction across all required sub-goal predicates.
- [ ] Test splits cluster instances by primitive template and application family.

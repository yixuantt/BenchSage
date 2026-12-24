---
name: gui-verify-synthesized-tasks
description: Verify composed and generated GUI tasks for setup feasibility, inspectable predicates and independent verifier sensitivity.
---

# Verify Synthesized GUI Tasks

The synthesized GUI task verifier certifies programmatically generated and composed benchmark suites by validating dependency graph reachability, state predicate sensitivity, and independent oracle isolation.

## 1. Scope & Contracts

### Input Context
- **Input Context**: Synthesized task packages from the builder ([build-synthesized-tasks](../../../builder/sub-skills/build-synthesized-tasks/SKILL.md)), domain verifier entry ([domain entry](../../SKILL.md)), operation dependency graphs, initial environment fixtures, and evaluation guidelines from the [hybrid oracle](../../../../../verifier/references/oracles/hybrid-oracle.md).

### Output Artifacts
- **Output Artifacts**: Synthesized task verification certificates (`verification_audit.json`), dependency DAG cycle validation logs, predicate sensitivity matrices, and rejection audit summaries.

### Role Boundary
- **Role Boundary**: Audits feasibility, reachability, and correctness of programmatically synthesized GUI tasks.
  - *Mandatory Duties*: Verify that operation graphs are strictly acyclic and preconditions are satisfied before task execution; confirm that postcondition predicates evaluate against persistent storage rather than superficial checks; ensure untouched initial states and negative mutations evaluate to score 0.0; audit candidate rejection logs.
  - *Strict Prohibitions*: Prohibited from certifying tasks solely on the basis of LLM generator self-attestation. Prohibited from relaxing predicate strictness for complex synthesized pipelines. Prohibited from building task graphs (reserved for Builder).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Measure composed multi-step desktop task execution across applications and state operations — the capability admitted synthesized-task packages must genuinely exercise as legitimate, solvable challenges.

### Observable Evidence
- **Observable Evidence**: Verified DAG reachability, zero cycles, clean precondition validation logs, verified oracle rejection of defective states, and lineage-disjoint split distributions.

### Construct Smells
- **Construct Smells**:
  - *Circular Operation Dependency*: Operation graphs where task steps depend cyclically on each other, rendering the workflow unexecutable.
  - *Always-True Predicates*: Synthesis generating tautological verification checks that pass regardless of whether the agent modified state.
  - *Tolerated Precondition Failures*: Silently ignoring missing initial assets instead of formally rejecting the candidate task during synthesis.
  - *Blind Generator Endorsement*: Accepting candidate benchmark tasks simply because an LLM evaluator assigned a high naturalness score.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Load candidate task packages, generator manifests, dependency DAG specifications, and private oracle definitions.
- Inspect task dependency structures: verify topological ordering, check that each prerequisite operation precedes dependent steps, and confirm absence of circular references.

### Step 2: Declared Interface & Package Surface Audit
- Verify initial state materialization: confirm that initial filesystem directories, files, database records, and application windows match task specifications.
- Verify that candidate tasks with missing initial assets are formally rejected with recorded reason codes (e.g. `rejected:precondition_missing`).

### Step 3: Oracle & Boundary Controls Audit
- Validate the verification oracle on the reference Archive filesystem composition:
  - Initial setup: `Inbox/report.txt` present; directory `Archive` absent.
  - Case 1 (Valid Execution): Replay reference sequence creating `Archive`, moving `Inbox/report.txt` into `Archive`, and renaming to `Q2-report.txt` with content SHA-256 preserved. Verifier evaluates all 4 predicates (`Archive` exists, destination file exists, source absent, content bytes unchanged) -> score = 1.0.
  - Case 2 (Copy Instead of Move): Destination file created but source file remains in `Inbox`. Verifier asserts source-absence predicate failure -> score = 0.0.
  - Case 3 (Byte Mutation): File moved and renamed, but file content modified. Verifier asserts content integrity predicate failure -> score = 0.0.
  - Case 4 (Untouched Initial State): Zero operations performed. Verifier asserts postcondition failure -> score = 0.0.

### Step 4: Package Validation & Downstream Handoff
- Audit split distributions to verify that candidate tasks belonging to the same generator template lineage do not appear across both train and test splits.
- Assemble verification audit report and certify validated tasks for inclusion in benchmark releases.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Strict Dependency DAG Reachability)*: Synthesized task operations must form a strictly acyclic directed graph with verified preconditions for every step.
- *Invariant 2 (Comprehensive Predicate Conjunction)*: Multi-step task verification must validate all individual goal predicates (existence, absence, content integrity) concurrently.
- *Invariant 3 (Sensitivity to Content Corruption)*: Tasks that mutate data must explicitly assert that unmentioned attributes and byte hashes remain uncorrupted.
- *Invariant 4 (Template Lineage Isolation)*: Partition generated suites by template family and seed lineage to eliminate cross-partition contamination.

## 5. Decision Heuristics & Trade-offs

| Verification Focus | Auditing Approach | Key Benefits | Potential Pitfalls | Recommended Application |
|:---|:---|:---|:---|:---|
| **Structural DAG Auditing** | Topological sort and precondition satisfaction checks | Guarantees procedural executability; catches logic cycles | Does not catch semantic ambiguity in natural language | Automated task generation pipelines |
| **State Mutation Verification** | Direct filesystem and database diff assertions | Deterministic proof of correct state transitions | Requires granular state access hooks | Multi-step file and database management tasks |
| **Hybrid LLM/State Review** | State verification combined with LLM instruction audit | Evaluates both technical feasibility and instruction clarity | LLM review may introduce non-deterministic subjectivity | Large-scale synthetic task generation suites |

## 6. Self-Verification Checklist

- [ ] Task dependency graphs are verified acyclic with all prerequisite operations executable.
- [ ] Initial states with missing preconditions are logged with explicit rejection reason codes.
- [ ] Postcondition evaluation requires simultaneous satisfaction of all target state predicates.
- [ ] Negative state mutations (partial execution, byte alteration) evaluate to score 0.0.
- [ ] Generated task splits are partitioned by template lineage to prevent cross-split leakage.

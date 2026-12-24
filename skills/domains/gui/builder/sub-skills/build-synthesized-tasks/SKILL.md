---
name: build-synthesized-gui-tasks
description: Implements GUI task generation with constrained candidate records, environment materialization, independent verifier checks, deduplication, filtering, and frozen release manifests.
---

# Build Synthesized GUI Tasks

The synthesized GUI task builder transforms programmatic task grammars, composition graphs, and state-mutation specifications into executable sandbox environments, verified postconditions, and frozen benchmark manifests.

- **References**: [source-provenance](../../references/source-provenance.md), [upstream-adaptation](../../references/upstream-adaptation.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Designer task generation schemas, primitive GUI operation specifications (OpenComputer, CUA-Gym, Crab), dependency DAGs, initial state definitions, and state predicate formulas.

### Output Artifacts
- **Output Artifacts**: Executable environment manifests (`synthesized_manifest.json`), candidate validation logs, negative control suites, frozen task release packages, and builder handoffs ([verify-synthesized-tasks](../../../verifier/sub-skills/verify-synthesized-tasks/SKILL.md)).

### Role Boundary
- **Role Boundary**: Generates, materializes, filters, and packages synthesized GUI task candidates into runnable benchmark suites.
  - *Mandatory Duties*: Parse operation dependency DAGs; materialize candidate environments in disposable sandboxes; verify preconditions and postconditions via independent state queries; filter unfeasible, cyclic, or ambiguous candidates; freeze release manifests with cryptographic checksums.
  - *Strict Prohibitions*: Prohibited from accepting candidate tasks based on self-attestation by the generating LLM. Prohibited from allowing candidate generation data to leak across test splits. Prohibited from certifying verification admission (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate autonomous agent capabilities across composed, multi-step desktop tasks synthesized programmatically across diverse applications and state operations.

### Observable Evidence
- **Observable Evidence**: Deterministic execution of composed operations, verified postcondition state vectors in persistent backend storage, complete rejection logs for unfeasible candidates, and frozen manifest checksums.

### Construct Smells
- **Construct Smells**:
  - *Self-Validating Generator*: Accepting synthesized tasks as valid based purely on the generator model claiming that the instruction is achievable.
  - *Unchecked Dependency Conflicts*: Emitting multi-step operation graphs where write operations conflict or prerequisites are not verified prior to execution.
  - *Manifest Leakage*: Allowing candidate tasks generated during pipeline tuning to appear in held-out benchmark splits.
  - *Trivial State Predicates*: Employing verification predicates that evaluate to true on the initial state before any agent actions occur.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Define machine-readable grammars for allowed applications, entities, initial states, primitive operations, and validation predicates.
- Materialize isolated container or virtual machine environments for disposable candidate generation runs.
- Initialize clean baseline filesystems and application databases.

### Step 2: Observation & Interface Surface Mapping
- Construct candidate task records containing explicit generation metadata:
  ```json
  {
    "candidate_id": "syn-comp-0104",
    "generator": "gui-composer-v2",
    "seed": 42,
    "template_id": "file-archive-rename",
    "initial_state": {"fs_root": "/sandbox/home"},
    "instruction": "Archive report.txt from Inbox into Archive folder and rename it to Q2-report.txt without modifying contents.",
    "operation_graph": [
      {"op": "create_folder", "args": {"path": "Archive"}, "id": "step_1"},
      {"op": "move", "args": {"src": "Inbox/report.txt", "dst": "Archive"}, "depends_on": ["step_1"], "id": "step_2"},
      {"op": "rename", "args": {"src": "Archive/report.txt", "dst": "Archive/Q2-report.txt"}, "depends_on": ["step_2"], "id": "step_3"}
    ]
  }
  ```
- Validate directed acyclic graph (DAG) topology to ensure zero circular dependencies and strictly ordered prerequisites.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Materialize candidate environments and execute reference implementations against private oracles.
- In the reference Archive filesystem composition:
  - Initial setup: `Inbox/report.txt` initialized with SHA-256 digest `sha256:demo_hash`; directory `Archive` absent.
  - Reference execution applies: `create_folder(Archive)`, `move(Inbox/report.txt, Archive)`, `rename(Archive/report.txt, Archive/Q2-report.txt)`.
  - Independent oracle evaluates postcondition vector:
    1. Directory `Archive` exists (True)
    2. File `Archive/Q2-report.txt` exists (True)
    3. Source file `Inbox/report.txt` is absent (True)
    4. File content SHA-256 equals `sha256:demo_hash` (True)
    All 4 predicates pass -> score = 1.
  - Boundary test: Source file missing at setup -> pipeline marks candidate `rejected:precondition_missing` and discards it.
  - Inverted graph test: Moving file before creating destination directory without explicit directory creation fails validation and is rejected.

### Step 4: Package Validation & Downstream Handoff
- Partition generated task suites strictly by template family, application type, and seed lineage.
- Freeze benchmark release manifest (`manifest.json`) and compute cryptographic signatures.
- Export package to verifier ([verify-synthesized-tasks](../../../verifier/sub-skills/verify-synthesized-tasks/SKILL.md)).

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Independent Oracle Verification)*: Every candidate task must be verified by an independent programmatic oracle; generator model self-assessment is strictly prohibited as acceptance evidence.
- *Invariant 2 (Strict Dependency DAG Validation)*: Operation graphs must be acyclic with valid preconditions; conflicting writes or missing dependencies must be caught and rejected during synthesis.
- *Invariant 3 (Content Preservation Assertions)*: File and data mutation tasks must verify that unmentioned data attributes (e.g. file content hashes, metadata) remain uncorrupted.
- *Invariant 4 (Disjoint Template Partitioning)*: Partition synthesized tasks across splits by generator template family to prevent memorization of synthesis patterns.

## 5. Decision Heuristics & Trade-offs

| Synthesis Paradigm | Generation Mechanism | Coverage Advantages | Operational Risks | Recommended Scope |
|:---|:---|:---|:---|:---|
| **Grammar-Based Composition** | Rule-based chaining of atomic UI operations | Guaranteed semantic validity; deterministic preconditions | Constrained diversity; predictable task structures | Core filesystem, settings, and database management suites |
| **Verifier-First Synthesis (OpenComputer)** | Inverting state-diff predicates to generate workflows | High scalability; programmatic oracle alignment | Risk of unnatural instructions or unreachable states | Large-scale automated desktop benchmark generation |
| **Rollout-Guided Augmentation (ZeroGUI)** | Perturbing observed user interaction trajectories | High naturalism; realistic multi-application flows | Potential visual noise or non-reproducible UI glitches | Complex exploratory workflow benchmarks |

## 6. Self-Verification Checklist

- [ ] Task dependency graph is acyclic and all operational preconditions are verified before materialization.
- [ ] Synthesized candidate tasks pass independent oracle verification on gold reference states.
- [ ] Initial untouched states and near-miss postconditions score zero under the generated verifier.
- [ ] Tasks with missing input assets or conflicting operations are logged with rejection reason codes.
- [ ] Dataset splits are partitioned by generator template family to eliminate cross-split template leakage.

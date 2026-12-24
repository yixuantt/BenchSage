---
name: games-verify-environment-authoring-suite
description: Verifies candidate validity, feasibility and full acceptance in games benchmark packages using production-path controls and mechanism-specific failure probes.
---

# Verify Environment-Authoring Game Suites

The environment-authoring game suite verifier certifies generative game level and curriculum benchmarks by validating static schema conformance, algorithmic solvability gates, novelty against training corpora, and decoupled reporting of author and solver metrics.

## 1. Scope & Contracts

### Input Context
- **Input Context**: Builder candidate packages ([builder procedure](../../../builder/sub-skills/build-environment-authoring-suite/SKILL.md)), designer contracts ([designer contract](../../../designer/sub-skills/environment-authoring/SKILL.md)), provenance manifests ([domain provenance map](../../../designer/references/source-provenance.md)), spine verifier protocols ([spine verifier](../../../../../verifier/SKILL.md)), and the [exact-test oracle reference](../../../../../verifier/references/oracles/exact-test-oracle.md).

### Output Artifacts
- **Output Artifacts**: Authoring verification audit certificates (`authoring_verification.json`), solvability proof logs, novelty verification manifests, and compliance summaries adhering to the [task package contract](../../../../../contracts/task_package.md).

### Role Boundary
- **Role Boundary**: Validates candidate level feasibility, reachability proofs, and experimental rigor of environment generation benchmarks.
  - *Mandatory Duties*: Verify that candidate environments pass multi-stage validation gates without heuristic repair; audit algorithmic solvability proofs using independent graph search oracles (BFS); verify novelty against training sets; ensure complete denominator accounting across all generation attempts; decouple authoring acceptance from solver performance.
  - *Strict Prohibitions*: Prohibited from certifying unexecutable or blocked levels. Prohibited from repairing defective level geometries. Prohibited from building validation scripts (reserved for Builder).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Certify that environment-authoring benchmarks evaluate genuine generative level design capabilities rather than measuring solver training or superficial syntax generation.

### Observable Evidence
- **Observable Evidence**: Independent graph search reachability proofs, verified shortest path lengths within target difficulty bands, distinct canonical wall hashes, and complete logs of rejected candidates.

### Construct Smells
- **Construct Smells**:
  - *Solver-Author Score Conflation*: Merging candidate acceptance rates with downstream agent performance into a single blended metric.
  - *Accepted-Only Denominator Bias*: Calculating authoring quality metrics conditioned only on the subset of valid levels.
  - *Unsandboxed Code Execution*: Executing untrusted candidate generation scripts directly on the host system without sandboxing.
  - *Trivial Level Acceptance*: Admitting levels with trivial 1-step shortest paths that fail difficulty criteria.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Load generated candidate packages, generation request prompts, static schemas, and reference baseline layouts.
- Verify sandbox isolation: confirm that generated levels are validated in sandboxed processes with strict timeout limits.
- Enumerate all candidate records to establish the complete generation denominator.

### Step 2: Declared Interface & Package Surface Audit
- Ingest candidate layout specifications: verify compliance with dimension constraints (e.g. exact 6x6 grid, start at `[0, 0]`, goal at `[5, 5]`, max 10 walls).
- Audit coordinate representations: verify integer types, check that walls do not overlap endpoints, and confirm canonical coordinate sorting.

### Step 3: Oracle & Boundary Controls Audit
- Validate evaluation oracles on the reference `authored-grid-v1` suite:
  - Case 1 (Valid Level): 6x6 grid with 8 walls. BFS computes shortest path length of 10. Falls within band `[6, 20]`. Canonical hash is distinct from training sets. Verifier asserts acceptance score = 1.0.
  - Case 2 (Duplicate and Blocked): Candidate contains duplicate wall `[1, 1]` and goal `[5, 5]` enclosed by walls. Verifier rejects candidate before solver; reason codes `duplicate_cell` and `goal_blocked`, score = 0.0.
  - Case 3 (Trivial Short Path): Candidate has unobstructed path of length 2. Solvable, but rejected by difficulty band filter (`path_too_short`), score = 0.0.
  - Case 4 (Empty/Malformed Candidate): Fails schema parsing; scores 0.0 and remains in the total generation denominator.

### Step 4: Package Validation & Downstream Handoff
- Replay accepted candidates across held-out seeds to verify environment determinism.
- Compute suite-level metrics: calculate acceptance rate `accepted / total_generated` and log rejection reason distributions.
- Compile verification report adhering to spine contract requirements.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Decoupled Evaluation Streams)*: Authoring acceptance scores and solver execution metrics must remain strictly separated.
- *Invariant 2 (Algorithmic Solvability Proof)*: Every accepted level must be verified as solvable via an independent algorithmic graph search.
- *Invariant 3 (Difficulty Band Enforcement)*: Solvable levels must satisfy both lower and upper path length bounds to eliminate trivial tasks.
- *Invariant 4 (Complete Generation Accounting)*: All candidate generation attempts, including syntax failures, must be counted in the evaluation denominator.

## 5. Decision Heuristics & Trade-offs

| Verification Gate | Validation Mechanism | Core Advantage | Failure Mode | Optimal Target |
|:---|:---|:---|:---|:---|
| **Static Geometry Check** | Coordinate bounds and collision verification | Ultra-fast; deterministic rejection of invalid data | Cannot determine reachability | Candidate level manifests |
| **Algorithmic Graph Search** | BFS / Dijkstra shortest path calculation | Exact mathematical proof of solvability and optimal steps | Computationally expensive on large mazes | Discrete gridworld environments |
| **Empirical Baseline Solver** | Evaluating fixed heuristic agents | Measures empirical gameplay viability | Stochastic solver variance | Dynamic multi-agent game worlds |

## 6. Self-Verification Checklist

- [ ] Static validation verifies bounds, coordinate uniqueness, and endpoint clearance without repair.
- [ ] Algorithmic BFS search proves level reachability and verifies path lengths within target bands.
- [ ] Novelty checker confirms candidate layouts are distinct from training sets.
- [ ] Evaluation denominator accounts for all candidate attempts rather than accepted tasks only.
- [ ] Authoring acceptance rates and downstream solver performances are reported separately.

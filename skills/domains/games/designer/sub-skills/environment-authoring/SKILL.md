---
name: design-environment-authoring-benchmark
description: Designs evaluations where the evaluated agent generates, modifies, selects, or improves game environments, tasks, curricula, or policies.
---

# Design Environment-Authoring Benchmarks

The environment-authoring benchmark designer specifies evaluation protocols where autonomous agents generate, configure, or synthesize game environments, levels, curricula, or rulebooks, decoupling authoring quality from downstream solver performance.

- **References**: [method-comparison](../../references/method-comparison.md), [source-provenance](../../references/source-provenance.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Environment authoring prompts, generation grammars, game domain rules (e.g. grid navigation, rulebook synthesis, physics puzzles), quality thresholds, and evaluation budgets.

### Output Artifacts
- **Output Artifacts**: Authoring benchmark task specifications (`authored-grid-v1`), candidate validation schemas, automated solvability oracles, diversity evaluation protocols, and builder handoffs ([build-environment-authoring-suite](../../../builder/sub-skills/build-environment-authoring-suite/SKILL.md)).

### Role Boundary
- **Role Boundary**: Defines generation constraints, validity gates, and quality metrics for generated game environments.
  - *Mandatory Duties*: Specify explicit authoring schemas and constraints; define multi-stage acceptance gates (syntax, bounds, solvability, difficulty); decouple authoring scores from downstream solver scores; enforce novelty checks against training sets; define sandboxed execution protocols.
  - *Strict Prohibitions*: Prohibited from treating a runnable game environment as inherently valid without verifying solvability and non-triviality. Prohibited from building sandbox runners (reserved for Builder). Prohibited from certifying verification admission (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate autonomous agent capabilities in synthesizing playable, challenging, and valid game environments according to structured specifications.

### Observable Evidence
- **Observable Evidence**: Deterministic schema conformance, provable level reachability and solvability via independent search algorithms (e.g. BFS), bounded shortest-path lengths, and novel configuration hashes.

### Construct Smells
- **Construct Smells**:
  - *Solver-Author Conflation*: Blending generator evaluation scores with downstream solver win rates instead of reporting authoring quality independently.
  - *Trivial Solvability Acceptance*: Admitting levels that are technically solvable in 1 or 2 trivial steps where the goal is adjacent to the start.
  - *Unsolvable Level Proliferation*: Scoring generators that produce mostly unplayable or blocked levels based solely on the few that happen to be solvable.
  - *Unsanitized Execution of Generated Code*: Executing arbitrary Python or engine script code emitted by candidate models outside isolated sandboxes.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Define the authoring domain abstraction (e.g. a 6x6 grid navigation environment) to ensure auditable transitions and verifiable reachability.
- Specify exact generation input prompts, tool constraints, and output data schemas.
- Define the evaluation task unit as `(generator_prompt_id, generation_seed, candidate_index)`.

### Step 2: Observation & Interface Surface Mapping
- Define structured candidate output schemas:
  ```json
  {
    "width": 6,
    "height": 6,
    "start": [0, 0],
    "goal": [5, 5],
    "walls": [[1, 0], [1, 1], [3, 4]]
  }
  ```
- Establish static validation gates: verify valid JSON syntax, exact required keys, coordinates within grid bounds, start and goal not blocked by walls, and wall count <= 10.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- In the reference `authored-grid-v1` level generation suite:
  - Step A (Solvability Oracle): Run an independent Breadth-First Search (BFS) oracle to calculate the shortest path from start to goal.
  - Step B (Difficulty Band): Require optimal path length in `[6, 20]`. Levels with path length < 6 are rejected as trivial; unreachable levels are rejected as unfeasible.
  - Step C (Novelty Filter): Compute canonical wall-set hash and verify that it is distinct from all training and baseline levels.
  - Step D (Acceptance Scoring): Candidate acceptance score = 1.0 only if static gates, solvability, difficulty band, novelty, and held-out seed replays all pass; otherwise score = 0.0.
  - Boundary test 1 (Trivial): Candidate has start at `(0, 0)`, goal at `(0, 1)`, path length 1. Solvable, but fails difficulty band -> rejected.
  - Boundary test 2 (Blocked): Candidate has walls completely enclosing the goal. BFS finds no path -> rejected with reason `unreachable_goal`.

### Step 4: Package Validation & Downstream Handoff
- Partition evaluation prompts into public training/dev families and hidden test prompt paraphrases.
- Assemble evaluation package with static validators, BFS solvability oracles, and novelty registries.
- Handoff specification to builder ([build-environment-authoring-suite](../../../builder/sub-skills/build-environment-authoring-suite/SKILL.md)).

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Decoupled Authoring Metrics)*: Maintain authoring acceptance rates and quality scores strictly separate from downstream solver win rates.
- *Invariant 2 (Independent Solvability Verification)*: Every generated environment must be proven solvable by an independent algorithmic solver or oracle.
- *Invariant 3 (Bounded Difficulty Thresholds)*: Enforce both upper and lower bounds on solution complexity to filter out both trivial and impossible instances.
- *Invariant 4 (Complete Candidate Accounting)*: Include all generated candidates in the evaluation denominator; never calculate metrics over accepted levels only.

## 5. Decision Heuristics & Trade-offs

| Authoring Target | Output Modality | Verification Approach | Key Risk | Best Application |
|:---|:---|:---|:---|:---|
| **Grid/Level Geometry** | Structured JSON manifests | Graph search (BFS/A*) and coordinate bounds checks | May lack dynamic gameplay depth | Path planning and spatial level design benchmarks |
| **Executable Rulebooks** | DSL or Python game scripts | Sandboxed execution and game engine fuzzing | Security vulnerability if unsandboxed | Game mechanics synthesis and procedural generation |
| **Physics Puzzles** | Rigid-body simulation configurations | Deterministic physics engine replays | Continuous physics non-determinism | Embodied puzzle and mechanical design evaluations |

## 6. Self-Verification Checklist

- [ ] Output schema enforces structured data representations rather than arbitrary unvalidated scripts.
- [ ] Multi-stage validation gates verify static syntax, grid bounds, and non-overlapping elements.
- [ ] Independent graph search algorithm verifies level solvability before candidate acceptance.
- [ ] Bounded difficulty criteria filter out both trivially simple and impossibly difficult levels.
- [ ] Evaluation denominator accounts for all candidate generation attempts rather than accepted tasks only.

---
name: design-multimodal-retrieval-composition-benchmark
description: Designs multimodal retrieval, localization, grounding, and multi-item composition benchmarks.
---

# Design Retrieval, Grounding, and Composition

The multimodal retrieval and composition designer specifies benchmarks where autonomous agents retrieve visual items from candidate pools, localize objects in scenes, and assemble multi-item bundles that jointly satisfy complex relational and sequential criteria.

## 1. Scope & Contracts

### Input Context
- **Input Context**: Behavioral research hypotheses regarding visual search, multi-image composition, and relational retrieval; candidate image pools with metadata; reference guidelines from the [method-selection guide](../../references/method-selection-and-claim-boundaries.md) and the [task-construction casebook](../../references/task-construction-casebook.md); retrieval ranking cutoffs.

### Output Artifacts
- **Output Artifacts**: Retrieval benchmark specifications (`bundle-route-01`), candidate pool manifests, relational predicate schemas, gold order definitions, and builder handoffs ([build-retrieval-composition](../../../builder/sub-skills/build-retrieval-composition/SKILL.md)).

### Role Boundary
- **Role Boundary**: Defines candidate visual pools, relational queries, and composition evaluation contracts.
  - *Mandatory Duties*: Specify candidate image pools with immutable asset IDs; define relational predicates that evaluate joint properties across retrieved bundles; separate set overlap (precision/recall) from relational path order correctness; establish pool-level split partitioning.
  - *Strict Prohibitions*: Prohibited from leaking ground-truth set cardinalities to candidate agents. Prohibited from equating unordered set overlap with relational sequence success. Prohibited from building image indexing pipelines (reserved for Builder). Prohibited from certifying verification admission (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate autonomous agent capabilities in retrieving relevant images from large candidate pools, localizing visual entities, and composing ordered multi-image sets that satisfy spatial or narrative relationships.

### Observable Evidence
- **Observable Evidence**: High set precision/recall at top-k, satisfaction of joint relational predicates across returned bundles, correct sequential ordering of narrative items, and mean reciprocal rank of target entities.

### Construct Smells
- **Construct Smells**:
  - *Oracle Cardinality Leakage*: Informing the agent in advance of the exact number of target items in the gold bundle, bypassing retrieval stopping criteria.
  - *Order-Insensitive Path Scoring*: Using unordered set F1 to score ordered route or storytelling tasks, crediting reversed or incoherent paths.
  - *Trivial Hard Negatives*: Populating candidate pools with visually unrelated images, reducing retrieval to basic keyword filtering.
  - *Visual Leakage Across Splits*: Placing crops or multiple angles of the same scene across both train and test partitions.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Curate candidate image pool (e.g. 12 synthetic building photographs `p01` through `p12`).
- Include challenging hard negatives: photos depicting adjacent corridors or alternative angles that do not form a continuous route.
- Define task unit as `(pool_id, query_text, top_k_cutoff)`.

### Step 2: Observation & Interface Surface Mapping
- Expose candidate pool to agents via public item IDs, captions, and thumbnails.
- Specify candidate output schema: `[{item_id: str, rank: int, brief_evidence: str}]` with ranking limit `top_k = 5`.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- In the reference `bundle-route-01` route composition benchmark:
  - Query: "Choose photos showing a visitor's route from the north entrance into the archive room."
  - Gold ordered bundle: `[p02, p07, p11]`.
  - Gold relational dependencies: `p02 --inside-transition--> p07`, `p07 --arrives-at--> p11`.
  - Case 1 (Valid Composition): Agent returns `[p02, p03, p07, p11]`. Set precision = 3/4, recall = 3/3, F1 ~ 0.857. Subsequence `[p02, p07, p11]` satisfies both transitions -> relational path rate = 1.0.
  - Case 2 (Broken Relation): Agent returns `[p02, p04, p11]`. Two gold items retrieved, but middle relation is unsupported -> relational path rate = 0.0.
  - Case 3 (Reversed Sequence): Agent returns `[p11, p07, p02]`. Perfect set F1 (1.0), but violates route progression -> relational path rate = 0.0.

### Step 4: Package Validation & Downstream Handoff
- Partition dataset splits: group candidate pools by building, session, or photographer to ensure complete scene isolation.
- Assemble evaluation package with candidate manifests, relational predicates, and scoring rubrics.
- Handoff package to builder ([build-retrieval-composition](../../../builder/sub-skills/build-retrieval-composition/SKILL.md)).

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Strict Relational Predicate Evaluation)*: Bundle retrieval benchmarks must evaluate joint relational predicates across retrieved items, not set overlap alone.
- *Invariant 2 (Hidden Target Cardinality)*: Candidate agents must not receive private target set sizes in query prompts or schema definitions.
- *Invariant 3 (Hard Negative Discrimination)*: Candidate pools must include hard negatives that share semantic attributes while breaking relational constraints.
- *Invariant 4 (Scene-Disjoint Partitioning)*: Partition splits strictly by scene and recording session to evaluate genuine visual retrieval generalization.

## 5. Decision Heuristics & Trade-offs

| Retrieval Paradigm | Output Structure | Core Evaluated Mechanism | Primary Failure Risk | Recommended Scope |
|:---|:---|:---|:---|:---|
| **Single-Target Retrieval** | Ranked list of item IDs | Visual similarity and semantic referring | Keyword shortcut matching | Visual search and image-text retrieval |
| **Relational Bundle Composition** | Ordered sequence of items | Joint constraint satisfaction across items | Order insensitivity in scoring | Multi-image storytelling, route navigation |
| **Spatial Object Grounding** | Bounding box coordinates | Fine-grained visual element localization | Loose IoU thresholding | Referring expression comprehension and detection |

## 6. Self-Verification Checklist

- [ ] Relational composition evaluations verify joint relations across returned items.
- [ ] Gold set cardinality is withheld from agent query prompts and schemas.
- [ ] Candidate pool includes verified hard negatives sharing semantic attributes.
- [ ] Evaluation metrics report both unordered set F1 and ordered relation success rates.
- [ ] Dataset splits are grouped strictly by scene identity to eliminate visual leakage.

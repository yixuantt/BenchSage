---
name: build-multimodal-retrieval-composition-benchmark
description: Builds fixed visual candidate pools, retrieval tasks, set-composition annotations, and ranking or relation-aware graders.
---

# Build Multimodal Retrieval and Composition Benchmarks

The multimodal retrieval and composition benchmark builder materializes frozen candidate image pools, packages complex visual search queries, and implements scoring engines that evaluate set-level retrieval precision/recall and multi-image relational bundle composition.

## 1. Scope & Contracts

### Input Context
- **Input Context**: Designer candidate pool specifications, visual queries, ordered photo relation graphs (`bundle-route-01`), candidate images (YFCC, synthetic collages), split keys, and reference notes ([source-implementation-notes](../../references/source-implementation-notes.md), [source-provenance](../../../designer/references/source-provenance.md)).

### Output Artifacts
- **Output Artifacts**: Frozen candidate pool manifests, benchmark query catalogs, ranking and set-composition evaluators, relation predicate checkers, execution logs, and verifier handoffs ([verify-retrieval-composition](../../../verifier/sub-skills/verify-retrieval-composition/SKILL.md)).

### Role Boundary
- **Role Boundary**: Packages visual candidate pools and implements set-retrieval and relation composition scoring engines.
  - *Mandatory Duties*: Freeze candidate pool manifests with cryptographic checksums; ensure candidate pool stability across all models; isolate gold IDs and relational annotations in evaluator-only directories; deduplicate near-duplicate images before splitting; evaluate set P/R/F1, ranking (MRR, Recall@k), and relational order predicates independently.
  - *Strict Prohibitions*: Prohibited from truncating predictions to gold answer size (no oracle-size truncation). Prohibited from silently dropping unknown candidate IDs (must count as false positives). Prohibited from replacing failed image downloads without logging. Prohibited from certifying verification admission (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate autonomous agent capabilities in retrieving relevant visual assets from large candidate image pools and composing ordered bundles satisfying multi-image relational constraints.

### Observable Evidence
- **Observable Evidence**: Precision, recall, and F1 over retrieved image sets, valid ordered subsequences satisfying temporal/spatial navigation relations, and absence of unknown ID errors.

### Construct Smells
- **Construct Smells**:
  - *Oracle-Size Truncation*: Truncating agent prediction lists to the exact length of the gold set, artificially masking low precision.
  - *Candidate Leakage*: Leaking target image IDs through metadata filenames or presentation collages.
  - *Ignored Invalid IDs*: Silently discarding hallucinated or unknown image IDs rather than counting them as false positives.
  - *Set-Order Conflation*: Scoring unordered set overlap without checking whether the retrieved images satisfy sequential or spatial ordering relations.

## 3. Operational Procedure

### Step 1: Acquire and Freeze Candidate Pool
- Ingest source image pools: record source URI, stable item ID, rights/terms, checksum, and image dimensions.
- Freeze the candidate pool manifest and embedding configurations.
- For external photo datasets, verify licensing and download accessibility; maintain local cache files to avoid network variability during evaluation.
- Remove perceptual and exact duplicates before dataset partitioning.

### Step 2: Build Tasks Without Candidate Leakage
- Assemble canonical benchmark task records:
  ```json
  {
    "task_id": "bundle-route-01",
    "query": "Find the sequence of photos documenting the path from building entry through the transition corridor to archive arrival.",
    "pool_snapshot_id": "pool_v1_2026",
    "gold": {
      "item_ids": ["p02", "p07", "p11"],
      "ordered_sequence": ["p02", "p07", "p11"],
      "relations": [
        {"from": "p02", "to": "p07", "relation": "leads_to_corridor"},
        {"from": "p07", "to": "p11", "relation": "enters_archive"}
      ]
    },
    "group_id": "building_complex_east",
    "split": "test"
  }
  ```
- Strip `gold` and relational labels before exposing task records to the agent runner.

### Step 3: Implement Multi-Dimensional Grader
- Deduplicate predicted candidate lists by first occurrence.
- Unknown / Hallucinated IDs: Count as false positives; increment invalid ID diagnostic counter.
- Compute set-level metrics:
  $$\text{Precision} = \frac{|P \cap G|}{|P|}, \quad \text{Recall} = \frac{|P \cap G|}{|G|}, \quad F_1 = \frac{2 \cdot P \cdot R}{P + R}$$
  Define $P = R = F_1 = 0.0$ when prediction list is empty.
- Evaluate relational order predicates: check whether the predicted list contains the required transition subsequence in the declared relative order.

### Step 4: Execute Worked Implementation (bundle-route-01)
- Gold items: `p02` (entry), `p07` (corridor transition), `p11` (archive arrival); gold sequence: `[p02, p07, p11]`.
- Prediction Vector 1: `[p02, p03, p07, p11]` -> 3 valid items from 4 predicted -> Precision = 3/4 = 0.75, Recall = 3/3 = 1.0, F1 = 6/7 ≈ 0.857. Contains valid subsequence `[p02, p07, p11]` -> relation predicate passes.
- Prediction Vector 2: `[p02, p04, p11]` -> 2 valid items from 3 predicted -> lacks intermediate corridor transition `p07` -> relation predicate fails.
- Prediction Vector 3: `[p02, p02, p99]` -> deduplicated to `[p02, p99]`; `p99` is an unknown invalid ID -> Precision = 1/2 = 0.5, Recall = 1/3 ≈ 0.333, F1 = 0.4.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Strict Pool Integrity)*: Candidate pools must be frozen with cryptographic checksums; all evaluated agents face the identical candidate pool.
- *Invariant 2 (Invalid IDs Count as False Positives)*: Hallucinated or unknown image IDs must never be silently discarded; they directly penalize precision.
- *Invariant 3 (No Oracle Truncation)*: Agents must decide bundle stopping points without hints regarding target set size.
- *Invariant 4 (Relational Order Verification)*: Tasks requiring narrative, navigation, or temporal transitions must evaluate relational sequences in addition to set membership.

## 5. Decision Heuristics & Trade-offs

| Retrieval Task Paradigm | Candidate Scale | Evaluation Metric Focus | Ordering Sensitivity | Recommended Scope |
|:---|:---|:---|:---|:---|
| **Isolated Target Search** | Large ($10^4$–$10^6$ images) | Recall@k, Mean Reciprocal Rank (MRR) | None (isolated single target) | Visual search engines, product catalog retrieval |
| **Ordered Relational Bundle** | Moderate (500–2,000 images) | Set F1 + Subsequence Alignment | High (temporal / spatial order) | Tour navigation, photo storytelling, event reconstruction |
| **Visual Collage Grounding** | Small (10–50 images in composite) | Spatial Bounding Box IoU ($\ge 0.5$) | Low (spatial coordinate mapping) | Multi-image comparative QA, visual puzzle solving |
| **Cross-Modal Association** | Moderate (1,000–5,000 images) | Bi-directional Cross-Modal Recall | None (bipartite graph matching) | Caption-to-image matching, museum artifact linkage |

## 6. Self-Verification Checklist

- [ ] Candidate pool manifest is frozen with unique IDs, checksums, and image dimensions.
- [ ] Task records withhold target item IDs and relational annotations from runner views.
- [ ] Unknown or hallucinated image IDs are penalized as false positives rather than discarded.
- [ ] Relational sequence evaluations verify ordering constraints in addition to set membership.
- [ ] Predictions are graded without oracle-size truncation or artificial length hints.

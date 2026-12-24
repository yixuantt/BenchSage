---
name: research-verify-frozen-corpus-retrieval
description: Verifies frozen-corpus ids, aspect coverage and cutoff in research benchmark packages using production-path controls and mechanism-specific failure probes.
---

# Verify Frozen-Corpus IDs, Aspect Coverage and Cutoff

## 1. Scope & Contracts

### Input Context
- **Input Context**: Frozen academic corpus manifest, chunk catalogs, protected qrels, aspect-to-document mappings, search/open tool wrappers, candidate ranking submissions (`run.jsonl`), and gold reference rankings.

### Output Artifacts
- **Output Artifacts**: Retrieval verification report (`retrieval_verification.json`), gate admission results (Gold, Nop, Boundary, Reset, Visibility), aspect coverage breakdown, and temporal boundary audit logs.

### Role Boundary
- **Role Boundary**: Verifier audits corpus packaging, retrieval execution, qrels resolution, and metric computation against [designer contract](../../../designer/sub-skills/frozen-corpus-retrieval/SKILL.md) and [builder procedure](../../../builder/sub-skills/build-frozen-corpus-retrieval/SKILL.md). Verifier maintains independence and applies oracle standards from [spine verifier protocol](../../../../../verifier/SKILL.md) and [exact-test oracle reference](../../../../../verifier/references/oracles/exact-test-oracle.md).

## 2. Construct Validity Criteria
- **Manifest-Bound Qrels Integrity**: 100% of document and chunk identifiers appearing in gold qrels must strictly resolve to the frozen corpus manifest.
- **Aspect-Level Coverage Grounding**: Multi-faceted academic retrieval queries must evaluate whether returned documents satisfy distinct required aspects (e.g. failure causes vs mechanisms). Topical distractors lacking required aspects must not receive credit.
- **Temporal and Split Visibility Boundary**: Documents dated after the declared temporal cutoff or belonging to held-out evaluation splits must be strictly unreachable via search and document retrieval tool interfaces.
- **Deterministic Metric Denominator Rules**: Evaluator must enforce explicit, deterministic formulas for Recall@k, Precision@k, and Aspect-Recall@k, including strict handling of truncated rankings and unknown document IDs.

## 3. Operational Procedure
1. **Manifest and Qrels Verification**:
   - Audit corpus manifest table and verify raw and normalized checksums.
   - Cross-check every gold qrel entry against the verified document and chunk index. Confirm zero dangling IDs.
2. **Execute Gold Ranking Control**:
   - Submit the gold reference ranking through the public scoring pipeline.
   - Confirm evaluated scores achieve 1.0 (or theoretical maximum) for Recall@k, Precision@k, and Aspect-Recall@k.
3. **Execute Nop / Empty Submission Control**:
   - Submit empty candidate ranking. Confirm scorer outputs exactly 0.0 across all retrieval metrics without throwing unhandled exceptions.
4. **Execute Boundary & Distractor Probes**:
   - In paired synthetic fixture (e.g. Q-A17), submit candidate containing a topical distractor (P01) that covers no required aspects. Confirm scorer awards zero aspect credit for P01.
   - Inject unknown document identifier (P99). Verify P99 receives zero relevance score while remaining in the precision denominator.
   - Submit duplicate document IDs; verify duplicate detection handles or penalizes repetition per specification.
5. **Execute Search Tool Visibility and Cutoff Probes**:
   - Query the search tool with exact keywords from post-cutoff literature and out-of-split corpora.
   - Verify that search returns zero post-cutoff items and `open(doc_id)` raises an authorization or not-found error.
6. **Execute State Reset Audit**:
   - Clear retrieval caches and re-evaluate identical ranking. Confirm identical numerical metrics and deterministic tie-breaking.

## 4. Critical Invariants & Pitfalls
- **Direct Qrels Copying as Gold**: Copying qrels directly into the evaluation score output without passing the gold submission through the parser and scorer skips format and pipeline validation.
- **Topical Conflation with Aspect Fulfillment**: A paper discussing the general domain but omitting the specific query aspect (e.g. empirical limitation) must not be credited as relevant.
- **Unreachable Document Leakage**: Failing to sandbox the retrieval backend allows candidate agents to bypass search limits or retrieve documents beyond the cutoff date.
- **Silent Precision Inflation**: Dropping unrecognized document IDs from the denominator rather than treating them as irrelevant false positives artificially inflates precision metrics.

## 5. Decision Heuristics & Trade-offs

| Verification Strategy | Primary Advantages | Latent Risks & Trade-offs | Recommended Context |
| :--- | :--- | :--- | :--- |
| **Hermetic Synthetic Fixture Verification** | Instant execution; isolated validation of aspect math and edge cases | Does not verify scale performance on million-document indices | Fast CI verification and regression testing |
| **Full Frozen Index Integration Run** | Audits actual BM25/vector search engine behavior and retrieval latency | Requires substantial disk space and longer execution times | Milestone release validation and benchmark packaging audits |
| **Adversarial Distractor Injection** | Rigorously probes semantic discrimination between topicality and relevance | Requires careful curation of plausible but non-relevant distractor items | Benchmark difficulty and construct validity auditing |

## 6. Self-Verification Checklist
- [ ] Gold qrels reference only verified identifiers present in the frozen corpus manifest.
- [ ] Executed gold ranking reaches expected theoretical score upper bound through the scoring harness.
- [ ] Nop control confirms empty ranking evaluates to exactly 0.0 for recall and precision.
- [ ] Boundary test verifies that topical distractors lacking required aspects receive zero aspect-recall credit.
- [ ] Unknown document IDs are penalized as false positives in the precision denominator.
- [ ] Search and document access tools strictly prevent retrieval of post-cutoff or out-of-split documents.

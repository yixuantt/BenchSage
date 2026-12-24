---
name: build-frozen-corpus-retrieval
description: Implement a fixed-corpus research retrieval benchmark with auditable snapshots, query/qrels records, bounded search, and retrieval or answer metrics.
---

# Build a Fixed-Corpus Retrieval Benchmark

## 1. Scope & Contracts

### Input Context
- **Input Context**: Designer specifications including corpus manifest, snapshot cutoff date, allowed academic sources (e.g. arXiv, PubMed, OpenAlex, Semantic Scholar / S2ORC), task split files, retrieval budgets, query definitions, and gold relevance annotations.

### Output Artifacts
- **Output Artifacts**: Deterministic frozen corpus store, manifest catalog with raw and normalized checksums, task split files (`tasks.jsonl`), protected qrels records (`qrels.jsonl`), sandboxed search/retrieval execution harness, and automated metric evaluators (`score_query.py` computing Recall@k, Precision@k, nDCG@k, and Aspect-Recall@k).

### Role Boundary
- **Role Boundary**: Builder constructs reproducible indexing, search interfaces, task packaging, and scoring execution scripts. Upstream domain task design and downstream candidate grading verification are governed by designer and verifier roles respectively.

## 2. Construct Validity Criteria
- **Temporal and Split Hermeticity**: Index artifacts strictly respect temporal cutoff dates and corpus splits. Out-of-split or future-dated literature must be verifiably unreachable.
- **Deterministic Identifier Traceability**: Every chunked passage retains explicit provenance mapping (`chunk_id` -> `doc_id`, heading, and character/token offsets). Matching relies on stable entity identifiers rather than raw free-text prompt matching.
- **Aspect-Level Coverage Grounding**: Multi-aspect research queries require faceted evaluation (`aspect_recall@k`), ensuring answers provide verifiable coverage across complementary dimensions (e.g., mechanism and limitation).
- **Protected Gold Label Isolation**: Gold relevance judgments (`qrels`) and hidden test annotations reside outside agent-visible file paths and execution environments.

## 3. Operational Procedure
1. **Corpus Ingestion and Manifest Verification**:
   - Parse designer corpus manifest. Verify licensing, access tiers, and availability across documented endpoints.
   - For each document record, record `doc_id`, source URL, version/timestamp, raw checksum, normalized text checksum, and inclusion justification.
2. **Deterministic Chunking and Index Construction**:
   - Chunk document text using fixed token or paragraph chunking policies.
   - Maintain a bi-directional mapping from `chunk_id` to `doc_id` and source text offsets.
   - Build local search indices (e.g. BM25 / vector index) strictly after corpus snapshot freeze and split segregation.
3. **Task and Protected Qrels Generation**:
   - Construct schema-compliant task records:
     ```json
     {"query_id":"Q17","query":"Identify recent methods and limitations in synthetic data generation","required_aspects":["mechanism","limitation"],"cutoff":"2025-01-15","corpus_version":"c1","split":"test","budget":{"search_calls":4,"results_per_call":5}}
     ```
   - Store ground-truth judgments in isolated qrels records:
     ```json
     {"query_id":"Q17","doc_id":"D3","chunk_id":"D3#p2","relevance":2,"aspect_ids":["mechanism"],"annotator":"A2","adjudication":"accepted"}
     ```
4. **Execution Interface Implementation**:
   - Expose explicit tool endpoints: `load_manifest()`, `load_tasks()`, `search(query, limit)`, `open(id)`, and `record_action()`.
   - Implement execution guards enforcing per-query retrieval quotas and corpus partition boundaries.
5. **Metric Computation Engine**:
   - Implement standard IR metrics: Binary Recall@k, Precision@k, graded nDCG@k, and multi-faceted Aspect-Recall@k.
   - Ensure scoring scripts handle empty returns, truncated ranks, and out-of-vocabulary candidate IDs deterministically.
6. **Boundary Fixture Validation**:
   - Execute regression tests against a synthetic minimal corpus containing valid gold passages, topical distractors, duplicate IDs, and future-dated passages. Confirm exact filtering behavior.

## 4. Critical Invariants & Pitfalls
- **Prompt-Key Join Fragility**: Do not join query text to evaluation rubrics using raw string prompts. Whitespace, newline, or Unicode differences will break joins. Always join via persistent `query_id`.
- **Title as Identifier Fallacy**: Never use academic document titles as entity identifiers; titles can collide or differ in formatting. Rely exclusively on persistent corpus identifiers (`doc_id`, DOI, arXiv ID).
- **Leaked Evaluation Labels**: Qrels files must never be located in the search execution sandbox or readable by agent subprocesses.
- **Unbounded Search Leaks**: Enforce strict call limits and maximum returned candidate limits inside the tool wrapper rather than trusting agent restraint.

## 5. Decision Heuristics & Trade-offs

| Strategy | Primary Advantages | Latent Risks & Trade-offs | Recommended Context |
| :--- | :--- | :--- | :--- |
| **Frozen Local BM25 / Lucene Index** | Fully deterministic, zero external API latency, reproducible ranking scores | Ignores semantic paraphrasing; requires pre-indexed disk storage | Standard academic retrieval benchmarks and CI unit test suites |
| **Frozen Dense Neural Embeddings** | Captures latent conceptual relevance and semantic synthesis | Embedding model updates or float precision variance can alter rankings | Advanced research synthesis tasks where terminology varies |
| **Hybrid Dense + Lexical Fusion** | Maximizes recall across exact terminology and conceptual synonyms | Higher index size; reciprocal rank fusion tuning complexity | Comprehensive multi-faceted evidence synthesis benchmarks |

## 6. Self-Verification Checklist
- [ ] Task records use immutable `query_id` keys and do not contain gold relevance labels or answers.
- [ ] Document manifest contains raw checksums, normalized checksums, and explicit split assignments for 100% of corpus items.
- [ ] Sandboxed search interface strictly prevents accessing documents outside the specified split or after the cutoff timestamp.
- [ ] Synthetic boundary fixture test validates deterministic tie-breaking, empty result handling, and rejection of duplicate document IDs.
- [ ] Evaluator implementation correctly computes macro-averaged Recall@k, nDCG@k, and Aspect-Recall@k according to documented formulas.
- [ ] Follows [worked implementation A](../../references/worked-implementations.md#implementation-a-complementary-retrieval-episode) for reference query schema and calculations.

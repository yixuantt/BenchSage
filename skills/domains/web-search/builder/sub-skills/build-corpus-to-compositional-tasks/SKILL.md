---
name: build-corpus-to-compositional-tasks
description: Build reproducible relation-chain and evidence-grounded web-search tasks from a frozen corpus, retaining passage provenance, qrels, proof records and answer/citation scoring.
---

# Corpus to Compositional Tasks

## 1. Scope & Contracts

### Input Context
- **Input Context**: Designer specifications for multi-hop web retrieval, frozen passage collections (e.g. MS MARCO, Wikipedia/KILT, Common Crawl), relation triple mappings, query generation templates, and gold proof annotations.

### Output Artifacts
- **Output Artifacts**: Structured task datasets (`tasks.jsonl`), frozen passage indices, isolated qrels and proof ledgers (`qrels.jsonl`), sandboxed retrieval search endpoints, and compositional scoring engines ([score_compositional.py](../../scripts/score_compositional.py)).

### Role Boundary
- **Role Boundary**: Builder constructs corpus indexing, entity graph extraction, backward-chained task materialization, and dual answer/evidence evaluators. Designer provides conceptual schemas; verifier conducts gate validation.

## 2. Construct Validity Criteria
- **Proven Passage Provenance**: Every knowledge triple and relation edge must retain bi-directional traceability to immutable source passage identifiers and character offsets (`chunk_id` -> `doc_id` and byte offsets).
- **Dual Answer and Evidence Grounding**: Evaluators must decouple final string correctness from evidence citation validity. Correct answers supported by incomplete or missing evidence must not receive full grounded success credit.
- **Shortcut-Free Traversal**: Index structures and search APIs must prevent single-query shortcut lookups that reveal the final answer without traversing intermediate entities.
- **Protected Proof Quarantining**: Proof records, gold relation chains, and relevance annotations must remain strictly isolated from candidate-accessible tool spaces.

## 3. Operational Procedure
1. **Corpus Acquisition and Provenance Cataloging**:
   - Reference the [source map](../../../designer/references/source-provenance.md) for pinned repository endpoints and corpus versions.
   - Archive raw text collections with cryptographic content hashes, licenses, and snapshot timestamps.
2. **Deterministic Passage Indexing & Graph Construction**:
   - Chunk documents deterministically into indexed passages.
   - Extract typed entity-relation-entity triples linked to supporting passage identifiers (`d01#p1`).
3. **Task Materialization & Backward Chaining**:
   - Construct schema-compliant task records:
     ```json
     {"task_id":"syn-bio-001","question":"Which region contains Mira Sol's birthplace?","corpus_snapshot":"fixture-v1","proof":["d01#p1","d02#p1"],"gold_answer":"Delta","split":"test","difficulty":"two-hop"}
     ```
   - Partition train/dev/test splits by entity clusters to prevent bridge memorization.
4. **Execution Interface & Sandbox Provisioning**:
   - Implement `search(query, k)` and `open(passage_id)` interfaces backed strictly by the frozen index.
   - Enforce hard limits on maximum retrieval rounds and per-call return counts.
5. **Implement Compositional Evaluator**:
   - Parse candidate submissions extracting both `final_answer` and `cited_evidence`.
   - Calculate exact match answer accuracy, evidence precision, evidence recall, and strict joint grounded success:
     $$\text{Grounded Success} = \mathbb{I}(\text{Answer Met}) \times \mathbb{I}(\text{Evidence Recall} = 1.0)$$
6. **Fixture and Boundary Verification**:
   - Validate against [synthetic_graph.json](../../assets/synthetic_graph.json) using shipped test suites:
     ```sh
     cd ../../scripts
     python3 score_compositional.py ../assets/synthetic_graph.json
     python3 -m unittest -v test_score_compositional.py
     ```

## 4. Critical Invariants & Pitfalls
- **Parametric Memory False Positives**: Evaluating only the final answer string allows LLMs relying on pre-training memory to score 100% without searching or grounding claims in the corpus.
- **Unverified Live Corpus Substitution**: Replacing an unavailable frozen corpus with a live search engine silently alters the benchmark construct and destroys reproducibility.
- **Dangling Passage References**: Modifying chunking logic after qrels creation invalidates passage IDs and breaks evidence scoring.
- **Overlooking Distractor Interference**: Omitting plausible topical distractors simplifies retrieval into basic keyword matching rather than discriminating evidence evaluation.

## 5. Decision Heuristics & Trade-offs

| Index & Retrieval Backend | Primary Advantages | Latent Risks & Trade-offs | Recommended Context |
| :--- | :--- | :--- | :--- |
| **Local BM25 / Lucene Index** | Fully deterministic; zero vector-model drift; lightweight memory footprint | Misses semantic synonyms and complex paraphrastic queries | Reproducible keyword-based multi-hop retrieval benchmarks |
| **Dense Vector Embeddings (Chroma / FAISS)** | Handles semantic paraphrasing and conceptual query matching | Embedding model version changes or float precision can alter top-k ranks | High-level synthesis and natural language question-answering tasks |
| **Hybrid Dense + Lexical Fusion** | Maximizes recall across exact named entities and semantic concepts | Higher indexing latency and tuning complexity for fusion weights | Comprehensive exploratory web search benchmarks |

## 6. Self-Verification Checklist
- [ ] Task records maintain persistent `task_id` and explicit proof passage lists.
- [ ] Search harness connects strictly to frozen local indices without unpinned live web calls.
- [ ] Evaluator decouples answer correctness from evidence precision and recall.
- [ ] Partial evidence citations yield fractional recall and zero strict grounded success.
- [ ] Shipped test suite (`test_score_compositional.py`) passes against [synthetic_graph.json](../../assets/synthetic_graph.json).

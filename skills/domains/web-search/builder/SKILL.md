---
name: web-search-benchmark-builder
description: Implement web-search benchmark datasets, environments, submissions, and grading from a designer's task contract, including corpus-grounded, interactive, multimodal, and structured-output workflows.
---

# Build Web-Search Benchmarks

- **References**: [implementation-patterns](references/implementation-patterns.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Designer task specifications, query definitions, multi-hop evidence requirements, frozen web corpus snapshots (WARC/Common Crawl/Wikipedia), temporal cutoff rules, tool APIs, and evaluation metrics.

### Output Artifacts
- **Output Artifacts**: Executable benchmark suites, local search indices (BM25/vector/hybrid), sandboxed web browsing harnesses, task split files (`tasks.jsonl`), protected answer ledgers (`gold_answers.jsonl`), and scoring evaluators (`evaluate_submission.py`).

### Role Boundary
- **Role Boundary**: Builder implements the technical retrieval environment, tool execution harnesses, document indexing, submission parsers, and metric evaluators according to designer specifications. Verifier independently executes quality gates.

## 2. Construct Validity Criteria
- **Target Capability**: Measure autonomous agents' multi-hop web search, browsing, evidence synthesis, and citation-grounded answer production under bounded tool budgets, as exercised by the built benchmark suites.
- **Mandatory Multi-Hop Traversal**: Answering target questions must require traversing an evidence chain across 2 to 4 distinct entities or web documents. Queries solvable via single-snippet lookup fail construct validity.
- **Disambiguation & Contradiction Resistance**: The search space must incorporate realistic distractors, outdated articles, and name collisions to test whether agents verify authority and temporal constraints.
- **Parametric Memory Resistance**: Tasks must resist zero-shot resolution from LLM parametric weights alone; closed-book baseline evaluations must verify near-zero baseline performance.
- **Temporal Cutoff Anchoring**: Web states must be tied to explicit temporal boundaries. Evaluators must verify that outdated or post-cutoff pages do not invalidate scoring.

## 3. Operational Procedure
1. **Method Routing and Sub-Skill Binding**:
   - Align the designer specification to corresponding builder and verifier sub-skills using the routing map:
     | Plan method (designer sub-skill) | Builder sub-skill | Verifier sub-skill |
     | :--- | :--- | :--- |
     | `curated-hard-questions` | [build-package-and-grade-answer-tasks](sub-skills/build-package-and-grade-answer-tasks/SKILL.md) | `verify-answer-tasks` |
     | `corpus-grounded-composition` | [build-corpus-to-compositional-tasks](sub-skills/build-corpus-to-compositional-tasks/SKILL.md) | `verify-corpus-composition` |
     | `interactive-multimodal-search` | [build-interactive-environment-execution](sub-skills/build-interactive-environment-execution/SKILL.md) | `verify-interactive-search` |
     | Cross-cutting structured outputs | [build-structured-output-scoring](sub-skills/build-structured-output-scoring/SKILL.md) | `verify-structured-output` |
2. **Build Search Environment & Corpus Stores**:
   - Ingest source web snapshots, extract clean text, and generate deterministic document and chunk IDs.
   - Build local search indices (Elasticsearch, Lucene, or BM25) with deterministic ranking and tie-breaking.
3. **Assemble Task and Protected Answer Records**:
   - Construct schema-compliant task records (`task_id`, `query`, `cutoff`, `allowed_tools`, `tool_budgets`).
   - Store gold answers, evidence URL paths, and intermediate hops in protected files quarantined from agent access.
4. **Implement Execution Harness & Tool Wrappers**:
   - Expose controlled tool endpoints (`search`, `open_page`, `interact_user`).
   - Enforce external hard call budgets and per-page timeout caps.
5. **Construct Scoring Engines**:
   - Implement deterministic text normalization (lowercasing, punctuation stripping, article removal, unit canonicalization).
   - Compute exact match, token F1, evidence chain recall, and structured tabular accuracy metrics.
6. **Boundary Fixture Verification**:
   - Validate harness against synthetic test fixtures: correct multi-hop traversal, snippet shortcut attempt, unreachable URL, and empty submission.

## 4. Critical Invariants & Pitfalls
- **Accidental Keyword Leakage**: Including distinctive terms from the target answer within the prompt text or intermediate URL queries allows trivial keyword matching.
- **Snippet-Sufficient Leakage**: If the search engine snippet contains the complete answer, the agent bypasses full webpage fetching and cross-source synthesis.
- **Live Link Rot & Volatility**: Pointing directly to live web URLs without offline archiving causes tasks to break when websites update or go offline.
- **Uncontrolled Tool Budget Leaks**: Allowing unbounded search queries enables brute-force guessing and masks search inefficiencies.

## 5. Decision Heuristics & Trade-offs

| Search Environment Implementation | Primary Advantages | Latent Risks & Trade-offs | Recommended Context |
| :--- | :--- | :--- | :--- |
| **Local Mock Search Engine (Elasticsearch / Whoosh)** | Completely deterministic; zero network dependency; instant local indexing | Limited web scale; text-only without dynamic JavaScript execution | High-throughput regression suites and reproducible multi-hop benchmarks |
| **Frozen Web Graph Snapshot (WARC / Common Crawl)** | Authentic web page structures, full links, and temporal immutability | Heavy storage footprint; complex DOM parsing for dynamic sites | Deep exploratory browsing and multi-source web navigation benchmarks |
| **Live API with Temporal Pinning (Bing / Tavily / Google)** | Real-world search friction; massive long-tail information coverage | API rate limits, non-deterministic ranking shifts, financial costs | Live-event tracking and real-time open-domain research benchmarks |

## 6. Self-Verification Checklist
- [ ] Builder workflow correctly binds the declared design method to its sub-skill implementation.
- [ ] Search environment enforces multi-hop evidence requirements across distinct web documents.
- [ ] Local search index or frozen web archive eliminates reliance on unversioned live URLs.
- [ ] Task records separate candidate-visible queries from protected gold answers and evidence paths.
- [ ] Execution harness enforces hard call limits independently outside the agent process.
- [ ] Evaluator handles exact match, token F1, and missing submission outputs deterministically.

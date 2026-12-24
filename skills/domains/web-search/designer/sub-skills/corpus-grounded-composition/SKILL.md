---
name: corpus-grounded-composition
description: Design reproducible search benchmarks whose answers require joining evidence across a corpus, with explicit proof units for facts, reports, or complete tables.
---

# Corpus-Grounded Composition

- **References**: [decision-patterns](../../references/decision-patterns.md), [source-provenance](../../references/source-provenance.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Frozen web/text corpus collections (e.g. Wikipedia dumps, Common Crawl slices, multi-document web scrapes), entity-relation graphs, factual schemas, and composition objectives (multi-hop graph paths, multi-aspect reports, tabular extraction).

### Output Artifacts
- **Output Artifacts**: Structured task definitions with explicit proof units (`task_spec.json`), frozen evidence graph mappings (`evidence_graph.json`), gold relation paths, atomic nugget catalogs, and split partitions (`splits.json`).

### Role Boundary
- **Role Boundary**: Designer defines the compositional graph schemas, multi-source proof structures, split isolation rules, and rubric criteria. Builder implements the corpus indexing, task generation pipelines, and scoring harnesses; verifier executes gate controls.

## 2. Construct Validity Criteria
- **Mandatory Multi-Node Proof Chains**: Every composition task must require combining evidence across at least two distinct passages or documents (e.g., entity A -> entity B -> entity C). Tasks solvable via single-passage lookups fail construct validity.
- **Shortcut Resistance**: The direct query-to-answer edge must not exist in any single document or snippet. Search queries containing the question text must not surface the gold answer without traversing intermediate entities.
- **Explicit Proof Unit Grounding**: Success is measured via verifiable units: explicit edge IDs, atomic nugget IDs, or tabular primary keys. Answer strings without corresponding proof units are considered incomplete.
- **Decoupled Retrieval and Answer Scoring**: Evaluators must report retrieval recall/precision independently from final answer accuracy or report synthesis quality.

## 3. Operational Procedure
1. **Choose Proof Unit Paradigm**:
   - Select appropriate proof unit representation:
     - *Relational graph path*: Multi-hop entity/relation chains (e.g. DRBENCHER style).
     - *Atomic report nuggets*: Multi-point factual nuggets and citation qrels (e.g. RAVine style).
     - *Tabular schema*: Primary key entities and structured attribute columns (e.g. WideSearch style).
2. **Freeze Evidence Corpus and Extract Graph**:
   - Record document/passage IDs, snapshot timestamps, content hashes, and canonical URLs.
   - Extract entity-relation triples and maintain bi-directional provenance links back to source passage offsets.
3. **Generate Multi-Hop Tasks via Backward Chaining**:
   - Sample target answer node, step backward through intermediate relation edges, and formulate natural question text from the origin entity.
   - Ensure question phrasing avoids verbatim naming of intermediate bridge nodes.
4. **Audit Shortcut Leakage & Answerability**:
   - Query search index with proposed question; verify no single retrieved snippet contains the final answer.
   - Execute baseline solver to confirm target answer is reachable within declared action and tool budgets.
5. **Construct Non-Leaking Splits**:
   - Partition train/dev/test splits by entity clusters and source document subgraphs to prevent memorization of intermediate bridge nodes.
   - Document corpus hashes, task counts, and hop-depth distributions.

## 4. Critical Invariants & Pitfalls
- **Direct Snippet Shortcuts**: Accidental co-occurrence of initial entity and final answer in a single web page or summary box destroys the multi-hop requirement.
- **Conflating Retrieval Recall with Synthesis**: Scoring only whether an agent fetched relevant documents without verifying correct factual synthesis overstates agent reasoning ability.
- **Ambiguous Entity Bridges**: Using common or polysemous entity names as intermediate hops without disambiguation creates multiple conflicting answer paths.
- **Graph Partition Leakage**: Placing different questions that share intermediate bridge entities across train and test splits allows memorization of bridge nodes.

## 5. Decision Heuristics & Trade-offs

| Composition Formulation | Primary Advantages | Latent Risks & Trade-offs | Recommended Context |
| :--- | :--- | :--- | :--- |
| **Relational Graph Path QA** | Clear deterministic proof chains; unambiguous exact match answers | Restricts evaluation to discrete relational knowledge triples | Multi-hop reasoning benchmarks and factual verification tasks |
| **Atomic Fact Nugget Rubrics** | Captures complex prose report synthesis and nuanced evidence attribution | Requires LLM or human adjudication of nugget coverage | Comprehensive research report and deep web synthesis benchmarks |
| **Tabular Matrix Extraction** | Evaluates broad entity enumeration, schema adherence, and recall | High annotation cost; sensitive to table alignment and missing fields | Broad web aggregation and competitive intelligence extraction tasks |

## 6. Self-Verification Checklist
- [ ] Task specifications require joining evidence across two or more distinct corpus documents.
- [ ] Backward-chaining generation verifies that no single snippet provides a shortcut to the final answer.
- [ ] Output definitions include explicit proof units (graph edge IDs, nugget IDs, or table primary keys).
- [ ] Retrieval metrics (passage Recall@k) and answer accuracy are decoupled into distinct reporting fields.
- [ ] Split generation partitions entity clusters to prevent bridge-entity memorization across splits.
- [ ] References [curated-hard-questions](../curated-hard-questions/SKILL.md) and paired [build-corpus-to-compositional-tasks](../../../builder/sub-skills/build-corpus-to-compositional-tasks/SKILL.md).

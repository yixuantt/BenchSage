---
name: frozen-corpus-retrieval-design
description: Design a reproducible retrieval or evidence-finding benchmark over a fixed document corpus, including relevance, coverage, and answer-quality contracts.
---

# Design Fixed-Corpus Retrieval Tasks

Fixed-corpus retrieval tasks evaluate an agent's capability to discover relevant, complementary scientific evidence across a frozen corpus of scholarly papers. Tasks evaluate ranked retrieval, multi-intent exploration, citation path reconstruction, and aspect coverage under fixed search budgets.

- **References**: [source-provenance](../../references/source-provenance.md), [stress-test-extensions](../../references/stress-test-extensions.md), [worked-designs](../../references/worked-designs.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Research capability claims, scholarly paper corpora (e.g., arXiv, PubMed), document chunking specifications, query definitions, search/call budgets, and evaluation quotas.

### Output Artifacts
- **Output Artifacts**: Structured retrieval task specifications including immutable corpus snapshot manifests, document ID mappings, aspect-decomposed query definitions, ground-truth relevance annotations (qrels), ranking metric contracts, and builder handoff documentation for [build-frozen-corpus-retrieval](../../../builder/sub-skills/build-frozen-corpus-retrieval/SKILL.md).

### Role Boundary
- **Role Boundary**: Defines corpus boundaries, query aspects, relevance schemas, and retrieval evaluation metrics.
  - *Mandatory Duties*: Publish immutable corpus snapshot hashes; decompose queries into independently judgeable evidence aspects; define explicit relevance grades; partition splits by research topic family.
  - *Strict Prohibitions*: Prohibited from generating search indexes or packaging container environments (reserved for Builder). Prohibited from certifying verification admission decisions (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate scholarly document retrieval, multi-faceted scientific query comprehension, complementary evidence discovery, and citation path reconstruction.

### Observable Evidence
- **Observable Evidence**: Deterministic ranking metrics (nDCG@k, MRR), set-based aspect coverage (Recall@k across required query dimensions), and exact document ID alignment against human-adjudicated qrels.

### Construct Smells
- **Construct Smells**:
  - *Single-Hop Keyword Lookups*: Queries answerable by exact title or author string search without requiring semantic or aspect-level retrieval.
  - *Uncalibrated Aspect Collapsing*: Evaluating multi-faceted scientific queries with a single flat document list, failing to measure whether all necessary sub-claims were retrieved.
  - *Live Endpoint Non-Determinism*: Relying on live web or API search endpoints that drift over time, invalidating frozen ground-truth qrels.
  - *Survey Paper Shortcut Leakage*: Including review papers published after the cutoff date that directly summarize the query's target literature.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Curate scholarly document collections. Freeze corpus snapshot dates, chunking boundaries, and document IDs.
- Record cryptographic SHA-256 digests for all raw corpus files and index manifests.

### Step 2: Observation & Interface Surface Mapping
- Define turn-zero observations: query string, background scope, and allowed search operations (`bm25_search`, `dense_retrieve`, `get_document`).
- Ensure private qrels relevance files and aspect mappings remain strictly hidden from the agent environment.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Construct dual retrieval evaluation metrics:
  - Ranking performance: nDCG@k and MRR over graded relevant documents.
  - Aspect coverage: recall over unique required evidence dimensions.
- Author negative controls: an empty submission scores 0.0; retrieving documents matching superficial keywords but missing required aspects must fail coverage checks.

### Step 4: Package Validation & Downstream Handoff
- Group queries by topic and research family to prevent near-duplicate leakage across splits.
- Hand off corpus manifests, qrels files, and evaluation parameters to the Builder.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Multi-Aspect Complementarity Requirement)*: Complex scientific queries must require retrieving at least two distinct papers covering complementary aspects; single-document matches violate construct validity.
- *Invariant 2 (Frozen Corpus Snapshot Immutability)*: Corpus contents, chunking strategies, and document IDs must be frozen with published cryptographic hashes; live API drift invalidates qrels.
- *Invariant 3 (Publication Cutoff Enforcement)*: All documents in the corpus must predate the declared evaluation cutoff timestamp to prevent retrospective literature reviews from answering the question directly.
- *Invariant 4 (Topic-Family Split Isolation)*: All queries, documents, and variants related to the same specific research thread or author group must remain in the same split partition.

## 5. Decision Heuristics & Trade-offs

| Research Benchmark Paradigm | Evidence Mechanics | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **Frozen Local Academic Corpus Retrieval** | Index curated papers locally with fixed document IDs and pre-computed qrels | 100% reproducible, zero web drift, deterministic ranking and aspect recall | Does not model dynamic web exploration or evolving scientific discovery | Systematic literature search, retrieval-augmented generation (RAG) |
| **Structured Systematic Comparison Synthesis** | Agents populate relational database tables from multi-paper comparisons | Exact schema/relational evaluation, deterministic field-level scoring | Requires structured schemas; does not evaluate long-form narrative prose | Meta-analyses, clinical trial comparisons, parameter extraction |
| **Fact-Checked Rubric with Grounded Citations** | Long-form report evaluated via atomic checklists and citation entailment checks | Evaluates deep scientific writing, nuance, and evidence attribution | Requires fine-grained rubric authoring and citation span resolution | Comprehensive literature reviews, scientific grant/report synthesis |

## 6. Self-Verification Checklist

- [ ] Corpus snapshot is frozen with verified document ID mappings and cryptographic digests.
- [ ] Query definitions decompose into explicit, independently judgeable evidence aspects.
- [ ] Evaluation metrics assess both ranked retrieval (nDCG@k) and aspect recall coverage.
- [ ] All corpus assets respect strict publication cutoffs with zero retrospective leakage.
- [ ] Split partitioning groups queries by topic family to prevent cross-split contamination.

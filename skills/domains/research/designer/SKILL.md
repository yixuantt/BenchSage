---
name: research-benchmark-designer
description: Turn a research-agent capability claim into a task, evidence protocol, oracle, comparison, and implementable benchmark handoff.
---

# Design Research Benchmarks

The research benchmark designer specifies benchmark tasks evaluating autonomous research agents on scientific literature retrieval, multi-source evidence synthesis, evolving open-question investigation, structured research artifact generation, and bounded workspace problem solving. Tasks enforce multi-document synthesis, verifiable citation attribution, and epistemic uncertainty calibration.

- **References**: [source-provenance](references/source-provenance.md), [stress-test-extensions](references/stress-test-extensions.md), [worked-designs](references/worked-designs.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Research capability claims, scholarly domain corpora (e.g., arXiv, PubMed, open scientific datasets), target research questions, time/step budgets, citation grounding requirements, and macro quotas from `contracts/plan.schema.json`.

### Output Artifacts
- **Output Artifacts**: Formal plan specification selecting method sub-skills ([frozen-corpus-retrieval](sub-skills/frozen-corpus-retrieval/SKILL.md), [research-report-quality](sub-skills/research-report-quality/SKILL.md), [open-question-investigation](sub-skills/open-question-investigation/SKILL.md), [structured-research-artifacts](sub-skills/structured-research-artifacts/SKILL.md), or [bounded-multi-source-workspaces](sub-skills/bounded-multi-source-workspaces/SKILL.md)), task item schemas, source provenance records, reference solutions, oracle specifications, split manifests, and builder handoff packages.

### Role Boundary
- **Role Boundary**: Defines research task constructs, evidence protocols, and admission contracts; specifies what constitutes valid scientific evidence.
  - *Mandatory Duties*: Ground tasks in multi-document synthesis requirements; define explicit publication date cutoffs; specify atomic citation verification rules; document source provenance and licensing.
  - *Strict Prohibitions*: Prohibited from indexing corpora, packaging runtime containers, or writing grader scripts (reserved for Builder). Prohibited from certifying gate passes or executing verifier trials (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate scientific literature exploration, cross-document evidence synthesis, hypothesis generation, methodological critique, citation attribution, and structured research artifact extraction.

### Observable Evidence
- **Observable Evidence**: Deterministic citation span verification against primary literature, aspect-level retrieval coverage (Recall@k, nDCG), structured schema and database delta accuracy, and calibrated uncertainty scoring on evolving questions.

### Construct Smells
- **Construct Smells**:
  - *Single-Document Factoid Lookups*: Tasks answerable via verbatim keyword matching on a single paper abstract or summary memo without cross-source synthesis.
  - *Hallucinated Citation Bypasses*: Oracles accepting fluent prose with synthetic, unverified, or irrelevant citation links as grounded scientific reports.
  - *Premature Certainty on Open Questions*: Rewarding dogmatic assertions on unresolved scientific questions while penalizing disciplined probabilistic uncertainty.
  - *Answer Leakage in Corpus Ingestion*: Including survey papers or review articles published after the cutoff date that directly summarize the target answer.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Curate scholarly document corpora (PDFs, LaTeX source, parsed text) and experimental datasets. Pin corpus snapshots, publication date cutoffs, and document checksums.
- Verify academic licensing terms and record immutable source provenance.

### Step 2: Observation & Interface Surface Mapping
- Define turn-zero observations: research question, domain scope, available query tools, and search indices.
- Keep gold reference reports, qrels relevance files, and hidden rubric dimensions strictly outside the agent environment.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Construct multi-tier evaluation oracles:
  - Retrieval gate: evaluate aspect-level precision, recall, and nDCG over target document IDs.
  - Report gate: evaluate atomic checklist coverage and verify that cited text spans entail the associated claims.
- Author negative controls: an empty submission scores 0.0; a report citing irrelevant papers or asserting unsupported conclusions must fail boundary checks.

### Step 4: Package Validation & Downstream Handoff
- Validate plan schema compliance against `contracts/plan.schema.json`.
- Hand off structured task specifications to the Builder via the appropriate sub-skill route.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Multi-Source Synthesis Requirement)*: Research tasks must require information from at least two distinct, non-overlapping primary sources; tasks solvable from a single document abstract violate construct validity.
- *Invariant 2 (Strict Citation Grounding)*: Every factual assertion in an evaluated research deliverable must be tied to a verified citation span in the corpus; presence of ungrounded or hallucinated citations triggers failure.
- *Invariant 3 (Publication Cutoff Enforcement)*: All corpus documents, preprints, and knowledge sources must respect a strict temporal cutoff to prevent an agent from retrieving post-hoc summaries of the discovery.
- *Invariant 4 (Topic-Family Split Isolation)*: Tasks and papers originating from the same research initiative, survey family, or laboratory must remain in the same split partition to prevent memorization of specific citation clusters.

## 5. Decision Heuristics & Trade-offs

| Research Benchmark Paradigm | Evidence Mechanics | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **Frozen Local Academic Corpus Retrieval** | Index curated papers locally with fixed document IDs and pre-computed qrels | 100% reproducible, zero web drift, deterministic ranking and aspect recall | Does not model dynamic web exploration or evolving scientific discovery | Systematic literature search, retrieval-augmented generation (RAG) |
| **Structured Systematic Comparison Synthesis** | Agents populate relational database tables from multi-paper comparisons | Exact schema/relational evaluation, deterministic field-level scoring | Requires structured schemas; does not evaluate long-form narrative prose | Meta-analyses, clinical trial comparisons, parameter extraction |
| **Fact-Checked Rubric with Grounded Citations** | Long-form report evaluated via atomic checklists and citation entailment checks | Evaluates deep scientific writing, nuance, and evidence attribution | Requires fine-grained rubric authoring and citation span resolution | Comprehensive literature reviews, scientific grant/report synthesis |

## 6. Self-Verification Checklist

- [ ] Task specification requires synthesizing evidence across multiple distinct primary sources.
- [ ] Document corpus enforces strict temporal publication cutoffs with verified snapshot hashes.
- [ ] Evaluation contracts require explicit citation verification rather than relying on ungrounded prose.
- [ ] Negative controls (empty submission, single-source shortcuts, hallucinated citations) fail evaluation gates.
- [ ] Planned splits cluster instances by research program and topic family to prevent cross-split leakage.

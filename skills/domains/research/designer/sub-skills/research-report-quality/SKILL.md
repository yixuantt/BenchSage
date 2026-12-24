---
name: research-report-quality-design
description: Design long-form research-report tasks with interpretable content, analysis, presentation, process, and citation-grounding scores.
---

# Design Report-Quality and Citation-Grounding Tasks

Report-quality and citation-grounding tasks evaluate an agent's capability to synthesize complex, multi-source scientific literature into formal research reports. Tasks enforce fine-grained content coverage, methodological critique, structured document formatting, and atomic citation entailment verification.

- **References**: [source-provenance](../../references/source-provenance.md), [stress-test-extensions](../../references/stress-test-extensions.md), [worked-designs](../../references/worked-designs.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Research questions, multi-paper scientific corpora (e.g., arXiv, PubMed, clinical trial registries), citation verification rules, report format templates, token/word budgets, and evaluation quotas.

### Output Artifacts
- **Output Artifacts**: Structured report task specifications including expert reference reports, atomic content checklists, citation audit schemas, dimension weights (content, analysis, presentation, grounding), and builder handoff documentation for [build-report-and-citation-scoring](../../../builder/sub-skills/build-report-and-citation-scoring/SKILL.md).

### Role Boundary
- **Role Boundary**: Defines report expectations, atomic checklist criteria, citation verification rubrics, and scoring dimensions.
  - *Mandatory Duties*: Specify explicit atomic checklist items; require claim-level citation entailment verification; separate factual grounding from text eloquence; enforce strict publication cutoffs.
  - *Strict Prohibitions*: Prohibited from implementing automated judge harnesses or prompt wrappers (reserved for Builder). Prohibited from certifying verification admission decisions (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate deep scientific literature synthesis, cross-document contradiction resolution, rigorous methodology critique, and accurate citation attribution in comprehensive research reports.

### Observable Evidence
- **Observable Evidence**: Deterministic coverage of atomic checklist criteria, claim-level citation entailment where primary sources support associated statements, absence of hallucinated citations, and compliance with structural document formatting.

### Construct Smells
- **Construct Smells**:
  - *Equating Citation Count with Grounding*: Awarding high grounding scores merely because a report includes numerous citations, without verifying whether cited sources actually entail the claimed facts.
  - *Monolithic Holistic Scoring*: Evaluating complex scientific reports with a single uncalibrated 1-to-5 LLM judge score that obscures factual errors behind fluent writing style.
  - *Single-Source Summarization*: Authoring tasks solvable by rephrasing a single existing review paper rather than synthesizing findings across disparate primary studies.
  - *Broken URL and Phantom Citation Bypasses*: Graders that fail to verify that cited DOIs, URLs, or paper IDs resolve to authentic primary literature.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Curate multi-paper research collections covering contested scientific questions or emerging methodologies.
- Verify that primary literature is accessible and record immutable document identifiers and publication dates.

### Step 2: Observation & Interface Surface Mapping
- Define turn-zero observations: research topic brief, required report outline, target audience, and allowed literature search tools.
- Ensure expert reference reports, hidden checklist criteria, and citation audit scripts remain strictly outside agent mounts.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Construct multi-dimensional evaluation rubrics:
  - Content coverage: weighted percentage of atomic checklist criteria addressed.
  - Citation grounding: percentage of factual claims backed by valid, entailing citations.
  - Presentation and structure: compliance with required sections, tables, and length budgets.
- Author negative controls: an empty submission scores 0.0; a fluent report with fabricated citations fails grounding checks.

### Step 4: Package Validation & Downstream Handoff
- Group report tasks by scientific topic to prevent template memorization across splits.
- Hand off task prompts, atomic checklists, citation audit protocols, and reference reports to the Builder.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Claim-Level Citation Entailment)*: Graders must verify that the cited primary document actually entails the specific factual claim made in the report; decorative or irrelevant citations must be penalized.
- *Invariant 2 (Multi-Dimensional Score Decomposition)*: Content coverage, analytical depth, presentation quality, and citation grounding must be scored as independent dimensions; never collapse them into a single holistic score.
- *Invariant 3 (Strict Publication Cutoff Enforcement)*: All literature available to the agent must predate the declared evaluation timestamp; later review papers summarizing the answer must be censored.
- *Invariant 4 (Topic-Family Split Isolation)*: All tasks and primary papers belonging to the same research domain or survey family must remain in the same split partition.

## 5. Decision Heuristics & Trade-offs

| Research Benchmark Paradigm | Evidence Mechanics | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **Frozen Local Academic Corpus Retrieval** | Index curated papers locally with fixed document IDs and pre-computed qrels | 100% reproducible, zero web drift, deterministic ranking and aspect recall | Does not model dynamic web exploration or evolving scientific discovery | Systematic literature search, retrieval-augmented generation (RAG) |
| **Structured Systematic Comparison Synthesis** | Agents populate relational database tables from multi-paper comparisons | Exact schema/relational evaluation, deterministic field-level scoring | Requires structured schemas; does not evaluate long-form narrative prose | Meta-analyses, clinical trial comparisons, parameter extraction |
| **Fact-Checked Rubric with Grounded Citations** | Long-form report evaluated via atomic checklists and citation entailment checks | Evaluates deep scientific writing, nuance, and evidence attribution | Requires fine-grained rubric authoring and citation span resolution | Comprehensive literature reviews, scientific grant/report synthesis |

## 6. Self-Verification Checklist

- [ ] Task requires synthesizing findings across multiple distinct primary sources.
- [ ] Evaluation rubric decomposes into atomic checklist criteria and citation entailment checks.
- [ ] Factual claims are verified against primary text spans rather than counting raw citations.
- [ ] Evaluation contracts enforce strict publication cutoffs with zero retrospective leakage.
- [ ] Reference report achieves full credit and negative boundary controls fail cleanly.

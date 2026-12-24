---
name: web-search-benchmark-designer
description: Design benchmarks for agents that search, browse, and synthesize web evidence. Select a method for curated hard questions, compositional corpus tasks, interactive or multimodal search, or structured outputs.
---

# Web-Search Benchmark Design

## 1. Scope & Contracts

### Input Context
- **Input Context**: Web-search capability hypotheses, target operational environments (live search APIs, frozen web snapshots, local search indices), domain sampling frames, temporal cutoff criteria, and research questions regarding multi-hop information retrieval and synthesis.

### Output Artifacts
- **Output Artifacts**: Benchmark design blueprint (`design_plan.json`), task specification records with multi-hop query structures, expected evidence trails, tool budget parameters, evaluation rubrics, and builder handoff contracts.

### Role Boundary
- **Role Boundary**: Designer defines the benchmark construct, query synthesis strategy, verification criteria, and difficulty strata. Builder implements search harnesses, scrapers, and evaluators; verifier validates package integrity and executes admission gates.

## 2. Construct Validity Criteria
- **Mandatory Multi-Hop Navigation**: Queries must require navigating multiple web pages, synthesizing disparate sources, and verifying temporal constraints. Single-hop entity lookups answerable directly via search engine snippets fail construct validity.
- **Information Discrimination & Disambiguation**: Tasks must challenge the agent to filter SEO spam, outdated facts, ambiguous entity names, and conflicting news reports.
- **Auditable Evidence Provenance**: Every task specification must include an explicit chain of evidence linking query terms through intermediate retrieved documents to the ground-truth answer.
- **Temporal and Corpus Pinning**: Web state must be grounded in an auditable timestamp or frozen snapshot. Live web changes must not invalidate gold answer stability.

## 3. Operational Procedure
1. **Define Research Construct & Method Alignment**:
   - Align target research question to the appropriate design sub-skill:
     - *Obscure, uniquely verifiable facts*: Route to [curated hard questions](sub-skills/curated-hard-questions/SKILL.md).
     - *Multi-source composition and tabular extraction*: Route to [corpus-grounded composition](sub-skills/corpus-grounded-composition/SKILL.md).
     - *Interactive browsing, DOM navigation, visual search*: Route to [interactive and multimodal search](sub-skills/interactive-multimodal-search/SKILL.md).
   - Review patterns in [design decision patterns](references/decision-patterns.md) and source provenance in [source provenance](references/source-provenance.md).
2. **Formulate Task Schema and Interaction Budget**:
   - Define schema specifying `task_id`, query text, temporal cutoff date, allowed search/browse tools, maximum round budget, and gold answer.
   - Specify hard constraints on per-episode search calls and total page fetches.
3. **Curate Multi-Source Evidence Chains**:
   - Construct multi-hop questions requiring joint information from at least two independent domains or pages.
   - Verify that gold answers cannot be retrieved directly from isolated snippet summaries.
4. **Establish Scoring and Oracle Protocols**:
   - Select evaluation oracle (exact string match for canonical entities, normalized F1/n-gram overlap, or frozen LLM rubric for compositional answers).
   - Establish penalty rules for hallucinated citations, broken URLs, and truncated trajectories.
5. **Construct Split Partitions and Leakage Guards**:
   - Partition train, dev, and test sets to prevent source family or template overlap.
   - Verify that private gold answers and intermediate hops are excluded from candidate-visible task inputs.

## 4. Critical Invariants & Pitfalls
- **Snippet-Sufficient Query Fallacy**: Designing questions whose answers appear entirely in the search engine result snippet bypasses web browsing and link traversal entirely.
- **Temporal Web Drift**: Relying on unpinned live web queries leads to non-reproducible answers when target websites update, relocate, or block scraping.
- **SEO and Spam Contamination**: Uncurated web queries often retrieve commercial marketing or AI-generated spam that obscures verifiable factual consensus.
- **Unbounded Action Loops**: Omitting explicit caps on tool invocations allows agents to issue hundreds of indiscriminate queries, inflating resource costs without measuring search efficiency.

## 5. Decision Heuristics & Trade-offs

| Search Environment Paradigm | Primary Advantages | Latent Risks & Trade-offs | Recommended Context |
| :--- | :--- | :--- | :--- |
| **Local Mock Search Engine (Elasticsearch / Whoosh)** | Fully deterministic; offline execution; zero external API costs; instant indexing | Lacks live web scale; text-only without full browser DOM rendering | Unit testing, CI regression suites, and frozen academic corpus benchmarks |
| **Frozen Web Graph Snapshot (Common Crawl / WARC)** | Complete web fidelity; frozen temporal state; reproducible link traversal | Massive storage footprint; stale JavaScript rendering; broken dynamic pages | Multi-hop exploratory web navigation and link-graph traversal benchmarks |
| **Live API with Temporal Pinning (Bing / Google / Tavily)** | Massive coverage of current information; authentic real-world search friction | Non-deterministic rankings; API rate limits, deprecations, and financial cost | Frontier live-event tracking and real-time open-domain research benchmarks |

## 6. Self-Verification Checklist
- [ ] Benchmark tasks require multi-hop synthesis across multiple distinct URLs rather than single-snippet lookup.
- [ ] Task specifications contain unique `task_id`, explicit query text, temporal cutoff, and tool call caps.
- [ ] Environment choice (local index, frozen snapshot, or live API) is explicitly justified with temporal pinning safeguards.
- [ ] Evaluation oracle and scoring rubrics are defined with unambiguous string normalization or grading rubrics.
- [ ] Test split partition guarantees zero leakage of gold evidence chains or hidden verification labels.

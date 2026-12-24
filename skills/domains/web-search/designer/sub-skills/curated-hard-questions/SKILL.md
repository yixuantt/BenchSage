---
name: curated-hard-questions
description: Design human-curated or hybrid web-search questions that are difficult to retrieve but have a short, stable and adjudicable answer.
---

# Curated Hard Questions

- **References**: [decision-patterns](../../references/decision-patterns.md), [source-provenance](../../references/source-provenance.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Obscure long-tail factual domains, verified web source documents, temporal cutoff definitions, entity alias catalogs, and capability hypotheses targeting complex multi-hop retrieval with concise adjudicable answers.

### Output Artifacts
- **Output Artifacts**: Structured question specification records (`tasks.jsonl`), accepted answer lists with canonical aliases (`answers.jsonl`), quoted evidence provenance maps, operation constraint tags (temporal, numerical, statistical), and difficulty tier calibrations.

### Role Boundary
- **Role Boundary**: Designer creates reverse-designed question schemas, validates multi-hop search necessity, filters out snippet shortcuts, and defines answer equivalence oracles. Builder implements the execution harness and scoring; verifier executes quality gates.

## 2. Construct Validity Criteria
- **Search Necessity and Parametric Resistance**: Questions must not be answerable using model parametric memory alone or through single-snippet search engine overviews. Closed-book baseline models must achieve near-zero accuracy on the task set.
- **Answer-First Backward Design**: Questions must be constructed backwards from verified evidence passages, ensuring the factual answer is uniquely determined and supported by an auditable chain of evidence.
- **Unambiguous Adjudicability**: The target fact must resolve to a concise, stable entity, number, or date with an enumerated list of valid spelling/unit variants. Questions with contradictory online consensus must be discarded.
- **Temporal Stability & Drift Control**: Questions involving current events or recent facts must include explicit as-of timestamps and cutoff dates. Time-sensitive answers must be evaluated against frozen snapshots or temporally pinned versions.

## 3. Operational Procedure
1. **Source Fact Selection and Provenance Pinning**:
   - Select an authoritative, obscure long-tail fact from primary web sources.
   - Record canonical URL, page snapshot, snapshot timestamp, and exact supporting text passage.
2. **Backward-Chaining Question Generation**:
   - Formulate question requiring two or more operations (e.g. identify entity meeting condition X, then retrieve its attribute Y, then calculate Z).
   - Invert relation directions to prevent simple keyword search matches against the source title.
3. **Filter Direct Snippets and Parametric Memorization**:
   - Evaluate question across popular web search engines; verify first-page snippets do not reveal the answer.
   - Test question against frontier closed-book LLMs without web tools; confirm near-zero pass rate.
4. **Dual-Reviewer Solvability & Disambiguation Audit**:
   - Have two independent human reviewers solve the question using only allowed web search tools.
   - Enumerate all acceptable aliases, acronyms, and formatting variants (e.g. ISO dates vs spoken dates).
   - Reject candidates where sources present conflicting evidence or ambiguous entities.
5. **Construct Non-Leaking Splits & Metadata Schema**:
   - Partition train/test splits by entity topic and query family to prevent shortcut transfer.
   - Format task records with complete metadata:
     ```yaml
     task_id: syn-bio-001
     question: Which region contains the birthplace of the fictional researcher Mira Sol?
     required_relations: [born_in, located_in]
     visible_to_agent: [question, corpus search tool]
     hidden_from_agent: [answer, gold_evidence_ids]
     gold_answer: Delta
     gold_evidence_ids: [d01#p1, d02#p1]
     difficulty: two-hop / explicit entity
     termination: final answer or 8 search/open actions
     reset: clear transcript and search state; retain frozen corpus
     split: test
     primary_metric: exact normalized answer accuracy
     ```

## 4. Critical Invariants & Pitfalls
- **Snippet-Sufficient Question Leakage**: If an existing knowledge graph or search engine snippet answers the query in one line, the task tests snippet reading rather than exploratory web search.
- **Uncontrolled Temporal Drift**: Facts that change over time (e.g., current CEO, latest record) become invalid without explicit temporal anchoring.
- **Under-Specified Equivalence Classes**: Failing to enumerate valid aliases (e.g. "USA", "United States", "U.S.") causes exact-match evaluators to unfairly fail correct candidate answers.
- **Contradictory Web Sources**: Web queries in controversial or poorly documented domains often surface conflicting claims; without cross-source adjudication, ground truth is corrupted.

## 5. Decision Heuristics & Trade-offs

| Design Approach | Primary Advantages | Latent Risks & Trade-offs | Recommended Context |
| :--- | :--- | :--- | :--- |
| **Answer-First Reverse Engineering** | Guarantees solvability and verified ground truth; eliminates unanswerable questions | Questions may feel synthetic or follow rigid syntactic templates | Obscure factual search and multi-hop reasoning benchmarks |
| **Expert Human Question Curation** | High ecological validity; reflects authentic human information needs | Expensive and slow; prone to under-specified constraints | Frontier benchmark evaluation for advanced research agents |
| **Automated Graph Extraction & Inversion** | Scales to thousands of diverse multi-hop questions across large corpora | Potential template artifacts; requires rigorous post-generation filtering | High-throughput pre-training and fine-grained diagnostic suites |

## 6. Self-Verification Checklist
- [ ] Question cannot be answered by closed-book baseline models without web search tools.
- [ ] Search engine snippets for the question do not directly reveal the gold answer.
- [ ] Gold answer is backed by verified source URLs and exact quoted passages.
- [ ] Accepted answer list comprehensively enumerates valid entity aliases and formatting variants.
- [ ] Reviewers independently verify question solvability and resolve any source contradictions.
- [ ] Follows reference specification schema illustrated in the synthetic stable-fact question design.

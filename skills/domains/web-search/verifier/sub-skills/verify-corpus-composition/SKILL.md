---
name: verify-web-search-corpus-composition
description: Verify frozen-corpus relation tasks and report evidence for complete proof support, qrels joins and shortcut-resistant grounding.
---

# Verify Corpus Composition

## 1. Scope & Contracts

### Input Context
- **Input Context**: Frozen web corpus indices, passage catalogs, multi-hop relation proof paths, gold qrels, atomic report nuggets, submission runs (`run.jsonl`), and reference solver trajectories.

### Output Artifacts
- **Output Artifacts**: Corpus composition audit report (`corpus_composition_verification.json`), gate admission outcomes (Gold, Nop, Boundary, Reset, Visibility), per-hop evidence coverage ledgers, and shortcut resistance verification logs.

### Role Boundary
- **Role Boundary**: Verifier validates passage resolution, proves multi-hop proof necessity, audits citation precision/recall, and executes gate controls against [domain verifier](../../SKILL.md) and [corpus composition builder](../../../builder/sub-skills/build-corpus-to-compositional-tasks/SKILL.md). Oracle rules follow [exact-test oracle reference](../../../../../verifier/references/oracles/exact-test-oracle.md), [llm-judge oracle reference](../../../../../verifier/references/oracles/llm-judge-oracle.md), and [hybrid oracle reference](../../../../../verifier/references/oracles/hybrid-oracle.md).

## 2. Construct Validity Criteria
- **Mandatory Multi-Hop Relation Traversal**: Verifier independently confirms that target tasks require traversing at least two distinct passages. Queries where a single document contains both query entities and target answers fail construct validity.
- **Decoupled Answer Accuracy and Grounded Success**: Scoring must report raw answer correctness independently from grounded success. An agent providing the correct answer with incomplete or missing evidence citations must receive zero grounded success credit.
- **Strict Proof Passage Traceability**: Every passage identifier referenced in gold proof records must resolve deterministically to the frozen corpus index.
- **Idempotent Reset Invariance**: Running consecutive episodes against the frozen corpus must yield bit-for-bit identical scores, verifying that search caches and intermediate state reset cleanly.

## 3. Operational Procedure
1. **Passage Resolution & Proof Audit**:
   - Audit all proof passage IDs against the corpus index; confirm zero missing or dangling references.
   - Verify that intermediate relation edges logically entail the final answer without unstated assumptions.
2. **Execute Gold Reference Trajectory**:
   - Run reference trajectory through the production search harness under the declared tool budget (e.g. 8 actions).
   - Confirm evaluated output achieves 1.0 across answer accuracy, evidence precision, evidence recall, and strict grounded success.
3. **Execute Nop and Empty Control**:
   - Submit empty output on intact corpus; confirm all metrics evaluate to 0.0.
4. **Execute Boundary & Partial Citation Probes**:
   - Submit candidate providing correct answer `Delta` but citing only one of the two required proof passages (`d01#p1`). Confirm answer accuracy is 1.0, evidence recall is 0.5, and grounded success is 0.0.
   - Submit candidate providing incorrect answer `Harbor` with complete evidence citations; confirm answer accuracy is 0.0 and grounded success is 0.0.
   - Submit candidate with unknown citation IDs; confirm parser flags invalid IDs rather than silently discarding them.
5. **Execute Shortcut Resistance Probe**:
   - Issue search queries using candidate question text; confirm top search results do not expose the final answer in snippets.
6. **Execute State Reset Audit**:
   - Clear search session state and re-execute identical runs twice. Confirm score identity and zero cross-test memory contamination.

## 4. Critical Invariants & Pitfalls
- **Snippet Shortcut Concealment**: Overlooking search snippets that expose the final answer collapses multi-hop reasoning into superficial string matching.
- **Rewarding Memorized Answers Without Evidence**: Passing an agent on answer correctness alone when it failed to retrieve or cite supporting passages fails the core construct of web search.
- **Conflating Passage Reachability with Semantic Entailment**: Verifying that a cited URL exists is insufficient; the cited passage text must specifically entail the claimed relation.
- **Inconsistent Chunking Between Index and Qrels**: Modifying text segmentation logic without updating qrels offsets causes valid agent citations to fail automated matching.

## 5. Decision Heuristics & Trade-offs

| Verification Strategy | Primary Advantages | Latent Risks & Trade-offs | Recommended Context |
| :--- | :--- | :--- | :--- |
| **Synthetic Multi-Edge Proof Fixture** | Instant deterministic verification of dual answer/evidence metric math | Does not test large-scale index latency or billion-token retrieval scale | Pre-commit CI regression suites and scoring contract audits |
| **Full BM25 Index Proof Traversal** | Validates realistic search engine retrieval, term weighting, and top-k ranking | Slower execution; requires disk indexing of large document dumps | Comprehensive release qualification of multi-hop search suites |
| **Ablation of Intermediate Hops** | Empirically proves that removing intermediate bridge documents breaks solvability | Requires combinatorial sub-corpus indexing | Construct validity and shortcut-resistance certification |

## 6. Self-Verification Checklist
- [ ] Gold proof passage records strictly resolve to verified passages in the frozen corpus index.
- [ ] Gold reference trajectory achieves 1.0 grounded success score under declared tool budget.
- [ ] Nop control confirms empty submissions evaluate to 0.0 score across all dimensions.
- [ ] Boundary probe verifies that partial evidence citations yield 0.0 grounded success.
- [ ] Search engine queries confirm absence of direct snippet shortcuts to the final answer.
- [ ] Reset audit proves search history and session states reset cleanly between runs.

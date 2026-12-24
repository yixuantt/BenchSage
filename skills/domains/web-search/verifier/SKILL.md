---
name: web-search-benchmark-verifier
description: Verify web search task packages by routing their declared mechanisms to production-path probes and identifying invalid references, leakage, scoring errors and reset gaps.
---

# Verify Web Search Task Packages

## 1. Scope & Contracts

### Input Context
- **Input Context**: Packaged web-search benchmark suites, indexed corpus snapshots, task specifications, encrypted reference stores, interactive dialogue harnesses, and candidate submission runs.

### Output Artifacts
- **Output Artifacts**: Comprehensive verification report (`verification_report.json`), admission gate verdicts (Canary, Gold, Nop, Boundary, Reset, Visibility, Construct Validity), metric calculation audits, and method routing records.

### Role Boundary
- **Role Boundary**: Verifier conducts independent black-box and white-box validation suites against builder packages without altering task content or grading rules. Verification adheres to [task package contract](../../../contracts/task_package.md) and [spine verifier protocol](../../../verifier/SKILL.md).

## 2. Construct Validity Criteria
- **Target Capability**: Measure autonomous agents' multi-hop web search, browsing, evidence synthesis, and citation-grounded answer production under bounded tool budgets — the capability admitted task packages must genuinely exercise.
- **Construct Validity & Observability Gate**: Verifier confirms that queries require multi-hop exploration across distinct documents or web pages. Verifier rejects single-hop entity lookups answerable via direct string match or single snippets.
- **Executed Gold Standard Control**: Reference search, browsing, and answer trajectories must be executed through the identical parser, scorer, and tool budget as candidate submissions. Stored labels or hand-replayed proofs cannot pass this gate without execution.
- **Executed Nop Boundary Control**: Empty submissions must evaluate to an exact score of 0.0 across answer accuracy and evidence dimensions. Evaluator liveness must be verified before interpreting zero scores.
- **Discriminative Boundary Probes**: The verification harness must inject negative boundary cases (e.g. correct answer with partial citations, valid entities with wrong attributes, spurious table rows) to verify penalty sensitivity.
- **Idempotent Reset Isolation**: Multiple sequential evaluations must produce invariant results. Search histories, conversation turns, browser cookies, and judge caches must reset completely between runs.
- **Information Visibility Boundaries**: Protected answer references, qrels, and hidden simulated user contexts must remain strictly inaccessible to agent search and browsing tools.

## 3. Operational Procedure
1. **Method Routing and Package Inspection**:
   - Inspect package structure and route to domain sub-skill using the method routing map:
     | Plan method (designer sub-skill) | Builder sub-skill | Verifier sub-skill |
     | :--- | :--- | :--- |
     | `curated-hard-questions` | `build-package-and-grade-answer-tasks` | [answer tasks](sub-skills/verify-answer-tasks/SKILL.md) |
     | `corpus-grounded-composition` | `build-corpus-to-compositional-tasks` | [corpus composition](sub-skills/verify-corpus-composition/SKILL.md) |
     | `interactive-multimodal-search` | `build-interactive-environment-execution` | [interactive search](sub-skills/verify-interactive-search/SKILL.md) |
     | Cross-cutting structured outputs | `build-structured-output-scoring` | [structured output](sub-skills/verify-structured-output/SKILL.md) |
   - Consult shared oracles: [exact-test](../../../verifier/references/oracles/exact-test-oracle.md), [llm-judge](../../../verifier/references/oracles/llm-judge-oracle.md), [hybrid](../../../verifier/references/oracles/hybrid-oracle.md).
2. **Execute Canary & Nop Probes**:
   - Run known positive canary to confirm search backend and judge API availability.
   - Run empty submission (nop) through scoring pipeline; verify output score is exactly 0.0.
3. **Execute Gold Trajectory Upper Bound**:
   - Execute gold reference trajectory through production tool wrappers and parsers. Confirm upper bound metric achievement.
4. **Execute Boundary & Error Injections**:
   - Submit candidate with correct answer but missing supporting evidence citations; verify answer score passes while grounded success fails.
   - Submit candidate with an extra ungrounded table row; verify table completeness drops to 0.0.
5. **Execute Reset & Isolation Audit**:
   - Run back-to-back duplicate runs. Confirm score invariance and verify scratch files, cache entries, and dialogue turn counters return to initial states.
   - Audit tool wrappers for path traversal or query leakage into protected reference directories.
6. **Compile Verification Report**:
   - Generate structured audit summary documenting all gate admission outcomes and error categories.

## 4. Critical Invariants & Pitfalls
- **Unexecuted Gold Replay**: Treating stored answer strings as gold proof without executing the full search and parse trajectory conceals environment and parser breakage.
- **Conflating Memorized Answers with Grounded Success**: Passing an agent on answer correctness alone when it failed to retrieve or cite valid evidence invalidates the web-search construct.
- **Silent Tool Failures as Nop**: When search APIs or LLM judges crash due to invalid credentials, submissions fail silently. Always verify environment health with a positive canary before interpreting zero scores as valid nop passes.
- **Harness Error Triage**: Search API outages, LLM judge timeouts, page-fetch infrastructure failures, and evaluator crashes must be classified as `harness_error` with no reward, never as 0.0 agent failures; reward 0.0 is reserved for genuine agent failure exercised through the public search and browsing interface.
- **Unbounded Reset Contamination**: Failing to flush conversational history or web driver cookies allows subsequent tasks to access information retrieved in previous episodes.

## 5. Decision Heuristics & Trade-offs

| Verification Strategy | Primary Advantages | Latent Risks & Trade-offs | Recommended Context |
| :--- | :--- | :--- | :--- |
| **Hermetic Synthetic Fixture Verification** | Ultra-fast execution; fully deterministic; zero external API costs | Does not exercise live web scraping rate limits or browser drivers | Continuous integration and pre-commit regression testing |
| **End-to-End Headless Browser Auditing** | Verifies dynamic DOM interaction, real screenshots, and network events | High compute overhead; intermittent network timeouts | Staging qualification of browser-based web navigation benchmarks |
| **Dual-Run Cache Invalidation Probes** | Proves cache invalidation and state reset idempotency across runs | Doubles evaluation runtime | Auditing complex multi-turn interactive and LLM-judged benchmarks |

## 6. Self-Verification Checklist
- [ ] Verification routing accurately maps the declared design method to its corresponding verifier sub-skill.
- [ ] Multi-hop exploration requirement is verified and single-snippet shortcuts are rejected.
- [ ] Gold reference trajectory is executed through production tools and achieves expected upper-bound score.
- [ ] Nop control confirms empty submissions evaluate to exactly 0.0 score.
- [ ] Boundary injections verify that missing citations or extraneous table rows are penalized.
- [ ] Reset audit proves back-to-back runs produce identical scores without state carry-over.
- [ ] Visibility audit proves gold answer keys and hidden user preferences are unreachable by agent tools.

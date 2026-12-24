---
name: research-benchmark-verifier
description: Routes verification of research benchmark packages to domain methods for production-path controls, known-wrong boundaries, reset and visibility evidence.
---

# Verify Research Benchmark Packages

## 1. Scope & Contracts

### Input Context
- **Input Context**: Packaged research benchmark task suites from builder, including frozen corpus indices, task definitions, protected gold qrels, rubric specifications, evaluation harnesses, and baseline reference submissions.

### Output Artifacts
- **Output Artifacts**: Verification audit report (`verification_report.json`), gate admission decisions (Pass/Fail/Inconclusive across Gold, Nop, Boundary, Reset, Visibility, and Construct Validity gates), failure diagnostics, and domain method routing records.

### Role Boundary
- **Role Boundary**: Verifier executes independent validation suites against builder packages without modifying task assets or grading formulas. Verifier confirms package integrity against [task package contract](../../../contracts/task_package.md) and [spine verifier protocol](../../../verifier/SKILL.md).

## 2. Construct Validity Criteria
- **Construct Validity & Observability Gate**: Research tasks must necessitate synthesizing findings across multiple independent publications or resolving conflicting empirical evidence. Verifier rejects single-document summaries or verbatim factoid lookups.
- **Executed Gold Standard Control**: Gold control establishes upper bound by running reference ranking, report, or workspace trajectory through the identical parser, scorer, and tool budget as candidate submissions. Copying gold labels directly into scores without execution is prohibited.
- **Executed Nop Boundary Control**: An empty ranking, blank report, or zero-action trajectory on an answerable task must evaluate to a score of zero. Nop tests run only after confirming evaluator infrastructure is operational.
- **Distinct Negative Boundary Probes**: Verifier injects deliberate negative boundary cases (topical documents lacking required aspects, fluent reports asserting claims violating negative rubrics, spurious database edits) to confirm discriminator sensitivity.
- **Idempotent Reset Isolation**: Multiple sequential evaluations must produce identical aggregate metrics; state stores, SQLite databases, and result caches must reset completely between runs.
- **Information Visibility Boundaries**: Protected evaluation assets (qrels, reference reports, rubric criteria, post-cutoff literature) must be completely inaccessible to agent processes through sandboxed tools.

## 3. Operational Procedure
1. **Method Routing and Package Inspection**:
   - Inspect builder package structure and identify primary method alignment using the method routing table:
     | Plan method (designer sub-skill) | Builder sub-skill | Verifier sub-skill |
     | :--- | :--- | :--- |
     | `frozen-corpus-retrieval` | `build-frozen-corpus-retrieval` | [verify-frozen-corpus-retrieval](sub-skills/verify-frozen-corpus-retrieval/SKILL.md) |
     | `research-report-quality` | `build-report-and-citation-scoring` | [verify-report-and-citation-scoring](sub-skills/verify-report-and-citation-scoring/SKILL.md) |
     | `open-question-investigation` | `build-open-question-evaluation` | [verify-open-question-evaluation](sub-skills/verify-open-question-evaluation/SKILL.md) |
     | `structured-research-artifacts` | `build-structured-artifact-grading` | [verify-structured-artifact-grading](sub-skills/verify-structured-artifact-grading/SKILL.md) |
     | `bounded-multi-source-workspaces` | `build-bounded-workspace-runtime` | [verify-bounded-workspace-runtime](sub-skills/verify-bounded-workspace-runtime/SKILL.md) |
   - Reference shared oracle guides where applicable: [exact-test](../../../verifier/references/oracles/exact-test-oracle.md), [state-check](../../../verifier/references/oracles/state-check-oracle.md), [llm-judge](../../../verifier/references/oracles/llm-judge-oracle.md), [hybrid](../../../verifier/references/oracles/hybrid-oracle.md).
2. **Execute Canary & Nop Probes**:
   - Run known positive canary to verify evaluator execution and credentials.
   - Run empty submission (nop) through scoring pipeline; verify reported score is exactly 0.0 without unhandled exceptions.
3. **Execute Gold Reference Baseline**:
   - Run gold reference submission through end-to-end execution and scoring harness. Confirm score achieves expected gold baseline.
4. **Execute Boundary & Error Injections**:
   - Submit deliberately flawed artifacts (e.g. out-of-aspect passages, spurious delta edits, unreachable citation URLs). Confirm scoring penalizes defects appropriately.
5. **Execute Reset & Hermeticity Audit**:
   - Run back-to-back duplicate executions. Confirm score invariance and verify scratch files, database tables, and caches return to baseline hashes.
   - Audit search and file tools to ensure post-cutoff or out-of-split documents cannot be inspected.
6. **Execute Construct Validity Audit**:
   - Re-run the designer's construct checks against the built package: confirm tasks require multi-source synthesis rather than single-document recall, enforce publication cutoffs, and demand citation grounding; record pass/fail per check.
7. **Synthesize Verification Findings**:
   - Compile verification matrix and emit structured audit report.

## 4. Critical Invariants & Pitfalls
- **Unexecuted Gold Replay**: Treating static gold annotations as verified without passing them through the actual parsing and scoring pipeline hides parser defects and schema mismatches.
- **Silent Zero Masquerading as Nop**: Missing API keys, network timeouts, or unhandled exceptions in the evaluator can produce zero scores. Verify infrastructure health with positive canaries before interpreting zero scores as valid nop passes.
- **Append-Only Result Accumulation**: If evaluators append execution results to an existing JSONL file without deduplication or truncation, re-running tests artificially multiplies sample counts and corrupts mean scores.
- **Information Leakage via Sandbox Tools**: Allowing agent access to parent directories or unfiltered search queries exposes evaluation labels, ground-truth reports, and post-cutoff evidence.
- **Harness Error Misclassification**: Infrastructure failures (search daemon crashes, corpus mount errors, evaluator exceptions, container timeouts) must be recorded as `harness_error` with no reward; reward 0.0 is reserved for genuine agent failure demonstrated through the public search and submission interface.

## 5. Decision Heuristics & Trade-offs

| Verification Strategy | Primary Advantages | Latent Risks & Trade-offs | Recommended Context |
| :--- | :--- | :--- | :--- |
| **Hermetic Synthetic Fixture Verification** | 100% deterministic, ultra-fast execution, zero API token costs | May fail to detect runtime regressions on massive production corpora | Mandatory pre-commit gate and continuous integration testing |
| **End-to-End Live Environment Auditing** | Tests real API rate limits, tool sandbox latency, and full system integration | Non-deterministic latency, potential rate limit throttling or cost spikes | Release qualification and packaging verification before deployment |
| **Dual-Run Permutation Testing** | Verifies deterministic seed stability, tie-breaking, and memory reset | Doubles verification execution runtime | Auditing complex multi-turn workspace and agentic retrieval benchmarks |

## 6. Self-Verification Checklist
- [ ] Verification routing accurately maps the declared design method to its corresponding verifier sub-skill.
- [ ] Construct validity gate confirms benchmark requires cross-document synthesis rather than single-document recall.
- [ ] Gold reference trajectory is executed through the real scoring harness and reaches expected performance threshold.
- [ ] Nop control confirms empty submissions produce 0.0 score after validating evaluator infrastructure with a positive canary.
- [ ] Boundary injections verify that missing aspects, spurious mutations, and invalid citations are penalized.
- [ ] Reset audit proves back-to-back runs produce identical scores without residual artifact accumulation.
- [ ] Visibility audit proves gold qrels, hidden rubrics, and post-cutoff sources are unreachable through agent tools.

---
name: research-verify-report-and-citation-scoring
description: Verifies report joins, criterion coverage and citation entailment in research benchmark packages using production-path controls and mechanism-specific failure probes.
---

# Verify Report Joins, Criterion Coverage and Citation Entailment

## 1. Scope & Contracts

### Input Context
- **Input Context**: Submitted research reports, task and criterion specifications, reference reports, captured citation snapshots, judge response outputs, and citation scoring ledgers.

### Output Artifacts
- **Output Artifacts**: Report verification report (`report_verification.json`), gate admission outcomes (Gold, Nop, Boundary, Reset, Visibility), citation entailment audit records, and parser truncation logs.

### Role Boundary
- **Role Boundary**: Verifier tests grader joins, validates criterion completeness, audits citation entailment discrimination, and probes parser truncation boundaries against [designer contract](../../../designer/sub-skills/research-report-quality/SKILL.md) and [builder procedure](../../../builder/sub-skills/build-report-and-citation-scoring/SKILL.md). Oracle requirements adhere to [spine verifier protocol](../../../../../verifier/SKILL.md) and [llm-judge oracle reference](../../../../../verifier/references/oracles/llm-judge-oracle.md).

## 2. Construct Validity Criteria
- **Immutable Join Stability**: Graders must bind reports and rubric criteria strictly through persistent IDs (`task_id`, `criterion_id`). Shuffled inputs, prompt whitespace variations, or non-deterministic key ordering must not break joins.
- **Three-Way Citation Grounding Discrimination**: Citation verification must independently evaluate link reachability, topical relevance, and semantic claim entailment. Verifier rejects any grader that equates HTTP 200 reachability with claim entailment.
- **Zero-Score Nop Validation with Healthy Canary**: Empty or unsubmitted reports must evaluate to 0.0 only after a healthy canary run confirms that evaluator credentials and APIs are operational.
- **Full Report Observability**: Parsers must not silently truncate long reports or drop embedded figures and tables. Reports hitting context or token limits must emit explicit truncation flags.

## 3. Operational Procedure
1. **Join Robustness and Manifest Audit**:
   - Ingest task, criterion, and report manifests.
   - Inject input row shuffling and whitespace perturbations into task prompts. Confirm that evaluator joins records by persistent IDs rather than array index or line position.
2. **Execute Gold Reference Control**:
   - Run expert reference report through the full preprocessor, rubric grader, and citation validator.
   - Confirm expected criterion fulfillment profile and score upper bounds.
3. **Execute Nop / Empty Submission Control**:
   - Run positive canary to verify judge API connectivity.
   - Submit empty report document; verify all dimension scores evaluate to 0.0 with appropriate diagnostic codes.
4. **Execute Four-Point Citation Boundary Probes**:
   - Submit synthetic report containing four controlled citation conditions:
     1. *S1*: Reachable and entails claim (expected: pass).
     2. *S2*: Reachable but does not entail claim (expected: fail entailment).
     3. *U3*: Inaccessible / 404 URL (expected: marked unknown/unreachable).
     4. *Uncited*: Fact assertion without citation (expected: flagged ungrounded).
   - Verify grader penalizes S2 and uncited assertions while categorizing U3 under documented unknown policies.
5. **Execute Parser Truncation and Multi-Format Probes**:
   - Submit document exceeding maximum token or character length thresholds. Confirm preprocessor outputs `truncated=true` and precise character counts.
   - Submit document containing tables and figures; verify preprocessor does not silently discard structural elements.
6. **Execute State Reset Audit**:
   - Reset evaluation output files and versioned judge caches.
   - Re-evaluate identical submission; verify output scores are bit-for-bit invariant and no duplicate rows are appended to aggregate metrics.

## 4. Critical Invariants & Pitfalls
- **Reachability Equated to Entailment**: Passing an unverified URL check simply because the domain is online fails construct validity. A citation must specifically entail the associated claim.
- **Silent Judge API Failure Masquerading as Nop**: When judge API credentials expire, calls fail silently and return zero scores. Always verify evaluator liveness with a known-good canary.
- **Silent Text Truncation**: Truncating submitted reports to fit evaluator context windows without recording truncation flags penalizes comprehensive research analyses unfairly.
- **Duplicate Result Record Inflation**: Evaluators that append output rows to existing JSONL files corrupt aggregate benchmark metrics upon re-execution. Always enforce clean resets.

## 5. Decision Heuristics & Trade-offs

| Verification Strategy | Primary Advantages | Latent Risks & Trade-offs | Recommended Context |
| :--- | :--- | :--- | :--- |
| **Synthetic Four-Point Citation Ledger** | Isolates accessibility, relevance, and entailment edge cases deterministically | Requires hand-curated citation and claim fixtures | CI regression testing and grader contract verification |
| **Dual Blind Cross-Model Judging** | Reduces individual LLM judge stylistic preferences and bias | Multiplies API latency and cost | Auditing contested scores or major benchmark releases |
| **Frozen Archive Citation Snapshotting** | Guarantees 100% reproducible citation link verification over time | Requires storage for offline web archive snapshots | Long-term stable research benchmark maintenance |

## 6. Self-Verification Checklist
- [ ] Task and rubric records join exclusively on immutable `task_id` and `criterion_id` keys under row-order permutation.
- [ ] Positive canary confirms evaluator API health prior to executing nop controls.
- [ ] Four-point citation probe confirms grader discriminates between reachable supporting and reachable non-supporting sources.
- [ ] Empty reports evaluate to exactly 0.0 across all dimensions.
- [ ] Document parser correctly emits `truncated=true` and character counts when length limits are exceeded.
- [ ] Re-running identical reports on clean reset stores produces identical aggregate scores without duplicate row accumulation.

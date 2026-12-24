---
name: research-verify-open-question-evaluation
description: Verifies dated status and frozen uncertainty rubric in research benchmark packages using production-path controls and mechanism-specific failure probes.
---

# Verify Dated Status and Frozen Uncertainty Rubric

## 1. Scope & Contracts

### Input Context
- **Input Context**: Open research question datasets, dated evidence bundles, status ledgers, frozen rubric definitions, agent response trajectories, and LLM judge configurations.

### Output Artifacts
- **Output Artifacts**: Question evaluation verification report (`open_question_verification.json`), gate admission outcomes, rubric calibration metrics, and status evidence boundary audit records.

### Role Boundary
- **Role Boundary**: Verifier inspects evidence bundles, tests judge sensitivity against negative boundaries, and audits rubric scoring integrity against [designer contract](../../../designer/sub-skills/open-question-investigation/SKILL.md) and [builder procedure](../../../builder/sub-skills/build-open-question-evaluation/SKILL.md). Oracle standards follow [spine verifier protocol](../../../../../verifier/SKILL.md) and [llm-judge oracle reference](../../../../../verifier/references/oracles/llm-judge-oracle.md).

## 2. Construct Validity Criteria
- **Temporal Anchor Immutability**: Research question status (`evidence-confirmed-open`, `partially_answered`, `resolved`) must be verified strictly using evidence captured prior to the designated cutoff date. Post-cutoff discoveries must never retroactively alter historical evaluation keys.
- **Negative Proof Rejection**: An absence of retrieved search results does not establish that a scientific question remains open. If positive follow-up evidence is missing, status must resolve to `unknown`.
- **Negative Boundary Criterion Sensitivity**: Graders must penalize overconfident or premature assertions via `must_avoid` criteria. Overly fluent responses that declare a question "definitively proven" without acknowledging limitations must fail boundary checks.
- **Synthesized Gold Separation**: Synthetic model-generated answers used during rubric drafting must never be treated as ground-truth factual oracles during agent scoring.

## 3. Operational Procedure
1. **Task ID and Evidence Cross-Audit**:
   - Verify unique task IDs are decoupled from source publication identifiers. Confirm no ID collisions across multiple questions derived from the same publication.
   - Cross-check dated evidence items against source registries (PubMed, OpenAlex). Verify all evidence dates precede the cutoff.
2. **Execute Canary & Gold Trajectory Control**:
   - Run known positive canary to confirm judge API responsiveness and prompt parsing.
   - Submit reference answer meeting all rubric requirements (`must_mention`, `must_acknowledge`, `must_ground`, `must_avoid`). Confirm high weighted score is achieved.
3. **Execute Nop and Empty Control**:
   - Submit empty answer; verify that score evaluates to 0.0 without crash, while logging appropriate diagnostic status.
4. **Execute Boundary and Overconfidence Probes**:
   - Submit fluent, polished response that asserts total resolution while violating `must_avoid` criteria. Confirm that judge assigns zero or penalized score to `must_avoid` dimension.
   - Submit citation pointing to document outside the authorized evidence bundle. Confirm grounding criteria (`must_ground`) detect and penalize out-of-bundle citations.
5. **Execute Malformed Rubric Failure Probe**:
   - Inject malformed or empty rubric into test harness. Verify that builder/harness flags task construction error rather than awarding silent zero score.
6. **Execute State Reset and Visibility Audit**:
   - Verify judge cache resets cleanly between evaluations.
   - Confirm status ledgers, reference rubrics, and post-cutoff evidence files remain strictly invisible to agent tool interfaces.

## 4. Critical Invariants & Pitfalls
- **Treating Silence as Openness**: Classifying an unanswered search query as proof that an open scientific hypothesis is unresolved conflates retrieval failure with empirical reality.
- **Gold Answer Oracle Misuse**: Comparing candidate scientific essays to a single synthetic gold answer using string similarity or ROUGE ignores valid alternative scientific hypotheses.
- **Silent Truncation by Judge Parsers**: Long agent responses truncated by LLM judge context limits without error logs cause systematic under-scoring of detailed arguments.
- **Permitting Post-Cutoff Knowledge Leaks**: Allowing judges or agents to evaluate historical scientific states using contemporary models without temporal grounding leads to severe hindsight bias.

## 5. Decision Heuristics & Trade-offs

| Verification Strategy | Primary Advantages | Latent Risks & Trade-offs | Recommended Context |
| :--- | :--- | :--- | :--- |
| **Dated Hermetic Evidence Bundle** | Prevents temporal contamination; fully auditable follow-up history | Requires upfront manual curation of follow-up literature | Core scientific question status verification |
| **Calibrated Multi-Model Judge Panel** | Mitigates individual model evaluation bias; high agreement stability | Multiplies API evaluation cost and latency | Milestone benchmark release audits and contested scores |
| **Adversarial Overconfidence Injections** | Rigorously verifies that LLM judges enforce negative criteria | Requires handcrafted plausible but incorrect scientific claims | Judge robustness and boundary discrimination audits |

## 6. Self-Verification Checklist
- [ ] Research question status is grounded in evidence items dated strictly prior to the temporal cutoff.
- [ ] Task IDs are uniquely assigned and decoupled from source publication identifiers.
- [ ] Judge scoring correctly penalizes overconfident claims via `must_avoid` criteria.
- [ ] Out-of-bundle citations are rejected and penalized under `must_ground` criteria.
- [ ] Empty answers evaluate to zero score following a healthy canary verification.
- [ ] Rubric and status ledgers are proven inaccessible to agent tools during task execution.

---
name: open-question-investigation-design
description: Design benchmarks for unresolved or evolving research questions with evidence-bounded rubrics, openness checks, and explicit uncertainty scoring.
---

# Design Open-Question Research Tasks

Open-question research tasks evaluate an agent's capability to investigate unresolved, evolving, or controversial scientific questions where the defensible conclusion may be "unknown," "partially answered," or "conflicting evidence." Tasks assess disciplined literature exploration, uncertainty calibration, and resistance to premature closure.

- **References**: [source-provenance](../../references/source-provenance.md), [stress-test-extensions](../../references/stress-test-extensions.md), [worked-designs](../../references/worked-designs.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Scientific research claims, unresolved biomedical/physical questions, post-cutoff follow-up literature, status ontologies (`open`, `partially_answered`, `answered`, `unknown`), tool budgets, and evaluation quotas.

### Output Artifacts
- **Output Artifacts**: Structured open-question specifications including dated status records, atomic checklist rubrics (`must_mention`, `must_acknowledge`, `must_ground`, `must_avoid`), citation requirements, and builder handoff documentation for [build-open-question-evaluation](../../../builder/sub-skills/build-open-question-evaluation/SKILL.md).

### Role Boundary
- **Role Boundary**: Defines status ontologies, evidence horizons, checklist rubrics, and uncertainty scoring formulas.
  - *Mandatory Duties*: Verify that questions are genuinely unresolved using follow-up literature; establish explicit as-of timestamps; design rubrics with negative criteria (`must_avoid`) penalizing dogmatic over-certainty; partition splits by research program.
  - *Strict Prohibitions*: Prohibited from implementing evaluation harnesses or running judge models (reserved for Builder). Prohibited from certifying verification admission decisions (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate scientific gap identification, nuanced uncertainty representation, synthesis of contradictory findings, and disciplined epistemic calibration on open questions.

### Observable Evidence
- **Observable Evidence**: Elicitation of essential evidence (`must_mention`), explicit acknowledgment of competing explanations (`must_acknowledge`), citation grounding to primary sources (`must_ground`), and avoidance of false consensus claims (`must_avoid`).

### Construct Smells
- **Construct Smells**:
  - *Rewarding Dogmatic Hallucination*: Awarding high scores to agents that assert conclusive answers to open scientific questions without supporting evidence.
  - *Penalizing Calibrated Uncertainty*: Treating appropriately qualified, cautious conclusions as failures simply because they do not match a dogmatic canonical phrasing.
  - *Static Drift of Open Status*: Scoring historical questions against modern discovery states without freezing an as-of evidence cutoff date.
  - *Conflating Query Wording with Research Gaps*: Treating a poorly phrased query whose answer is well-known as a genuine scientific open problem.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Curate unresolved scientific problems from expert consensus reports, clinical priority roadmaps, or recent literature disputes.
- Verify through follow-up publication searches that the problem remained unresolved as of the evaluation cutoff date.

### Step 2: Observation & Interface Surface Mapping
- Define turn-zero observations: research question, domain context, and allowed exploration tools (`search_literature`, `retrieve_paper`).
- Ensure hidden status labels, expert consensus rubrics, and evaluation scripts remain strictly outside agent mounts.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Construct four-part checklist rubrics:
  - `must_mention`: core hypotheses and relevant experimental approaches.
  - `must_acknowledge`: unresolved contradictions or limitations in current data.
  - `must_ground`: valid citation references for every claimed finding.
  - `must_avoid`: dogmatic claims of proof or discredited theories.
- Author negative controls: an agent asserting full certainty without evidence fails the `must_avoid` gate.

### Step 4: Package Validation & Downstream Handoff
- Group questions by scientific topic and research laboratory to prevent leakage across splits.
- Hand off question definitions, status ontologies, and rubric criteria to the Builder.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Verified Open Status)*: Benchmarks must independently verify that the target scientific question was unresolved as of the evaluation timestamp; relying solely on a single paper's introduction is insufficient.
- *Invariant 2 (Mandatory Uncertainty Rubric Inclusion)*: Graders must include explicit `must_acknowledge` and `must_avoid` criteria; omitting uncertainty penalties rewards agents that guess dogmatically.
- *Invariant 3 (Strict Temporal As-Of Cutoff)*: Every open question must be stamped with an immutable evaluation date; discoveries occurring after this date must not influence scoring.
- *Invariant 4 (Topic-Family Split Isolation)*: All variants and paraphrases of a scientific question must remain in the same split partition to prevent memorization of consensus rubrics.

## 5. Decision Heuristics & Trade-offs

| Research Benchmark Paradigm | Evidence Mechanics | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **Frozen Local Academic Corpus Retrieval** | Index curated papers locally with fixed document IDs and pre-computed qrels | 100% reproducible, zero web drift, deterministic ranking and aspect recall | Does not model dynamic web exploration or evolving scientific discovery | Systematic literature search, retrieval-augmented generation (RAG) |
| **Structured Systematic Comparison Synthesis** | Agents populate relational database tables from multi-paper comparisons | Exact schema/relational evaluation, deterministic field-level scoring | Requires structured schemas; does not evaluate long-form narrative prose | Meta-analyses, clinical trial comparisons, parameter extraction |
| **Fact-Checked Rubric with Grounded Citations** | Long-form report evaluated via atomic checklists and citation entailment checks | Evaluates deep scientific writing, nuance, and evidence attribution | Requires fine-grained rubric authoring and citation span resolution | Comprehensive literature reviews, scientific grant/report synthesis |

## 6. Self-Verification Checklist

- [ ] Question openness is verified using literature published after the originating paper.
- [ ] Evaluation rubric includes explicit `must_acknowledge` and `must_avoid` uncertainty criteria.
- [ ] As-of timestamp is permanently fixed with strict post-cutoff data suppression.
- [ ] Calibrated uncertainty and acknowledgment of competing evidence receive full credit.
- [ ] Negative controls (dogmatic assertions, false consensus claims) fail evaluation gates.

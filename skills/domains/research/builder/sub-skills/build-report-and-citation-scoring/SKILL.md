---
name: build-report-and-citation-scoring
description: Implement report benchmarks with stable task/rubric joins, report preprocessing, auditable rubric scoring, and claim-level citation verification.
---

# Build Report and Citation Scoring

## 1. Scope & Contracts

### Input Context
- **Input Context**: Submitted comprehensive research reports (Markdown, LaTeX, or document formats), task specification contracts, frozen multidimensional rubrics, reference reports, source document archives, and citation URL verification caches.

### Output Artifacts
- **Output Artifacts**: Normalized report text extracts with character/section mappings, structured criterion grading records (`rubric_scores.jsonl`), claim-level citation verification ledgers (`citation_ledger.jsonl`), aggregate dimension scores, and evaluation audit logs.

### Role Boundary
- **Role Boundary**: Builder implements report parsers, criterion join logic, citation extraction pipelines, rubric grading harnesses, and mathematical aggregation routines. Verifier conducts independent calibration and error checks on grading pipelines.

## 2. Construct Validity Criteria
- **Stable ID-Keyed Joins**: Graders join submission records to evaluation rubrics strictly using immutable identifiers (`task_id`, `criterion_id`), never raw prompt strings or free text.
- **Three-Way Citation Decoupling**: Citation assessment must decouple link accessibility, topical relevance, and semantic entailment into explicit orthogonal checks. A reachable source that does not support the stated claim receives zero support credit.
- **Auditable Truncation Reporting**: Reports exceeding parser token limits must explicitly record `truncated=true` and document character offsets; silent truncation is strictly prohibited.
- **Separation of Rubric Coverage and Prose Polish**: Rubric fact fulfillment, citation support rates, and subjective stylistic metrics must be reported as distinct component scores rather than combined into an unweighted single number.

## 3. Operational Procedure
1. **Report Ingestion and Normalization**:
   - Parse submitted documents while preserving structural section hierarchies, tables, and inline citation markers.
   - Record total character and token lengths. If length limits are exceeded, emit `truncated=true` with precise byte offsets.
2. **Criterion Manifest Binding**:
   - Ingest immutable rubric criterion manifest:
     ```json
     {"task_id":"R-04","criterion_id":"C1","dimension":"coverage","weight":2,"criterion":"Analyzes off-target cleavage rates across Cas variants","evidence_rule":"Must cite comparative empirical assays","source_ids":["S1"]}
     ```
   - Validate that submission keys align with task IDs without relying on text matching.
3. **Structured Checklist Grading**:
   - Execute LLM or human rubric evaluators across individual criteria, emitting structured verdict records:
     ```json
     {"task_id":"R-04","criterion_id":"C1","verdict":1.0,"reason":"Report compares spCas9 and enCas12a cleavage frequencies in Table 2","evidence_quote":"Off-target rates were 0.12% vs 0.03%","evidence_source_ids":["S1"],"judge_version":"v1.2"}
     ```
   - Calculate dimension scores using normalized weights:
     $$\text{Score}_{\text{dimension}} = \frac{\sum_{i} w_i v_i}{\sum_{i} w_i}$$
     where $v_i \in \{1.0, 0.5, 0.0\}$. Explicit `unknown` verdicts are handled per documented denominator policy.
4. **Claim-Level Citation Extraction and Verification**:
   - Extract discrete factual claims and associated source citation links or document IDs from the report text.
   - For each claim-citation pair, evaluate three orthogonal dimensions:
     1. *Accessibility*: Source resolves successfully in archive snapshot.
     2. *Relevance*: Source covers the topic domain of the claim.
     3. *Entailment*: Source text logically entails the specific assertion made in the report.
   - Record verification outcomes in the citation ledger.
5. **Aggregation and Offline Boundary Testing**:
   - Test against offline regression fixtures: a report satisfying C1, missing C2, with an unreachable citation link and a misattributed quote.
   - Confirm proper exception handling for duplicate criteria or malformed judge outputs.

## 4. Critical Invariants & Pitfalls
- **Prompt String Join Vulnerability**: Do not join rubrics on prompt text. A single trailing whitespace or line ending variation can invalidate joins and discard grading outputs.
- **Equating Fetchability with Entailment**: A citation link that returns HTTP 200 does not prove that the document contains or supports the agent's factual assertion.
- **Silent Report Truncation**: Truncating submitted reports to fit LLM judge context windows without setting a truncation flag introduces fatal evaluation noise.
- **Reference Article Monoculture**: Never treat a single reference report as an absolute truth oracle; reference reports may have omissions or stylistic idiosyncrasies.

## 5. Decision Heuristics & Trade-offs

| Strategy | Primary Advantages | Latent Risks & Trade-offs | Recommended Context |
| :--- | :--- | :--- | :--- |
| **Pointwise LLM Checklist Grading** | High diagnostic clarity; explicit granular evidence quotes per criterion | Requires multiple evaluation calls per report; susceptible to judge drift | Primary benchmark scoring for structured technical reports |
| **Automated Claim Entailment (NLI)** | Scalable verification across hundreds of inline citations | False positives on complex scientific reasoning or statistical inferences | High-throughput citation verification and factual grounding audits |
| **Pairwise Elo Comparison to Reference** | Natural holistic quality assessment; intuitive ranking | Non-transitivity; positional bias; cannot identify missing specific facts | Complementary subjective stylistic ranking alongside checklist scores |

## 6. Self-Verification Checklist
- [ ] Task and rubric records join exclusively via persistent `task_id` and `criterion_id` keys.
- [ ] Document parser extracts sections and tables while emitting explicit `truncated` flags if bounds are reached.
- [ ] Rubric evaluation outputs structured verdicts with verbatim evidence quotes and source citations.
- [ ] Citation verification decouples link accessibility, topical relevance, and semantic entailment.
- [ ] Aggregator correctly handles met (1.0), partial (0.5), unmet (0.0), and unknown verdicts according to documented policy.
- [ ] Follows [worked implementation B](../../references/worked-implementations.md#implementation-b-report-checklist-and-citation-ledger) for reference CouncilResearch R-04 rubric and citation metrics.

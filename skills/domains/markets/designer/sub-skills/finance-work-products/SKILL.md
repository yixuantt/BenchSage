---
name: finance-work-product-design
description: Designs fixed finance question, tool-use, spreadsheet, adversarial dialogue, and report tasks with explicit evidence, answer/file oracles, and grading policy.
---

# Design Finance Work-Product Tasks

## 1. Scope & Contracts

### Input Context
- **Input Context**: Financial domain capabilities (SEC 10-K/10-Q filing analysis, financial statement accounting, DCF valuation modeling, portfolio attribution, compliance auditing), corporate source documents, financial tables, spreadsheet templates, and adversarial dialogue prompts.

### Output Artifacts
- **Output Artifacts**: Structured financial task definitions (`tasks.jsonl`), ground-truth answer ledgers with numerical tolerances (`answers.jsonl`), modified spreadsheet/report evaluation specifications, tool schemas, and rubric grading definitions.

### Role Boundary
- **Role Boundary**: Designer defines the financial task taxonomy, source filing curation, numerical tolerance thresholds, formula invariants, and evaluation rubrics. Builder implements the data pipelines, document sandboxes, and scoring scripts; verifier executes quality gates.

## 2. Construct Validity Criteria
- **Rigorous Numerical Precision & Tolerance Grounding**: Financial arithmetic (EPS, EBITDA, working capital, discount rates) must be evaluated against deterministic formulas with explicit absolute or relative numerical tolerances. Fuzzy text matching on critical monetary values fails construct validity.
- **Evidence-Grounded Document Provenance**: Factual claims and financial metrics must cite specific SEC filing tables, line items, and report sections. Numbers asserted without document provenance are invalid.
- **Auditable Spreadsheet Accounting Invariants**: For spreadsheet modeling tasks, evaluation must verify mathematical formula integrity (e.g. balance sheet balancing: $\text{Assets} = \text{Liabilities} + \text{Equity}$) rather than merely comparing static cell strings.
- **Separation of Factual Truth, Forecasts, and Recommendations**: Tasks must explicitly declare whether the expected output is a historical factual calculation, a prospective scenario forecast, or an investment recommendation, applying distinct evaluation oracles to each.

## 3. Operational Procedure
1. **Curate Authoritative Financial Source Documents**:
   - Extract primary filings (SEC 10-K, 10-Q, 8-K, earnings call transcripts, audited financial statements).
   - Record corporate CIK, ticker, fiscal year/quarter, filing date, and document cryptographic checksum.
2. **Formulate High-Construct Financial Tasks**:
   - Construct multi-step financial analysis questions requiring synthesizing numbers across multiple tables (e.g. calculating Free Cash Flow across Income Statement and Cash Flow Statement).
   - Design unanswerable or conflicting filing tasks to test agent abstention and contradiction detection.
3. **Establish Deterministic Oracles and Numerical Tolerances**:
   - Compute ground truth via verified accounting formulas.
   - Specify explicit tolerance rules:
     ```json
     {"task_id":"FIN-012","metric":"free_cash_flow","gold_value":482.5,"unit":"USD_millions","tolerance":{"type":"relative","value":0.01}}
     ```
4. **Define Tool Access and Sandboxing Constraints**:
   - Specify allowed tools: SEC EDGAR document retriever, tabular calculator, Python pandas execution sandbox.
   - Enforce read-only isolation on financial source archives; prevent real-time financial web search lookaheads.
5. **Construct Non-Leaking Splits & Paraphrase Groups**:
   - Partition train/test splits by corporate entity and fiscal year to prevent memorization of historical financial data.
   - Include adversarial/incomplete filing cases where information is intentionally withheld.

## 4. Critical Invariants & Pitfalls
- **Fuzzy Matching on Monetary Quantities**: Using semantic LLM judges to grade dollar figures allows subtle mathematical errors (e.g. confusing millions with billions) to pass as correct.
- **Ignoring Corporate Restatements and Adjustments**: Failing to specify whether GAAP or non-GAAP metrics are expected produces false conflicts between valid financial interpretations.
- **Unchecked Spreadsheet Hardcoding**: In financial spreadsheet modeling, grading only the final cell values allows agents to paste hardcoded numbers without implementing real formula models.
- **Temporal Contamination via Corporate Hindsight**: Asking models to evaluate a 2021 financial distress situation while allowing tools to search 2023 bankruptcy filings ruins the prospective analysis construct.

## 5. Decision Heuristics & Trade-offs

| Financial Evaluation Approach | Primary Advantages | Latent Risks & Trade-offs | Recommended Context |
| :--- | :--- | :--- | :--- |
| **Deterministic Formula / Numerical Match** | 100% reproducible; exact precision; zero judge variance or token cost | Fails to reward partially correct financial methodology or reasoning steps | Quantitative metrics, ratio calculations, and financial statement verification |
| **Spreadsheet Cell & Formula Invariant Audit** | Audits live financial modeling, dynamic cell dependencies, and balance sheet logic | Fragile to alternative spreadsheet layouts or cell coordinate offsets | DCF valuation models, LBO models, and operational budgeting tasks |
| **Calibrated LLM Rubric Judging** | Evaluates qualitative equity research commentary, risk factors, and MD&A prose | Vulnerable to stylistic bias and hallucinations regarding numerical claims | Investment memos, earnings call summaries, and regulatory compliance reports |

## 6. Self-Verification Checklist
- [ ] Financial metrics specify exact ground-truth values and explicit numerical tolerances (`atol` / `rtol`).
- [ ] Tasks are grounded in authoritative corporate filings with verified timestamps and source tables.
- [ ] Spreadsheet tasks evaluate dynamic formula dependencies and balance sheet conservation invariants.
- [ ] Evaluation protocol separates historical factual audits from prospective valuation forecasts.
- [ ] Test splits group corporate tickers and fiscal years to prevent cross-split financial data leakage.
- [ ] References [worked filing-analysis task](../../references/worked-designs.md#finance-work-products) and [source provenance map](../../references/source-provenance.md).

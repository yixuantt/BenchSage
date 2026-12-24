---
name: build-finance-work-products
description: Packages and grades finance question, tool-use, adversarial dialogue, spreadsheet and report tasks with source-aware splits and deterministic checks.
---

# Build Finance Work-Product Tasks

## 1. Scope & Contracts

### Input Context
- **Input Context**: Designer specifications for financial analysis, corporate filings (SEC 10-K/10-Q), tabular financial statements, financial tool schemas (EDGAR APIs, valuation engines), spreadsheet workbook templates, and numerical tolerance configurations.

### Output Artifacts
- **Output Artifacts**: Packaged financial task suites (`tasks.jsonl`), sandboxed document workspaces, protected answer ledgers with numerical tolerances, spreadsheet cell/formula diff checkers, and multi-component evaluation scorecards.

### Role Boundary
- **Role Boundary**: Builder implements filing extractors, tool execution wrappers, deterministic arithmetic validators, spreadsheet formula diff engines, and judge evaluation bridges. Designer specifies financial questions; verifier executes gate controls.

## 2. Construct Validity Criteria
- **Deterministic Numerical Calculation**: Mathematical and accounting metrics must be evaluated using deterministic formulas with explicit tolerance limits (`atol`, `rtol`). Semantic LLM judges must never be used to evaluate exact numeric answers.
- **Strict Evidence Citation Verification**: Reports and answers asserting factual financial numbers must provide exact filing citations (document, table, line item). Uncited assertions fail grounding criteria.
- **Dynamic Spreadsheet Formula Invariance**: In spreadsheet modeling tasks, evaluation must verify dynamic formula dependencies rather than static cell values alone, ensuring models update correctly upon parameter changes.
- **Auditable Tool Scope Enforcement**: Tool-augmented tasks must enforce explicit tool authorization boundaries, logging unauthorized endpoint calls as security and compliance violations.

## 3. Operational Procedure
1. **Document Ingestion & Split Generation**:
   - Ingest financial source filings with cryptographic content hashes and fiscal timestamps.
   - Partition train/test splits strictly by corporate ticker and fiscal year to prevent cross-split leakage.
2. **Task Packaging & Protected Reference Isolation**:
   - Assemble schema-compliant task records:
     ```json
     {"task_id":"FIN-012","prompt":"Calculate operating margin for ticker XYZ in FY2023","source_ids":["10K-XYZ-2023"],"cutoff":"2024-02-15","allowed_tools":["edgar_query","calculator"],"expected_type":"float"}
     ```
   - Quarantining private expected values, formulas, and rubrics in protected reference files.
3. **Execution Sandbox & Tool Protocol**:
   - Provision clean workspace for each task episode with registered financial tools.
   - Enforce timeouts and tool call budgets outside the agent process.
4. **Implement Deterministic Evaluators**:
   - Parse submitted candidate answers, extracting numerical values and unit designations.
   - Compare values against gold answers using declared numerical tolerances:
     $$|V_{\text{pred}} - V_{\text{gold}}| \le \text{atol} + \text{rtol} \times |V_{\text{gold}}|$$
   - For spreadsheet models, evaluate cell values, formula strings, and balance sheet conservation equations.
5. **Boundary Fixture Verification**:
   - Validate against offline fixtures: exact calculation, rounding tolerance boundary, missing evidence citation, unanswerable query, malformed JSON, and unauthorized tool endpoint.

## 4. Critical Invariants & Pitfalls
- **LLM Judge Hallucination on Numbers**: Using LLM judges to grade financial arithmetic often leads to false passes on incorrect values or false failures on valid rounding.
- **Ignoring GAAP vs Non-GAAP Discrepancies**: Failing to specify reporting frameworks creates false errors when candidates extract valid non-GAAP adjusted earnings.
- **Hardcoded Spreadsheet Submissions**: Accepting static cell numbers without checking underlying formula relationships allows models to pass without actually building financial models.
- **Uncontrolled Financial Lookahead**: Exposing financial data published after the declared cutoff allows models to retrieve future earnings revisions.

## 5. Decision Heuristics & Trade-offs

| Financial Evaluation Engine | Primary Advantages | Latent Risks & Trade-offs | Recommended Context |
| :--- | :--- | :--- | :--- |
| **Deterministic Numerical Formula Match** | 100% reproducible; instant execution; zero API token cost; zero judge variance | Cannot award partial credit for correct reasoning with arithmetic typos | Quantitative financial metrics, ratio calculations, and valuation outputs |
| **Openpyxl / Spreadsheet Dependency Diff** | Validates dynamic formula graphs, balance sheet integrity, and cell linkages | Sensitive to coordinate layout changes or alternate modeling styles | DCF valuation models, budgeting sheets, and corporate financial planning |
| **Calibrated LLM Qualitative Rubric** | Evaluates MD&A analysis, risk factor commentary, and investment thesis prose | Vulnerable to judge prompt drift and stylistic biases | Qualitative equity research reports, earnings call analysis, and credit memos |

## 6. Self-Verification Checklist
- [ ] Numerical financial metrics evaluate against deterministic formulas with explicit tolerance bounds.
- [ ] Task records separate candidate-visible prompts from protected reference values and formulas.
- [ ] Spreadsheet evaluators inspect both rendered cell values and underlying dynamic formula dependencies.
- [ ] Financial source documents are pinned with cryptographic checksums and cutoff dates.
- [ ] Ingestion loaders partition splits by corporate issuer to prevent financial data leakage.
- [ ] Follows reference [worked finance task implementation](../../references/implementation-examples.md#finance-work-products).

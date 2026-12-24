---
name: markets-verify-finance-work-products
description: Verifies numeric units, evidence and no-answer boundaries in markets benchmark packages using production-path controls and mechanism-specific failure probes.
---

# Verify Numeric Units, Evidence and No-Answer Boundaries

## 1. Scope & Contracts

### Input Context
- **Input Context**: Packaged financial analysis tasks, corporate SEC filings, financial statement tables, spreadsheet workbooks, numerical tolerance configurations, evidence mapping catalogs, and candidate submission runs.

### Output Artifacts
- **Output Artifacts**: Financial work product verification audit (`finance_verification.json`), gate admission results (Gold, Nop, Boundary, Reset, Visibility), numerical tolerance check ledgers, and evidence grounding audit logs.

### Role Boundary
- **Role Boundary**: Verifier audits mathematical precision, checks evidence citation validity, verifies spreadsheet formula integrity, and tests no-answer abstention boundaries against [designer contract](../../../designer/sub-skills/finance-work-products/SKILL.md) and [builder procedure](../../../builder/sub-skills/build-finance-work-products/SKILL.md). Oracle standards follow [spine verifier protocol](../../../../../verifier/SKILL.md) and [hybrid oracle reference](../../../../../verifier/references/oracles/hybrid-oracle.md).

## 2. Construct Validity Criteria
- **Deterministic Numerical Unit Grounding**: Numerical metrics must be evaluated against deterministic formulas with explicit tolerance limits and unit definitions. The harness must distinguish percentages (15.0%) from fractions (0.15) and enforce exact unit consistency.
- **Evidence Citation Decoupling**: Numerical correctness must be evaluated independently from evidence provenance citations. An agent providing the correct numerical value without citing source filing rows must fail the grounding dimension.
- **Explicit Justified Abstention Verification**: For unanswerable financial tasks (e.g. asking for Q2 metrics when only Q1 filings are provided), the harness must require an explicit, justified abstention. Guessing a number on an unanswerable query fails construct validity.
- **Auditable Spreadsheet Formula Verification**: For spreadsheet tasks, verifiers must inspect the actual file artifact (`.xlsx`) to confirm formula execution and double-entry balancing rather than relying on agent prose claims.

## 3. Operational Procedure
1. **Filing Data and Tolerance Manifest Audit**:
   - Ingest corporate source filings, task specifications, and tolerance definitions.
   - Verify that gold reference answers and formulas are stored in protected files quarantined from agent access.
2. **Execute Gold Reference Submission Control**:
   - Submit reference financial analysis (e.g. synthetic filing: revenue 200,000, operating income 30,000 -> operating margin 15.00%, citing row IDs `rev_q1` and `op_income_q1`).
   - Confirm evaluated scores achieve 1.0 on both numerical accuracy and evidence citation precision.
3. **Execute Nop and Empty Submission Control**:
   - Run positive canary to confirm evaluator health.
   - Submit empty output on answerable task; confirm score evaluates to 0.0 with diagnostic code `empty_submission`.
4. **Execute Boundary & Abstention Probes**:
   - Submit correct numeric value 15.00% without evidence citations; confirm numeric score passes (1.0) while evidence citation score fails (0.0).
   - Submit fraction 0.15 where percentage 15.00 is required; confirm unit validator catches formatting mismatch.
   - Query unanswerable Q2 task with only Q1 data; verify that a lucky numeric guess fails while a justified abstention passes.
   - For spreadsheet models, verify that formulas update dynamically upon changing input cells.
5. **Execute State Reset Audit**:
   - Reset working files, tool caches, and versioned judge caches.
   - Re-evaluate identical submissions back-to-back; confirm score invariance across runs.

## 4. Critical Invariants & Pitfalls
- **Confusing Percentages with Decimals**: Evaluating numerical answers without strict unit checking allows 0.15 and 15.0 to be scored inconsistently.
- **Rewarding Hallucinated Numbers on Unanswerable Tasks**: Allowing a model that hallucinated a plausible financial number on an unanswerable query to pass rewards overconfidence and factual fabrication.
- **Trusting Prose Claims of Spreadsheet Modifications**: Believing an agent that claims "I created the DCF formula in cell C14" without parsing the submitted workbook file allows trivial cheating.
- **LLM Judge Inconsistency on Numbers**: Invoking LLM judges for numerical math produces arbitrary scoring variance; calculations must always use deterministic evaluators.

## 5. Decision Heuristics & Trade-offs

| Financial Verification Engine | Primary Advantages | Latent Risks & Trade-offs | Recommended Context |
| :--- | :--- | :--- | :--- |
| **Deterministic Unit & Tolerance Matcher** | 100% reproducible; instant execution; zero API token cost | Requires upfront specification of exact allowable units and tolerances | Quantitative metrics, ratio calculations, and financial statement verification |
| **Spreadsheet Openpyxl AST Analyzer** | Inspects formula syntax, circular dependencies, and balance sheet equations | Sensitive to alternate spreadsheet template structures | Financial modeling, DCF valuations, and accounting balance sheet tasks |
| **Blinded LLM Judge Panel** | Evaluates qualitative executive summaries and regulatory risk disclosures | Vulnerable to judge prompt drift and stylistic preferences | Qualitative investment memos, MD&A analysis, and compliance audit reports |

## 6. Self-Verification Checklist
- [ ] Financial metrics evaluate against deterministic formulas with explicit tolerance limits.
- [ ] Correct numerical answers lacking source filing citations fail evidence grounding.
- [ ] Unanswerable tasks require explicit justified abstentions; numeric guesses are rejected.
- [ ] Spreadsheet evaluators inspect underlying formulas and dynamic cell dependencies.
- [ ] Nop control confirms empty submissions evaluate to 0.0 score following a healthy canary.
- [ ] Reset audit proves document fixtures and evaluator caches reset cleanly between runs.

---
name: build-structured-output-scoring
description: Build graders for complete tables, multi-point reports, hierarchical codes, checklists, product sets and rubric-scored search outputs.
---

# Structured Output Scoring

- **References**: [implementation-patterns](../../references/implementation-patterns.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Submitted structured search outputs (tabular matrices, JSON entities, hierarchical classification codes, multi-point product catalogs), target schemas, primary key definitions, gold ground-truth tables, and attribute tolerance rules.

### Output Artifacts
- **Output Artifacts**: Validated schema parsers, row/column alignment engines, multidimensional scorecards (`table_metrics.json`), perfect-table exact match flags, row/item confusion matrices (Precision, Recall, F1), and format diagnostic logs.

### Role Boundary
- **Role Boundary**: Builder constructs schema validation routines, primary-key record joiners, confusion matrix aggregators, and rubric leaf evaluators. Designer defines schema requirements; verifier audits boundary edge cases.

## 2. Construct Validity Criteria
- **Strict Primary-Key Alignment**: Tabular comparison must align rows strictly by unique primary key identifiers. Fuzzy line matching or shifted column guessing that masks alignment defects fails construct validity.
- **Decoupled All-or-Nothing and Fractional Quality**: Benchmarks must report perfect-table success (exact match across all rows and cells) strictly decoupled from fractional row/cell precision, recall, and F1.
- **Hierarchical Prefix Depth Enforcement**: Hierarchical classification outputs (e.g. HSCodeComp-style commodity codes) must be evaluated with explicit prefix accuracy at discrete depth tiers (2/4/6/8/10 digits) rather than arbitrary text similarity.
- **Zero-Tolerance for Silent Row Repair**: Malformed JSON or CSV tables with misaligned columns or corrupted delimiters must be flagged as `invalid_format` rather than silently patched or truncated.

## 3. Operational Procedure
1. **Schema Definition and Versioning**:
   - Define strict schema specification: mandatory primary keys, permitted nulls, column data types, and numeric tolerances.
   - Version schema artifacts alongside benchmark task definitions.
2. **Defensive Parsing & Format Validation**:
   - Ingest candidate structured submission (JSON/Markdown table/CSV).
   - Reject unparseable or truncated structures, emitting `invalid_format` while retaining the item in the denominator.
3. **Primary-Key Alignment and Set Arithmetic**:
   - Align candidate rows with gold reference rows using declared primary keys.
   - For candidate set $C$ and gold set $G$:
     $$\text{Precision} = \frac{|C \cap G|}{|C|}, \quad \text{Recall} = \frac{|C \cap G|}{|G|}, \quad \text{F1} = \frac{2 \cdot P \cdot R}{P + R}$$
   - Define 0/0 edge cases deterministically (typically 0.0 unless both sets are legitimately empty).
4. **Cell-Level and Attribute Evaluation**:
   - For aligned matching rows, compare cell attributes using exact normalized strings or numerical tolerances.
   - Report cell-level macro-F1 across all attributes.
5. **Hierarchical Code and Prefix Accuracy**:
   - For hierarchical taxonomy codes, evaluate exact prefix matches across standardized string lengths:
     $$\text{Acc}_d = \frac{1}{N} \sum_{i=1}^N \mathbb{I}(\text{pred}_{i}[:d] = \text{gold}_{i}[:d])$$
6. **Boundary Fixture Verification**:
   - Validate synthetic product table fixture: submission with missing row drops recall; submission with extra unknown row drops precision; malformed header raises `invalid_format`.

## 4. Critical Invariants & Pitfalls
- **Silent Column Shift Recovery**: Heuristically guessing shifted table columns masks format errors and rewards invalid tabular generation.
- **Conflating High Row F1 with Table Completeness**: Reporting only 95% row F1 on exhaustive table extraction benchmarks obscures the fact that the agent failed to provide a fully complete, reliable dataset.
- **Lax Semantic Matching on Precise Taxonomy Codes**: Using LLM judges to score near-miss taxonomy codes (e.g. HS tariff codes) bypasses the legal precision required in international trade domains.
- **Omitting Zero-Division Handlers**: Failing to define behavior for empty candidate submissions ($|C| = 0$) results in runtime zero-division crashes in scoring pipelines.

## 5. Decision Heuristics & Trade-offs

| Structured Scoring Paradigm | Primary Advantages | Latent Risks & Trade-offs | Recommended Context |
| :--- | :--- | :--- | :--- |
| **All-or-Nothing Exact Table Match** | Zero tolerance for incomplete data; guarantees complete dataset fidelity | Highly punitive; provides zero gradient for partially correct outputs | Critical regulatory, financial, and inventory extraction benchmarks |
| **Primary-Key Row & Cell Macro-F1** | Granular diagnostic signal; rewards partial entity and attribute discovery | May obscure missing entity coverage if baseline sets are small | Broad web search aggregation and entity discovery benchmarks |
| **Hierarchical Prefix Tier Accuracy** | Measures semantic depth and taxonomy granularity progressively | Requires standardized hierarchical classification schemas | Industrial classification, patent categorization, and taxonomic search |

## 6. Self-Verification Checklist
- [ ] Schema validator strictly checks primary keys and column types without silent repairs.
- [ ] Evaluator reports perfect-table success strictly decoupled from row and cell F1.
- [ ] Missing or extraneous rows correctly update confusion counts (TP, FP, FN).
- [ ] Hierarchical codes are evaluated using deterministic prefix accuracy by character depth.
- [ ] Zero-division edge cases for empty submissions are handled cleanly with declared defaults.
- [ ] Synthetic product table fixture validates exact match, partial row, and format error branches.

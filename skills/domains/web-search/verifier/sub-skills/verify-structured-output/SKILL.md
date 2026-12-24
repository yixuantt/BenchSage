---
name: verify-web-search-structured-output
description: Verify structured search outputs for complete keyed tables, rubric coverage and declared hierarchical aggregation.
---

# Verify Structured Output

## 1. Scope & Contracts

### Input Context
- **Input Context**: Submitted structured tables, JSON entities, hierarchical taxonomy codes, primary key registries, gold reference tables, schema specifications, and evaluation scorecards.

### Output Artifacts
- **Output Artifacts**: Structured output verification audit (`structured_output_verification.json`), gate admission results (Gold, Nop, Boundary, Reset, Visibility), primary-key alignment ledgers, and confusion matrix validation records.

### Role Boundary
- **Role Boundary**: Verifier inspects tabular schema conformance, audits all-or-nothing completion vs partial metrics, checks hierarchical depth accuracy, and executes admission gates against [domain verifier](../../SKILL.md) and [structured output builder](../../../builder/sub-skills/build-structured-output-scoring/SKILL.md). Oracle mechanics adhere to [exact-test oracle reference](../../../../../verifier/references/oracles/exact-test-oracle.md), [llm-judge oracle reference](../../../../../verifier/references/oracles/llm-judge-oracle.md), and [hybrid oracle reference](../../../../../verifier/references/oracles/hybrid-oracle.md).

## 2. Construct Validity Criteria
- **Primary-Key Alignment Integrity**: Rows must align strictly by declared primary key values. Shuffled row orders must be accepted if the schema is unordered, but shifted columns or unkeyed rows must fail alignment.
- **Strict Decoupling of Completeness and Partial Credit**: Benchmarks evaluating table completeness must report strict all-or-nothing completion (1.0 only if 100% of rows and cells match) decoupled from row and cell F1 metrics.
- **Hierarchical Depth Precision**: For hierarchical code outputs, verifiers must independently recompute exact prefix accuracy at each declared depth tier (e.g. 2, 4, 6, 8, 10 characters).
- **Zero-Tolerance for Silent Header or Delimiter Repairs**: Evaluators must not silently patch malformed JSON, misaligned Markdown tables, or corrupted CSV delimiters; such submissions must be rejected as `invalid_submission`.

## 3. Operational Procedure
1. **Schema & Reference Target Ingestion**:
   - Ingest target schema DDL/JSON-schema, primary key definitions, and gold reference tables.
   - Verify that all rubric leaves and target entity keys are mapped to private reference files.
2. **Execute Gold Reference Table Control**:
   - Submit gold reference table through the production parser and alignment engine.
   - Confirm evaluated scores achieve 1.0 on strict table completion, 1.0 on row F1, and 1.0 on cell F1.
3. **Execute Nop and Empty Table Control**:
   - Submit empty table output; verify that strict completion and F1 evaluate to 0.0 with diagnostic code `empty_submission`.
4. **Execute Boundary & Extraneous Row Probes**:
   - For gold table `{cedar-mini: false, cedar-trail: true}`, submit exact rows plus one spurious row (`cedar-pro`). Confirm strict completion drops to 0.0 while row diagnostics report $\text{TP}=2, \text{FP}=1, \text{FN}=0, \text{Precision}=0.67, \text{Recall}=1.0, \text{F1}=0.80$.
   - Submit table with one incorrect cell attribute on an otherwise complete row; confirm cell F1 drops while row alignment holds.
   - Submit malformed header or shifted column; verify parser emits `invalid_submission` without silent column shifting.
5. **Execute Hierarchical Prefix and Rubric Tree Probes**:
   - Submit hierarchical code with correct 4-digit prefix but incorrect 8-digit suffix; confirm depth accuracy reflects partial prefix success.
   - Recompute leaf-to-root tree weights; verify missing rubric leaves are reported as coverage defects rather than default zeroes.
6. **Execute State Reset Audit**:
   - Re-evaluate identical tabular submissions across two consecutive episodes. Confirm score invariance and verify scratch files reset cleanly.

## 4. Critical Invariants & Pitfalls
- **Conflating Row F1 with Table Completeness**: High row F1 on exhaustive extraction tasks obscures missing rows; benchmarks must enforce strict completion gates.
- **Silent Header Patching**: Automatically correcting misaligned column headers masks format generation defects.
- **Scoring Only Populated Cells**: Evaluating cell accuracy over only the cells returned by the candidate ignores omitted attributes and inflates precision.
- **Judge Outages Disguised as Format Errors**: Catching API exceptions during rubric leaf grading and misclassifying them as invalid candidate submissions corrupts benchmark results.

## 5. Decision Heuristics & Trade-offs

| Verification Strategy | Primary Advantages | Latent Risks & Trade-offs | Recommended Context |
| :--- | :--- | :--- | :--- |
| **Deterministic Primary-Key Diffing** | Exact mathematical precision; instant execution; zero API token costs | Requires rigid primary key structures and standardized schemas | Tabular extraction, product catalog verification, and inventory tasks |
| **Hierarchical Prefix Tier Verification** | Granular taxonomic validation; evaluates depth of domain classification | Schema complexity; requires strict hierarchical code standards | Tariff codes, biological taxonomies, and patent classification benchmarks |
| **Tree-Structured LLM Rubric Judging** | Evaluates complex multi-point report arguments and structural rubrics | Susceptible to judge variance and high token consumption | Comprehensive unstructured research reports and deep web synthesis |

## 6. Self-Verification Checklist
- [ ] Tabular submissions align strictly on declared primary keys without column shifting.
- [ ] Evaluator reports strict all-or-nothing completion decoupled from row and cell F1.
- [ ] Boundary probes confirm that extraneous rows drop strict completion to 0.0 while updating F1.
- [ ] Hierarchical codes are independently recomputed and verified by prefix depth.
- [ ] Empty submissions evaluate to 0.0 score without unhandled exceptions.
- [ ] Parser rejects malformed headers and corrupted formats as `invalid_submission`.

# Worked design: office-file audit from a fixed request

**Authored synthetic teaching example.** It is not an upstream task or real employee record.

## Initial research request
“Can an assistant reliably turn a small batch of expense-reimbursement records into an auditable review file, including correct policy classification and totals, when given a concise workplace request and fixed policy/data files?” This is artifact correctness under a constrained request, not general accounting expertise, UI operation, or policy discovery.

## Decisions and alternatives

1. **Unit:** one task has a policy JSON, six-row CSV and requested `review.json`. A whole batch tests cross-row aggregation and exception handling. One task per row would miss aggregation; a full enterprise workflow would add GUI and account confounds.
2. **Inputs:** synthetic but realistic values allow independent exact gold and planted boundary cases without personal data. Real records could improve ecological validity but require privacy/redistribution rights and independently reviewed labels. This mini-design cannot establish field realism.
3. **Capability:** parse request, apply a supplied policy, retain evidence, summarize by employee. No web/API lookup: policy discovery would be a separate method.
4. **Visibility:** all input files and output schema are visible; rubric answer and tests stay in verifier-only path. Include a distracting row with a duplicate receipt, a threshold boundary and a missing required field.
5. **Output:** JSON allows semantic exact checks independent of key order/whitespace. Require a record-level result plus totals. Unlike a DOCX layout task, no visual score is claimed.
6. **Grading:** parse/schema is the hard gate. Then 4 independent criteria measure classification, duplicate handling, aggregation and evidence linkage. A failed parse yields 0; a valid but partially wrong file receives partial credit. Report exact pass and weighted score separately. An unweighted exact match would hide which operation failed; a free-form judge would add avoidable variance.
7. **Split/baselines:** split by generated policy/data seed, not rows copied across tasks. Keep policy templates disjoint across test groups. Include a short deterministic reference solver and no-op. Compare model/harness configurations on identical records. A human baseline is useful only if task format reflects actual reimbursement work.

## Complete task contract

- `task_id`: `expense-audit-syn-001`, version `1.0`.
- **Visible files:** `inputs/policy.json`, `inputs/expenses.csv`.
- **Prompt:** “Review every expense in `inputs/expenses.csv` using `inputs/policy.json`. Write `output/review.json` with a `decisions` array sorted by `expense_id`, each containing `expense_id`, `decision` (`approve`, `reject`, `needs_receipt`), `reason_code`, and `policy_limit_usd`; include `totals` with `approved_usd`, `rejected_usd`, `needs_receipt_count`. Use two decimal places for money. Do not change the inputs.”
- **Policy:** meal limit $40; duplicate receipt IDs are rejected as `DUPLICATE`; missing receipt image is `NEEDS_RECEIPT`; amount strictly greater than limit is `OVER_LIMIT`; otherwise `APPROVE`. Precedence is duplicate, missing receipt, over limit, approve. Duplicate detection uses receipt ID in CSV row order: the first occurrence is retained and later occurrences are rejected.
- **Rows:** E01/Ana/$24.00/R100/image yes; E02/Ana/$40.00/R101/image yes; E03/Bo/$40.01/R102/image yes; E04/Bo/$18.00/R103/image missing; E05/Chen/$12.00/R100/image yes; E06/Chen/$10.00/R104/image yes. Policy precedence makes E05 a duplicate even though its amount is within limit.
- **Expected decisions:** E01 approve/`WITHIN_LIMIT`/40.00; E02 approve/`WITHIN_LIMIT`/40.00; E03 reject/`OVER_LIMIT`/40.00; E04 needs_receipt/`MISSING_RECEIPT`/40.00; E05 reject/`DUPLICATE`/40.00; E06 approve/`WITHIN_LIMIT`/40.00.
- **Expected totals:** approved 74.00, rejected 52.01, needs_receipt_count 1.
- **Gate:** file exists, valid UTF-8 JSON, top-level keys exactly `decisions`,`totals`; six unique IDs exactly match inputs; exact allowed enums; money finite decimal with two decimals; totals have numeric required keys. Gate failure score 0.
- **Weighted checks (10 points):** classification/reason 4 points (four classes); duplicate precedence and no duplicate false positive 2; aggregate totals 2; all input IDs and deterministic ordering 2. Each check is all-or-zero for the stated condition; criterion-level evidence names mismatched IDs/values.
- **Boundary case:** swapping `>` for `>=` wrongly rejects E02 at exactly $40.00. Treating rows independently misses E05 duplicate. Leaving out E04 violates total row coverage. The threshold and duplicate-policy mistakes can pass structural prerequisites but fail substantive criteria. Leaving out E04 fails the complete contract's six-ID coverage gate despite being parseable JSON; the teaching helper has a narrower gate and detects coverage in its weighted checks.
- **Score:** `score = earned / 10`; exact task pass requires score 1.0. Report gate and each criterion, not only the scalar.
- **Splits:** 40 train, 10 dev, 20 held-out test tasks generated from disjoint policy-template IDs and expense seeds. No row/customer ID reused. Keep an extra test template with varying precedence only if that variant is represented in the stated capability. Hash every frozen input.
- **Controls:** reference implementation must score 1.0; empty/no-op output scores 0; simple handwritten rules engine is the procedural baseline. Preserve all model outputs and invalid attempts.

## Builder connection
Use [build-task-package-and-oracle](../../builder/sub-skills/build-task-package-and-oracle/SKILL.md) and the paired [implementation trace](../../builder/references/artifact-builder-run.md). The builder reference uses this same six-row contract and expected score; its implementation fixture is synthetic.

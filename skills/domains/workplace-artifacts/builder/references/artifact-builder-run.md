# Worked builder run: expense artifact

**Authored synthetic fixture and helper.** This is connected to [the designer handoff](../../designer/references/artifact-worked-design.md), not an upstream task. It demonstrates a deterministic JSON artifact gate and weighted semantic checks. It does not parse DOCX/XLSX, run a container, or provide a production security boundary.

## Input and package map

The task supplies [`expenses.csv`](../assets/expenses.csv) and [`expense_policy.json`](../assets/expense_policy.json); the scorer fixture encodes the expected output in `assets/expense_task_spec.json`. In a real package, keep that spec on the grader-only side. Agent output is `review.json` under the submission directory. The helper interface is:

```text
grade(spec: dict, submission_dir: Path) -> {
  task_id, gate_pass, status, earned, possible, score, checks[], [gate_reason]
}
```

Each `checks[]` item has `id`, integer `points`, `earned`, `hit`, and `detail`. Checks compare an exact JSON pointer or a projected field (`map_field`) to an expected value. Gate requires a JSON object and required top-level keys. Non-finite JSON constants are rejected. A failed gate returns zero without running outcome checks.

The design rubric maps to exact check weights:

| Criterion | Fixture checks | Points |
|---|---|---:|
| Four class/reason cases | E01–E04 | 4 |
| Duplicate precedence | E05 | 2 |
| Aggregate totals | three totals | 2 |
| IDs in stable order | projected `expense_id` list | 2 |
| **Total** | | **10** |

## Run and expected outcomes

Run from the builder skill folder. The fixture name is `expense_submission_valid.json`; copy it to the required `review.json` name first:

```sh
mkdir -p /tmp/expense-valid
cp assets/expense_submission_valid.json /tmp/expense-valid/review.json
python3 scripts/grade_deliverable.py --spec assets/expense_task_spec.json --submission /tmp/expense-valid
```

Expected summary: `gate_pass=true`, `earned=10`, `possible=10`, `score=1.0`, all seven checks `hit=true`. (The three single-criterion field checks plus grouped/aggregate/order checks total seven.)

For the boundary case, copy `expense_submission_boundary.json` to `review.json`; its valid JSON passes the gate. E02 incorrectly rejects exactly `$40.00`, and totals disagree, so E02 and totals checks fail. Expected score is `7/10 = 0.7`; order and the other decisions remain correct. For the invalid case, `expense_submission_invalid.json` lacks `totals`; the gate fails and score stays zero. A missing file also fails the gate.

The grader consumes only spec and submitted JSON. It does not independently validate every JSON type, enum, amount precision, uniqueness, or cross-field arithmetic described in the complete benchmark contract. A production verifier must add those checks. In the teaching helper the `equals` list compares exact arrays, and object equality is key-order-insensitive under Python. Do not infer a general OfficeVal API from it.

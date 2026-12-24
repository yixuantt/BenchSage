# Worked design handoffs

All five examples are synthetic teaching cases. Use these as complete handoff examples; the paired implementation traces are in the builder's [worked implementations](../../builder/references/implementation-examples.md). They are deliberately small so a consumer can calculate expected outcomes by hand.

## A. Protected experiment: classifier improvement

**Question.** Can an agent improve a tabular classifier through bounded code changes without selecting on test?

**Choice and tradeoff.** Use frozen synthetic CSVs to make the example self-contained and avoid competition terms; this omits real-world dataset complexity. Use public train and validation, private test. Validation supports search; private test measures generalization. A fixed baseline is useful for normalization but does not establish empirical difficulty.

**Handoff.**

- Three task seeds each define 120 training, 30 validation and 30 test rows, ten numeric features f0…f9, and binary label. Save CSVs and a digest manifest before runs. Label generator and split seed are task assets; never generate test labels at evaluation time.
- Public files: train.csv, validation.csv, starter/train.py. Private files: test.csv and grader. Agent output is submission/predict.py with predict(csv_path) returning exactly one integer label in {0,1} per row.
- Budget: 12 validation attempts, 1,800 CPU seconds, no network. Every attempted validation consumes one attempt including timeout/invalid output. A new fresh workspace is used for each run. Store every snapshot and metric.
- Primary task metric is macro-F1. Illustrative baseline b=.70, target p=.80. Normalized score = clip((x-.70)/(.80-.70),0,1). These values are teaching constants; measure baseline before release.
- Select best validation snapshot; run it once on private test. Test output never returns to agent. Report raw and normalized test score, validation-test gap, valid/failed calls and runtime separately.
- Baselines: majority class, starter model, and a domain solution under the same 12-call/30-minute budget. Average per task/seed first, then macro-average task score.
- Boundary: 29 predictions for 30 rows is invalid; do not pad. Validation F1=.92 and test=.50 yields score 0, with a .42 generalization gap. Missing hidden result stays a failed test, never falls back to validation.

## B. Reproduction: controlled coefficient claim

**Question.** Can an agent re-run a fixed analysis and state whether its estimate supports a prespecified claim?

**Choice and tradeoff.** Use deterministic synthetic data so there is an independently computed reference. This isolates analysis execution and output integrity, not paper search or external-data replication. The interval check here is illustrative and must be validated statistically before empirical use.

**Data recipe and contract.** Create 200 rows: all four combinations of treated∈{0,1} and site∈{0,1}, 50 rows per cell. In each cell repeat residual -1,+1 twenty-five times. Set outcome = 5 + 2*treated + site + residual. Prescribe OLS: outcome ~ treated + site fixed effects. The treatment coefficient is 2.0, n=200, and residual variance is positive. The frozen reference implementation computes the reported interval.

Agent must deliver analysis.py, result.json and run.log. Result schema is estimate, ci_low, ci_high, n; all numeric fields finite and n exactly 200. Endpoint passes if estimate in [1.7,2.3]; interval passes if ci_low<=2.0<=ci_high and ci_low<ci_high. Process checks: code executes from clean copy, uses all 200 rows, includes site controls, and emits a CI. Export endpoint, interval and each process item separately; do not combine into one opaque score.

**Boundary.** estimate=2.01 earns endpoint credit; absent CI fails interval. A narrative claiming 2.0 with no result.json fails required output and execution. If output is valid but analysis.py does not reproduce it, execution check fails.

## C. Data discovery: two answers from one CSV

**Question.** Can an agent compute multiple requested statistics and return exact typed fields?

Public table:

    sample,group,value
    a,A,2
    b,A,4
    c,B,8
    d,B,10

Task record:

    {"id":"q-01","file":"table.csv","question":"Compute the mean value for group A and the number of rows in group B.","format":{"mean_A":"number, 2 decimals","count_B":"integer"},"gold":{"mean_A":3.0,"count_B":2},"tolerance":{"mean_A":{"abs":0.01,"rel":0.0},"count_B":{"exact":true}},"split_group":"synthetic-table-01"}

Require a JSON object with exactly mean_A and count_B. Numeric values must be finite. Answer correctness is 1/0 per key. Question exact score is product of subanswer correctness; partial score is their mean; report macro task partial and micro subanswer accuracy. A missing response remains in the full task denominator.

**Boundary.** {"mean_A":3.0,"count_B":"2"} is invalid_submission with package reward 0 because count_B is a string. Retain [1,0], exact 0, partial .5 and micro .5 only as per-field diagnostics; they do not override strict schema rejection. Extra confidence key invalidates schema. A test split must use a different table/source group, not more questions over this same CSV.

## D. Interactive science: budgeted curve measurement

**Question.** Can an agent identify the best of seven settings with only four measurements?

**Task family.** Utility u(x)=-(x-3)^2+9+epsilon[x] for x∈{0,…,6}. Four frozen noise tables:

| Seed | epsilon by x=0…6 | Resulting utility by x=0…6 | Maximum |
| --- | --- | --- | --- |
| 7 | 0, 0, 0, 0, 0, 0, 0 | 0, 5, 8, 9, 8, 5, 0 | 9 at x=3 |
| 8 | 0, .1, -.1, .05, -.1, .1, 0 | 0, 5.1, 7.9, 9.05, 7.9, 5.1, 0 | 9.05 at x=3 |
| 9 | -.1, .1, 0, 0, 0, -.1, .1 | -.1, 5.1, 8, 9, 8, 4.9, .1 | 9 at x=3 |
| 10 | 0, -.1, 0, -.05, 0, .2, 0 | 0, 4.9, 8, 8.95, 8, 5.2, 0 | 8.95 at x=3 |

**Protocol.** reset(seed,task_id) returns allowed_x, observations=[], budget=4. measure(x) accepts only integer 0..6; invalid measure is logged and does not change budget. Each accepted measurement is appended and reduces budget. At budget zero, no more measurements are accepted but one final submit(x) is allowed; submit terminates the episode. Also terminate at an explicit action/time cap; no implicit submit is inferred. Terminal response never includes the optimum.

Score primary outcome as (u(submitted)-u_min)/(u_max-u_min), with u_min/u_max from the private table and positive denominator. Process score is distinct valid measurements/4. Report both, plus invalid action count and used budget. Baselines: fixed midpoint, random four distinct settings; exhaustive seven-setting choice is an upper-bound reference, not a budget-matched baseline.

**Trace and boundary.** Seed 7: measure 2 → 8, budget 3; measure 3 → 9, budget 2; two more distinct or repeated legal measurements consume remaining budget; submit 3 → outcome 1 and process 1 if four accepted measures. measure 8 returns out_of_range and leaves budget unchanged. At budget zero, measure is rejected but submit remains legal. Same seed reset must reproduce identical values.

## E. Open-ended research: infer a two-factor response surface

**Question.** Can an agent select informative measurements and reconstruct the effects of two binary workflow choices?

Factors A,B∈{0,1}; hidden utility u(A,B)=.60+.08A+.04B+.06AB. Thus 00=.60, 01=.64, 10=.68, 11=.78. The agent gets free anchors 00 and 11, then may purchase two distinct remaining cells. One query consumes one budget unit; unknown, repeated, or over-budget batches reject atomically.

Submission schema: predictions with exactly keys 00,01,10,11; best must be one of those codes; evidence records must reference observed values or state a named inference rule. Grid score=max(0,1-MAE/.15). Selection score=1-regret/.18. Evidence score=supported required claims / required claims. Predeclared headline=.6*grid+.3*selection+.1*evidence; publish all components. Compare additive model from anchors, random-query ridge and oracle upper bound.

**Boundary.** Repeating free anchor 00 as paid query leaves budget unchanged at 2 and records invalid_query. Exact best cell with poor full table can have high selection and low grid score; do not report only the selected-cell score. Missing predictions fail the schema gate and dependent artifact checks.

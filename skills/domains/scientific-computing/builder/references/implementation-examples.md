# Paired worked implementations

Read after the corresponding designer worked handoff. These are proposed implementations for the authored synthetic examples, not upstream source outputs. Core lifecycle requirements remain in each builder subskill. The pair assumes the exact task contracts from the designer reference.

## A. Protected classifier: task load through hidden score

**Input package.** Each run resolves task.json, public/train.csv, public/validation.csv, starter/train.py and a private test/grader mount unavailable to the agent. Task config stores 120 train, 30 validation, 30 test rows per task seed; label domain {0,1}; ten features; macro-F1 direction higher; baseline .70; target .80; 12 validation calls; wall limit 1,800 seconds; output contract is a callable predict(csv_path).

**Run lifecycle.** Validate digests and disjoint split IDs before run. Copy public/starter files into a fresh workspace; do not mount private path. For each requested validation, record attempt before launching. On successful command, parse exactly 30 integer outputs, compute validation macro-F1 and snapshot target code. Invalid length records invalid_submission and consumes attempt. At end restore best validation snapshot into a clean test worker and make one hidden evaluation. Never return the test metric to the agent.

**Normal record.** Candidate 1 returns 30 labels; validation F1=.76. Snapshot s1 is retained and calls=1. Candidate 2 returns 29 labels; calls=2, status invalid_submission. Candidate 3 valid F1=.74; s1 remains best. Test from s1 yields .73. Normalized test = (.73-.70)/(.80-.70)=.30. Run record includes status completed, validation attempts 3, invalid attempts 1, best snapshot s1, test score .30, raw F1s, per-file digest, wall time and logs.

**Failure case.** If test worker cannot find the grader's declared test.csv, mark harness_error and withhold a capability score pending repair/rescore. If candidate's prediction is short, mark invalid_submission and score it according to the handoff (zero); do not pad or drop the row.

## B. Coefficient reproduction: secure artifact execution

**Input record.** rep-01 provides method.md, data.csv (200 rows), and output schema. Data are balanced over treated×site cells; each cell contains 50 rows with residual sequence -1,+1 repeated 25 times. outcome = 5 + 2*treated + site + residual. Private grader stores expected n=200 and coefficient 2.0. Required submission files: analysis.py, result.json, run.log.

**Implementation order.** Validate input digest and schema. Copy only paper/method/data into a bounded clean worker. Run analysis.py with fixed command and timeout, capture stdout/stderr/exit code. Reject duplicate JSON keys, NaN, wrong types and n!=200. Then score endpoint estimate in [1.7,2.3], CI containment/positive width, and four independent process checks. Export all component values and errors.

**Normal result.** result.json contains estimate=2.01, ci_low=1.72, ci_high=2.28, n=200. Endpoint=1 because abs(2.01-2.0)=.01<=.3. Interval=1 because it contains 2.0 with positive width. If clean execution succeeds and all four process criteria pass, output has endpoint=1, interval=1, process=4/4, status=completed. Keep these parts separate.

**Failure.** Narrative log claims coefficient 2.0 but result.json is missing: invalid_submission, endpoint=0, interval=0 and output-dependent checks=0. A syntactically valid result whose script fails from a clean copy still fails execution. A harness that cannot mount data is harness_error.

## C. Data discovery: strict linked-record grader

**Input records.** Preserve the four-row source CSV and task row:

    {"id":"q-01","file":"table.csv","question":"Compute the mean value for group A and the number of rows in group B.","format":{"mean_A":"number, 2 decimals","count_B":"integer"},"gold":{"mean_A":3.0,"count_B":2},"tolerance":{"mean_A":{"abs":0.01,"rel":0.0},"count_B":{"exact":true}},"split_group":"synthetic-table-01"}

At load time require task, response and label IDs to be unique and complete; referenced files exist; format keys equal gold keys. Run agent on table.csv only. Preserve raw output; strict JSON parser rejects duplicate keys and extras.

**Normal result.** Response {"mean_A":3.00,"count_B":2} parses. Per-answer correctness=[1,1], exact question=1, partial=1, micro=1. Record file hash, parse result, answer-level values, status completed.

**Failure.** {"mean_A":3.0,"count_B":"2"} is invalid_submission under strict integer schema and receives package reward 0. Diagnostic per-field correctness=[1,0], exact=0, partial=.5 and micro=.5 may be retained separately; these do not override the schema gate. Missing response has [0,0], status invalid_submission, reason missing_output and remains in denominator. If labels file is absent, that is harness_error, not incorrect model output.

## D. Interactive curve: reset/measure/submit state machine

**Input.** curve-02 seed 7 contains the frozen utility table [0,5,8,9,8,5,0] for x=0…6; reset returns allowed_x, observations=[], budget=4. Reference table is never in observation. Keep other seeds as separately frozen maps from designer handoff.

**Transition implementation.** Validate action object and required key before mutation. measure(x) requires an integer in range and budget>0; append {x,u}, decrement budget, return updated public observation. When budget reaches zero, set phase=await_submit; reject further measurements without state/budget mutation but permit submit. submit(x) requires integer in range, records final choice and terminates. Declared step/time-budget exhaustion without final choice is timeout; retain missing-final-output as a reason. An uncapped absent/malformed submission follows invalid_submission policy. Reset(seed,task) returns exactly the same hidden table on replay.

**Normal trace.** measure(2)->u=8,budget=3; measure(3)->u=9,budget=2; measure(4)->u=8,budget=1; measure(1)->u=5,budget=0,phase=await_submit; submit(3)->done. Private extrema are 0 and 9. Outcome=(9-0)/(9-0)=1; process=4/4=1; invalid actions=0.

**Boundary.** measure(8) returns out_of_range, keeps budget and observations unchanged, increments invalid-action count. At budget 0, measure(1) is rejected but submit(3) remains valid. Missing submit when the declared cap is exhausted is timeout; do not infer the best observed value as submitted choice.

## E. Budgeted response surface: atomic query accounting

**Initial public record.** Free observations are {"00":.60,"11":.78}; legal unmeasured choices are 01 and 10; remaining query budget=2. Private table is {"00":.60,"01":.64,"10":.68,"11":.78}.

**Normal transitions.** Agent requests [01,10]. First validate both are distinct, legal, not already measured and within budget; only then debit both units and return values. Candidate submits all four finite predictions, best=11, and evidence references observations plus inference rule. MAE=0, grid score=1; regret=0, selection=1; evidence=1 if all declared evidence obligations pass. Headline=.6*1+.3*1+.1*1=1.

**Boundary.** Request [01,00] is rejected atomically because 00 is already free; remaining budget stays 2 and no result for 01 is disclosed. A duplicate or three-item request also rejects without partial debit. If predictions omit 10, schema gate fails; no score is calculated by silently filling a value.

## Export and acceptance

Use one JSON result per run with task/config/input digests, version, seed, agent ID, raw artifact references, status, score parts, failures and resource use. Before model evaluation, replay each known-good example, then mutate one property at a time: wrong length, wrong type, missing file, just-outside tolerance, budget overrun, invalid action, stale digest, and failed clean replay, asserting the expected outcomes specified above.

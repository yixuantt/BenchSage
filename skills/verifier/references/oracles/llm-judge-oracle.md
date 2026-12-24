# Verify LLM-judge oracles

Supporting reference for the [shared verifier](../../SKILL.md). Use when model judgments or rubric ratings affect the score. Source examples and protocol-specific findings are in the [verifier digest](../../../references/verifier-digest.md), §1C and §6.

## Reference and control behavior

Run a trusted reference through the scoring pipeline used for candidate submissions. Check the rendering, judge inputs, rubric, parsing and reward mapping, investigating unexpected results as possible reference defects, rubric ambiguity, judge variability or integration errors. The current package contract requires gold reward 1.0 and empty-nop reward 0.0. Apply the frozen repeat/aggregation protocol; report incompatibility for design review rather than changing expectations after observing scores.

Establish that the judge is live before interpreting zeros. Missing credentials, rendering failures and invalid verdicts can imitate successful negative controls. Keep an empty submission distinct from explicit abstention, which may earn credit on unanswerable tasks.

Use plausible wrong answers to investigate false acceptance. Where reference overfitting is a concern, try an equivalent correct answer or a different supported conclusion as an expected-pass control, outside oracle.json's known-wrong boundary list. Select controls that test the task's reasoning and evidence requirements; keyword overlap alone cannot establish correctness.

## Judge protocol and calibration

Record enough information to reproduce a judgment: model/endpoint identity, effective prompt and rubric, task/reference inputs, generation settings, parser and aggregation policy. A shared grader with versioned task data and a per-task script can both satisfy this requirement. Inspect the effective implementation, including overrides, rather than inferring behavior from configuration names.

Assess repeat sensitivity where it could change admission or reported scores. Freeze repeat count, aggregation and acceptable variability before candidate evaluation. Temperature zero does not guarantee determinism; source-specific repeat counts or agreement thresholds are examples, not defaults.

Establish credible labels independently of the judge being tested, using expert review or independently checkable evidence appropriate to the task. Choose calibration evidence proportional to the claim and scoring consequences. Passing a few authored controls demonstrates integration and local discrimination; it does not establish population-wide judgment accuracy. Disclose material calibration gaps and any coupling between judge, reference author and evaluated policy. Different model names alone do not establish independence.

## Input boundaries, visibility and reuse

When candidate text enters a judge prompt, investigate whether instructions, irrelevant verbosity or misleading formatting can change judgment independently of answer quality. Exercise relevant declared input limits and verdict framing. Avoid adding arbitrary length caps or an unrelated attack catalog.

Keep protected reference answers and judge instructions within authorized evaluator channels; public rubrics and simulator private goals follow the role policy. Participant settings must not select a different trusted judge or bypass its parser.

Reuse judgments only when the effective task, submission, reference, judge protocol and aggregation inputs match the declared cache policy. Change a relevant input to check invalidation where stale reuse is plausible. Saved verdicts can replay aggregation under the original fingerprint; fresh judging is a separately recorded model run.

Judge/API outages and unparseable judge verdicts are `harness_error`, with no fabricated zero. A valid below-threshold judgment is interpreted under the frozen candidate policy. Unexpected variability is an evaluation issue to investigate before treating the result as candidate failure.

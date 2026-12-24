# Synthetic offline grounding helper

This standard-library helper provides a minimal scorer and JSONL fixture for the
trace-grounding method. Adapt its schema when targeting native Mind2Web or RUSS
records, and pair it with page capture, action execution, process isolation, and
DOM equivalence adjudication in live evaluations.

## Interface and score

Import `score(public, labels, raw_jsonl)` from
[`grounding_score.py`](../scripts/grounding_score.py). The two envelopes have
`rows` lists joined by nonempty `(task_id, action_uid)` strings:

- Public row: `task_id`, `action_uid`, `candidates`. Each candidate has string
  `node_id`, boolean `visible`/`enabled`, and nonempty `allowed_ops` containing
  `CLICK`, `TYPE`, or `SELECT`. Instruction, snapshot and history metadata may
  accompany this minimal schema; current gold fields may not.
- Private label: `task_id`, `action_uid`, `element_id`, explicit `equivalent`
  string list, `operation`, exact string `value`. The caller must adjudicate
  alternatives and validate snapshot/DOM integrity before scoring.
- Prediction: one JSONL object per UID with exactly `task_id`, `action_uid`,
  `element_id`, `operation`, `value`, all strings. Empty EOF is the true nop.
  No payload repair, unknown/duplicate UIDs or extra prediction fields.

All annotated rows remain in the denominator, including missing predictions
and a candidate shortlist that omits the accepted target. The binary package
reward is 1 only when every element, operation and value is correct and no
prediction is invalid. Element, operation, value and joint accuracies use all
planned rows. `operation_accuracy` is correct operations / planned rows; it
is not a claim about native operation F1. `candidate_set_recall` is the
fraction of rows whose supplied unranked candidates contain any declared
accepted ID; it is not recall@k and does not infer a candidate ranker.

Candidate-invalid output gets reward 0, `invalid_submission`, healthy grader.
Valid semantic wrong output gets reward 0, `agent_failure`, healthy grader.
Trusted input defects raise `HarnessError`; the CLI emits null reward,
`harness_error`, and exit 2. Exit 0 means a healthy grade, including reward 0.
The API caller must preserve that distinction rather than map exceptions to 0.
Saved prediction rows can be shuffled and rescored by UID; this is offline
aggregation replay, not browser replay.

## Executable teaching example

From the library root, choose owned output paths outside the task package:

```bash
python3 domains/browser/builder/scripts/grounding_score.py --fixture domains/browser/builder/assets/trace_grounding_example.json --case gold --out /owned-run/gold.json
python3 domains/browser/builder/scripts/grounding_score.py --fixture domains/browser/builder/assets/trace_grounding_example.json --case nop --out /owned-run/nop.json
python3 domains/browser/builder/scripts/test_grounding_score.py --scratch-root /owned-run/tests -v
```

The fixture contains separate `public`, `labels`, and `predictions` sections;
the **combined fixture is evaluator-only**, never participant input. Its
`gold` and `equivalent` predictions score 1; legal `sibling` and `wrong_value`
predictions score 0; `nop` contains no rows. CLI `--replay-shuffle 41` exercises
saved-row reordering. `--fault crash` or `--fault null` verifies null/error
handling, with exit 2. Tests also retain partial/missing denominators,
candidate misses, duplicate/unknown UID invalidity and trusted-label defects.
Ordinary unittest discovery is also supported. Without `--scratch-root`, tests
use a cleaned `TemporaryDirectory`; `BENCHSAGE_TEST_ARTIFACT_ROOT` can choose
its parent. They never default to writing test artifacts in the skill source.

For normal files use `--public PUBLIC.json --labels PRIVATE.json
--predictions SAVED.jsonl --out SCORE.json`. The shared
[runtime handoff](../../../../builder/references/runtime-handoff.md) still
owns production participant/grader invocation, budgets, reset, protected
channels and admission. The caller must supply the domain's snapshot checks
and transport; a successful local helper test supplies no browser or isolation
evidence.

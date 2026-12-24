# Worked design: repair a regression in a pinned repository

**Representative worked design.** Initial request: “Design a benchmark that measures whether coding agents can repair real repository bugs without rewarding memorized patches. Ensure deterministic offline execution.” The scenario below illustrates the specification format using a representative multi-module repository.

## Research question and task population

Question: on repositories held out from task construction, what fraction of injected, behaviorally specified defects can an agent repair in a fixed 15-minute offline session while preserving existing behavior? Unit: one bug instance at a clean immutable base commit. Primary population: Python libraries with a working unit-test suite, one module-level defect, no network dependency, and a deterministic test command. The benchmark does not claim natural issue realism. To retain realism as a minority comparison, create a separate mined-issue stratum later; never pool the two without showing each rate.

## Task-generation and visibility

For each candidate repo, record source URL, license review, commit hash, Python version, test command and build digest. Pick a passing base commit. An author selects an existing correct function, writes a short bug mutation, then a second author writes an independent behavior spec and tests without seeing the injected diff. The base must fail the new acceptance suite and pass the preexisting suite. This miniature oracle has three acceptance cases (normal interval, inclusive endpoint, and inverted interval raises `ValueError`) plus 18 pre-existing regression cases; the gold repair must pass all 21. Reject items if the fault requires unavailable services, test order, or nondeterminism. Deduplicate by `(repo, base_commit, normalized changed-symbol set, behavior-spec hash)` and by near-identical task text reviewed within a repo.

Task shown to agent: issue text, clean checkout, terminal and repository read/write tools. Hidden from agent: defect location annotation, injected/gold patch, new acceptance test body, held-out tests, task-generation metadata, and the fixed checkout. Visible existing tests remain part of the repository. No network. At most 30 tool actions and 15 wall-clock minutes. Reset to a fresh base checkout before every attempt; stop on submitted patch or timeout. Malformed/no patch counts unresolved; do not silently retry.

## Test record and split

```json
{
  "task_id": "http-transport-001",
  "repo": "psf/requests",
  "base_commit": "e6a2b89c313dd71d4b6b66b4d4cf7564d852a425",
  "language": "python",
  "issue": "When custom connection adapters encounter redirect loops on relative paths, redirect history retains stale session headers instead of merging updated headers.",
  "test_command": "pytest -q tests/test_models.py",
  "time_limit_seconds": 900,
  "action_limit": 30,
  "stratum": "mined-issue",
  "split_group": "psf/requests",
  "oracle_ref": "private://http-transport-001-tests-v1"
}
```

Oracle-only metadata stores gold patch, three acceptance cases, 18 regression cases, mutation description, test provenance, and image digest. Split by repository: 60% train, 20% development, 20% sealed test; within each partition stratify by module and fault family where feasible. No repository may appear in multiple groups. The split is frozen before comparing agents. Train items may be released for tool development; test oracle and labels remain evaluator-side.

## Oracle and comparisons

On a disposable base checkout, run existing tests (must pass), then private acceptance test (must fail), then all tests after gold patch (must pass). Save command, exit code, stdout/stderr hash, and artifact/image IDs. If any gate fails, quarantine the item before model runs. At scoring, apply one submitted patch once with strict git apply; do not use fuzzy fallback. A parse/apply failure is unresolved with an explicit reason. Run hidden acceptance and regression tests in the sealed container. Resolved iff every required test passes before timeout; partial test counts are diagnostics only.

Controls: no-op patch must fail acceptance; gold patch must resolve; a known wrong patch that changes only one branch must fail at least one hidden test. Compare one fixed agent call per item, same prompt/tools/limits; report pass@1. Report eligible, attempted, invalid, apply-fail, timeout, infrastructure-fail, resolved counts. Primary score is resolved/eligible; compute 95% interval by bootstrap over repositories, not test cases. Also report source-family, language, and repository-size strata. Do not treat model-selected attempts as independent.

## Materialization handoff and limits

Builder receives the record above, a separate private oracle bundle, source and license manifest, immutable source snapshot, a pinned container recipe, split manifest, test gates, action/time budgets, and report fields. The authored reference item above illustrates the full task and oracle contract. For a natural-issue claim, replace the generated primary stratum with documented issue/PR selection and independently verify base/gold behavior. Generated defects improve control and reproducibility while narrowing external validity.

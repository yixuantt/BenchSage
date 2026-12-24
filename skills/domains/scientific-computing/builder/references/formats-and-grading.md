# Formats, adapters and grading contracts

Read this when translating a designer handoff into task records and verifier modules. Schemas below are source-specific; do not combine fields across repositories and assume they form one standard.

## Freeze the contract before agent integration

Every task should have a stable ID/version, family, public/private assets, prompt, environment/reset policy, action/output schema, metric, resource budget, evaluator revision and provenance. Validate every task-to-file-to-oracle reference before runtime.

Every response pipeline should preserve:

    run_id, task_id, config_digest, input_digest, raw_output,
    parsed_output, status, errors, score_components, resource_usage

Statuses distinguish completed, invalid_submission, timeout, agent_failure, harness_error and protected_file_violation. Missing output remains in the declared denominator. A broken grader is a harness error to repair/rescore, not a solver failure.

## Source interfaces and their claims

### Competition record — MLE-bench (2410.07095)

Directory per competition contains config.yaml, description.md, optional prepare.py/grade.py, checksums.yaml, leaderboard.csv and prepared/public/private. Config binds data paths and import strings. Preparer is prepare(raw: Path, public: Path, private: Path); grader returns native score and raises InvalidSubmissionError for malformed output. Leaderboard thresholds convert native score to medals. Medal/rank differs from fixed target normalization; report raw score and rank separately, and run gold/sample integration checks against the prepared splits.

### Per-step optimization — older FML-bench (2510.10472)

The legacy `2510.10472` layout stores task `config.json` with `repo_dir`, `pinned_commit`, `conda_env`, `target_files`, `val_command`, and `test_command`; `prompt.json` carries `system`/`task_description`; and `baseline_results` stores validation/test references. The run copies the workspace, resets outputs, validates candidate snapshots, and selects the best validation snapshot before running the hidden test. Note that `pinned_commit` is not automatically verified against the checkout in that script, and current `main` tracks the newer `2605.17373` release; check the matching branch before adopting the legacy schema.

### Paper rubric — PaperBench (2504.01848)

Nested rubric nodes contain id, requirements, weight, sub_tasks and category metadata. Leaves carry a category; internal nodes aggregate child scores by weighted mean. Code-only/resource-provided transforms drop or zero-weight categories. Reproduction and grading are separate. Preserve reproduction status and judge score independently.

### Closed-form questions — InfiAgent-DABench (2401.05507)

Coupled question, label and response rows:

    question: {id, question, concepts, constraints, format, file_name, level}
    label:    {id, common_answers: [[answer_name, gold], ...]}
    response: {id, response}

Parser extracts `@name[value]`, then compares extracted names against `common_answers` using exact string equality or `abs(float(pred) - float(gold)) < 1e-6`. A new package should validate unique IDs and full question/label/response coverage, output key sets, file existence and denominator. Do not inherit silent missing-row behavior.

### Scientific world — DISCOVERYWORLD (2406.06769)

Action submission is followed by an explicit `tick()` call, and the scorecard separates `completedSuccessfully`, `scoreNormalized`, and `criticalQuestions`. Preserve this update phase and report outcome, procedural, and knowledge measures separately. Exact API classes may vary by revision.

### Formal proof pipeline — FormalPhysics (2604.23002)

Intermediate artifacts flow through `qa_data.json`, `lean_prompt_data.json`, `lean_output_data.json`, `structured_proofs.json`, `postprocessed_batches.json`, and `formal_qa_data.json`, combining Lean compile/fix loops with human review, theorem-boundary alignment, extraction, and audit. Flattened records use `question`, `answer`, and `formal_answer`. Compilation is necessary but cannot detect premise-loading shortcuts or an unfaithful formalization by itself.

## Parser and scorer boundary

1. Parse strictly. Reject duplicate JSON keys, non-finite numbers, wrong types, missing/extra fields and cardinality mismatch.
2. Resolve task ID and private reference by exact key, not row order or fuzzy matching.
3. Validate units, domain, range and file digest before metric computation.
4. Keep parser status separate from metric score. Parse failure is invalid_submission; missing grader assets are harness_error.
5. Preserve per-item/per-criterion results and evidence. Aggregate only after checking denominators and aligned weights.

For numeric comparison, convert units then apply a declared rule:

    abs(pred-gold) <= max(abs_tol, rel_tol * abs(gold))

Handle zero explicitly with abs_tol; reject NaN/Infinity first. For normalized scores, assert finite values in [0,1]. For weighted scores, assert criteria/weights align and weights sum to 1 within declared tolerance.

For judge scoring, freeze judge model/version, prompt, rubric and response ordering. Require evidence path/quote per criterion and allow not_assessable. Validate on double-annotated examples and adversarial pairs before use. An uncalibrated judge is not an oracle.

## Runtime adapter and isolation

Use a narrow adapter:

    prepare(task) -> runtime
    reset(runtime, seed) -> observation
    act(runtime, action) -> transition
    collect(runtime) -> declared outputs
    grade(outputs, private_reference) -> score record

Only public inputs go to the agent. Mount evaluator/reference after collection in a separate grader process. For stateful tools, log action, observation digest, transition, time and budget decrement. For file tasks, record visible paths and digests at reset.

Upstream hazards worth testing:

- Docker/VM state can persist across tasks unless reset or recreated (DSGym and OSWorld-Science).
- PaperBench assets use Git-LFS, so a plain `git clone` leaves pointer files.
- InfiAgent generation JSON arrays and grading JSONL files use mismatched outer containers.
- FML-bench (`2510.10472`) does not enforce `pinned_commit` against the checked-out revision; verify commit SHAs explicitly.
- ReplicatorBench interactive approval may stall unattended execution.
- Formal proof batches require per-theorem alignment; batch compilation alone can validate the wrong target.

## Deterministic fixture suite

For every task family create a known-good artifact/reference, a schema mutation, tolerance/budget boundary and just-outside value, missing artifact, timeout, stale input digest, and private-path access attempt if isolation is part of the claim. Assert both score and status/error detail. An import-only check or README-heading assertion does not validate the benchmark contract.

# Handoff and directory contract

This contract defines the directory placeholders used by the spine skills
(planner, plan-reviewer, builder, verifier) and how a review is bound to the
exact plan it audited. All spine skills must treat these names as defined here;
runners may relocate the root or inject role-scoped directory paths as noted
below.

## Directory layout

In the default standalone layout, everything for one benchmark build lives under
a single run root chosen by the runner (for example `benchmarks/<run_id>/`):

```
<run_root>/
  plan/                          # {handoff_dir}
    plan.json                    # conforms to contracts/plan.schema.json
    plan.md                      # human-readable design plan
    dependencies.json            # conforms to contracts/dependencies.schema.json
  plan-review/                   # {plan_review_dir}
    candidates/<n>/              # archived, immutable candidate plans
      plan.json
      dependencies.json
    report.md                    # review report for the current candidate
    checks/                      # structured check evidence records
  packages/<sub-direction-id>/   # {benchmark_dir}, one per accepted sub-direction
    <task-package>/              # conforms to contracts/task_package.md
    BUILD.md                     # builder handoff document
```

- `{handoff_dir}` defaults to `<run_root>/plan/` and holds the planner's
  artifacts (`plan.json`, `plan.md`, `dependencies.json`).
- `{plan_review_dir}` defaults to `<run_root>/plan-review/`.
- `{benchmark_dir}` defaults to `<run_root>/packages/<sub-direction-id>/` for
  the sub-direction currently being built, containing its task packages and
  `BUILD.md`.

When orchestrated by an external pipeline controller (such as
`BenchSage/pipeline`), the controller injects role-scoped workspace paths for
`{handoff_dir}`, `{plan_review_dir}`, and `{benchmark_dir}` (and may build the
full suite in `{benchmark_dir}` and retain supporting files in `{handoff_dir}`).

## Candidate plan binding

In standalone runs, before requesting review, the planner copies its exact
`plan.json` and `dependencies.json` into `{plan_review_dir}/candidates/<n>/`,
incrementing `n` for every revised candidate; under a managed pipeline
controller, the planner writes only to `{handoff_dir}` and the controller
freezes and delivers the immutable candidate snapshot to the reviewer
automatically. The reviewer audits only the archived copy, never
the live files in `{handoff_dir}`, and every report, check record and decision
names the candidate path it audited. A revised plan always gets a new `n`; the
reviewer never edits or overwrites an archived candidate. The archived copy is
the binding anchor; a runner may additionally supply a content hash as the
candidate's identity (the reference pipeline binds candidates by SHA-256).

## Cross-references

- Plan contents: `contracts/plan.schema.json` (validated by
  `python3 contracts/validate_plan.py <plan.json>`).
- Tool dependencies: `contracts/dependencies.schema.json` (validated by the
  same command when `dependencies.json` sits next to the plan).
- Task package shape: `contracts/task_package.md` and
  `contracts/validate_task_package.py`.
- Skill library contract linter: `contracts/lint_skills.py`.

# Task package contract

A task package is the unit that flows from **Builder** to **Verifier** and later to any
evaluation harness. This canonical package contract unifies common
source-repository layouts; native upstream wire formats require a documented
adapter, and the bundled validator checks this canonical directory layout.

## Directory layout

```
<task_id>/
├── task.toml          # required. Metadata + oracle pointers; [limits] optional (see below)
├── instruction.md     # required. The complete agent-visible statement
├── environment/       # required. Pinned runtime recipe and bundled inputs; Dockerfile when applicable
├── solution/          # required. Gold solution (solve.sh, patch, or program)
├── tests/             # required. Verifier entry test.sh (+ test bodies / fixtures)
├── oracle.json        # required. Machine-readable gates and score semantics
├── provenance.json    # required. Source material, license, pins, generation record
└── (source/, refinement/, pipeline_artifacts/ — optional generation provenance)
```

The directory design follows Harbor / BenchFlow conventions: SkillsBench
ships `oracle/solve.sh` + `verifier/test.sh` for 87/87 tasks with
`test.sh` writing `1`/`0` to `/logs/verifier/reward.txt`; TerminalWorld keeps
exactly this final tree (2605.22535, 2606.31179, 2602.12670, 2606.03918). The
upstream terminal-bench format (laude-institute/terminal-bench) is an accepted
wire variant: `task.yaml` with the instruction as a field, flat `solution.sh`,
`run-tests.sh` at the task root with `tests/` holding the body, `Dockerfile` +
`docker-compose.yaml` at the root (no `environment/`), and parser-based results
(the harness parses post-test output via `parser_name`; success = all tests
PASSED) instead of `reward.txt`. Flat JSONL instance records in the SWE-bench
family (2602.23866) are interconvertible: the record is the package with
`environment/` replaced by an image reference and `install_config` build recipe.
Record the upstream wire format and adapter version in provenance; materialize the
canonical fields before running this validator, as no universal converter is bundled.

## task.toml (required fields)

```toml
task_id = "example-task-001"            # stable; joins every artifact and result row

[statement]
file = "instruction.md"                 # agent-visible statement

[metadata]                              # strata for later analysis; never agent-visible
category = "software-engineering"       # one of the 15 domain routes
method = "issue-to-patch"               # method family from the domain library
difficulty = "hard"                     # construction-side tier, not model-derived
stratum = ["injected-single-fault"]     # source-family tags

[limits]                                # OPTIONAL — omit the whole section for untimed tasks
agent_timeout_sec = 1800                # illustrative, not a default; size it per task
verifier_timeout_sec = 900
max_actions = 30                        # omit when the interface has no action budget

[sandbox]
network = "none"                        # none | public | tasknet
cpus = 1
memory_mb = 2048

[verifier]
entry = "tests/test.sh"                 # writes reward to /logs/verifier/reward.txt
score_semantics = "binary"              # binary | partial | continuous
uses_judge = false                      # true iff a judge participates in scoring
judge = { model = "", protocol = "" }   # REQUIRED non-empty iff an LLM judge scores

[agent_visible]                         # exhaustive allowlist of what enters the agent's view
paths = ["instruction.md", "environment/"]
```

`[limits]` is optional. Declare it only when working under a budget is part of the
measured construct (efficiency-sensitive tasks, time-horizon comparisons); omit the
section for untimed tasks. When present, the validator checks that the values are
positive finite numbers; it never judges their magnitude.

`verifier.judge` follows the corpus lesson that judge identity must be disclosed and
pinned (2605.16679 pins its judge; 2506.21506 hardcodes it; 2606.05557 documents the
bias when judge and policy share a model). A judge-based scorer must declare
`uses_judge = true` and nonempty model/protocol. Deterministic continuous metrics
and partial-credit state checks need no judge; binary scoring can use a judge.
The validator checks declared judge metadata, not whether hidden scorer code makes
model calls. The verifier must inspect that implementation.

## oracle.json (required)

```json
{
  "gates": {
    "gold": {"run": "solution/solve.sh", "expected_reward": 1.0},
    "nop": {"run": "nop", "expected_reward": 0.0},
    "boundary": [
      {"name": "wrong-branch-fix", "run": "boundary/wrong_branch.sh", "expected_reward": 0.0}
    ]
  },
  "score_semantics": "binary",
  "protected_paths": ["tests/", "solution/", "boundary/", "oracle.json", "provenance.json"],
  "failure_classes": ["agent_failure", "harness_error", "invalid_submission", "timeout", "protected_file_violation"]
}
```

`gates.*.run` vocabulary (closed set): `"solution"` executes the package's gold
through the same agent interface a candidate uses; `"nop"` executes no actions
and submits nothing (an empty/absent submission); any other value is a path
(relative to the package root) to a script executed as if it were the agent's
final action. For the `gold` gate the `"solution"` sentinel and an explicit
path to the gold entry point (for example `solution/solve.sh`) are equivalent;
the worked example uses the explicit path. At least one `boundary` entry is mandatory — the static validator
rejects packages without one, because a verifier with no known-wrong case has
unproven teeth.

- `gold` gate: the reference solution must score full marks — the task is solvable.
- `nop` gate: an empty / no-op submission must score zero — the verifier cannot be
  gamed by doing nothing. These two are the corpus-rare, framework-mandatory pair
  (executable exemplars: 2412.21033 `test_oracle_model`/`DummyModel`,
  2404.03648 teacher-forcing 1.0/0.0 fixtures, 2605.22535 `--mode oracle|nop|partial`).
- `boundary`: at least one known-wrong solution with numeric expected reward in
  `[0,1)`, proving the verifier
  has teeth (2609.04167 ships a `non-compliant.patch`/`gold.patch` differential pair).
- `protected_paths`: evaluator-only paths. Never baked into the environment image;
  mounted or injected only at grade time (2605.22535, 2606.31179, 2605.10912, 2605.16679).


For hybrid scoring, an optional `composition` object records the rule (`and`,
`weighted` or critical gating), required components, weights and missing-result
policy. `score_semantics` alone cannot specify those details. Keep raw metrics,
units/direction, acceptance tolerances and the frozen mapping to package reward
in the oracle metadata and verifier report. Do not fit a new reward mapping to
observed candidates. A source metric that cannot support this contract's gold=1
and empty-nop=0 is a declared compatibility gap, not a reason to silently change
the source metric.

## Verifier result convention

`tests/test.sh` (or its equivalent) must write a machine-readable reward. Either
convention is acceptable, stated in task.toml:

- **Reward file** (Harbor/BenchFlow convention): a single number at
  `/logs/verifier/reward.txt` (2605.22535, 2602.12670 — verified in-repo for
  87/87 SkillsBench tasks, 2606.03918, 2606.30573), optionally `reward.json` /
  `scorecard.json` for per-check detail (2605.16679), or terminal-marker JSON
  blocks (2603.16011 `FORMULACODE_*_START/END`, 2603.13023 `OPENSWE_EXIT_CODE`).
- **Parsed test output** (terminal-bench convention): the harness runs
  `run-tests.sh` and parses the post-test output with a declared parser;
  success requires every parsed unit test `PASSED`. Declared parser, never
  ad-hoc substring matching.
- The verifier must distinguish harness failure from agent failure: a grader crash or
  missing artifact is `harness_error`, never a legitimate zero (2606.03918 documents
  the always-`exit 0` trap; 2505.13291 converts grade exceptions to
  `valid_submission=false`).
- Exit-code capture discipline: capture the graded status before another command
  or pipe, using a guard or temporarily disabling `set -e` (2602.12670, 2603.13023).
  In the example pytest wrapper, status 1 is an assertion failure; collection,
  usage, interruption and internal errors produce `harness_error` and no reward.
  Exit 0 from a wrapper alone never proves the candidate passed.

## provenance.json (required)

```json
{
  "source_material": [{"kind": "mined-repo", "url": "...", "commit": "<40-hex>", "license": "..."}],
  "pins": {"base_image": "...", "upstream_commit": "...", "seeds": {"master": 42}},
  "generation": {"pipeline": "authored", "artifact_note": "hand-authored task"},
  "dedup_key": "example/task-001",
  "split_group": "example"
}
```

Optional portable-bundle evidence: `source_material` may mark a pointer with
`"reference_type": "local"`; relative pointers starting `./` or `../` are also
checked as local. `local_artifacts` may contain objects such as
`{"path":"../../design.json","sha256":"<64 lowercase hex>"}`. Paths resolve
from the task package. They must exist as files within the declared bundle;
supplied SHA-256 values must match. Run the static checker with
`--bundle-root <materialized-bundle>` to permit shipped provenance siblings.
The default boundary is the task directory. Absolute paths and symlink escapes
are rejected. This does not relax agent-visible/runtime path confinement.
Opaque attribution text and external URLs are not fetched or verified.
See the [runtime handoff](../builder/references/runtime-handoff.md) for relocation
and participant/grader reproduction evidence.

Split discipline (planner's decision) is recorded here so no near-duplicate or
same-group task ever lands across train/test (2207.13738 master-split-before-slicing;
repo-level grouping 2505.23419; patient-level 2601.13918).

## Material provenance and realism

Every package carries its provenance in the standalone `provenance.json` shown
above; an inline field inside another metadata file is not a substitute. Each
`source_material` record must declare a `kind` from the closed set
`mined-repo`, `real-dataset`, `derived-real`, `synthetic-program`,
`handwritten-diagnostic`; the static validator rejects records whose `kind` is
missing or outside this set. `handwritten-diagnostic` and `synthetic-program`
are legitimate for diagnostic fixtures — worked examples, oracle self-tests and
boundary probes — but a release admitted for measurement must disclose its
stratum composition: the count and share of tasks per `kind`, cross-tabulated
with category and difficulty tier. Because handwritten and synthetic strata
cannot evidence transfer to real material, the plan commits to a minimum share
of `mined-repo`, `real-dataset` and `derived-real` tasks for any measurement
claim, and the release report shows achieved shares against that commitment.

## Static checks versus runtime proof

All declared local paths must remain inside the package. Agent-visible paths must
exist and must not overlap protected assets. The static checker also scans visible
text for literal protected-path references and emits review warnings, not hard
failures: common words and path mentions do not prove protected contents are
accessible. Actual path overlap/escape remains a hard error. The heuristic does
not establish filesystem/API isolation. Build, actual channels, gold/nop and
reset are runtime checks. Native upstream adapters are not implemented here.

## What the package must NOT contain

- Gold or tests referenced from any agent-visible file (structural sanitization,
  2606.02060 `sanitize_case`; key-name scrubbing 2605.28158).
- Absolute local paths, placeholder credentials, or cwd assumptions beyond
  "run from the package root" (the corpus's most recurrent fragility class).
- A `results/` or run-state directory — runs are written outside the package.

## Canonical package template

Use [skeleton-package](examples/skeleton-package/) as the clean structural template
for task packages. Run `python3 contracts/validate_task_package.py contracts/examples/skeleton-package`
from the library root for static checks. It provides the required layout, schema fields,
oracle structure, and provenance metadata without prescribing domain-specific logic.

## Environment and validation evidence

The `environment/` directory contains a pinned reproduction recipe for the chosen
backend. Docker is optional; the backend must enforce the declared filesystem,
resource and network boundary on untrusted participant code. A host subprocess
without an enforced boundary is not an equivalent isolation claim. Check tool
access under the actual construction and evaluation permissions before choosing
a backend, then validate setup, reset and protected channels on that backend.

Separate runtime control receipts, independent oracle/answer review and grading
calibration. Risk-based alternative-valid controls check for reference overfitting.
Fixture rating replay does not establish semantic grading. Human grading may be
part of a runnable protocol, but unstaffed or uncalibrated grading and empirical
difficulty/ranking claims must be disclosed explicitly. Save empty diagnostic logs
with nonempty command/result context rather than inventing output.

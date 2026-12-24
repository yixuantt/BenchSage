# Executable runtime handoff

Use this checklist when a task needs a participant process, tools or a generated
bundle. It supplements the [package contract](../../contracts/task_package.md).

## Freeze two interfaces

Write a runnable participant invocation and a separate grader invocation. For
each, declare argv, cwd, environment, stdin/files, stdout framing, stderr,
termination, deadlines, exit interpretation and artifact locations. A gate
label such as `gold` or `nop` needs an adapter that resolves it to that concrete
invocation; it is not an executable command on its own. Export how observations,
tool calls/results, finish and state reach the grader. Keep public and private
fields explicit. If an upstream transport already exists, implement its adapter
rather than translating it into a different task interface by accident.

Gold, nop and wrong policies use this same production path, permissions and
budgets. Empty EOF/no submission is the empty nop. An explicit refusal/abstention
is an action and can earn credit when the task requires refusing a denied write.
Do not synthesize nop's reward without running the healthy grader. Bind shell
wrappers to the declared participant run and grader outputs, not just a final
action file or an always-successful marker.

The tool-use [offline protocol recipe](../../domains/tool-use/builder/references/offline-protocol-runtime.md)
provides an executable JSONL transport and confirmation example for that family.
Its unit tests verify mechanics; task predicates and isolation still need
integration evidence.

## Close the portable bundle

Ship the frozen plan/design, generator, fixtures, schemas, resources and local
provenance files inside a named bundle root. A task may refer to a sibling
design only when that sibling ships in this bundle. Use relative paths; resolve
them from the documented root, never the author's cwd or temporary source tree.
Record local artifacts as described in the package contract. An attribution URL
is not evidence that its contents were downloaded or that a package is portable.

From the library root:

```bash
python3 contracts/validate_plan.py /bundle/plan.json
python3 contracts/validate_task_package.py /bundle/tasks/task-001 --bundle-root /bundle
```

Without `--bundle-root`, local provenance is confined to the task directory.
This option permits provenance siblings, not public/runtime paths escaping the
task directory. The plan checker implements the bundled schema's keywords and
semantic routing checks; it is not a general JSON Schema implementation.

Copy the bundle to a clean location and run one documented reproduction command.
Do not rely on symlinks into an author's checkout. Save commands, raw failures,
state and result files outside the package. Retain diagnostic test artifacts
when they are evidence; auto-deleted temporary directories cannot substantiate
a report. Freeze a version/hash before testing a repair and retain the original.

## Attribute failures before interpreting control roles

| Observation | Episode ownership | Verification consequence |
|---|---|---|
| Candidate exits nonzero, trusted executor/grader healthy | Candidate failure under frozen scoring policy | Preserve exit and grader evidence; a broken gold reference fails admission |
| Malformed candidate payload | Invalid submission | Zero only under the declared policy; malformed data does not prove a semantic boundary |
| Launcher cannot start, tool executor faults, grader/parser crashes | Harness error | Null/no fabricated reward; record phase, exception/exit and unexecuted stages |
| Participant/action deadline | Timeout under frozen policy | Preserve deadline, attempted actions and the policy's reward/null decision |
| Correctly executed wrong policy gets its expected non-full score | Candidate objective/process failure | Passed boundary check, provided its intended semantic error actually ran |

Keep participant status, error owner, grader status, task reward and control gate
diagnosis in separate fields. A candidate crash can be a scored failure while the
same executable supplied as a reference is a broken reference. A crashed wrong
control cannot prove its planned wrong-case predicate even when its numeric zero
matches. Healthy grading distinguishes these from infrastructure faults; process
exit alone cannot establish ownership.

## Runtime proof remains necessary

Record build, reset, replay and protected-channel probes separately from control
scores. A host diagnostic with all controls passing can still expose private
fixtures to a same-UID child. A different cwd, Python isolated mode or omission
of protected fields from JSON does not enforce filesystem isolation. Quarantine
until the actual execution boundary denies protected reads and satisfies the
declared resource/network policy. Unavailable backends remain `not_run`.

## Diagnose readiness without inflating it

Check required tools under actual role permissions before choosing the backend,
then test its mounts, setup and boundary; host version probes are only inventory.
Preserve empty stderr/diff artifacts with command, exit and result context. Report
runtime integration, independent oracle review and grading calibration separately.
Execute risk-based valid alternatives to detect false negatives; fixture aggregation
and passing controls do not establish calibrated semantic judgment or difficulty.

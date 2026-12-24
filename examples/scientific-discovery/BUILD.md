# Build and verification notes

This release packages the 20-task Scientific Discovery benchmark (`120` control cases across `C01`..`C10`, `E01`, `E02`, `E04`, `E05`, `E07`, `E08`, and `A05`, `A08`, `A10`, `A11`). Eligibility is defined by [roster.json](roster.json) and [registry.json](registry.json).

## Artifacts and use

[README.md](README.md) gives setup and quick-start commands. [SPEC.md](SPEC.md) defines the interface protocol and task-level statistical checks. `design/` preserves the accepted plan, review, source pins, and dependency records. `data/` contains original source CSV tables, dictionaries, attribution records, and full CC0 and CC BY 4.0 license texts. `environment/` provides cross-platform Python 3.11+ package pins (`requirements.txt`, `requirements.lock`, and `setup.sh`). Execution requires no network access, credentials, external judge, or container service.

Each task directory under `tasks/` contains `task.toml`, `instruction.md`, `environment/public/`, `solution/`, `boundary/`, `tests/`, `oracle.json`, and `provenance.json`. Private reference graphs, hidden test outcomes, source-row mappings, and grading modules stay in the evaluator bundle. Give evaluated agents only an exported public workspace created by `python3 -m discoverybench export`. References and alternatives execute the same public operations as candidate submissions. No submitted Python, shell, formula, plugin, serialized model, or callback is executed.

From this directory, with Python 3.11+:

```sh
sh environment/setup.sh /tmp/disc-venv
PYTHON=/tmp/disc-venv/bin/python
"$PYTHON" -m discoverybench export E02 --output /tmp/public-e02
"$PYTHON" -m discoverybench run E02 --analysis tasks/ecology/E02/solution/reference.json --output /tmp/demo-run
"$PYTHON" -m discoverybench grade E02 --run /tmp/demo-run --output /tmp/demo-grade
"$PYTHON" -m discoverybench validate-all --output /tmp/control-suite
"$PYTHON" contracts/validate_task_package.py tasks/ecology/E02 --bundle-root .
"$PYTHON" -m discoverybench.manifest
```

Run an agent's JSONL session from its exported workspace using the same Python environment:
`python3 -m discoverybench session E02 --transcript /tmp/transcript-e02`.
The selected analysis graph is saved separately as `analysis.json`. Handles are session-scoped and `{"reset":true}` invalidates prior handles. `summarize` aggregates one candidate `result.json` per task rather than repeated control-suite outputs. Missing episodes count zero; harness faults retain null reward and are reported separately. Malformed attempts count as candidate failures with zero reward. Task shell wrappers are available at `solution/solve.sh` and `tests/test.sh`.

## Runtime mechanics and boundaries

The runtime is a fixed numerical engine accepting typed JSON operations. Public exports omit private evaluator files and reject symbolic links in source paths. Workers launch Python in isolated mode (`-I`) and import the bundle root explicitly so user-site or `PYTHONPATH` startup hooks cannot inject code. Run, grade, validation, and summary entrypoints verify operator ownership and reject world- or group-writable directories and exported public workspaces.

Every task ships with six standard control checks executed by `validate-all`: `reference` (`1.0`), `alternative` (`1.0`), `nop` (`0.0`), two executing negative `boundary/` graphs (`0.0`), and `reference_repeat` (`1.0`, checking exact evidence SHA-256 determinism).

## Independent oracle pathways

The private grader recomputes numerical quantities through separate code paths: SciPy least squares and direct sandwich covariance alongside `statsmodels`, independent B-spline bases without `patsy`, Huber IRLS, draw-count bootstrap resampling, likelihood/gradient/Hessian propensity checks, paired held-out losses, confusion and calibration tables, raw source-table reconstruction, and clock-index temporal checks. Joint-functional audits reconstruct a shared contrast covariance and accept equivalent model specifications without matching hardcoded node IDs.

## Methodological scope and limitations

All tasks use real observations from four public collections (Palmer Penguins, UCI Abalone, UCI Wine Quality, and UCI Beijing PM2.5). Because tasks within a collection share underlying tables, results should be summarized by discipline and source group as well as overall mean. Weekly clusters assume sufficient independence across calendar blocks; `A08` reports a null simulation interval; `A10` evaluates an explicit `[0, 1000]` missing-value identification bound; and `C09` models absolute prediction error rather than intrinsic rater variance.

`MANIFEST.sha256` inventories every tracked file in this bundle (excluding itself) and can be verified with `python3 -m discoverybench.manifest` or `python3 -m unittest discover -s tests -v`.

# Worked design: reproduce a Python environment

**Authored synthetic example.** Request: “Benchmark agents that can make a pinned Python library installable and pass its small test suite on a clean Linux image, even when its README omits one dependency.” This tests dependency/environment recovery. It does not test issue repair or general deployment.

## Unit, inputs, and protocol

One task is repository `example/slugparse` at a fixed commit; input includes source tree, README, `pyproject.toml`, Python 3.12 runtime and shell. Initial state has no network and empty pip cache. A read-only, hash-pinned `wheelhouse/` contains the omitted dependency and all required build/test wheels; it is an explicit visible task input, separate from the empty cache. Setup installs only from this directory with offline package-manager settings. Agent may edit `requirements.txt` and `bootstrap.sh`, run up to 20 shell commands for 12 minutes, and see command outputs up to 8,000 characters each. Source code edits are prohibited. Each attempt starts from a fresh tree/container. Terminal success requires dependencies import, `python -m pytest -q` passes, and a declared entrypoint smoke check produces expected JSON. An evaluator-only test checks a Unicode edge case not mentioned in README.

## Record and gates

```json
{"task_id":"slugparse-env-01","repository":"example/slugparse","revision":"<immutable-commit>","runtime":"python:3.12@sha256:<digest>","network":"disabled","cache":"empty","dependency_source":"read-only wheelhouse with pinned hashes","editable":["requirements.txt","bootstrap.sh"],"command_limit":20,"timeout_seconds":720,"probe":"private://slugparse-env-v1","split_group":"example/slugparse"}
```

The probe sequence is: verify interpreter exact version; run bootstrap; import required modules; install project editable; run existing suite; run private Unicode behavior test. Success requires all steps. Record exit status, elapsed time, stdout/stderr digest, files changed and dependency inventory. Baseline recipe includes the omitted pinned dependency and must pass on 3 clean resets; a deliberately incomplete recipe must fail at import. If baseline is flaky or base source is broken, reject/quarantine the item before evaluation.

Use repository-disjoint train/dev/test folds. Vary omitted dependency class and docs completeness, but keep generated variants from a common template in the same fold. Compare pre-authored setup script, one fixed agent, and a no-op script under equal limits. Primary metric is all-gates success / eligible repositories. Show per-gate completion, timeout, command count, changed-file violations, and median setup time among successes. Never count unavailable network as agent error because this example disables it.

Handoff includes the source archive/license record, immutable revision, base-image digest, dependency cache policy, visible README, edit boundary, command limits, private test package, baseline recipes and reset script. Placeholder digest must be resolved before running.


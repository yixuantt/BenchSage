# Repository environment source map: EnvBench, Repo2Run, installation tasks

Command and resource details for repository environment benchmarks:

## EnvBench `2503.14443`

[JetBrains-Research/EnvBench](https://github.com/JetBrains-Research/EnvBench) uses a Python workspace (`uv venv --python 3.12; uv sync`, Python >=3.10 project requirement), with data_collection, environment utilities, inference and evaluation. Inference/evaluation require Docker; environment variables include `HF_TOKEN` and `OPENAI_API_KEY`. Python/JVM images are named `ghcr.io/jetbrains-research/envbench-python` and `ghcr.io/jetbrains-research/envbench-jvm` and are reported to include language tooling (Python image: pyenv, conda, Poetry, uv, pipenv, pyright; JVM image: SDKMAN Java, Maven, Gradle, Android SDK/NDK).

Documented entrypoints include `uv run envbench -cn <conf> [overrides]`, `python inference/main.py --config-name <run_inference_*.yaml>`, and `python evaluation/main.py`. The inference input is `{repository, revision}` from an HF/local source; output is per-task trajectory JSONL, including agent/tool updates and (except Installamatic) a final `commands_history`. `env_setup_utils.process_trajectories_to_scripts` emits `{repository, revision, script}` from successful commands, commenting failures; Installamatic uses `shell_script` fallback. Evaluation receives a script or baseline and runs a build script in Docker, exporting per-repo JSON and aggregate `results.jsonl`.

Known repository caveats and failure modes:

- Repository collection clones the default branch without revision pinning and emits archives under a layout that differs from the HF fallback path expected by `RepoDownloader` (`repos/final/<language>/<repo__>.tar.gz`). Check actual archive topology before evaluation.
- Truncated trajectories can yield empty scripts; extraction does not syntax-check or replay them. Always replay a packaged script from a fresh source state.
- `remove_bad_commands` strips build/test commands from submissions; `do_dry_run` is present in config but reported as unused. The README's `run_inference.py` is stale; the active entrypoint is `inference/main.py`.
- Evaluation success checks `exit_code == 0 and issues_count == 0`, but malformed/missing result JSON can leave an initialized zero issue count; a new implementation should fail closed on missing result artifacts.
- Config defaults differ between standalone and pipeline evaluation (`use_scripts`, language and source path); freeze the effective config and hash it.
- Dataset and archive terms are not stated in the repository separately from the MIT code license. Review before redistribution.

## Repo2Run `2502.13681` and Repository Installation Tasks `2412.06294`

[bytedance/Repo2Run](https://github.com/bytedance/Repo2Run) structures the workflow as Dockerfile/environment synthesis with a configuration agent and `runtest`/`poetryruntest` validation. The installation-task source combines repository mining, exemplar Dockerfiles, relevant-document labels and heuristic scoring with documentation-based iterative repair on a VM. Neither source should be substituted for the EnvBench trajectory-script task without changing the research design. Verify repository availability and dataset/license terms on a pinned release before reuse.


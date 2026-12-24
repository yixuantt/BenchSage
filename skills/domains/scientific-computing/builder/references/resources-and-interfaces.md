# Resource and interface map

Read this before acquiring upstream datasets or adapting repository commands. Pin an exact commit revision and verify dataset and competition terms before running any external preparation pipeline.

## Protected experiments

### MLE-bench — source 2410.07095

Repository: https://github.com/openai/mle-bench

The upstream README documents Kaggle-backed preparation with `mlebench prepare -c <competition-id>` for a single task or `mlebench prepare --lite` for the reduced split (requiring Kaggle API credentials and accepted competition rules; full preparation can take roughly two days). Grading commands are `mlebench grade-sample <submission.csv> <competition_id>` and batch `mlebench grade --submission <submissions.jsonl> --output-dir <dir>`, where JSONL rows pair `competition_id` with `submission_path`. Preserve the exact MLE-bench release version when comparing scores across v1 and v2 task revisions.

Task directories live under `mlebench/competitions/<id>/` with `config.yaml`, `description.md`, optional `prepare.py` and `grade.py`, `checksums.yaml`, `leaderboard.csv`, and `prepared/public` + `prepared/private` splits. The preparer signature is `prepare(raw: Path, public: Path, private: Path)` and the scorer signature is `grade(submission, answers) -> float`, bound in `config.yaml` as `module:function`. Leaderboard CSVs are tracked with Git-LFS, so checksum mismatches or unpulled LFS pointers must block grading. Data rights are governed by individual Kaggle competition terms rather than the repository's code license.

If an external competition dataset becomes unavailable, check the official competition host and archived sample-submission schema rather than fetching from an unvetted mirror, and recompute baseline and checksum fixtures before admitting the task.

### FML-bench — sources 2510.10472 and 2605.17373

Repository: https://github.com/qrzou/FML-bench

The repository distinguishes `2510.10472` (legacy branch) from `2605.17373` (current `main`); do not mix their task configurations or baseline numbers. On current `main`, setup runs `python setup.py --task Causality_causalml`, activates the `fmlbench` conda environment, and invokes `python run_agent_benchmark.py --agent-config ... --task-config ... --model ... --provider ... --output-dir ...`.

On the legacy `2510.10472` branch, tasks live under `ml_tasks/<TaskName>/` with `config.json`, `prompt.json`, `baseline_results`, `target_files`, and validation/test commands; `setup.py` creates per-task conda environments and clones repositories, without enforcing `pinned_commit` against the checked-out SHA. Verify branch, commit SHA, path layout, metric direction, and private test isolation before adapting legacy tasks.

## Reproduction and replication

### PaperBench — source 2504.01848

Repository: https://github.com/openai/preparedness

Tasks live under `project/paperbench/data/papers/<paper_id>/` with `config.yaml`, `paper.pdf`, `paper.md`, optional addenda, assets, `rubric.json`, and `blacklist.txt`. Hydrate Git-LFS assets explicitly before running:

    git lfs fetch --include 'project/paperbench/data/**' --exclude ''
    git lfs checkout project/paperbench/data

From `project/paperbench`, `uv sync` installs the locked Python environment; local execution requires Docker (plus NVIDIA Container Toolkit for GPU tasks), and a debug split with a dummy solver/judge provides a lightweight smoke check.

`rubric.json` is a nested `TaskNode` tree (`id`, `requirements`, `weight`, `sub_tasks`, and category metadata) where leaves carry categories and internal nodes aggregate child scores by weighted mean. Keep judge-only addenda separate from agent-facing addenda, and review paper and third-party dataset rights independently of the MIT code license.

### ReplicatorBench — source 2602.11354

Repository: https://github.com/CenterForOpenScience/llm-benchmarking

Requires Python 3.9+, Docker, `requirements-dev.txt`, and `Makefile` targets run from `replicatorbench/`:

    cd replicatorbench
    make pipeline-easy STUDY=./data/original/<id> MODEL=<model>
    make evaluate-pipeline-easy STUDY=./data/original/<id> EVAL_MODEL=<model>

Task directories pair the paper, post-registration/reference materials, replication data, and ground-truth files. Watch for an upstream environment-variable mismatch (`OPENAI_API_KEY` in the README vs `API_KEY` in code), CWD-sensitive relative paths, gitignored task data directories, and interactive execution-approval prompts that can stall unattended batch runs.

## Data analysis and discovery

### InfiAgent-DABench — source 2401.05507

Repository: https://github.com/InfiAgent/InfiAgent

Coupled task formats:

- questions JSONL rows: `id`, `question`, `concepts`, `constraints`, `format`, `file_name`, `level`;
- labels JSONL rows: matching `id` and `common_answers` as `[answer_name, gold]` pairs;
- CSV resources: referenced table files.

The response parser extracts `@name[value]`, comparing strings exactly and numeric values within `1e-6` absolute tolerance. Upstream scripts (`pipeline/activities/eval.py` for generation and `examples/DA-Agent/eval_closed_form.py` for grading) have an outer JSON-array vs JSONL mismatch, CWD-relative path assumptions, legacy `openai==0.27.7` pins, and silent skipping of unmatched answers; enforce strict schema, key-set, and denominator checks in new packages.

### Other answer interfaces

- DSBench (2409.07703): separate analysis and modeling tasks; judge scoring for analysis and task metric/oracle normalization for modeling.
- DataSciBench (2502.13897): `metric.yaml` task functions plus `gt/` files; a BCB workflow extracts a callable from the candidate plan.
- DA-Code (2410.07331): task/eval JSONL plus source/gold directories.
- DS-Lighting (2608.28590): normalized task directories with `config.yaml`, `description.md`, `prepare.py`, `grade.py`, `raw/`, and `prepared/public` + `prepared/private`.
- DCA-Bench (2406.07275): mined issue records, pre-fix files, graduated hints, and contextual evidence rubrics (check rubric weights directly, as one upstream rubric sums to 1.05).

## Interactive and formal environments

### DISCOVERYWORLD — source 2406.06769

Repository: https://github.com/allenai/discoveryworld

Scorecards separate task completion, normalized procedural progress, and critical discovery questions across a Python/Pygame environment, and agent actions require an explicit `tick()` call after `performAgentAction()`; do not wrap `performAgentAction()` as a Gym step that omits `tick()`.

### OSWorld-Science — source 2609.39903

Repository: https://github.com/DiscoAILab/OSWorld-Science

Uses per-task JSON records, `configs/snapshots.yaml`, `scripts/vm_prep`, and `osci vm reset/check/stage/run` over external dataset and VM snapshot images. Inspect CLI `--help` and host VM prerequisites at a pinned commit before downloading large guest images.

### FormalPhysics / FormalScience — source 2604.23002

Repository: https://github.com/jmeadows17/formal-science

Implements a human-in-the-loop formalization pipeline (batch QA, Lean 4.24.0-rc1 / Mathlib generation and compilation, theorem-boundary postprocessing, and flattened dataset export), distinguishing original `FormalPhysics` from `FormalPhysics_v2`. Keep dataset versions separate, and pair Lean compilation checks with statement-faithfulness review.

## Recovery if a resource is unavailable

1. Check the benchmark's official organization release page and primary dataset host, recording the URL and retrieval date.
2. Verify license, version, schema, split boundaries, label privacy, and metric semantics; reject substitutes that alter the capability claim.
3. Validate a minimal permitted sample first (raw record, SHA-256 digest, encoding, units, and relative paths).
4. Recompute baseline and oracle outputs independently, retaining original and normalized artifacts with transform version tags.
5. When an external asset cannot be redistributed, supply an explicit synthetic fixture for offline contract verification and document the external data dependency.

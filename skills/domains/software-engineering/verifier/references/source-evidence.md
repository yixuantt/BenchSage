# Verifier source evidence

This software-engineering reference summarizes verification workflows across representative benchmarks in the domain.

## Representative benchmark workflows

| Source | Verification and grading workflows |
|---|---|
| 2311.09835 | Post-process and package the ML-Bench dataset (repo crawl + BM25 retrieval augmentation); Runtime environment initialization (Docker + per-repo conda envs + asset download); Model response generation for ML-LLM-Bench tasks 1-4 (API and fine-tuned models); Submission grading and pass@k scoring (execution oracle) |
| 2408.14354 | Task-instance mining and construction (collect → commits_scraper → parse_mvn → convert_fail_to_pass); Docker environment initialization and instance-image build; Prediction evaluation, log parsing and oracle grading |
| 2502.13681 | Per-repository environment construction task (main.py + Configuration agent); Batch / multi-repo construction driver (multi_main.py); Oracle validation: runtest / poetryruntest; Code patching and Dockerfile export (SEARCH/REPLACE edits + integrate_dockerfile) |
| 2503.14443 | Repository mining and archival (data_collection); Agent-based environment setup inference and Docker initialization (inference); Trajectory-to-bootstrap-script packaging (env_setup_utils.process_trajectories_to_scripts); Submission evaluation and build-based grading (evaluation) |
| 2506.04894 | Task record definition and Hugging Face dataset loading; LLM solution generation and Refine@K evaluation; Local compile/run judge and verdict oracle (traditional + special judge) |
| 2507.00699 | Environment provisioning and language toolchain validation; Single-level submission grading (rule-based + LLM-based + dimension scores); Compilation and AST syntax validation; Functional evaluation with LLM-as-judge (and optional testcase augmentation) |
| 2605.25246 | FrontierOR task construction (frontieror_task_builder skill + paper_reproduce authoring pipeline): turn a submitter artifact (PDF, description, formulation, or both) into a complete canonical benchmark task with schemas, instances, reference solver, checker and reference solutions; Test-time self-evolution evaluation (run_eval_modes.py + scoring/): evolve a candidate solver with OpenEvolve/EoH/CORAL from the one-shot code, gated on tiny, then score dev and held-out test instances with staged QTE; Trusted agent evaluation and official submission grading (trusted_eval_infra): fail-closed, Docker-isolated evaluation of untrusted agents or immutable code-only submissions with hidden final instances and trusted host-clock scoring; Reference (oracle) generation and benchmark metric computation (paper_reproduce/run_program_solutions.py + scripts/compute_benchmark_main_metrics.py): run Gurobi on every canonical instance, maintain the consolidated reference table, and compute Full/Hard split metrics from model result CSVs. |
| 2606.30573 | Deepswe hidden-test verification and oracle validation (test.sh base/new); Refactoring (rf_task) grading: master-validator test comparison plus LLM rubric scoring; SWE-Bench Pro grading: fail_to_pass / pass_to_pass test execution and oracle validation |
| 2608.15931 | Task-definition schema and public release layout (Spider-PLSQL, Spider2-ST-dev, Spider2-MT-dev, MBPP-PLSQL); Schema preparation and benchmark state initialization from schema/ DDL/DML artifacts; Execution-based grading and oracle validation against reference behavior |
| 2609.04167 | Docker environment build and gold validation from released contexts (07/12 + shared_utils.docker_validation); Prediction grading and oracle self-test (eval_swe_if.py + decode_patch.js); Release packaging and structural verification (prepare_release_dataset.py / sanitize_release_paths.py / check_release.py) |

## Adaptation notes

Check source-specific thresholds, counts, CLI flags, cache behavior, and metric formulas against a pinned upstream commit before reuse. See the [domain source map](../../designer/references/source-provenance.md) for the full benchmark inventory, specialized variants, and upstream implementation gaps.

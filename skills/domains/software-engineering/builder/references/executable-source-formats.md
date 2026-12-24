# Executable benchmark source formats and adaptation notes

Source schemas and adaptation caveats for ML-Bench `2311.09835`, ICPC-Eval `2506.04894`, and PLSQLBench `2608.15931`. Pin an exact upstream release before adopting a contract.

## ML-Bench: repository instruction tasks

Source rows include `github_id`, `github`, `repo_id`, `id`, `path`, `arguments`, `instruction`, `oracle`, `type`, `output`, and `prefix_code`. Post-processing adds `readme_content` and `bm25_result`. The repository dump is concatenated file blocks with README-like files first; the BM25 retrieval uses whitespace tokenization over sliding 10-sentence windows, stride 1, max 1000 sentences, one best window. The evaluation entrypoint is `python utils/exec.py --input_path <model_outputs.jsonl> --dataset_path cache/ml-bench-merged --split full`; code snippets are executed in a repo-specific environment, and `output` is expected as five snippets. In agent mode, operational setup and output-file creation become part of success.

Adaptation hazards:

- Dataset conventions drift: some components use `instruction`/`oracle`/`readme`; fine-tuning uses `instructions`/`extend_instructions`/`oracle_segment`; retrieval fields appear only after post-processing.
- Repo lookup relies on exact URL keys. `crawl_repos.py` defines `checkout_commit()` but does not call it, so passing a commit argument does not prove the dump matches that revision.
- The cache and merged dataset are absent from the repository; no sample row is vendored. `requirements.txt` is empty despite real dependencies in the pipeline. The Docker image is untagged and assets may require HF login and lengthy downloads.
- Several acceptance conditions are file/command checks; if adapting, independently validate semantic outputs rather than copying an existence-only check.

## ICPC-Eval: compile/run and special judge

The benchmark uses Hugging Face dataset `RUC-AIBOX/ICPC-Eval`, config `default`, split `test`, with fields including `id`, `title`, `type`, `time_limit_ms`, `memory_limit_mb`, `description`, `input`, `output`, `examples`, `test_cases`, `tags`, and optional `spj_code`. Actual loader keys are `id` and `qoj_url`; a commented example uses `problem_id` and `url`, so the loader is the operative contract. `traditional` rows compare normalized output lines; `spj` rows compile a C++ checker and invoke it with input, expected output and candidate output paths. Reported compile flags include `-std=c++23 -O2 -pipe -static -s`; runtime controls include per-case timeout and POSIX address-space limits plus a memory polling process. Those choices are platform-dependent and require independent validation.

The repository ships evaluation scripts without a task mining or curation pipeline. `eval_local.py` loads an HF or local dataset; task construction and rights therefore must be sourced separately. One scoring caveat: the reported success rate divides accepted by completed rows rather than the entire intended dataset, so resumed or partial runs need explicit completion counts. `--auto_choose` resumes only completed IDs. The repository also includes a self-test for traditional A+B and one SPJ fixture.

## PLSQLBench `2608.15931`: database state plus executable program tests

[oracle-samples/plsqlbench](https://github.com/oracle-samples/plsqlbench) is a data-only release with `datasets/spider/spider1.jsonl` (970 rows), `datasets/spider2_st/spider2_st.jsonl` (407), `datasets/spider2_mt/spider2_mt.jsonl` (750 turn rows representing 208 conversations), and `datasets/mbpp/mbpp_plsql.jsonl` (806). Important contracts:

- Spider rows link `db_id`, table list, question, `reference_answer`; Spider-PLSQL also has `gold_sql_query` but no `tests` field.
- Spider2 single-turn rows add `tests` scripts; multi-turn rows additionally have `conversation_id`, `turn_index`, `turn_count`, and score as one ordered conversation, not 750 independent tasks.
- MBPP-PLSQL rows carry a task/function prompt, PL/SQL tests, original Python prompt/test/solution and `type_ddl_info` for Oracle types.
- Six DDL/DML artifacts initialize filtered Oracle schemas; DDL is applied before DML. The repository supplies no schema loader, connection configuration, credentials or grading runner. Dataset `db_id` casing may differ from uppercase schema owners; Spider DML is subsampled.

This is a meaningful minority route because correctness depends on both compiling submitted PL/SQL and executing it against an initialized database with `DBMS_OUTPUT` or test assertions. For a new benchmark, write a database adapter and a fresh schema reset; run each case in a transaction or disposable schema, capture DBMS_OUTPUT, and preserve cross-turn database objects for one conversation only. PLSQLBench does not ship a grading runner, so consumers must implement their own database adapter and evaluator. The release's data counts and JSON syntax checks do not validate semantic task quality, and test-only partitions are not all released.

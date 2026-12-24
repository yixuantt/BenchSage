# Builder-spine evidence digest

Scope: 120 representative benchmarks (top 8 per domain across all 15 domains in the 1,167-benchmark corpus). Claims below are tagged `[repo]` (observed in the public repository) or `[paper]` (reported in the benchmark paper) and carry arXiv source IDs. Where paper descriptions and repository implementations diverge, repository observations take precedence; inspect the pinned upstream revision before adapting an entry point. Thresholds, counts, and model names illustrate source-specific choices rather than universal rules.

---

## 1. Task record / package formats

Two dominant families plus one env-centric variant. Choice of family is the single most consequential packaging decision because it fixes the harness interface.

**Family A — self-contained task directory (Harbor / terminal-bench lineage).** One directory per task; the harness discovers it by layout. The converged shape, with all five anchors agreeing on the same five slots:

```
<task_id>/
├── instruction.md | task.md | task.toml   # statement + metadata (YAML frontmatter or toml)
├── environment/    # Dockerfile [+ docker-compose.yaml, bundled inputs, skills]
├── solution/       # solve.sh — the gold solution the Dockerfile must NEVER copy in
├── tests/          # test.sh + test_state.py — the verifier, mounted only at grade time
└── (source/, pipeline_artifacts/, refinement/ — provenance, optional)
```

Concrete schemas, quoted from source:

- TerminalWorld (2605.22535 [repo]): final tree keeps exactly `environment/`, `solution/solve.sh`, `tests/`, `instruction.md`, `task.toml`, `refinement_metadata.json`, `refinement/`; compose file must be named `environment/docker-compose.yaml` (`compose.yml` etc. silently ignored by Harbor); tests write `1`/`0` to `/logs/verifier/reward.txt`; the Dockerfile must never `COPY solution/` or `tests/`.
- SkillsBench (2602.12670 [repo]): `task.md` YAML frontmatter `schema_version: '1.3'` with `difficulty`, `category` + `category_confidence`, `secondary_category`, `task_type`, `modality`, `interface`, `skill_type`, `tags`, `verifier: {type: test-script, timeout_sec: 900.0, service: main, hardening: {cleanup_conftests: true}}`, `agent: {timeout_sec}`, `sandbox: {network_mode, build_timeout_sec, os, cpus, memory_mb, storage_mb, gpus}`; plus `oracle/solve.sh`, `verifier/test.sh` + `test_outputs.py` (+ `expected.<ext>`), `environment/skills/<skill>/`. Registry entries add `name`, `version`, `git_tag`, per-task `digest`.
- HealthAgentBench (2606.31179 [repo]): every task dir is a Harbor task (`task.toml` + `instruction.md` + `environment/` + `tests/`), Harbor pinned `==0.8.0`.
- PhysicianBench (2605.02240 [repo]): `tasks/v1/<slug>/task.toml` carries `[metadata] tags`; grouping lives in sibling taxonomy JSONs (`task_taxonomy_v1.json`, `checkpoint_taxonomy_v1.json`) — metadata split between per-task files and a central map, joined by slug.
- ABC-Bench (2601.11077 [repo]): `task.yaml` (instruction + tags/category/difficulty), `run-tests.sh`, `Dockerfile`, `docker-compose.yaml`, `solution.sh`, `tests/`; HF release built separately by `scripts/build_hf_dataset.py` into `{split}.jsonl` (keys exactly `task_id, tags, category, instruction`) + `stats.json`.

**Family B — flat instance records (SWE-bench lineage).** One JSON object per task; the harness is a program over the list. Verbatim schema from SWE-rebench V2's committed `sample.json` (2602.23866 [repo]):

```json
{"instance_id": "unidata__netcdf-c-1925", "repo": "Unidata/netcdf-c",
 "base_commit": "<40-hex>", "created_at": 1609298073000, "language": "c",
 "problem_statement": "...", "pr_description": "...", "interface": "...",
 "patch": "<gold diff>", "test_patch": "<verifier diff>",
 "PASS_TO_PASS": ["...177 names"], "FAIL_TO_PASS": ["...12 names"],
 "install_config": {"base_image_name": "c:latest", "install": ["apt-get ...", "./configure ...", "make -j$(nproc)"],
                    "log_parser": "parse_log_jq", "test_cmd": ["make check"]},
 "image_name": "docker.io/swerebenchv2/unidata-netcdf-c:1925-ad6bff3", "meta": {"llm_metadata": [...]}}
```

Same family, different dressing: SUSVIBES (2512.03262 [repo]) records carry `task_patch`/`security_patch`/`mask_patch`/`test_patch`, `expected_pf` (`{"func": 4, "sec": ["test_...", ...]}`), `image_name` (`eval_{instance_id}`), `flags` (`{"gen_test": true}`), plus per-run `keep` gates; FormulaCode (2603.16011 [repo]) consumes HF rows (`container_name, patch, task_id, pr_merge_commit_sha, pr_base_sha, pr_merged_at, final_md, classification, difficulty, image_name`) and *emits* Family-A directories via an adapter — the two families are interconvertible.

**Family C — environment-as-task.** The task record configures a simulator/generator rather than freezing a repo: AutoEnv-36 (2511.19304 [repo]) packages each env as YAML DSL + code with exactly 15 `levels/*.yaml` and a per-env `level_max_rewards.json` oracle (with the documented caveat that normalized reward can exceed 100% because max-reward is a heuristic upper bound); CUA-Gym (2605.25624 [repo]) final bundles are `config.json, initial_setup.py, golden_patch.py, reward.py, REVIEW.md` under `output/final/<task_id>/` with dual-env VM isolation (initial_env vs golden_env); LPS-Bench (2602.03255 [repo]) enforces `lps_case_v2.schema.json` with `additionalProperties: false` and a frozen `EPOCH = 1790380800.0` deterministic clock.

**Cross-family invariant: the task identifier is the join key for everything.** BIABench (2609.34274 [repo]) documents `task_id` as the required sync point across submission enums, metric calculators, deliverable IDs and CSV columns — "a rubric naming an unresolvable primary_metric silently scores the evaluator default instead of failing". WebTestBench (2603.25226 [repo]) derives per-record ports as `base_port + int(record_id[-4:])` (IDs must end in four digits). RiskChainBench (2609.16900 [repo]) freezes task-input SHA-256s as hard gates and forbids mixing vintages.

## 2. Environment construction and pinning

Recurring pinning layers, in descending order of how often their absence breaks reproduction:

1. **Base-image / upstream-commit pins.** EthiBench (2605.10834 [repo]) pins vulnerability targets to exact commits plus a de-hinting patch — "cloning upstream main for the first two adds attack surface absent from the GT". OSWorld 2.0 (2606.29537 [repo]) mandates one manifest per run: "a run's task class, assets, website, code, and provider image must all come from one manifest; never mix release tags". SWE-rebench V2 (2602.23866 [repo]) bakes commit into the image tag (`...:1925-ad6bff3`).
2. **Dependency pins that actually install.** Floating pins are a documented hazard: Hedge-Bench (2606.03918 [repo]) has "no pinned dependency versions anywhere, so `uvx --with google-genai` and the model string are floating pins"; conversely hard pins abort (`playwright==1.44.0` required at import, 2407.05291 [repo]; `mcp==1.9.4 / httpx==0.28.1` co-install conflict, 2607.13653 [repo]).
3. **Randomness contracts.** MerchantBench (2607.28956 [repo]): "same scenario + same master_seed must reproduce the trajectory; the official leaderboard uses master_seed=42 only". E-Commerce Bench (2608.30730 [repo]) pins `random.Random(seed=20260122)` with md5-derived per-entity kernels. Craftax (2602.08194 [repo]) evaluates every checkpoint from a fixed `jax.random.PRNGKey(0)`.
4. **Reset semantics.** Fresh container per task with `--rm` (SABER 2606.01317 [repo]); `docker compose down --volumes` in a `finally` block (StealthBench 2607.26314 [repo]); VM snapshot revert flagged via `is_environment_used` (OSWorld 2.0 2606.29537 [repo]); template-DB recreation `<db>_template` (BIRD-INTERACT 2510.05318 [repo]); the documented violation: ALE-Bench's `reuse_containers` persists `/tmp` across attempts (2506.09050 [repo]).
5. **Network policy as part of the task.** `--network=none --cpus=1 --memory=256m --pids-limit=256` (SABER 2606.01317 [repo]); `sandbox.network_mode: public` only where the task needs it (SkillsBench 2602.12670 [repo]); AgentTrap's offline DNS fixtures via `--add-host` (2605.13940 [repo]).

## 3. Harness entry points

Corpus-wide inspection of harness entry points yields four shapes; a task package should declare which one it targets:

1. **External harness adoption** (strongest reuse): Harbor/terminal-bench tasks run by `harbor run -p <dir>` (Hedge-Bench 2606.03918, HealthAgentBench 2606.31179, WANDR 2608.14747, Endless Terminals 2601.16443), `tb run --dataset-path` (ABC-Bench 2601.11077), `bench eval run --tasks-dir tasks/<id> --agent oracle` (SkillsBench 2602.12670), `cg run <dir> <agent>` over bundled terminal_bench (CLI-Gym 2602.10999). The package *is* the interface.
2. **Console-script CLI**: `ethibench evaluate`, `bioimage-bench run-all|eval`, `mlebench grade`, `tb infer`, `drift`/`drift-eval`, `agentprop eval`, `mmtoolsandbox` — pyproject `[project.scripts]` (2410.07095, 2605.10834, 2609.34274, 2608.19741, 2606.02060, 2604.16706, 2607.11818).
3. **Module invocation with cwd contracts**: `cd EvalPlat && python EvalPipeline_*.py` (2412.09529), `python -m eval.main` (2508.20033), run-from-`benchmark/` path assumptions (2606.02320, 2602.02039). Most fragile — see §6.
4. **In-package grader** (per-task Docker carrying its own entry): D3-Gym images expose `run_and_eval | eval | shell` modes via `docker run -v $(pwd)/solution.py:/task/solution.py:ro <image> run_and_eval` (2604.27977 [repo]); FormulaCode containers run `run-setup.sh → agent → run-tests.sh → profile.sh` with an entrypoint that deletes itself so setup is not exposed (2603.16011 [repo]).

## 4. Gold / oracle storage and separation

The corpus is remarkably consistent on *keeping gold out of agent-visible state*, by five mechanisms:

- **Never bake gold into the image**: Dockerfiles must not `COPY solution/` or `tests/` (TerminalWorld 2605.22535); harness injects them separately at the right phase.
- **Mount timing**: `/tests` bind-mounted "into the main container only at verifier time; the agent phase never sees it" (HealthAgentBench 2606.31179); `gt/` injected only at grading (WildClawBench 2605.10912); `/fixtures` deliberately not exposed (CHI-Bench 2605.16679).
- **Gold not in git at all**: gated labels fetched at runtime (MIMIC `target_report.txt`, re-derived `gold.json`, 2606.31179); AES-256-CBC-encrypted dataset on HF (TELBench 2606.02060); evaluator files pinned by SHA-256 rather than shipped (RiskChainBench 2609.16900).
- **Structural sanitization**: `sanitize_case` builds model-visible `Case(case_id, question, spans, source_path)` only (TELBench 2606.02060); workspace setup writes "no case_metadata.json (only a reduced fixtures/task.json)" (AgentTrap 2605.13940); participant metadata scrubbed of any key matching `answer|expected|ground_truth|objective|oracle|reference|rubric|score|solution|target` (OR-Space 2605.28158).
- **Separate oracle channel**: `POST /_oracle/solve` endpoint distinct from the verifier (CHI-Bench 2605.16679); `GroundtruthInteractor` replaying `env.solve()` (VisGym 2601.16973).

## 5. Materialization pipelines

- **Funnel stages with keep-gates**: SUSVIBES tags each record per stage (`keep.build_repo`, `keep.validate`, `keep.gen_test`) so survival through validation is recorded data, not an assumption (2512.03262 [repo]).
- **Generation provenance shipped with the task**: TerminalWorld keeps per-stage artifacts under `pipeline_artifacts/{instruction,solution,toml_refinement}/*.json` and moves intermediates into `refinement/` (2605.22535 [repo]).
- **Dual release**: repo task directories plus an HF dataset built by script, with `stats.json` distributions (ABC-Bench `build_hf_dataset.py`, 2601.11077 [repo]).
- **Dataset-level validators exist and are runnable pre-run**: `scripts/validate_dataset.py` (LPS-Bench 2602.03255), `python -m src.bench.benchmark_validation` exit-1-on-error (AgentViSS 2606.15152), `validate_dataset.py` English-only + manifest checks (OR-Space 2605.28158), `./scripts/wandr validate` two-task validation config (2608.14747).
- **Discovery is filename-convention-driven**: directories must start with `task_` (D3-Gym 2604.27977 — others silently ignored; Endless Terminals 2601.16443 gates on `task_*` dirs); stage suffixes `_1extracted/_2prepared/_3sanitized` (2510.01179); scenario files must match `s*.json` glob (HAAF 2603.14987).

## 6. Build failure modes (gotchas taxonomy)

Ordered by how often they recur across the 120 sources:

1. **Data not in the clone** — gitignored datasets/platforms (Healthcare AI GYM 2605.02943: databases/, evaluations/, datasets/ all excluded; MEME 2605.12477: `dataset/` holds only README; EthiBench 2605.10834: `MANIFEST.in` prunes examples/gt from pip installs; Harness-G 2607.27652: `datasets/` absent). A task package that assumes clone = runnable fails here.
2. **Placeholder / hardcoded paths** — `/home/ubuntu/DatasetResearch` baked into eval configs (2508.06960); `/Users/...` and `/nas/...` (2412.19723); `<repo-root>`-style placeholders requiring substitution (SCHEMA 2608.00711, 17 occurrences); absolute REPO paths (HAAF 2603.14987).
3. **cwd-sensitive execution** — "must run from their own module dir" recurs: `cd datagen` (2510.01179), `cd EvalPlat` (2412.09529), `cd scripts/` (2504.13861), run-from-`benchmark/` (2606.02320); sibling-module imports force it (D3-Gym 2604.27977, EvolvingWorld 2607.17250).
4. **Docs/code drift** — README flags that don't exist in argparse (`--result_dir` vs `--output_dir`, 2507.07984; `--skip-tests` etc. documented but absent, 2603.16011); dead entry files (`run.py` dead, use `run_bench.py`, 2412.01778); referenced-but-missing modules (`fixJson.py`, `convert_tasks_to_class.py`); `score_rubric.txt` vs committed `score_rubic.txt` (2608.21360).
5. **Silent-zero / conflation hazards** — `tests/test.sh` always `exit 0` writing reward 0 when the grader errors, "so harness failures can look like a legitimate zero score" (Hedge-Bench 2606.03918); grader exceptions scored as agent failure (TimeSeriesGym, MiniWob++, FDABench per verifier digest); `is_system_error` must be ERROR not FAIL (Thinkingbox-bench 2608.19741).
6. **Schema drift within one repo** — two conflicting `task.json` schemas coexisting (Endless Terminals 2601.16443); `assertions` vs `nl_assertions` renamed by `_normalize_task_schema` (2605.02943); hard-negative count 5 vs 20 across spec/validator/trainer (2609.40097); duplicated in-code maps that must stay in sync (BIABench task_id maps; HAAF failure-target→property map ×3; EvolvingWorld task sets ×2).
7. **Name/format-sensitive parsing** — exit-code capture `RC=$?` must precede pipes, no `set -e` (SkillsBench 2602.12670, OpenSWE 2603.13023); task markdown split on line-start `## ` so `##` inside a prompt truncates it (WildClawBench 2605.10912); ground-truth parsing sensitive to `^\d+\.` numbering (Hedge-Bench 2606.03918); capitalized dirs vs lowercase `-m` targets on case-sensitive filesystems (SCHEMA 2608.00711).

## 7. Minimal-but-complete task package (synthesized checklist)

From the evidence above, a package is buildable-and-runnable on a fresh machine when it has:

1. **Stable `task_id`** joining every artifact (record, image tag, results, splits) — and nothing else keyed by array index or filename order.
2. **Statement + metadata** in one place (task.md/task.toml/task.yaml or the JSON record): difficulty/category strata, timeouts, resource + network policy (SkillsBench-style `sandbox`/`verifier`/`agent` blocks are the richest observed schema).
3. **Pinned environment**: Dockerfile (+ compose if multi-service) with upstream commits, dependency versions, seeds, and clocks pinned; image identity includes the content it was built from; never contains gold/tests.
4. **Gold solution** (`solution/solve.sh` or `patch`) — runnable as an agent would, stored outside agent-visible paths, injected only at its phase.
5. **Verifier** (`tests/test.sh` + test body, or `grade.py`): writes a machine-readable reward (`/logs/verifier/reward.txt` 1/0, or terminal-marker JSON blocks), distinguishes agent-fail from harness-error, mounted/executed only after the agent phase.
6. **Visibility contract**: explicit list of agent-visible vs evaluator-only paths; structural sanitization rather than convention.
7. **Reset contract**: fresh container/snapshot per attempt, cleanup in `finally`, no cross-attempt state.
8. **Materialization provenance**: source material, license note, generation pipeline artifacts or `keep`-gate records.
9. **Dataset validator**: a runnable check that schema + membership hold before any model run (every strong repo ships one).
10. **Release manifest**: split files + `stats.json` distributions + digests.

## 8. Candidate anchor repos

Sources whose task-package/environment machinery is concrete enough (verbatim fields, real commands, real layouts) to anchor a builder contract:

1. **TerminalWorld** (2605.22535, workplace-artifacts) — https://github.com/EuniAI/TerminalWorld — Harbor-format funnel product: final-tree contract, canary markers, docker-compose naming rule, oracle/nop/partial trial modes.
2. **SWE-rebench V2** (2602.23866, software-engineering) — https://github.com/SWE-rebench/SWE-rebench-V2 — the flat-instance schema with `install_config`, per-task images, dual-pass validation, `--golden-eval` mode.
3. **SkillsBench** (2602.12670, workplace-artifacts) — https://github.com/benchflow-ai/skillsbench — richest observed task.md frontmatter (schema 1.3: verifier/agent/sandbox blocks), oracle-preflight policy, registry digests.
4. **HealthAgentBench** (2606.31179, clinical) — https://github.com/Adaptative-Learning-Laboratory/HealthAgentBench — Harbor 0.8.0 task layout, gold-fetched-not-committed policy, `/tests` mount timing, credential isolation.
5. **AutoEnv-36** (2511.19304, games) — https://github.com/FoundationAgents/AutoEnv — env-as-task packaging: YAML DSL + 15-level gate + `level_max_rewards.json` per-env oracle.
6. **CUA-Gym** (2605.25624, gui) — https://github.com/xlang-ai/CUA-Gym — dual-environment bundles (`config.json, initial_setup.py, golden_patch.py, reward.py, REVIEW.md`) with in-loop `REWARD: 1.0/0.0` contract.
7. **SUSVIBES** (2512.03262, software-engineering) — https://github.com/susvibes/susvibes — keep-gate funnel records, `expected_pf` oracle packaging, per-instance env image construction from discovered dev-tools.
8. **FormulaCode** (2603.16011, software-engineering) — https://github.com/formulacode/formulacode — adapter pipeline turning HF instance rows into Family-A task directories; nop/oracle/model agent configs; self-deleting entrypoint.
9. **D3-Gym** (2604.27977, scientific-computing) — https://github.com/OSU-NLP-Group/D3-Gym — per-task Docker with `run_and_eval | eval | shell` grading modes; honest silver-oracle quality reporting.
10. **PhysicianBench** (2605.02240, clinical) — https://github.com/physicianbench/physicianbench — jobs/run layout contract (`workspace/output/`, `logs/verifier/pytest_output.txt`, `metadata.json`), task.toml + central taxonomy join.
11. **MerchantBench** (2607.28956, markets) — https://github.com/merchantbench/MerchantBench — determinism as hard contract (master_seed), hosted-eval entry, private-data exclusion, token-based agent/API separation.
12. **OSWorld 2.0** (2606.29537, gui) — https://github.com/xlang-ai/OSWorld — single-manifest pinning rule, snapshot reset flag, gated-asset handling.
13. **EMBODIEDSWE-BENCH** (2609.27308, robotics) — https://github.com/embodiedswe/embodiedswe-bench — build_env/run_agent/run_grade separation, minimal-tree extraction that always drops `grader/` dirs, receipt-style `resolved.json`.
14. **WANDR** (2608.14747, browser) — https://github.com/wandr-bench/wandr — task.toml `[verifier.env]`, `validate`/`smoke`/`preflight`/`check` command ladder, key_hierarchy config invariants.
15. **Thinkingbox-bench** (2608.19741, tool-use) — https://github.com/thinkingbox-bench/thinkingbox-bench — test-collection conventions (top-level literal `!`), ERROR-vs-FAIL distinction, repeat/run result formats.

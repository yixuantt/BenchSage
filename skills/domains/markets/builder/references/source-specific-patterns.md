# Source-specific patterns worth adapting

Source IDs and pinned repository commits appear in [source-provenance.md](../../designer/references/source-provenance.md). Inspect the pinned upstream repository and current data-provider documentation before adapting any CLI command or schema, as several upstream workflows are partial or contain configuration mismatches.

## Time-indexed trading and forecasts

### STOCKBENCH (2510.02209)

The runtime creates one decision per `(date, symbol)`, not a labeled QA record. `Strategy._build_features_for_day` and `core/features.py:build_features_for_prompt` assemble `market_data`, `news_events`, `position_state`, optional `fundamental_data`, portfolio info and recent history. Reported fields include 7 prior closes (warmup default 15; code can zero-pad a short history), up to 5 news events with a two-day lookback, position value/holding days/shares, and up to 7 records/30 days of decision history. The action schema has `increase|hold|decrease|close`, `target_cash_amount`, `cash_change`, reasons and confidence. In dual-agent mode a fundamentals filter precedes the decision agent; model output becomes orders through a portfolio-wide cash check and retries (default 3), then fallback holds. This is a runnable harness shape, not a gold-label task generator.

The cache layout is directly reusable: `storage/parquet/{SYMBOL}/day/*.parquet` plus `.sha256`; `storage/cache/{financials,news,news_by_day,stock_indicators,corporate_actions}`. Upstream commands:

```sh
python -m stockbench.apps.pre_cache --cfg config.yaml --start 2025-03-01 --end 2025-07-31 --symbols GS,MSFT
python -m stockbench.apps.run_backtest --cfg config.yaml --start 2025-03-01 --end 2025-07-31 --strategy llm_decision --run-id RUN --llm-profile PROFILE --agent-mode dual
```

The repository has no immutable task export/generator. Code-level lookahead safeguards filter news through the decision date and exclude the current day from close history, but `trade_date` can fall back to `datetime.now()`, news empty-placeholder strings disagree, and fundamental data may silently be empty. The repository configuration specifies commission 1 bp and slippage 2 bp, whereas one paper experiment omitted transaction costs; keep those configurations distinct.

### LiveTradeBench / WorldCup forecasting (2511.03628, 2607.17765)

LiveTradeBench constructs the cycle input dynamically: `market_data` varies by market system (ticker records, question/outcome records, or BitMEX fields such as funding rate, depth and open interest); `account_data` includes cash, total value, positions, target/current allocation, allocation history and prior prompts/outputs; news is keyed to the same market ID. This contract can support heterogeneous forecast/trade tasks, but the market-type adapter must be explicit.

WC2026-Agents provides a clean data-construction recipe: parse raw model transcripts into per-match blocks; normalize canonical team order; emit schedule/results/odds metadata; retain `_parse_issue`; preserve hand-read score truth and compare with multi-source consensus. Group-stage fixtures `m01..m72` and knockout fixtures `m73..m104` are separate tables. Outcomes are `team_a_win|draw|team_b_win`; penalty ties preserve draw for 1X2 probabilities while separately recording advancement. Odds rows include source/book, raw and decimal odds, de-vigged implied probabilities and overround. Group and knockout odds live in separate CSVs; metrics over 72 matches must not silently be called full 104-match metrics. Probability scoring: Brier sums squared three-class errors (range 0..2), log-loss clips actual-class probability at `1e-6`, and ECE uses 10 bins. A market baseline is de-vigged implied probability. Report incomplete probability/odds rows rather than dropping them without a count.

### PowerMarketJax (2609.37321)

Market environments use a JAX `reset(key, params) -> (obs, state)` and `step(action, state) -> (obs, state, reward, costs, done, info)` style; observation/state shapes vary by market, and settlement varies by market (LMP/two-settlement, pay-as-bid, etc.). Validation compares against an independent NumPy reference and HiGHS solver solutions; using a second code path that merely swaps `jnp` for `np` is not independent validation. Preserve solver optimality gap (reported median ~2% for a case29gb relaxation) and market-specific constraints. Do not install/train the full JAX/GPU environment for a small new benchmark unless the designer chose this route.

## Game and opponent mechanics

### GLEE (2410.05254)

GLEE uses one JSON config per game. Keys include `player_1_type`, `player_2_type`, player args (`public_name`, optional `player_id`, `model_name`), `game_type`, and `game_args`. Bargaining args include total money, max rounds, information/message flags and discount factors; negotiation has seller/buyer values and price order; persuasion has product price/probability/value/cost and information/message conditions. `python main.py -c config.json -n N` creates player/game factories and saves `config.json`, `game.csv`, `log_player_1.csv`, `log_player_2.csv` under a randomly sharded `Data/.../<id>` tree. Its bargaining validator checks both gain keys, sum equals total money and decision is accept/reject. Note that shipped `vertexai` sample configs fail because that factory name is unregistered, malformed output aborts a run, and analysis scripts assume particular output prefixes. Do not reuse its invalid-output behavior without deciding it as part of the task protocol.

### E-Commerce Bench (2608.30730)

The benchmark exposes an 18-tool registry, including `open_store`, `publish_to_store`, `set_prices`, `wait_for_next_day`, `chatbox`, `operate_memory`, `supplier_search`, `ship_orders` and `trace_return_sources`. New tools implement static `invoke(env, **kwargs)` and `get_info()` with an OpenAI-style function schema, are registered via decorator and imported in `tools/__init__.py`. Each run launches a fresh process without an in-process reset API or checkpoint. Simulated days advance through wait tool calls with daily settlement/events. Supplier bargaining economics are deterministic while an LLM renders dialogue. Price-floor computation is shared between negotiation kernel and order processor; accepted agreements remain pending until order success, then commit/rollback, avoiding phantom deals. The supplier pool spans 424 good and 152 bad suppliers across five scam mechanisms; public task examples should retain synthetic labels without publishing private real catalog details. Important failures: tool calls can be localized, but a critical exception suppresses environment advance; three idle turns terminate; JSON `null` versus missing metrics once broke summary formatting; finalization settles escrow/returns and must be idempotent.

### ERPBench (2609.04667)

Entrypoints use `uv run python -m orgconstruct benchmark generate [--export]`, then `benchmark run <problem_id> --provider ... --model ...` for solo, or `run-erpsim --problem <id> ...` for market/team conditions. Problem cards persist in SQLite (`benchmark_problems`) with difficulty/category/seed/fixed disruption JSON. A fixed disruption record has event type, trigger round, target selector, target count, and explicit target list. The task itself has no natural-language problem file or gold decision. Six-round results persist team-round decisions and state; terminal company value is a DDM. Distinguish Solo with deterministic opponents from Arena with evaluated LLM opponents. Known repository caveats: difficulty YAML supports different event sets, `random_hard` maps unexpectedly, event objects mutate on trigger and must be reloaded, and benchmark exporter/scorer wiring is incomplete (`ConstraintReport` is absent and L2 can default to 1.0). Never treat that default as a validated composite score.

## Stateful task cards, filing, triggers and judges

### Argo-Bench (2610.02122)

Argo-Bench uses one JSONL card per question (`id`, `prompt`, `data_cutoff`, `area`, `domain`, `version`, optional prompt revision/contracts) and a hidden answer key. Month cutoff maps to an as-of schema; reference SQL must be supplied for both DuckDB and BigQuery. A separate 71 GiB warehouse kit contains Parquet and month-view SQL outside the code repository. The agent-facing warehouse server exposes read-only `run_sql`, `list_tables`, and `describe_table`; the Python server executes bounded code; and Mission Control creates consequential filings. Exported gzipped JSONL records question/model/run metadata, filings, errors, model usage, and timings, while computing only a local `filed` rate (held-out answer-key grading is external). Check `TIME_LIMIT_S` directly in `task.py` at the pinned commit (`97a537e9`), as the README documents 3,600 seconds / 500 turns whereas `task.py` sets `TIME_LIMIT_S = 14400`. Never expose grader code inside the agent container, which previously enabled reward-hacking runs to read answer logic.

### ReLiveGym (2610.00710)

Task-local directories contain `README.md`, templated `INSTRUCTION.md`, `task.py`, server-side `env/apps.py`, agent scaffolds, and data build/provenance scripts. Run YAML separates harness fields (`run_id`, cell, simulated start/end, budget, agent, seed) from task config; launch model and cost row are separate. Output run directories contain a priced `ledger.jsonl`, workspace, and `results.json` with primary metric, resource spend, budget flags, and outcomes. Trigger mechanisms (sleep/watcher/cron) are explicit experimental conditions; seeds do not seed the LLM provider. Data bundles are not shipped in the repository, missing responses in a scoring period count as misses that can invalidate ranking, abstention is budgeted, and the repository includes no explicit code/data license file.

### Judge or artifact workflows (2512.09506, 2512.13168, 2606.03918, 2605.28850)

CNFinBench merges per-round JSONL predictions before running a two-stage LLM judge; retain raw and normalized records, judge prompt/version, and component scores. Finch chains `src/organize_files.py`, multimodal `src/preprocessor/`, judge prompts under `src/build_prompt/content_builder/`, and `src/call_gpt_judge.py`; Excel/file tasks still need deterministic output-file invariants alongside judge prose. Hedge-Bench uses Harbor container tasks and rubric grading. TradeArena separates FinAudit defect-injected audit generation, skill-task rubric validation, run trajectories, and redacted submissions/reproducibility hashes. For every judge, add a blinded calibration set and report agreement.

## AgentSociety's integration warnings (2502.08691)

The task registry `TASK_CONFIGS` records task name, description, dataset repo/branch, dependencies, agent base class, prepare/entry/evaluation functions, and version/author/tags/modes. The CLI runs `asbench clone <TASK>` (storing datasets under `.agentsociety-benchmark/datasets/<TASK>`) followed by task-specific run/evaluate commands. In the pinned release, the runner targets v1 types (`IndividualAgentBase`, `CitizenAgentBase`), the README's `BenchmarkRunner(home_dir=...)` snippet diverges from the implemented `BenchmarkRunner(config)` signature, and result reading expects database methods absent from the package-local writer.

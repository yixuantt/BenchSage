# Repository patterns and adaptation boundaries

Treat the upstream interfaces below as architectural patterns to adapt rather than drop-in dependencies; pin an exact tag or commit and check licenses and source files before implementation.

## Diagnostic experiment registries
[google-deepmind/bsuite](https://github.com/google-deepmind/bsuite) (`1908.03568`) connects three registries: environment constructor lookup, sweep IDs/settings (`bsuite_id`), and analysis-score registration. The `catch/0` experiment uses a 10×5 float board, three discrete actions, a 10,000-episode setting, and regret-based analysis, logging step/episode/return fields alongside environment metadata. A common mistake when extending bsuite-style suites is adding an environment constructor without registering its sweep and analysis entries.

For sparse tabular exploration tasks (`2001.00119`), task-specific dynamic programs make oracle return and distracting reward structure directly inspectable (note that the upstream repository does not include a top-level license file). For procedural suites such as Memory Gym or XLand-MiniGrid, record generation parameters and distinguish generated task quality from policy-training performance.

## Text/tool tasks
[ScienceWorld](https://github.com/allenai/ScienceWorld/blob/main/scienceworld/scienceworld.py) (`2203.07540`) defines named tasks, variation indices, simplification strings, and optional generated gold action paths. Pin a specific release tag because the API is version-sensitive, and do not make exact gold-path matching the sole score when multiple valid action sequences reach the goal state.

Plancraft structures its pipeline as `construct_example` → `generate_dataset.py` → `analysis/create_dataset.py` paired with a Gym wrapper and oracle planner. TextGym pairs a Gym-to-text state translator with few-shot exemplar levels (2–5) and a PPO expert baseline. Preserve each task record's initial inventory, rules, and split identity, and keep a protected state predicate independent of prompt demonstrations.

## Multi-agent APIs and scores
Upstream multi-agent game benchmarks use distinct interaction protocols: ordered partner sequences and cross-play in Lifelong-Hanabi; joint coordination tasks in MACO; behavior-diverse partner pools and Best-Response Proximity in ZSC-Eval; episode-batch rollouts in MessySMAC; and league/PSRO evaluation in FightLadder. An upstream “oracle” may denote an exact planner, a trained RL checkpoint, or an empirical best response; record its construction and compute budget rather than pooling incompatible references under one “optimality” label.

## Visual/engine environments
[facebookresearch/nle](https://github.com/facebookresearch/nle) (`2006.13760`) wraps NetHack 3.6.6 with task environments, ttyrec dataset tooling, and recursive submodule setup (check the repository's current home/tag pointer before copying legacy paths).

Other visual and simulator layouts include SMARTS Scenario Studio and agent-zoo registries; MCU atomic/compositional YAML tasks with VLM grading; TeamCraft per-variant JSON configs and five-bucket aggregation; and visual perception/reasoning parquet splits in VS-Bench. Verify game binaries, asset redistribution licenses, and simulator frame timing independently; several repositories omit proprietary game binaries by design.

## Generator/validation patterns
gg-bench synthesizes candidate Gym environments from LLM-authored rulebooks before running RL self-play filtering, upper-bound oracle selection, and difficulty splitting. AutoEnv-36 translates themes into runnable environments with `ECodeAgent` level validation. Interphyre replays solver actions after numerical rounding and marks unsolvable seeds explicitly in certified seed bundles. Across all three, preserve rejected candidates, rejection reasons, oracle compute budgets, and schema/version hashes.

## Acquisition and version discipline
For any upstream repository selected from [source-provenance.md](../../designer/references/source-provenance.md), inspect its `README`, `LICENSE` and asset rights, release tag, task registry, `reset`/`step`/action parser, grader, unit tests, and minimal smoke examples, and record the exact commit SHA in benchmark provenance.

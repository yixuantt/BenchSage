# Browser category source map

This index maps 49 browser-agent benchmarks to the construction and verification sub-skills they inform.

Shared labels such as “browser agent” do not make evaluation protocols interchangeable: offline trace grounding, self-hosted stateful web replicas, bounded interactive widgets, generated web apps, robustness perturbations, and human pairwise arenas require distinct environment and oracle contracts. A README schema does not guarantee released task-generation code. Pin an upstream commit, inspect the paper and repository licenses, and run a small contract fixture before adapting any source workflow.

| Source ID | Source / repository | Supported method(s), useful variant or evidence boundary |
|---|---|---|
| 1602.02261 | WikiNav — [WebNav](https://github.com/nyu-dl/WebNav) | Trace/grounding: directed page graph, neighbor-text peek, capped hops/branching, stop decision, HDF5 paths and Jeopardy candidate variant. Legacy Python 2/Theano; parser and candidate API hazards require careful adaptation. |
| 2103.16057 | RUSS — [russ](https://github.com/xnancy/russ) | Trace/grounding: natural language/WebTalk to DOM target, synthetic dialogue, offline element scoring and live voice/browser integration; distinct from multi-step site completion. |
| 2207.01206 | WebShop — [WebShop](https://github.com/princeton-nlp/WebShop) | Stateful sites: constrained catalog/search/product simulator, attribute/price goals, Gym text interface and reward; retain sim-to-real as separate transfer. |
| 2306.00245 | MiniWoB++ — [pix2act](https://github.com/google-deepmind/pix2act) | Bounded interactive: registered component tasks, environment rollout, MCTS demonstrations and per-task reward/oracle validation. |
| 2306.06070 | Mind2Web — [mind2web](https://github.com/osu-nlp-group/mind2web) | Trace/grounding: Playwright trace -> DOM snapshots -> human verification/candidates, cross-task/site/domain splits, candidate recall plus action scoring. External construction exports absent; CUDA and legacy stack constraints. |
| 2307.13854 | WebArena — [webarena](https://github.com/web-arena-x/webarena) | Stateful sites: multi-site replica, intent configs, storage state, browser rollout and URL/string/HTML/image evaluation. Reset, auth and environment are substantial requirements. |
| 2401.13649 | VisualWebArena — [visualwebarena](https://github.com/web-arena-x/visualwebarena) | Stateful sites: image-grounded intents, optional input images, visual/action difficulty, unachievable tasks; inherits WebArena-style reset and evaluator. Task mining is manual. |
| 2404.03648 | AutoWebBench — [AutoWebGLM](https://github.com/THUDM/AutoWebGLM) | Trace/grounding + stateful sites + bounded tasks: cross-benchmark harness spans Mind2Web offline, WebArena live replica, MiniWoB++ reward; useful as multi-protocol contrast. |
| 2404.09992 | MMInA — [MMInA](https://github.com/shulin16/MMInA) | Stateful sites: multi-domain/multi-hop tasks, login/runtime integration and per-domain success/hop metrics; live-service conditions need drift controls. |
| 2406.01623 | WebSuite — [websuite](https://github.com/erichli1/websuite) | Bounded interactive: component-level tests and E2E playground with golden checkpoints; framework task registration/replay checks. |
| 2406.12373 | WebCanvas — [webcanvas](https://github.com/imeanai/webcanvas) | Stateful sites: atom-flow traces to task tuples, live browser/DOM planning and key-node scoring; trace-derived/live behavior boundary. |
| 2407.05291 | WorkArena++ — [WorkArena](https://github.com/ServiceNow/WorkArena) | Stateful sites: L1 atomic and L2/L3 compositional enterprise tasks, task configuration/mining, instance lifecycle and oracle/cheat validation. Requires ServiceNow environment. |
| 2410.06703 | ST-WebAgentBench | Stateful sites: task/policy definitions and test.raw configs, benchmark run, oracle and leaderboard. Repository link/version details should be checked against the official paper release before adoption. |
| 2412.05467 | BrowserGym Ecosystem | Stateful sites: benchmark registration via task/env_args, parallel studies, aggregation and reproducibility journal; ecosystem/interface rather than one task construct. |
| 2502.18356 | WebGames | Bounded interactive + human comparison: challenge authoring JSONL/CSV, local/D1 analytics, Inspect AI/Browser-Use evaluation and human answer collection. |
| 2503.09780 | AgentDAM | Stateful sites + robustness: seed-to-task WebArena config, privacy leakage and task-success oracle; judge leakage on actual outputs. |
| 2504.10445 | RealWebAssist | Trace/grounding: issue-mined tasks, coordinate grounding from offline caches, reasoning-augmented replay. Preserve acquisition and trace provenance/privacy. |
| 2504.11543 | REAL | Stateful sites: authored web-clone tasks, local verification, reset, agent integration and submission oracle. |
| 2505.03733 | WebGen-Bench | Generated artifacts: functional UI tasks vs appearance VLM score/filter, train/test data conversion and decontamination. Keep functional and visual endpoints separate. |
| 2505.24878 | Open CaptchaWorld | Bounded interactive: interactive CAPTCHA task types, live environment, answer API and oracle validation. Synthetic/self-hosted challenge route. |
| 2506.01952 | WebChoreArena | Stateful sites: curated multi-step tasks with AgentOccam and BrowserGym harness options, auto-login/reset and grading. Keep harness adapters comparable. |
| 2508.01858 | Web-CogBench | Stateful sites + trace/grounding: offline memorizing/understanding/exploring tasks, online Selenium/WebVoyager judge and staged curriculum data. Offline vs online scores differ. |
| 2509.24709 | IWR-Bench | Generated artifacts: video/assets -> HTML website generation, browser interaction, assertion-based functional IFS and visual VFS. |
| 2510.00507 | Graph2Eval-Bench | Stateful sites + trace/grounding: collect->graph->generate pipelines for text/web, Docker SuiteCRM/WordPress environments and evaluation. |
| 2510.02418 | BrowserArena | Human comparison: live task submissions, battle records, cleaned pairwise preferences and Elo leaderboard; preference is not absolute task correctness. |
| 2510.18560 | WebDevJudge | Generated artifacts: static preference/rubric trees, single/pair judges, screenshot inputs, dynamic UI-TARS evaluation and unit feasibility. |
| 2511.19663 | WebTailBench | Stateful sites: external HF task set, Fara trajectories and Universal Verifier with aggregate/oracle rescoring. External dataset/runtime boundary. |
| 2602.11724 | WebTestPilot | Testing/robustness: test cases and bug injection, Docker lifecycle, runner, completion vs bug-report metrics, transformed specs. |
| 2602.13516 | SPILLage | Stateful sites + robustness: persona shopping tasks, Browser-Use self-report vs MultimodalWebSurfer judge, LLM-Jury oversharing. Preserve the differing grading arms. |
| 2603.04949 | TimeWarp | Stateful sites + robustness + human comparison: deterministic verifier, UI theme variants, environment reset, benchmark run and teacher trajectory collection. |
| 2603.09652 | MiniAppBench | Generated artifacts: mini-app task records, code generation, compile/sandbox startup and agentic LLM judge over live app/code. |
| 2603.10505 | VeriEnv | Stateful sites: clone environment/reset, synthetic task generation plus SDK validation, deterministic final-state oracle. |
| 2603.25226 | WebTestBench | Testing/robustness: packaged app/task JSONL, two-stage WebTester evaluation and oracle alignment. |
| 2604.00892 | InterruptBench | Testing/robustness: raw updates -> transformed tasks/interrupt_spec, single and multi-round injection, replay, offline metrics and retest. |
| 2604.10261 | The Amazing Agent Race (AAR) | Bounded interactive: Wikipedia-seeded trail puzzle generation/repair, Harbor packaging, oracle grading and standalone agent evaluation. Static quality checks are part of task construction. |
| 2604.10988 | WebForge-Bench | Stateful sites: synthetic tasks.jsonl/manual authoring, stateful-site reset and final-state oracle. |
| 2604.15309 | MM-WebAgent webpage generation | Generated artifacts: hierarchical webpage generation, multi-level LLM scoring and reflection/best-round selection; selection policy affects budget. |
| 2604.27419 | InteractWeb-Bench | Stateful sites + robustness: task records, builder/persona/browser simulation, weighted oracle slots, retest isolation, clarification/intent metrics. |
| 2605.17439 | DiagEval | Testing/robustness: requirements -> cases, GUI agent, diagnostic retries/branch selection/Bayesian environment-failure updates and result parsing. |
| 2606.02031 | OpenWebRL | Stateful sites: JSONL->Parquet/host filtering, runtime init/reset/step and multi-protocol VLM judges. Host filtering affects claimed domain. |
| 2606.02449 | Humanity's Last Line of Verification (HLL) | Bounded interactive: generated CAPTCHA types, MobileAgent closed loop, server answer checks and batch outputs. |
| 2606.14397 | GauntletBench | Stateful sites + human comparison: registered suite, REAL harness, objective grader plus 3-stage trajectory judge and alternate computer-use runners. |
| 2606.17727 | LongWebBench | Stateful sites: long-horizon browser task; repository provides limited public workflow implementation detail. |
| 2606.27499 | DMV-Bench | Bounded interactive: base photos, bijective incidental cues, cue-bearing image set, runtime probe and exact matching; generation/mapping validity is central. |
| 2607.28074 | Echoverse | Stateful sites: released JSONL plus per-environment scenarios, database isolation and LLM-judged answer or DB diff. |
| 2608.29387 | EvoGenUI-Bench | Generated artifacts: task plus Python tool backend, multi-turn generation, build and browser-actor snapshots, turn reliability scores. |
| 2609.01383 | InSight | Stateful sites + human comparison: multi-turn Playwright/VLM tasks, answer normalization, grading and resumable W&B lifecycle. |
| 2609.16900 | RiskChainBench | Testing/robustness: six-variant tasks, resumable HTTP inference, paired bootstrap analysis and evidence protocol. Exact paired inputs unrecovered; historical/private claims must not be reconstructed. |
| 2609.31957 | CaptchaArena | Bounded interactive + human comparison: synthetic puzzle types, natural/display coordinate mapping, 15-turn screenshot tool loop, type-specific oracle, human study and trajectories. Dataset gated; puzzle generators absent. |

## Exclusions and gaps

All 49 sources in this domain are mapped above, preserving specialized mechanisms rather than forcing every task into stateful site completion. Several entries omit a public repository URL or release incomplete workflow code (`LongWebBench` exposes limited implementation detail, `CaptchaArena` omits puzzle generators, and `RiskChainBench` lacks exact paired inputs and relies in part on private historical evidence). Verify the official repository and dataset terms before relying on upstream commands.

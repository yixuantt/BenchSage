# Source implementation boundaries

Source IDs and repositories are mapped in the domain [source map](../../designer/references/source-provenance.md). Repository availability and commit pinning vary across upstream projects; distinguish README setup instructions from code-level evaluation contracts when adapting an upstream harness.

Important upstream boundaries:

- **Mind2Web (2306.06070):** repository code is MIT, dataset is CC BY 4.0; the README notes that test splits are password-protected and unzipped test data must not be redistributed online. Playwright/PySpark construction inputs are not shipped in the repository, and the action-evaluation code assumes CUDA and specific candidate pickle keys.
- **WebArena / VisualWebArena (2307.13854 / 2401.13649):** task records and evaluator primitives require Dockerized site replicas and auth storage state. VisualWebArena relies on manual task authoring rather than an automated template miner, and has state-reset gaps for Reddit and shopping tasks.
- **WikiNav (1602.02261):** legacy Python 2.7/Theano/HDF5 pipeline with parser and candidate-search interface hazards; not a modern drop-in browser environment.
- **WorkArena++ (2407.05291):** ServiceNow instance and task/config mining workflow; provisioning a controlled enterprise application differs from self-hosting public local replicas.
- **RiskChainBench (2609.16900):** exact paired source inputs are unrecovered and portions rely on private historical evidence. Never reconstruct missing labels or metrics from published aggregates.
- **CaptchaArena (2609.31957):** dataset is gated and puzzle generators are absent from the repository; the published schema documents task records without releasing puzzle-generation code.

For BrowserGym, distinguish the core custom task (`AbstractBrowserTask`) from AgentLab's study-level `AbstractBenchmark` wrapper; the upstream README designates `AbstractBrowserTask` as the custom-task entry point. For WebArena, the upstream README requires evaluator-owned self-hosted sites, notes that public demo sites are for browsing only, and instructs resetting site state after running its 812 examples.

Helper scripts and fixtures in this skill directory are self-contained offline contract examples; verify upstream CLI flags and environment setup against a pinned commit before running an external benchmark.

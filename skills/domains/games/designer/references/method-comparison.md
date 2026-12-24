# Choosing a game-benchmark construction route

This guide maps game-benchmark measurement targets to the five construction sub-skills and highlights adjacent evaluation mechanisms that require explicit protocol adjustments.

| Design target | Best-fitting route | Keep distinct | Typical comparison/control |
|---|---|---|---|
| Exploration, memory, credit assignment, robustness | Diagnostic task suite | Per-condition curves, controlled factors, hidden task distribution | Random + exact/simple oracle + matched factor ablation |
| Coordination, partner adaptation, strategic robustness | Multi-agent interaction | Partner identity, role/seat, self-play vs cross-play | Frozen partner pool, cross-play matrix, scripted baseline |
| Planning/rule use via text or tools | Language/tool games | Parsed action vs raw output; state progress vs path match | Random legal, planner, no-tool/visibility ablation |
| Pixel-grounded control, timing, long-horizon play | Visual/real-time | Frame cadence, action duration, latency, reset quality | Human/scripted/privileged oracle under matched budget |
| Agent generates tasks/worlds/policies | Environment authoring | Generator acceptance vs solver success | Independent validator + fixed solver + hand-authored controls |

## Retain adjacent designs as explicit variants

- **Offline trajectories and datasets:** AlphaStar Unplugged, GOAT, NLD and Procgen/WebShop offline splits test data quality/generalization or offline learning. Specify behavior-policy provenance, trajectory schema, deduplication and dataset leakage; do not substitute trajectory accuracy for interactive competence.
- **Human or preference evaluation:** BEDD, ZSC-Eval human study, VS-Bench HCI, and social game studies use human judgments/play. Keep consent/protocol, sampling, adjudication and inter-rater reliability distinct from engine scores.
- **Causal safety, belief and diagnostic probes:** AI Safety Gridworlds, MACHIAVELLI and MafiaScope use hidden objectives, moral consequence labels, private belief probes or counterfactual replay. Freeze protected state and probe wording; report probe calibration and avoid conflating inferred belief with true belief.
- **Game logs and replay:** AgenticSTS, Digital Player, live game benchmarks and CivBench trajectories may support retrospective trace scoring. Trace admissibility and information available at each decision are essential; replay logs do not by themselves establish live interaction.
- **Open-ended/generative worlds:** LingBot-World and PlayWorld emphasize qualitative or rubric-based world evolution. Define duration, interventions, observation schedule and rubric gates before using aggregate judge scores.
- **Online leaderboards/arena infrastructure:** MAgIC, Orak, KORGym and hosted submission systems add operational reliability and versioning requirements. A live leaderboard is not a design substitute for task validity or frozen scoring.

If an upstream repository contains only an announcement or README without construction or evaluation code, treat it as paper-only rather than a reusable harness. Full per-source mapping is in [source-provenance.md](source-provenance.md).

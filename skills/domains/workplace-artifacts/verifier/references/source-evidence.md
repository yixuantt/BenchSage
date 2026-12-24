# Verifier source evidence

This workplace-artifacts reference summarizes verification workflows across representative benchmarks in the domain.

## Representative benchmark workflows

| Source | Verification and grading workflows |
|---|---|
| 2410.10934 | Collect developer-agent workspaces and trajectories (grading inputs / agent integration); Agent-as-a-Judge requirement grading (gray-box/black-box, planning modes); Human-as-a-judge oracle comparison, confidence evaluation, and report generation. |
| 2605.23657 | Deterministic output verification and oracle solution; Two-stage Docker eval-agent + VLM judge grading (data-visualization, report-generation, web-design); Judge-only poster grading (no Docker stage); Three-machine PPT grading (Linux pack -> macOS rasterise -> Linux judge) |
| 2607.27155 | Task record and rubric definition plus submission ZIP packaging; Verifier authoring, registration, and the evaluate() scoring contract; Full-suite submission grading, validation gating, and report aggregation |
| 2608.00155 | Add / define a benchmark adapter (contract, evaluator, session, registry, setup); Construct the streaming task stream (isolated / sequential / interleaved); Environment initialization/reset and agent integration; Submission grading and oracle validation |
| 2608.03764 | Stage 1 scenario discovery — mine source benchmark items into a scenario folder; Stage 2 task-group factory — design, shared environment, 10 train/test tasks, integration and rubric self-check; Difficulty calibration and self-evolution skill generation (Dockerized Codex gpt-5.5 xhigh); Stage 3 quality filtering — deterministic structure check plus 6 independent reviewer votes; Score evaluation — four-mode acc@3 / population std@3 with eval.sh grading, /api/judge oracle and report aggregation |
| 2608.04003 | Family authoring and sequence-manifest generation (task definition + adding a family/episode); Per-episode environment, persistence seeding and agent execution (mock services + Hermes/nanobot/zeroclaw integration); Episode grading, paired persistence comparison and V2 reporting (submission/oracle validation) |
| 2608.22510 | Scenario definition and catalog construction (declarative YAML + custom check + seeded workspace); Live environment initialization, agent execution and trace capture; Deterministic grading, safety gating, oracle validation and report generation |
| 2609.35025 | Sample and package benchmark task subsets into the flat v2 layout (stage 1); Record the customer model's rollouts on the original sampled tasks (stage 2a / prep); Derive hidden failure-mode rubrics from rollouts (stage 2b / prep); Author exactly one new task from one original (stage 3a, the measured capability); Grade a delivered task and aggregate episode scores (stage 3b + reporting) |
| 2609.37539 | SkillGym Harbor-format task package and manifest layout (README-described; no construction/eval code in repo) |

## Adaptation notes

Check source-specific thresholds, counts, CLI flags, cache behavior, and metric formulas against a pinned upstream commit before reuse. See the [domain source map](../../designer/references/source-provenance.md) for the full benchmark inventory, specialized variants, and upstream implementation gaps.

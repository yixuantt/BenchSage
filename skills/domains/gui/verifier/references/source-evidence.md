# Verifier source evidence

This GUI reference summarizes verification workflows across representative benchmarks in the domain.

## Representative benchmark workflows

| Source | Verification and grading workflows |
|---|---|
| 2404.07972 | Benchmark task definition and new-task registration (author JSON + HF file cache + suite list); Environment initialization, snapshot reset and agent rollout; Submission grading, gold comparison and score aggregation |
| 2508.09123 | Reflective long-CoT synthesis and trajectory scoring (data/cot-generate); AgentNetBench offline evaluation run (model predictions to per-step and aggregate scores); Offline re-scoring and scoring oracle validation (reeval.py + test_eval.py) |
| 2602.22190 | WebArena-Lite-v2 online evaluation: task definition, environment init/reset, agent rollout and grading; Online-Mind2Web online agent evaluation (external browser env + external scorer); AndroidWorld evaluation: Docker emulator farm, task suite, agent run and success scoring; Partially verifiable GRPO reward/verifier construction for GUI agents |
| 2605.19769 | Task generation and finalization (propose → evaluate → match to verifier → task.json); Verifier construction and endpoint extension; Submission grading and verification (reward computation, LLM judge fallback) |
| 2607.11185 | VeriGen seed-free verifiable task synthesis (task_verify) for OSWorld and ScienceBoard; VeriGen trajectory-guided task augmentation (traj_verify) and Docker sandbox oracle validation; OSWorld and ScienceBoard checkpoint evaluation and grading (osworld_eval) |
| 2609.00048 | Dataset definition, task-record loading, and integrity validation (offline reference-action and online milestone tasks); Offline reference-action rollout (autoregressive world-model prediction packaging); Offline evaluation, scoring, and aggregation (grading); Online evaluation, scoring, and aggregation (grading) |

## Adaptation notes

Check source-specific thresholds, counts, CLI flags, cache behavior, and metric formulas against a pinned upstream commit before reuse. See the [domain source map](../../designer/references/source-provenance.md) for the full benchmark inventory, specialized variants, and upstream implementation gaps.

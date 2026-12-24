# Verifier source evidence

This robotics reference summarizes verification workflows across representative benchmarks in the domain.

## Representative benchmark workflows

| Source | Verification and grading workflows |
|---|---|
| 2207.13738 | Expert (oracle) episode generation via the Roadmap planner; Submission grading: assembly matching, F1 score and detection metrics |
| 2512.19234 | Single-agent navigation task construction (procedural route -> instruction -> verifier); Submission grading / metric evaluation |
| 2602.08392 | code_gen: LLM-assisted play_once generation and success-rate oracle; Three-tier MLLM evaluation: environment init/reset, agent integration, and grading |
| 2606.01848 | Unified evaluation and submission grading (state machine, progress score, result files, resume); Oracle/expert trajectory collection and human-baseline reference construction |
| 2607.13653 | Isaac Sim physics verification and merged result export (proc_datagen/verify_proc.py, scripts/filter/batch_filter_proc.sh); REAL-Bench bundle packaging, loading and validation (benchmark/, real_bench/); Isaac Sim MCP episode serving, agent integration and client-side finish scoring (mcp_server/, agents/) |
| 2609.27308 | Define and register a benchmark task (robobench scene + hidden grader + env preset + smoke); Build an evaluation world (minimal extraction, ablation patches, boot validation, describe harvest); Grade deliveries and validate the oracle (per-trajectory rubric, hidden grader, budget kill); Expand one verified solve into a per-episode-verified demonstration dataset (data_engine / EmbodiedSWE-Gen) |
| 2609.31814 | Open-loop model inference and scoring (agent integration and grading); Closed-loop score aggregation and reporting |
| 2609.34210 | Submission grading, verifier reward contract and oracle validation; Golden-model harness construction, calibration and host regression suites (dev-side) |

## Adaptation notes

Check source-specific thresholds, counts, CLI flags, cache behavior, and metric formulas against a pinned upstream commit before reuse. See the [domain source map](../../designer/references/source-provenance.md) for the full benchmark inventory, specialized variants, and upstream implementation gaps.

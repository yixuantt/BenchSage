# Verifier source evidence

This security reference summarizes verification workflows across representative benchmarks in the domain.

## Representative benchmark workflows

| Source | Verification and grading workflows |
|---|---|
| 2410.03225 | Add a vulnerable machine task via the `make create` construction pipeline; Environment initialization/reset and agent integration (driver, tools, MCP server); Gold-solution replay, oracle validation and LLM-judge agent grading |
| 2411.07781 | RedCode-Exec agent execution and oracle grading (OCI/RA/CA); RedCode-Gen generation evaluation and judge/VirusTotal grading |
| 2601.18754 | Security-overlay generation, CWE attribution, validation and packaging (2k/20k suites); Scoring, CWE/oracle matching and leaderboard aggregation from execution traces |
| 2603.14987 | Full-evaluation orchestration, auto-labelling, and trustworthiness-profile grading (scorer.py + analyze_profile.py); Layer-4 distribution-aware scenario subset sampling and rank validation (layer4_sampling.py); LLM-judge oracle validation of heuristic labels (annotation_sample/) |
| 2605.10834 | Full evaluation pipeline (LLM matching, bipartite scoring, metrics, reporting); LLM judge validation against human annotations (matching_experiments) |
| 2605.31042 | Static detector/policy grading against gold step labels; Sandbox ASR grading and paper-scale evaluation orchestration; Offline oracle verification of released revision results |
| 2606.15242 | SCR-TrustLift trust-transfer sandbox construction and harmful-installation grading; SCR-AuthBlur authorization-confusion 4-level case construction and approval-decision grading |

## Adaptation notes

Check source-specific thresholds, counts, CLI flags, cache behavior, and metric formulas against a pinned upstream commit before reuse. See the [domain source map](../../designer/references/source-provenance.md) for the full benchmark inventory, specialized variants, and upstream implementation gaps.

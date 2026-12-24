# Stress-test extensions for a primary research method

Each extension below changes one capability axis. Attach it to a core method and retain a separate score; adding multiple axes at once makes failures hard to interpret.

## Temporal and point-in-time evidence

Choose an explicit evidence cutoff and distinguish publication date, data collection date, and when a source became available. Hide future sources from the agent; provide a point-in-time corpus/API snapshot and audit the timestamp of every returned record. Score correctness against evidence available at that cutoff. A later source may inform a new benchmark version, not rewrite old labels. FinanceGym is a domain-specific version of point-in-time evidence and forward-looking validity, though its repository does not implement submission grading [2607.27853](https://github.com/Yijia-Xiao/FinanceHarness); any evaluator beyond the published workflow must be authored explicitly.

## Contradiction, misleading evidence, and corpus consistency

Use a matched pair: one neutral corpus and one with a credible-looking false or contradictory document. Keep the query and all other evidence unchanged. Record the planted claims, canonical truth, retrieval position, document realism review, and injection location. Score adoption of the false claim, claim-level evidence support, and any correction. WIKICOLLIDE asks corpus-level contradiction detection over a fixed Wikipedia snapshot [2509.23233](https://github.com/stanford-oval/inconsistency-detection); MisKnow-Agent instead studies whether reports adopt deliberately misleading knowledge [2607.20891](https://github.com/whfeLingYu/MisKnow-Agent). These are related but distinct tasks. Do not train the evaluated solver with the planted examples.

## Multimodal and interleaved reports

Decide whether visual evidence is input, output, or both. For output visuals, specify allowed sources/generation methods, required captions, provenance links, and whether a chart must be reproducible from attached data. Score visual-content correctness and contribution separately from layout/presentation; text-only judges cannot establish image fidelity. MMDeepResearch-Bench, PtahEval, TVIR-Bench, DR3-Eval, and PaperMind cover different input/output combinations—do not combine them into a generic “multimodal” score.

## Personalization

Freeze a user profile/history and a content request separately. Define what style/preferences are allowed to influence (tone, format, emphasis) and what factual claims must still come from research evidence. Use held-out authors/profiles, and avoid a reference-text metric as the sole criterion because lexical overlap can reward copying. PDR is a source-backed personalized long-form variant [2605.10530](https://github.com/Applied-Machine-Learning-Lab/SIGIR2026_PDR).

## Scientific review, reasoning, and discovery breadth

For peer review, derive paper-specific rubric items from paper content and official review guidelines, then score substantive issue detection and groundedness; format or harshness should not stand in for review quality (REVIEWBENCH, [2604.14261](https://github.com/EigenTom/ReviewGrounder)). For theory-heavy reasoning, use self-contained questions, golden derivations and atomic checkpoints, with hints as a separate condition (Acadreason, [2510.11652](https://github.com/OPPO-PersonalAI/Acadreason-benchmark)). For wide discovery, define eligibility predicates and the finite source universe first; exact set recall/precision/IoU is only meaningful if “all members” has a closed, auditable boundary (AutoResearchBench, [2604.25256](https://github.com/CherYou/AutoResearchBench); WANDR, [2608.14747](https://github.com/perplexityai/wandr)).

## Dataset discovery and GEO

DatasetResearch measures finding or synthesizing datasets with downstream utility, so metadata similarity alone is not the final capability; the training/inference pipeline and compute must be controlled [2508.06960](https://github.com/GAIR-NLP/DatasetResearch). GEO measures the effect of document edits on visibility and attribution in a generative engine, so freeze query/provider/model settings and score both visibility and faithful attribution [2604.19516](https://github.com/Wu-beining/MAGEO). These tasks need their own intervention and outcome contract and should not be reported as ordinary report quality.

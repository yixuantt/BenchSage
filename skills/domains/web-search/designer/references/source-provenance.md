# Source-to-method map: web-search

Source IDs below are arXiv identifiers linked to their upstream repositories. Several papers describe construction pipelines that are absent or partial in the linked repositories; check each row's boundary notes before reusing an upstream workflow.

| Source / repository | Supported method(s), useful variant(s), or boundary |
|---|---|
| [2504.12516 BrowseComp](https://github.com/openai/simple-evals) | Curated reverse-designed, hard, short-answer live-web questions; canary; encrypted flat CSV and LLM semantic grader. Evaluator exists; question miner does not. |
| [2504.19314 BrowseComp-ZH](https://github.com/PALIN2018/BrowseComp-ZH) | Chinese ecosystem, multi-engine difficulty check, human solving and ambiguity filter; distinguishes product/manual extraction from agent LLM grading. |
| [2504.21776 WebThinker](https://github.com/RUC-NLPIR/WebThinker) | Hybrid existing benchmark evaluation plus a distinct 30-item report-generation task and listwise quality rubric; text-only and judge caveats. |
| [2505.15859 Instruct2DS](https://github.com/GraphResearcher/AutoData) | Structured dataset-collection tasks from symbolic instruction templates; attribute-level precision/recall/F1 against curated authoritative database. Linked repository contains no benchmark workflow; construction details come from the paper only. |
| [2505.16582 O²-QA](https://github.com/acade-mate/o2-searcher) | Open-ended multi-finding answers; offline cached web pages vs Wikipedia retriever, finding-level embedding/Hungarian F1 plus holistic judge. Keep 240/60 split and cache distinct from a live benchmark. |
| [2505.18105 ORION](https://github.com/RUCAIBox/ManuSearch) | Long-tail entity tasks, five reasoning operations (numerical, temporal, fact, statistical, scenario), authoritative evidence URLs, human/source verification. |
| [2506.21506 Mind2Web 2](https://github.com/OSU-NLP-Group/Mind2Web-2) | Authentic long-horizon information gathering; task-specific tree rubrics and URL attribution; 10 public dev / 120 private test; Playwright pre-cache. |
| [2507.15061 WebShaper](https://github.com/Alibaba-NLP/WebWalker) | Formalized set/entity projection, layer-wise expansion and solver-assisted validation; training synthesis must not be confused with held-out benchmark construction. Expansion pipeline is absent from the repository. |
| [2507.16725 RAVine](https://github.com/SwordFaith/RAVine) | Static MS MARCO V2.1 reports; qrels plus dynamically clustered answer nuggets; citation-block completeness/faithfulness and search-gain metrics. |
| [2508.04026 VeriWeb](https://github.com/VeriGUI-Team/VeriWeb) | Human trajectories decomposed into subtasks; intermediate scoring, dual review and model validation. Action counts are scaffold-specific. |
| [2508.05748 BrowseComp-VL](https://github.com/Alibaba-NLP/WebAgent) | Image-plus-question tasks, explicit vs fuzzed entity tiers, text/image evidence, selector/examiner QC; live observation variability. |
| [2508.07999 WideSearch](https://github.com/ByteDance-Seed/WideSearch) | Exhaustive query-to-table population, primary-key row alignment, exact perfect-table success plus row/item F1; live web, high human effort. |
| [2508.13186 MM-BrowseComp](https://github.com/MMBrowseComp/MM-BrowseComp) | Expert-authored cross-modal tasks and fine-grained checklist; answer accuracy and strict answer+checklist accuracy are separate. |
| [2509.06501 WebExplorer](https://github.com/hkust-nlp/WebExplorer) | Iterative long-to-short query evolution/obfuscation and solver-based difficulty; released QA is primarily training data, not a static public test. |
| [2509.10446 DeepDive](https://github.com/THUDM/DeepDive) | KG random-walk synthesis, entity obfuscation, strict binary reward; rollout/training pipeline is not benchmark construction itself. |
| [2510.13913 Progressive Difficulty Enhancement](https://github.com/facebookresearch/sam2) | Paper describes top-down tree-of-facts and bottom-up rare-entity synthesis plus rejection sampling. **Repository mismatch:** linked repository contains SAM 2 video object segmentation rather than the web-agent pipeline. Treat as paper-only until an official web-agent repository is published. |
| [2510.14438 WebAggregatorQA](https://github.com/Tencent/WebAggregator) | URL-seeded heterogeneous-source compositional QA with 12 operation subtypes, independent verification and 30-step evaluation cap. |
| [2510.19631 HSCodeComp](https://github.com/AIDC-AI/Marco-Search-Agent) | Hierarchical domain code prediction; expert double annotation, official rulings, level-wise prefix accuracy. Public data omits some product URLs/images. |
| [2510.24668 InteractComp](https://github.com/FoundationAgents/InteractComp) | Structural ambiguity with target/distractor and hidden context, simulated user clarification, interaction/no-interaction ablations; exact-match alone does not measure interaction quality. |
| [2511.05271 RealX-Bench](https://github.com/Visual-Agent/DeepEyes) | Image perception + web evidence + reasoning; tool-availability conditions and short unique answer. |
| [2511.22978 ShoppingComp](https://github.com/ByteDance-BandAI/ShoppingComp) | Product-set, rationale, scenario coverage and safety-trap rubric; separate judge outputs and deterministic aggregation; live source/time sensitivity. |
| [2512.16553 Needle in the Web](https://github.com/Tango-Whiskyman/Needle_in_the_Web) | Scraped article claims ranked by theme similarity, masked into vague criteria, target-URL identification. |
| [2512.23044 Video-BrowseComp](https://github.com/chrisx599/Video-Browser) | Video-source task records, external dataset ingestion, per-question LangGraph execution, LLM answer judge. |
| [2601.06943 VideoDR](https://github.com/QuantaAlpha/VideoDR-Benchmark) | Video/key-frame manifest and trajectory/error analysis; use video timing and frame identity explicitly. |
| [2602.08543 GISA](https://github.com/RUC-NLPIR/GISA) | ReAct task execution and SimpleEvaluator-style submission metrics; included as evaluation-harness variant. |
| [2602.13543 LiveNewsBench](https://github.com/LiveNewsBench/LiveNewsBench) | Current-events mining, human-reviewed splits, explicit search budget; requires event and cutoff timestamps to make freshness claims. |
| [2603.15594 OpenSeeker](https://github.com/rui-ye/OpenSeeker) | JSONL QA, ReAct search/visit, v2 sandbox addition; compare tool capability versions separately. |
| [2603.16289 VisBrowse-Bench](https://github.com/ZhengboZhang/VisBrowse-Bench) | Encrypted visual browsing task release/decryption, multimodal rollout and judge. |
| [2604.09251 DRBENCHER](https://github.com/IBM/DrBencher) | Answer-first domain multi-hop generation, V1/V2 filtering, diversity merge, executable/per-domain oracle checking; one-domain construction preserves domain checker requirements. |
| [2604.13418 MERRIN](https://github.com/HanNight/MERRIN) | Multimodal search paired with no-search/native-search conditions; exact match plus judge. |
| [2604.14448 MARCA](https://github.com/maritaca-ai/MARCA) | Manual question+gold checklist and dynamic checklist retrieval for time-sensitive academic facts; rubric scoring. |
| [2605.07177 IMEB](https://github.com/DeepExperience/HyperEyes) | Task packaging plus trace-level and outcome-level reward; training stages are not benchmark scoring. |
| [2606.00408 Observation Masking](https://github.com/i-DeepSearch/observation-masking) | Paired offline/live search conditions and configurable observation masking; gold recall helps expose retriever coverage vs answer correctness. |
| [2606.02373 Harness-1](https://github.com/pat-jj/harness-1) | SearchDataset/qrels/corpus collections, working memory/sliding-window environment and retrieval recall/precision distinct from final-answer recall. |
| [2606.02404 K-BrowseComp](https://github.com/prometheus-eval/K-BrowseComp) | Automated adversarial synthesis in stages, well-formedness and answerability checks; distinguish actual code stages from designer recipe. |
| [2606.12087 FORT-Searcher](https://github.com/RUCAIBox/FORT-Searcher) | Shortcut-resistant synthesis design is README-described only; no implementation released in the repository. |
| [2606.12871 DailyReport](https://github.com/AGI-Eval-Official/DailyReport) | Repository contains no construction, task-generation, environment, or grading workflow. |
| [2607.07820 DeepSearch-World](https://github.com/ornamentt/DeepSearch-World) | Wikipedia offline multi-hop QA, teacher scaffold, rejection sampling, trajectory conversion. Training/self-distillation is separate from fixed benchmark. |
| [2607.19793 MMSearch-Plus](https://github.com/DingWu1021/silent-failures-multimodal-agentic-search) | Stratified multimodal tasks, silent-failure judge, cross-judge agreement and blank-image shortcut control. |
| [2607.27652 Harness-G](https://github.com/7HHHHH/Harness-G) | Paragraph/sentence/entity graph construction, parquet split, reset/rollout and reward validation. |
| [2608.01822 SearchMaster](https://github.com/WentaoTan/SearchMaster) | ECG self-play task generation and SDR/OOP reward; repository provides supplementary algorithm descriptions rather than a released implementation. |
| [2608.03979 Video-DR-Bench](https://github.com/Osilly/Vision-DeepResearch) | Manifest plus keyframe materialization and multi-turn reset/step integration; independent LLM judge. |
| [2608.20317 BrowseComp-Plus_CM](https://github.com/castorini/cmass) | Hint-document task transformation, agentic hop/clue grounding and answerability, reviewer workbook to qrels, duplicate graph and harness-neutral evaluation. |
| [2608.23045 IBIS](https://github.com/PangSMPang/NIS-Agent) | Paper defines next-action objectivity (re-search vs visit) from prior query/result abstracts, with Agentic/Observer/Direct views and unanimous human labels. Linked repository is an NIS multi-agent runner for GAIA/WebWalkerQA/BrowseComp with no IBIS data, construction, runner, or scorer code. Treat IBIS build as proposed only; do not attribute repo interfaces to IBIS. |

## Coverage note

All 44 benchmarks in this domain are mapped above. Outlier methods (structured table completeness, clarification interaction, video timing, current-events freshness, KG synthesis, and hierarchical tariff code prediction) are kept as distinct variants rather than collapsed into a single web-QA template. Repository mismatches (such as `2510.13913` pointing to SAM 2) and paper-only benchmarks with no released construction code are noted explicitly so builders do not rely on unshipped upstream pipelines.

## Upstream documentation notes

Key public documentation entrypoints include RAVine's Hugging Face release links, `python download.py`, two-environment/JDK setup, and run/log-replay commands ([README](https://github.com/SwordFaith/RAVine), [evaluation/reproduction guide](https://github.com/SwordFaith/RAVine/blob/main/docs/evaluation_and_reproduction.md); note that RAVine's codebase also has an internal `topics_path` mismatch beyond the README); InteractComp's JSONL fields/path, modes, Python dependencies, `run_benchmark.py` entrypoint, and Serper configuration ([README](https://github.com/FoundationAgents/InteractComp)); MARCA's manual question/checklist specification and run/eval interfaces ([README](https://github.com/maritaca-ai/MARCA)); and Video-DeepResearch's VDR subset/full dataset links and evaluation layout under `Video-DeepResearch/` ([README](https://github.com/Osilly/Vision-DeepResearch)). Pin an immutable commit hash before adapting any upstream `main` branch.

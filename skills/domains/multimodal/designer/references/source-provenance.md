# Source-to-method provenance

This map covers all 78 multimodal agent benchmarks in the domain. Method tags indicate the construction and evaluation sub-skills each benchmark informs rather than an exclusive taxonomy. See [source-implementation-notes.md](../../builder/references/source-implementation-notes.md) for upstream CLI/schema caveats and asset-licensing boundaries.

## 2311.01767 — PPTC
- Repository: https://github.com/gydpku/PPTC
- Methods: artifact creation/editing
- Workflows: Gold task construction and base/label PPT preparation (--prepare); Model/agent inference on prepared states (--test, basic_run/run.sh); PPTX-Match submission grading and oracle validation (--eval)
## 2312.00401 — VIoT-Tool
- Repository: https://github.com/zhongyy/VIoTGPT
- Methods: interactive evidence
- Workflows: VIoT-Tool benchmark task definition and extension; Vision-tool environment initialization and LLM agent integration; Full VIoT-Tool evaluation run and prediction export; ReAct LoRA instruction tuning of the VIoT scheduler
- Variant/gap: Partial release: incompatible data schemas, absent tool/media/model artifacts, no grader in repository; preserve tool-name reconciliation.
## 2411.02937 — Dyn-VQA
- Repository: https://github.com/Alibaba-NLP/OmniSearch
- Methods: interactive evidence, retrieval/grounding/composition
- Workflows: Dyn-VQA task definition and date-stamped data packaging; Qwen-VL OmniSearch SFT data packaging and training (ms-swift); GPT-4o and Qwen-VL agent inference (self-adaptive planning loop); Token F1-Recall grading (submission evaluation)
- Variant/gap: Date snapshots and bilingual answers; older files misspell golden_query; no committed reference output or requirements file.
## 2412.04531 — MageBench
- Repository: https://github.com/microsoft/MageBench
- Methods: retrieval/grounding/composition, structured visual environments
- Workflows: Scenario/task definition, packaging and registry files (resources layout); Environment initialization/reset and agent-flow execution (Global, Online, WebUI-online); Submission grading, scoring and oracle validation
## 2412.06771 — DesignBench
- Repository: https://github.com/google-deepmind/proactive_t2i_agents
- Methods: structured visual environments
- Workflows: DesignBench data packaging and task extension (add a new benchmark case); Agent environment setup and multi-turn interactive dialogue (agent integration); Automated simulated two-agent evaluation and belief-state oracle scoring
## 2501.13468 — StreamBench
- Repository: https://github.com/hmxiong/StreamChat
- Methods: streaming and memory
- Workflows: StreamBench annotation schema, dataset download and corpus curation/filtering; Streaming agent environment/model initialization and memory-enhanced inference; LLaMA-3 judge grading and StreamBench score aggregation
## 2502.06787 — VADAR
- Repository: https://github.com/damianomarsili/VADAR
- Methods: interactive evidence, structured visual environments
- Workflows: Task/benchmark definition and custom-dataset ingestion; Dynamic API and program construction pipeline (Signature -> API -> Program agents); Environment initialization, model loading and dataset-specific module wiring; Program execution, answer normalization, grading and CLEVR oracle validation
- Variant/gap: Dynamic Signature→API→Program pipeline is a method variant; distinguish its program-construction workflow from benchmark scoring.
## 2503.10613 — challenging multi-turn image editing
- Repository: https://github.com/tianyi-lab/CoSTAR
- Methods: artifact creation/editing
- Workflows: Benchmark task instance layout and end-to-end agent invocation; Subtask-tree generation and tool-subgraph construction; A* toolpath search, tool execution and quality gating; Adding a new tool or subtask to the pipeline
## 2503.11060 — BannerRequest400
- Repository: https://github.com/sony/BannerAgency
- Methods: artifact creation/editing, rubric-first evaluation
- Workflows: BannerRequest400 task definition and dataset packaging (abstract + concrete banner requests); Prompt-based multimodal banner-generation agent pipeline (prompts/ only; orchestration and tools not released); Single-image LLM-as-judge evaluation (eval.py)
## 2503.17671 — FlowBench
- Repository: https://github.com/comfygpt/comfygpt
- Methods: artifact creation/editing
- Workflows: Instruction -> ComfyUI workflow generation and optional execution (FlowAgent -> RefineAgent -> ExecuteAgent); RefineAgent SFT data packaging and LLaMA-Factory full fine-tuning (FlowDataset)
## 2504.05288 — LiveVQA
- Repository: https://github.com/fumingyang2004/LIVEVQA
- Methods: interactive evidence, streaming and memory
- Workflows: News topic mining and image filtering (collectors + ranking); Level 1 QA generation and filtering (qa_makers + qa_Filter); Level 2 multi-hop QA generation and GPT-4 validation (qa_makers_mh + qa_L2_Filter); Auto-ArXiv paper QA construction (arxiv pipeline); Video frame QA construction (video_code pipeline + reused QA stages); Benchmark execution and LLM grading (unified + enhanced harness)
## 2505.11604 — TSBench
- Repository: https://github.com/KyuDan1/Talk-to-Your-Slides
- Methods: artifact creation/editing
- Workflows: TSBench task construction and packaging (seed prompts to GPT-4o variant augmentation to filtered 379-instruction JSON plus slide decks); TSBench agent evaluation harness (open benchmark deck over COM, run the planner/parser/processor/applier pipeline, save edited deck and log); GPT-4o judge grading / oracle validation (render original and edited decks to PNG + notes, score instruction adherence and visual quality, aggregate by category); Instruction-to-Code baseline construction and scoring (LLM emits a win32com program that is exec'd against copied mockup decks)
## 2505.16832 — EduVisBench
- Repository: https://github.com/aiming-lab/EduVisBench
- Methods: artifact creation/editing, rubric-first evaluation
- Workflows: Benchmark task schema, loading, and adding a task (data.json + question images); Answer-image submission packaging and GPT-4.1 rubric grading
## 2506.17612 — MMArt-Bench
- Repository: https://github.com/LYL1015/JarvisArt
- Methods: artifact creation/editing
- Workflows: Task-instance construction: image pairs, instruction + Lightroom-config generation, CoT and format conversion (data_scripts); Environment init and agent-to-Lightroom execution (model serving, A2L reverse connection, batch inference); Submission grading: VIEScore semantic metrics plus global/local pixel losses on MMArt-Bench
## 2506.23329 — IR3D-Bench
- Repository: https://github.com/LiuHengyu321/IR3D-Bench
- Methods: retrieval/grounding/composition
- Workflows: Task definition, dataset layout and packaging (benchmark instance format); Agent inference: inverse-rendering JSON estimation rollout; Blender scene reconstruction and rendering; Object matching/alignment between predicted and GT scene JSON; Submission grading and oracle-style metric computation
## 2507.07306 — DoveBench
- Repository: https://github.com/pigeonai-org/ViDove
- Methods: audio-visual alignment
- Workflows: DoveBench data layout, reference normalization and ID-indexed eval-set construction; ViDove agent environment initialization and batch media-to-SRT execution; Submission grading: BLEU/COMET/LLM/SubER/SubSONAR and corpus averaging; Baseline reproduction on DoveBench (Whisper+DelTA, Gemini, Qwen-2.5-Omni)
- Variant/gap: Minority speech/subtitling method: long-form aligned translation needs separate lexical, translation and timing measures.
## 2507.07984 — OST-Bench
- Repository: https://github.com/OpenRobotLab/OST-Bench
- Methods: interactive evidence, structured visual environments
- Workflows: Task definition, OST_bench.json record layout, and manual task extension (construction pipeline not included in repository); Multi-turn online inference: baseline drivers and custom model integration (response generation); OST-evaluator grading (submission scoring and metric aggregation)
- Variant/gap: Construction pipeline not reported; evaluation data and scorer do not establish how task labels were generated.
## 2507.07998 — PyVision
- Repository: https://github.com/agents-x-project/PyVision
- Methods: interactive evidence, structured visual environments
- Workflows: Single-image agentic VQA inference with dynamic Python tools (main pipeline); Sandboxed persistent Python execution runtime (agent tool environment); Multi-image/video inference variants and batch wrappers (present but not wired)
## 2508.09736 — M3-Bench
- Repository: https://github.com/bytedance-seed/m3-agent
- Methods: streaming and memory
- Workflows: Task definition and QA annotation packaging (M3-Bench task records); Per-video memory-graph construction (memorization environment initialization); Control evaluation and GPT-4o oracle grading
## 2510.05571 — EvoPresent Benchmark
- Repository: https://github.com/eric-ai-lab/EvoPresent
- Methods: artifact creation/editing, rubric-first evaluation
- Workflows: EvoPresent benchmark task definition and per-paper packaging; EvoPresent paper-to-presentation agent pipeline (content extraction, storyline/script, scholar enrichment, HTML rendering with aesthetic checker); PresAesth multi-task aesthetic evaluation (score / deficiency / comparison oracle); PresAesth multi-task GRPO training (Qwen2.5-VL-7B aesthetic model); Presentation video generation (TTS + FLOAT talking face + HTML composite)
## 2510.19600 — PageBench
- Repository: https://github.com/AutoLab-SAI-SJTU/AutoPage
- Methods: artifact creation/editing
- Workflows: Paper-to-project-page generation (AutoPage) and task packaging; Environment initialization and model/agent integration; PageBench submission grading (page_eval metrics)
## 2511.01833 — TIR-Bench
- Repository: https://github.com/agents-x-project/TIR-Bench
- Methods: artifact creation/editing
- Workflows: TIR-Bench task/data schema and per-task definition (evaluation set); LLM answer extraction from model responses (`extract_answer.py`); Grading and per-task scoring (`calculate_score.py` + `tools.py`)
## 2511.08521 — UniVA-Bench
- Repository: https://github.com/univa-agent/univa
- Methods: interactive evidence
- Workflows: Environment initialization and agent integration: run a natural-language video task through the Plan→Act agent over MCP tools; Extending UniVA with a new MCP tool/capability (adding a task type); UniVA-Bench task-set construction (generation, mining, filtering, packaging) — not implemented in this repository; Submission grading and oracle validation — not implemented in this repository
- Variant/gap: Task-set construction and grader are not implemented in the repository.
## 2511.15705 — GeoBench
- Repository: https://github.com/ekonwang/GeoVista
- Methods: interactive evidence, retrieval/grounding/composition
- Workflows: GeoBench task definition and dataset loading (construction pipeline not reported); Environment setup and agent-mode geolocalization inference; GeoBench submission grading and oracle validation (multi-level accuracy + nuanced distance)
## 2511.19773 — VISTA-Gym
- Repository: https://github.com/Lucanyc/VISTA-Gym
- Methods: structured visual environments
- Workflows: Dataset conversion and unification into vlmgym annotations; Add a dataset/task type via task wrappers and the component registry; Environment initialization/reset and agent integration (VisionQAEnv); ChartQA reflection/tool evaluation and grading; Unified LLaVA-format evaluation (ChartQA + ScienceQA)
## 2511.20785 — VideoSIAH
- Repository: https://github.com/EvolvingLMMs-Lab/LongVT
- Methods: interactive evidence, streaming and memory
- Workflows: VideoSIAH-Eval evaluation task family + answer grading (lmms-eval longvt tasks); VideoSIAH benchmark/data construction pipeline (segment detection → captioning → QA generation → filtering → iMCoTT traces); Native tool-calling agent integration and execution environment (MCP crop_video + vLLM chat template + single-sample inference); RL/RFT reward + oracle environment for agentic training (GRPO with custom_rewards and MCP VideoTools)
## 2512.03042 — PPTArena
- Repository: https://github.com/michaelofengend/PPTArena
- Methods: artifact creation/editing, rubric-first evaluation
- Workflows: Benchmark case definition, rubric refinement and integrity audit; PPTPilot hybrid generation run (run_benchmark.py + orchestrator); CLI coding-agent cohort generation (agent_bench) with isolated workdirs; VLM-judge grading and leaderboard scoring
## 2512.03746 — CodeVision
- Repository: https://github.com/ByteDance-BandAI/CodeVision
- Methods: structured visual environments
- Workflows: Task/data schema definition and dataset packaging (CodeVision-SFT and CodeVision-RL); Environment initialization and agent integration (multi-turn code-as-tool GRPO training); Evaluation and oracle grading (benchmark scoring with rule check + LLM judge)
## 2512.05111 — ARMBench-VL
- Repository: https://github.com/InternLM/ARM-Thinker
- Methods: structured visual environments
- Workflows: ARMBench-VL task-record schema and evaluation-set registration; Agent environment initialization and Verl tool integration; Evaluation execution, submission parsing and scoring; Task/tool packaging for reward-model SFT and two-stage GRPO training
## 2512.18745 — O3-Bench
- Repository: https://github.com/m-Just/InSight-o3
- Methods: interactive evidence, retrieval/grounding/composition
- Workflows: Benchmark task schema and adding an evaluation task (O3-Bench + other single-image VQA datasets); Visual-search collage construction with generate_collages.py (synthetic multi-image training tasks with target bboxes); Single-image VQA evaluation run and model integration (API or self-hosted vLLM); Answer extraction, judge grading, metrics and trial aggregation; vSearcher RL training data packaging and training/eval (external modified verl)
## 2512.24330 — HR-MMSearch
- Repository: https://github.com/OpenSenseNova/SenseNova-MARS
- Methods: interactive evidence, retrieval/grounding/composition
- Workflows: HR-MMSearch task definition, packaging and dataset loading; Agent environment initialization and tool integration; Standalone lightweight inference and oracle grading (inference/eval.py); Full-suite veRL evaluation and reward scoring
## 2601.04794 — APEX-Bench
- Repository: https://github.com/Breesiu/APEX
- Methods: artifact creation/editing
- Workflows: Benchmark task definition and LangSmith dataset packaging; Base-poster generation via PosterGen integration; APEX poster editing graph execution (agent integration); LLM-judge grading of edited posters
## 2602.01756 — Mind-Bench
- Repository: https://github.com/PicoTrex/Mind-Brush
- Methods: artifact creation/editing
- Workflows: Mind-Bench task schema and dataset record layout (construction pipeline not included in repository); Mind-Bench checklist grading (eval.py submission scorer / oracle); Mind-Brush agent inference run (produces candidate submissions)
## 2602.03828 — FigureBench
- Repository: https://github.com/ResearAI/AutoFigure
- Methods: artifact creation/editing, rubric-first evaluation
- Workflows: FigureBench task/data layout and local evaluation-set convention; Figure generation / refinement pipeline (task solving and SDK agent execution); VLM-as-judge grading, oracle scoring and pairwise comparison; Web/backend session integration (agent execution via Flask + Next.js)
## 2602.09084 — HDD-Bench
- Repository: https://github.com/taco-group/agent-banana
- Methods: artifact creation/editing
- Workflows: No benchmark construction or evaluation workflow released in repository
## 2602.13179 — V-QPP-Bench
- Repository: https://github.com/phycholosogy/VQQP_Bench
- Methods: retrieval/grounding/composition
- Workflows: Benchmark task definition: dataset records, augmentation-parameter records and oracle reverse-image packaging; Retrieval backend construction: embedding databases (get_embedding.py) and Flask retrieval service (retrieval_service.py); Agentic V-QPP pipeline execution: preprocessing decision/execution, retrieval decision and answer generation (pipeline.py); Grading: Sub-Exact-Match, retrieval recall@k and tool-invocation correctness (eval_result.py)
## 2602.13318 — DECKBench
- Repository: https://github.com/morgan-heisler/DeckBench
- Methods: artifact creation/editing, structured visual environments
- Workflows: Benchmark task definition and paper-slide input packaging; Multi-turn editing trajectory generation (simulated user + baseline editor agent); HTML-to-PDF conversion for generated and multi-turn decks; Task 1 generation evaluation (grading); Task 2 multi-turn editing evaluation (grading)
## 2602.22897 — OmniGAIA
- Repository: https://github.com/RUC-NLPIR/OmniGAIA
- Methods: audio-visual alignment, interactive evidence, rubric-first evaluation, streaming and memory
- Workflows: Benchmark task definition, dataset layout and adding a task; Baseline agent inference (Gemini / Qwen / OmniAtlas with tools and active perception); Grading and oracle validation (EM + LLM equivalence, re-evaluation)
## 2602.23166 — AgentVista
- Repository: https://github.com/hkust-nlp/AgentVista
- Methods: interactive evidence, retrieval/grounding/composition
- Workflows: Benchmark task record and dataset-loading contract (val.json -> SearchNode); Agent environment initialization and tool-integrated rollout; Verifier-based submission grading and results aggregation
## 2603.12155 — GlyphBanana
- Repository: https://github.com/yuriYanZeXuan/GlyphBanana
- Methods: artifact creation/editing
- Workflows: Benchmark task/sample definition and packaging (prompts.json + optional regions.json); Agentic text-rendering generation (Pass 1 reference -> VLM typography plan -> Pass 2 glyph injection -> optional Pass 3 FluxKlein harmonization); VLM OCR submission grading and oracle validation
## 2603.15030 — VTC-Bench
- Repository: https://github.com/zhuzil/VTC-Bench
- Methods: interactive evidence, structured visual environments
- Workflows: Task-definition and ground-truth toolchain construction/repair; Track A: code-interpreter (code-driven) agent rollout; Track B: atomic OpenCV toolbox (interface-driven) agent rollout; Submission grading and oracle validation (answers + tool-chain diagnostics)
## 2603.28767 — KnowGen
- Repository: https://github.com/tulerfeng/Gen-Searcher
- Methods: interactive evidence, retrieval/grounding/composition
- Workflows: KnowGen task loading + agentic search rollout (trajectory/gen_prompt generation); Search-grounded image generation from rollout results (multi-backend); KnowGen GPT-4.1 grading / oracle scoring; RL training task registration and KnowGen-aligned reward integration
## 2603.29602 — MTEditBench
- Repository: https://github.com/hackermmzz/IMAGAgent
- Methods: artifact creation/editing
- Workflows: Task definition, instruction decomposition and >=4-turn dataset filtering; Environment/model initialization and agent execution (tool-chain orchestration); Submission grading and oracle validation (VLM multi-expert scoring)
## 2603.29620 — FactIP
- Repository: https://github.com/shawn0728/Unify-Agent
- Methods: artifact creation/editing
- Workflows: FactIP task definition and image generation; FactIP MLLM-judge scoring and aggregate report; Three-stage task/trajectory construction pipeline (prompt -> trajectory -> image); Agentic SFT dataset assembly and FSDP training
## 2603.29902 — ATP-Bench
- Repository: https://github.com/Qwen-Applications/ATP-Bench
- Methods: rubric-first evaluation
- Workflows: Benchmark task definition and dataset assembly (data/data.jsonl schema and image resources); Inference / agent integration (API and local-model runners producing `answer`); MAM-Judge grading (reference-free multi-agent MLLM-as-a-Judge); Score aggregation and leaderboard generation (eval/eval.py)
## 2604.03016 — Agentic-MME
- Repository: https://github.com/ChoS3nE11ven/Agentic-MME
- Methods: interactive evidence, structured visual environments
- Workflows: Task definition, dataset layout and adding a task; Agent rollout execution and environment initialization (general code-execution mode and atomic function-calling mode); Process-track grading and final-answer oracle validation
## 2604.04017 — GeoBrowse
- Repository: https://github.com/ornamentt/GeoBrowse
- Methods: interactive evidence, retrieval/grounding/composition
- Workflows: Task packaging and bilingual dataset construction (Benchmark/codes/data_processing); GATE agent environment initialization and task execution (run.sh + System/ckv3); Submission grading and official-style oracle validation (baseline + in-runner judges)
## 2604.04875 — Mashup-Bench
- Repository: https://github.com/AK-DREAM/DIRECT
- Methods: audio-visual alignment
- Workflows: Task packaging and footage preprocessing (Mashup-Bench task setup); DIRECT hierarchical mashup generation (Screenwriter → Director → Editor with LLM validator loop); T2V baseline mashup generation (text-only storyboard retrieval); Metric-based submission grading (m1–m6 reference-free scoring)
## 2604.19689 — ArtCoT-QA
- Repository: https://github.com/ShuaiWang97/A-MAR
- Methods: interactive evidence
- Workflows: ArtCoT-QA sample construction from SemArtv2 (filter → Bedrock CoT-QA generation → JSON packaging); Art knowledge-graph construction and AMAR agent runtime initialization; ArtCoT-QA inference, grading and oracle validation
## 2604.25914 — DV-World
- Repository: https://github.com/DA-Open/DV-World
- Methods: rubric-first evaluation, structured visual environments
- Workflows: Task/dataset layout and construction-adjacent configuration (HuggingFace dataset -> tasks/ and gold/); Agent execution, environment initialization and result conversion (all three families); DV-Evolution submission grading (VLM visual rubric + CSV table similarity); DV-Interact submission grading (rubric + trajectory LLM judge with ISR adjustment); DV-Sheet Create submission grading (functionality gates + rubric VLM + table coverage); DV-Sheet Dashboards submission grading (Excel COM export + context extraction + rubric LLM); DV-Sheet Fix submission grading (broken->gold must-fix hard gate / chart comparison)
## 2605.11363 — multimodal presentation benchmark
- Repository: https://github.com/AIGeeksGroup/PresentAgent-2
- Methods: artifact creation/editing, audio-visual alignment
- Workflows: Task-record and batch topic-list construction; Query/URL-to-narrated-video end-to-end pipeline; DeepResearch source discovery and top-3 HTML selection; HTML/PDF to multimodal refined_doc.json; Document + template to slides (template induction and notes modes); Slides to narrated MP4; Interactive Q&A delivery (interaction mode); PresentEval-2 benchmark evaluation protocol (objective quiz + subjective scoring)
## 2605.15128 — MemEye
- Repository: https://github.com/MinghoKwok/MemEye
- Methods: streaming and memory
- Workflows: Task definition, construction and packaging (dialog JSON + images + generated task config); Environment initialization and method/agent integration; Full evaluation run, grading and oracle validation
## 2605.16962 — Full-Spectrum Tool Reasoning (FSTR) dataset
- Repository: https://github.com/shen8424/OmniVL-Guard-Pro
- Methods: interactive evidence
- Workflows: FSTR dataset construction and benchmark evaluation (README-announced plan only; no implementation in repo)
- Variant/gap: README-announced plan only; no implementation found in the repository.
## 2605.18748 — AgentEdit-Bench
- Repository: https://github.com/yeates/Aurora
- Methods: artifact creation/editing, rubric-first evaluation
- Workflows: AgentEdit-Bench task layout and agent-plan record generation; AgentEdit-Bench editor inference (full evaluation render); AgentEdit-Bench VLM rubric grading and score aggregation
## 2605.21605 — GenEvolve-Bench
- Repository: https://github.com/MeiGen-AI/GenEvolve
- Methods: interactive evidence
- Workflows: Benchmark task definition and prompt-set ingestion (GenEvolve-Bench rows -> agent inputs); Environment initialization and GenEvolve agent integration (vLLM serving + ReAct tool orchestration); Image rendering and Gemini-oracle submission grading
## 2605.26396 — MM-CreativityBench
- Repository: https://github.com/CreativityBench/MM-CreativityBench
- Methods: artifact creation/editing, rubric-first evaluation
- Workflows: Benchmark task schema and hydration from the released task files; Training trajectory construction (positive, negative, and hard-negative branch sampling); SFT and DPO dataset export to LlamaFactory format; Model evaluation and grading (static, CoT, interactive, interactive-noimg); LlamaFactory Qwen3-VL LoRA SFT and DPO training
## 2605.30611 — CraftBench
- Repository: https://github.com/HaozheZhao/Crafter
- Methods: artifact creation/editing, structured visual environments
- Workflows: CraftBench task schema, bundled sample layout, and registering a new sample; Agent/harness integration for CraftBench inference (bench record -> CraftInput -> <id>.png); Submission grading and oracle validation against human-drawn targets
## 2605.31529 — SVI-Bench
- Repository: https://github.com/Texaser/SVI-Bench
- Methods: interactive evidence
- Workflows: Task-package definition and registry wiring (add a task); Benchmark data acquisition, tar extraction, and split/tracker setup (T7/T8); T4 strategic-reasoning QA generation, revision, and blind filtering (task generation/mining); T8 goal-conditioned LoRA fine-tuning (Wan2.1-Fun-V1.1-1.3B-Control); T8 multi-GPU inference / submission generation; T8 submission grading: last-frame mIoU + SigLIP2 feature similarity + LLaVA goal accuracy; Eval-only task model integration and scoring (T1/T3/T4/T5/T6/T9)
## 2606.08091 — VideoWeaver
- Repository: https://github.com/JianhuiWei7/VideoWeaver
- Methods: audio-visual alignment, streaming and memory
- Workflows: Task/category definition and dataset packaging (skill_query + case folder + deterministic rubric); Harness environment initialization and agent/workspace integration (OpenClaw, Codex, Claude Code); Composition-skill creation and long-video case generation; Evidence-grounded grading: process/trace evaluation (PRM) and final-video evaluation (ORM); Skill evolution: optimizer refinement of composition skills and pairwise creator merging
## 2606.16295 — VisualClawArena
- Repository: https://github.com/UCSC-VLAA/VisualClaw
- Methods: interactive evidence, rubric-first evaluation
- Workflows: Scenario authoring + video grounding + validator gate (task construction); HF dataset packaging and manifest generation; Environment initialization, workspace reset, and agent integration; Submission grading and oracle validation
## 2607.00115 — Pinpoint-Bench
- Repository: https://github.com/godx-7/PixelEyes-train-infer-eval
- Methods: interactive evidence, retrieval/grounding/composition
- Workflows: Unified benchmark conversion/packaging (build_eval_benchmark.py + per-dataset converters); Environment/model setup and PixelEyes multi-turn inference (agent integration); Submission grading: LLM answer accuracy, Pinpoint-Bench LSR, and TAE; SFT training data bundling and checkpoint merge (model-production workflow)
## 2607.05382 — SearchGen-Bench
- Repository: https://github.com/HaozheH3/SearchGen
- Methods: interactive evidence, retrieval/grounding/composition
- Workflows: Agentic reasoner with search tools (prompt -> S4 generation manifest); Image generator from S4 manifest (search-augmented generation); Submission grading and oracle validation (AgentGen-Bench / SearchGen-Bench evaluator)
## 2607.11523 — EgoServe
- Repository: https://github.com/SitongGong/EgoMemo
- Methods: interactive evidence, streaming and memory
- Workflows: EgoServe task/annotation construction: per-service Gemini generation, filtering and cleaning into the released benchmark; EgoMemo three-level memory-graph construction (processing stage); Proactive-service retrieval and response generation over the memory graph; Baseline (GPT / Qwen / Gemini) prediction generation for EgoServe; EgoServe evaluation, submission grading and release-oracle validation; Streaming demo / online agent integration and environment initialization
## 2607.11818 — MM-ToolSandBox
- Repository: https://github.com/apple/ml-mmtoolsandbox
- Methods: structured visual environments
- Workflows: Scenario definition, loading and registration (JSON task packaging, FULL dataset); AppWorld task conversion and cross-environment scenario construction (task_adapters + runner); Per-scenario environment initialization, agent execution and CLI integration; Submission grading and oracle validation (entity-diff oracle + LLM judge)
## 2607.23588 — JarvisHub
- Repository: https://github.com/LYL1015/JarvisHub
- Methods: structured visual environments
- Workflows: Harness bootstrap: one-command environment init/reset and multi-service launch; Creative-task definition on the canvas (project setup profile + typed task node); Extend the harness: author agent definitions and Skills; Multimodal evaluation and attempt tracking (critic subagent rubric)
## 2607.25565 — Figma Edit Replay Benchmark
- Repository: https://github.com/jintae-00/ReDesign
- Methods: artifact creation/editing, structured visual environments
- Workflows: Figma-909 task definition, download and episode discovery; Crello record construction: Parquet shards -> agent/eval-ready episodes with paper-subset filtering; Agent inference: environment initialization, GPU/tool configuration, episode execution and resume; Reconstruction-accuracy grading of submissions (Figma and Crello); Editability (edit-replay) grading and oracle matching (atomic edits + text editability)
## 2607.27703 — SpatialCLI-Bench
- Repository: https://github.com/IANNXANG/SpatialCLI
- Methods: interactive evidence, structured visual environments
- Workflows: Task schema, JSONL case store and adapter/registry registration; Deterministic category-aware split construction; Agentic evaluation environment and agent/tool integration; Submission grading, rescoring and oracle validation; Capability Internalization Index (CII) evaluation
## 2608.05703 — StreamArena
- Repository: https://github.com/JIA-Lab-research/StreamArena
- Methods: audio-visual alignment, streaming and memory
- Workflows: Task-definition and dataset-layout workflow (StreamArena question JSONL loading); Offline / streaming agent evaluation workflow (environment init, question replay, record emission); Submission grading and oracle-validation workflow (LLM-as-Judge)
## 2608.06865 — FaceVid-Forensics-100K
- Repository: https://github.com/XavierJiezou/ARGUS
- Methods: interactive evidence, streaming and memory
- Workflows: Dataset acquisition, frame decoding, and task-record schema; Multi-annotator aggregation and ms-swift dataset preparation; Model training: Observation SFT, Judge SFT, and Judge GRPO; Environment initialization, checkpoint/weight download, and agent/demo integration; Inference/oracle generation, grading, and explanation-quality scoring
## 2608.08219 — VAD-Tool
- Repository: https://github.com/MICLAB-BUPT/VTO
- Methods: interactive evidence
- Workflows: VAD-Tool task definition and batch agent inference (query JSON -> prediction JSONL); Environment bootstrap, tool loading and per-sample agent reset; Registering a new visual expert tool into the agent; Tool-call statistics and submission grading/oracle status
## 2608.13560 — PosterBench
- Repository: https://github.com/Yaxin9Luo/AutoDesign
- Methods: artifact creation/editing
- Workflows: PosterBench task-corpus construction and verified local download; Candidate packaging, system-slot mapping and agent-integration preflight; PosterBench submission grading, gate and official aggregation
## 2608.14718 — VideoGAIA
- Repository: https://github.com/zfkarl/VideoGAIA
- Methods: interactive evidence
- Workflows: Task-record contract, dataset loading and input validation (videogaia_271.jsonl); ReAct agent-loop inference / harness environment integration (frames, tools, observations, traces); Submission grading and accuracy reporting (primary/fallback LLM judge, resume, summaries)
## 2608.21360 — OmniAssistBench
- Repository: https://github.com/XianyunSun/OmniAssistBench
- Methods: audio-visual alignment, rubric-first evaluation, streaming and memory
- Workflows: Task construction and annotation (4-phase human pipeline); Model response generation (per-model inference); LLM-as-a-Judge scoring; Score aggregation by task hierarchy
## 2608.24134 — EgoErrorVQA
- Repository: https://github.com/z1oong/EgoErrorVQA
- Methods: interactive evidence, rubric-first evaluation, streaming and memory
- Workflows: Dataset and task-record construction (JSON answer/QA files + procedure.json + video layout); Environment initialization and A2A agent integration (launcher + Qwen2.5-VL white agent); Submission grading and reporting (green agent: multiple-choice accuracy and open-end dual-judge scoring)
## 2608.28695 — IBCBench
- Repository: https://github.com/LaVieEnRose365/Image-Bundle-Composition
- Methods: retrieval/grounding/composition
- Workflows: IBCBench task definition and image-pool acquisition; BundleWeaver agent pipeline: artifact initialization, beam search and VLM reranking; Submission grading and oracle validation
## 2609.21386 — AgentVidBench
- Repository: https://github.com/krafton-ai/agentvidbench
- Methods: interactive evidence, rubric-first evaluation
- Workflows: Dataset/task definition and item loading (prebuilt HF benchmark; no construction code); Inference — singleturn baseline (one model call per question, 5 backends); Inference — `ours` ReAct agent (planner + analyze_video/get_transcript tools); Grading / oracle validation — letter extraction, LLM judge, aggregation
## 2609.24094 — WidgetVABench
- Repository: https://github.com/Hiverwin/widgetva
- Methods: structured visual environments
- Workflows: Widget-family contract authoring and planner workflow catalog (task definition and adding a task); Live official-page scenario task definition with enforced agent guidance; Official-page environment binding, reset, recovery, and agent integration; Action execution verification and acceptance checks (runtime oracle)
- Variant/gap: No dedicated benchmark harness reported; WidgetVA library/extension is a runtime pattern, not the benchmark grader; repo marked private/unlicensed.
## 2609.35611 — LME-Bench
- Repository: https://github.com/liangbingzhao/MT-OPSD
- Methods: artifact creation/editing, rubric-first evaluation
- Workflows: LME-Bench task schema, authoring and packaging; LME-Bench session generation for a candidate editor; LME-Bench grading and oracle validation (SR/CR); Gate-set evaluation and gated teacher promotion; In-training sentinel session monitoring (mt_eval); OmniEdit source/instruction training stream (self-distillation data)
- Variant/gap: Ten-turn generator scripts absent; evaluate command and judge noted, but source-image/task authoring cannot be reconstructed from repository code alone.

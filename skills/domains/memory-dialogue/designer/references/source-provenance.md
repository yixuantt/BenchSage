# Source coverage and provenance

This map covers all 85 memory, personalization, social-dialogue, and multi-turn stress benchmarks in the domain. A README description does not guarantee a released implementation; check each entry's workflow and gap notes before adapting an upstream repository.

Method tags indicate the sub-skills a benchmark informs rather than exclusive category membership, and a single source may inform multiple sub-skills. `adjacent / minority` marks specialized task families whose interaction protocols or scoring schemas transfer without reducing them to generic memory retrieval.

- `1807.03367` **Talk The Walk** — interactive social-information dialogue. Variant: Grounded dialogue navigation involving perception, action, and interactive communication.
  Repository workflows: Task definition and dialogue/configuration split construction (download, split, dictionary); Environment initialization and tourist/guide agent integration (checkpoint training and loading); Full-task roll-out and grading, plus oracle upper-bound validation.
- `2110.08542` **CommaQA** — adaptive/adversarial/tool-mediated stress. Variant: Learning to solve complex tasks by communicating with existing agents.
- `2305.20076` **Decision-Oriented Dialogue Environments** — interactive social-information dialogue. Variant: Decision-oriented dialogue for human-AI collaboration.
  Repository workflows: Randomized task-instance generation and static dataset definition (dialop/games); Text environment initialization, message protocol, and agent/human play (dialop/envs, dialop/players, dialop/apps text interfaces); Human-human dialogue collection web app and JSONL dataset packaging (dialop/apps, dialop/data.zip); Proposal scoring, oracle normalization, and self-play evaluation harness (dialop/games scoring, dialop/evaluate.py).
- `2308.09853` **LOGICOM** — adaptive/adversarial/tool-mediated stress. Variant: Rational thinking and robustness against logical fallacies in multi-round argumentative debates.
- `2310.11667` **SOTOPIA** — stateful personalization and evolving beliefs, interactive social-information dialogue. Variant: Social Intelligence.
- `2402.09205` **IN3** — interactive social-information dialogue. Variant: Implicit user intention understanding and proactive clarification during user-agent interaction.
- `2405.19444` **MathChat** — adjacent / minority task family; see variant note. Variant: Multi-turn mathematical reasoning and instruction following.
- `2406.13144` **DialSim** — long-history memory retrieval and use. Variant: Long-term multi-party dialogue understanding.
  Repository workflows: LongDialQA task construction, filtering and packaging (TKG + fan questions); Simulator rollout and agent integration (history accumulation, retrieval, answering); Answer grading, calibration and oracle validation.
- `2406.14928` **InformativeBench** — interactive social-information dialogue. Variant: Multi-agent collaboration under information asymmetry.
- `2409.20163` **MemDaily** — long-history memory retrieval and use. Variant: Memory evaluation for LLM-based personal assistants.
- `2410.06733` **SPLAT** — adaptive/adversarial/tool-mediated stress. Variant: Lateral Thinking.
- `2410.16270` **Reflection-Bench** — adaptive/adversarial/tool-mediated stress. Variant: Epistemic Agency.
- `2410.19346` **AgentSense** — stateful personalization and evolving beliefs. Variant: Social Intelligence.
- `2502.06882` **Multi-stage Interactive Legal Evaluation (MILE)** — interactive social-information dialogue. Variant: Intensive interactive legal reasoning and goal-oriented dialogue management.
- `2502.18308` **RefuteBench 2.0** — adaptive/adversarial/tool-mediated stress. Variant: Refutation instruction following. Repository gap: repository does not establish an end-to-end construction/evaluation workflow.
- `2504.09772` **M500** — adaptive/adversarial/tool-mediated stress. Variant: Multi-agent collaborative reasoning and test-time scaling via structural decomposition of long-context reasoning chains.
- `2504.21625` **Meeseeks** — adaptive/adversarial/tool-mediated stress. Variant: Instruction Following.
- `2505.20246` **HistBench** — adaptive/adversarial/tool-mediated stress. Variant: Multimodal Historical Reasoning.
- `2505.21471` **∞Bench+** — adaptive/adversarial/tool-mediated stress. Variant: Scaling external knowledge input beyond context windows via multi-agent collaboration.
- `2506.04649` **Flex-TravelPlanner** — interactive social-information dialogue. Variant: Flexible planning with dynamic constraint adaptation and prioritization.
- `2506.08295` **AR-Bench** — adaptive/adversarial/tool-mediated stress. Variant: Active Reasoning.
- `2506.21605` **MemBench** — long-history memory retrieval and use. Variant: Memory mechanism evaluation (factual/reflective retention, retrieval, and temporal reasoning).
  Repository workflows: Task construction: generate synthetic memory dialogues and QA from persona knowledge graphs (DialogueGeneration/*.py, DialogueGenerationCouple/*.py, graphs.json); Dataset assembly and noise/length packaging into benchmark inputs (benchmark/load_test_data.py + MakeNoise/NoiseMeta pools); Memory-ability evaluation: agent/environment integration, memory mechanisms and grading (benchmark/MembenchAgent.py, benchmark/env/Membenenv.py, benchmark/memory/*).
- `2507.00875` **TransLaw** — adjacent / minority task family; see variant note. Variant: Legal machine translation with multi-agent collaboration. Repository gap: repository does not establish an end-to-end construction/evaluation workflow.
- `2507.04037` **J1-ENVS** — adjacent / minority task family; see variant note. Variant: Legal intelligence in dynamic environments, specifically procedural adherence, multi-stakeholder interaction, and decision-making in evolving contexts.
- `2508.17393` **Agent-Testing Agent (ATA)** — adaptive/adversarial/tool-mediated stress. Variant: Adversarial testing and automated evaluation of conversational AI agents.
- `2508.18321` **KAIROS** — interactive social-information dialogue. Variant: Multi-agent social interaction, resistance to peer pressure, and integration of high-quality peer information.
- `2509.09685` **TalkPlayData 2** — interactive social-information dialogue. Variant: Multimodal Conversational Music Recommendation.
- `2510.07414` **HaystackCraft** — long-history memory retrieval and use. Variant: Long-context robustness against retrieval-induced distractors and cascading errors in agentic multi-round reasoning.
- `2510.15501` **DeceptionBench** — adaptive/adversarial/tool-mediated stress. Variant: AI Deception Behaviors in Real-world Scenarios.
- `2511.03506` **HaluMem** — long-history memory retrieval and use. Variant: Operation-level memory hallucination evaluation (extraction, updating, retrieval/QA).
- `2511.03508` **EvolIF** — adaptive/adversarial/tool-mediated stress. Variant: Multi-turn instruction following.
- `2511.04153` **BAPPA** — adaptive/adversarial/tool-mediated stress. Variant: Multi-agent collaboration and reasoning for SQL generation.
- `2601.02702` **MultiSessionCollab** — stateful personalization and evolving beliefs. Variant: Long-term memory and preference learning in multi-session human-AI collaboration.
- `2601.02854` **M3MAD-Bench** — adaptive/adversarial/tool-mediated stress. Variant: Multi-Agent Debate.
- `2601.06966` **RealMem** — long-history memory retrieval and use, stateful personalization and evolving beliefs. Variant: long-term memory-driven interaction.
- `2601.07023` **CloneMem** — long-history memory retrieval and use, stateful personalization and evolving beliefs. Variant: Long-term memory for AI Clones grounded in non-conversational digital traces.
- `2601.08118` **MirrorBench** — stateful personalization and evolving beliefs. Variant: User-proxy simulation / Human-likeness evaluation.
- `2601.10702` **CAME-Bench** — long-history memory retrieval and use. Variant: Context-aware retrieval in realistic, dynamic, goal-oriented trajectories.
- `2601.18225` **ShopSimulator** — stateful personalization and evolving beliefs, interactive social-information dialogue. Variant: Personalized multi-turn shopping agent interaction with fine-grained product discrimination.
  Repository workflows: Task/goal dataset construction, schema and split definition (standard vs persona); Shopping environment service bring-up and reset/interact API (plus in-process gym runner); Single-turn and multi-turn agent evaluation harness (config, resumable task loop, output records); Multi-turn Shopper simulation protocol; Submission grading / reward oracle and score aggregation.
- `2601.18700` **TEA-Bench** — interactive social-information dialogue. Variant: Tool-enhanced emotional support dialogue with factual grounding.
- `2601.20730` **AgentLongBench** — adaptive/adversarial/tool-mediated stress. Variant: Long-horizon agentic reasoning, state tracking, and information synthesis from high-density tool logs.
- `2602.00428` **MANBENCH** — interactive social-information dialogue, adaptive/adversarial/tool-mediated stress. Variant: Resistance to collective cognitive bias and social influence in multi-agent memory consolidation.
- `2602.16173` **PAHF benchmarks** — stateful personalization and evolving beliefs, interactive social-information dialogue. Variant: Continual personalization.
- `2602.16493` **MMA-Bench** — adaptive/adversarial/tool-mediated stress. Variant: Belief dynamics under multimodal conflict, specifically handling reliability inversion (unreliable source with strong visual evidence) and unknowable scenarios requiring calibrated abstention.
- `2603.00686` **C3EBench** — adaptive/adversarial/tool-mediated stress. Variant: Agentic text synthesis, specifically evaluating reasoning capability for planning, drafting, reviewing, and refining under limited or under-specified instructions.
- `2603.01045` **Silo-Bench** — interactive social-information dialogue. Variant: Distributed coordination and reasoning integration under information silos.
- `2603.23231` **PERMA** — stateful personalization and evolving beliefs. Variant: Personalized memory management and persona consistency over time.
- `2603.27183` **COSMIC** — adaptive/adversarial/tool-mediated stress. Variant: Language-mediated spatial integration across partial views.
- `2604.04202` **ClawArena** — stateful personalization and evolving beliefs. Variant: Persistent assistant belief maintenance in evolving information environments.
  Repository workflows: Six-layer scenario authoring for the trace_* paper set (docs/data-spec + registration); Real-source exec_check authoring and gold-solvability audit (scripts/clawarena_authoring, data/clawarena-real); Benchmark execution: work-copy initialization, dynamic update injection and agent integration; Scoring, reporting (CRS) and leaderboard submission.
- `2604.07054` **SalesLLM** — interactive social-information dialogue. Variant: Realistic selling skill / Asymmetric persuasion.
- `2604.16358` **STEER** — adaptive/adversarial/tool-mediated stress. Variant: Multi-turn multimodal safety alignment.
- `2605.12477` **MEME** — adjacent / minority task family; see variant note. Variant: Multi-entity & Evolving Memory Evaluation.
- `2605.13841` **EVA-Bench** — interactive social-information dialogue. Variant: Voice agent evaluation.
- `2605.17641` **Causal-LoCoMo** — long-history memory retrieval and use. Variant: Causal memory selection for long-horizon LLM agents.
  Repository workflows: Causal-LoCoMo grounded memory-intervention task construction (build_causal_locomo.py); CausalMemBench synthetic generation, enrichment and subset sampling (src/benchmark/generate_causalmembench.py, scripts/01_*.py); Causal-LoCoMo deterministic cleanup, leakage stripping and history packaging (filter_causal_locomo.py + merge_causal_locomo_history.py); Environment initialization, dataset loading and agent execution/integration (scripts/00_setup.py + src/experiments/run_experiment.py + src/agents/*); Deterministic + LLM-judge grading and oracle validation (src/scoring/*, src/benchmark/validate_dataset.py).
- `2605.17894` **ChildAgentEval** — adaptive/adversarial/tool-mediated stress. Variant: Cognitive age alignment / Developmental calibration in interactive agents.
- `2605.18421` **EvoMemBench** — long-history memory retrieval and use. Variant: Self-evolving agent memory.
- `2605.18630` **SCICONVBENCH** — adaptive/adversarial/tool-mediated stress. Variant: Conversational scientific task formulation.
- `2605.25971` **ProActEval** — stateful personalization and evolving beliefs. Variant: Proactive assistance via idle-time compute, including future-state prediction, knowledge gap resolution, and utility-aware delivery.
- `2605.26911` **TADDLE** — adaptive/adversarial/tool-mediated stress. Variant: Tool-augmented agent for fine-grained deficient LLM-review detection.
- `2605.27141` **VitaBench 2.0** — stateful personalization and evolving beliefs. Variant: Personalized and proactive agent behavior in long-term user interactions.
- `2605.29341` **WorldMemArena** — long-history memory retrieval and use, stateful personalization and evolving beliefs. Variant: Multimodal Agent Memory (Write, Maintain, Retrieve, Use).
- `2606.05557` **AURA** — adaptive/adversarial/tool-mediated stress. Variant: implicit-need surfacing.
- `2606.05563` **SoCRATES** — interactive social-information dialogue. Variant: Proactive LLM mediation, social cognition, conflict resolution, multi-agent negotiation.
- `2606.05761` **SubtleMemory** — adaptive/adversarial/tool-mediated stress. Variant: Fine-grained relational memory discrimination.
- `2606.15152` **AgentViSS** — interactive social-information dialogue. Variant: Visual Social Intelligence.
- `2606.18728` **LegalWorld** — interactive social-information dialogue. Variant: Life-cycle legal agent simulation with cross-stage causal dependency, role-bound interface adherence, and long-horizon memory management.
- `2606.18829` **GateMem** — stateful personalization and evolving beliefs. Variant: Shared-memory governance (utility, access control, active forgetting).
  Repository workflows: Task construction: authoring episodes.jsonl and hidden checkpoints.jsonl (and new domains); Environment/agent integration and incremental evaluation run (reset/ingest/query over episodes); Submission grading: rule-based + LLM-judge scoring and MGS oracle.
- `2607.01071` **MemSyco-Bench** — long-history memory retrieval and use. Variant: Post-retrieval memory decision calibration and resistance to memory-induced sycophancy.
  Repository workflows: Release task definition, schema and dependency-free data loading; Unified five-task answer generation and LLM-judge grading; Memory baseline construction, retrieval and disk-store reuse (agent memory integration).
- `2607.08497` **Unified Scenario Engine** — adaptive/adversarial/tool-mediated stress. Variant: long-horizon multimodal dialogue with episodic visual memory. Repository gap: repository does not establish an end-to-end construction/evaluation workflow.
- `2607.10526` **Personal Agent Sycophancy Benchmark** — stateful personalization and evolving beliefs. Variant: Persistent Sycophancy / Memory Governance.
- `2607.14499` **CEDI** — adaptive/adversarial/tool-mediated stress. Variant: Visual Hallucination Resistance under Contextualized Multi-turn Interaction.
- `2607.17250` **EvolvingWorld** — stateful personalization and evolving beliefs. Variant: Long-horizon role-play simulation with open-schema character and world state co-evolution.
- `2607.20764` **ArbiGraph** — adaptive/adversarial/tool-mediated stress. Variant: Context management (state propagation, selective forgetting, cross-task interference).
- `2607.24368` **InMind** — long-history memory retrieval and use. Variant: Long-term memory retrieval and application under implicit association.
- `2607.24780` **LivingArena** — adaptive/adversarial/tool-mediated stress. Variant: Peer-probing, adaptive test construction, weakness diagnosis, and self-verification.
- `2607.25218` **DebtBench** — interactive social-information dialogue. Variant: Behaviorally Heterogeneous Negotiation Dialogue. Repository gap: repository does not establish an end-to-end construction/evaluation workflow.
- `2607.27816` **PALATE** — stateful personalization and evolving beliefs, interactive social-information dialogue. Variant: Interactive role-playing evaluation with person-aligned user simulation.
- `2608.08160` **NCP-Bench** — stateful personalization and evolving beliefs. Variant: Long-horizon consistency in interactive narratives / Narrative Commitment Preservation (NCP).
- `2608.13606` **MobileMem** — long-history memory retrieval and use, stateful personalization and evolving beliefs. Variant: On-device long-term memory, cross-session reasoning, temporal consistency, knowledge updating, implicit preference inference, and multimodal retrieval.
- `2608.30508` **UtilMem** — long-history memory retrieval and use, adaptive/adversarial/tool-mediated stress. Variant: Memory Utilization. Repository gap: repository does not establish an end-to-end construction/evaluation workflow.
- `2609.11101` **ProMediConv** — interactive social-information dialogue. Variant: Proactive Conversational Agents in Legal Dispute Mediation.
- `2609.13149` **BudgetBench** — stateful personalization and evolving beliefs. Variant: Memory strategy evaluation under fixed active context budgets.
- `2609.18605` **PACT** — adaptive/adversarial/tool-mediated stress. Variant: Rule-following under pressure in regulated enterprise domains.
- `2609.34385` **Memory-Gym** — long-history memory retrieval and use. Variant: Just-In-Time Agent Memory / Runtime Agentic Research.
- `2609.36987` **CypherTurn** — interactive social-information dialogue, adaptive/adversarial/tool-mediated stress. Variant: Conversational Text-to-Cypher generation and multi-turn error management.
  Repository workflows: Benchmark task definition and packaging: per-graph multi-turn session JSON schema and how to extend it; Environment initialization: seven Neo4j 5.15 instances and per-graph data import; Guided protocol evaluation (oracle history, 3 actions per turn); Agentic protocol evaluation (autonomous actions, shared budget, persona user simulator); Grading and oracle checks: metric computation, aggregation, and benchmark integrity validation.

## Minority methods and exclusions

- This domain also includes multi-hop QA, mathematical dialogue, historical/multimodal QA, conversational Text-to-SQL/Cypher, scientific clarification, voice interaction, developmental calibration, legal mediation, sales persuasion, and spatial coordination benchmarks whose multi-turn protocols and state-tracking oracles inform dialogue benchmark construction.
- Several upstream repositories omit end-to-end construction or grading code — specifically RefuteBench 2.0 (2502.18308), TransLaw (2507.00875), Unified Scenario Engine (2607.08497), DebtBench (2607.25218), and UtilMem (2608.30508) — while others publish partial workflows or synthetic data scripts only.
- Pin an exact commit revision, review code and dataset licenses, and verify asset availability before adapting or redistributing any upstream benchmark.

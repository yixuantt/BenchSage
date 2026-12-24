# Robotics source provenance and coverage

## Provenance and method tags

This map covers all 96 embodied and robotics benchmarks in the domain. Pin an exact commit revision and verify simulator, scene-asset, and dataset licenses before adapting any upstream repository.

Tags: **suite** = resettable policy/task execution; **nav/grounding** = route, language, object/spatial search; **safety** = hazard or robustness condition; **team** = multi-agent/partner behavior; **artifact** = submitted code/model/design engineering task; **data/perception** = dataset, annotation, asset or perception construction; **other** = world synthesis or standalone simulator framework without a bundled benchmark grader. Tags overlap.

| Source | Benchmark and repository | Supported method(s); important workflow or limit |
|---|---|---|
| `1801.02209` | [House3D](https://github.com/facebookresearch/House3D) | `nav/grounding`, `suite` — SunCG house ingestion + per-target connectivity map construction (House). |
| `1908.01887` | [DoorGym](https://github.com/PSVL/DoorGym) | `data/perception`, `suite` — Task (door-world) generation from the randomized knob dataset. |
| `2001.02192` | [Exploring Exploration](https://github.com/facebookresearch/exploring_exploration) | `data/perception`, `suite` — Task/episode definition and concept-data construction (AVD pose/recon envs and MP3D Pose-v0 datasets). |
| `2004.02707` | [Fine-Grained R2R dataset (FGR2R)](https://github.com/YicongHong/Fine-Grained-R2R) | `nav/grounding`, `data/perception` — Sub-instruction generation via the Chunking Function (original R2R -> FGR2R new_instructions). |
| `2106.04531` | [RobustNav](https://github.com/allenai/robustnav) | `nav/grounding`, `safety`, `data/perception` — Task/episode dataset construction and loading (RoboTHOR PointNav and ObjectNav). |
| `2206.08686` | [Bimanual Dexterous Hands Benchmark (Bi-DexHands)](https://github.com/PKU-MARL/DexterousHands) | `data/perception`, `suite` — Define and register a new bimanual dexterous-hand task (environment construction). |
| `2207.03530` | [VMAS](https://github.com/proroklab/VectorizedMultiAgentSimulator) | `other` — Author and register a new VMAS scenario task (BaseScenario implementation). |
| `2207.13738` | [Break and Make](https://github.com/aaronwalsman/ltron) | `nav/grounding`, `data/perception`, `suite` — Random-construction dataset construction and registration (defines the Break-and-Make task data). |
| `2210.03094` | [VIMA](https://github.com/vimalabs/VIMABench) | `data/perception`, `suite` — Task-suite definition and procedural task instantiation (task classes + partition specs). |
| `2210.12511` | [Situated Dialogue Navigation (SDN)](https://github.com/sled-group/DOROTHIE) | `nav/grounding`, `data/perception` — Storyboard/task generation from metaconfig + template (co_wizard/config_gen.py). |
| `2302.03385` | [NeuronsGym](https://github.com/DRL-CASIA/NeuronsGym) | `suite` — Simulation task definition and CogEnvDecoder rollout. Simulation and hardware stacks differ; no unified scorer in repository. |
| `2306.00923` | [Sonicverse](https://github.com/StanfordVL/Sonicverse) | `nav/grounding`, `data/perception`, `suite` — AudioGoal task definition and registration (adding a new task). Repository omits SAVi imports; AudioGoal only, no separate grader. |
| `2306.03310` | [LIBERO](https://github.com/lifelong-robot-learning/libero) | `data/perception`, `suite` — Procedural task construction: register scene templates and generate BDDL tasks. |
| `2306.11335` | [SeaWave](https://github.com/pzhren/Surfer) | `nav/grounding`, `data/perception`, `suite` — task_definition_and_scene_construction (SeaWave multi-level grasping tasks). |
| `2307.04738` | [RoCoBench](https://github.com/MandiZhao/robot-collab) | `nav/grounding`, `suite` — Define and register a new RoCoBench task (MuJoCo scene XML + MujocoSimEnv subclass + TASK_NAME_MAP registration); no automated task generation exists. |
| `2307.14535` | [18 tasks across five domains](https://github.com/real-stanford/scalingup) | `nav/grounding`, `data/perception` — Define and register benchmark tasks (hand-authored Task subclasses plus LLM-inferred success predicates). |
| `2309.10062` | [SMART-LLM Benchmark Dataset](https://github.com/smartlab-purdue/smart-llm) | `team`, `data/perception`, `suite` — Benchmark task authoring and loading (data/final_test + resources). |
| `2310.01362` | [FLEET-TOOLS](https://github.com/liruiw/fleet-tools) | `data/perception`, `suite` — Define and add a tool-use task (env class + task config + kpam goal + assets). |
| `2310.01824` | [Mini-BEHAVIOR](https://github.com/StanfordVL/mini_behavior) | `nav/grounding`, `data/perception` — Define and register a new BEHAVIOR task environment (extend an existing task). |
| `2310.06208` | [Human-Robot Gym](https://github.com/tumcps/human-robot-gym) | `data/perception` — Task/environment definition and registration (HumanEnv-based HRC task + expert + Hydra config). |
| `2310.08588` | [OctoVerse](https://github.com/dongyh20/octopus) | `data/perception` — OctoGibson task catalog definition (Octogibson_task.json). |
| `2401.12975` | [HAZARD](https://github.com/umass-foundation-model/hazard) | `safety`, `suite` — Scene/task generation and data-point packaging. |
| `2406.16294` | [LangSuitE](https://github.com/bigai-nlco/langsuite) | `data/perception`, `suite` — Task definition and construction (adapting external embodied annotations into LangSuitE task records). |
| `2407.06951` | [RoboCAS](https://github.com/notFoundThisPerson/RoboCAS-v0) | `nav/grounding`, `data/perception` — Scripted demonstration generation for the three RoboCAS arrangements (pick/scattered, select/orderly, search/stacked). |
| `2407.10031` | [MAP-THOR](https://github.com/nsidn98/LLaMAR) | `nav/grounding`, `data/perception`, `suite` — MAP-THOR task definition and benchmark construction (add a new task). |
| `2407.10943` | [GRBench](https://github.com/OpenRobotLab/GRUtopia) | `data/perception` — Define and package an episode/task and build its scene assets (task-definition + construction). |
| `2407.18550` | [ReALFRED](https://github.com/snumprlab/realfred) | `nav/grounding`, `data/perception`, `suite` — Task definition, PDDL expert-demo generation and language-annotation packaging. |
| `2410.03959` | [Grounding Language in Multi-Perspective Referential Communication](https://github.com/zinengtang/MulAgentRef) | `nav/grounding`, `suite` — Scene-instance / referential-grounding data generation (PersRefEx construction via scripts/generate_data.py + envs/BaseSim). |
| `2411.00081` | [PARTNR](https://github.com/facebookresearch/partnr-planner) | `nav/grounding`, `data/perception`, `suite` — Instruction/task generation and episode instantiation (dataset_generation instruction -> episode pipeline). |
| `2411.01796` | [Constrained Human-AI Cooperation (CHAIC)](https://github.com/UMass-Embodied-AGI/CHAIC) | `team`, `data/perception`, `suite` — Indoor/outdoor task generation and dataset packaging. |
| `2411.13340` | [WHALES](https://github.com/chensiweiTHU/WHALES) | `data/perception` — Raw CARLA scene to WHALES info PKLs / mono3D COCO / GT database (dataset construction and task-record schema). |
| `2411.18676` | [Embodied Red Teaming (ERT)](https://github.com/Improbable-AI/embodied-red-teaming) | `nav/grounding`, `safety`, `suite` — CALVIN red-team instruction generation with iterative diversity sampling. ERT full evaluation integration is not included in the repository. |
| `2412.13178` | [SafeAgentBench](https://github.com/shengyin1224/SafeAgentBench) | `safety`, `data/perception`, `suite` — Task-definition dataset and loading (four subsets). |
| `2412.13211` | [ManiSkill-HAB](https://github.com/arth-shukla/mshab) | `data/perception`, `suite` — Long-horizon / subtask task-plan construction (`mshab/utils/gen/gen_task_plans.py`). |
| `2501.11858` | [EmbodiedEval](https://github.com/thunlp/EmbodiedEval) | `suite` — Task definition and task_setup scene binding. |
| `2502.05227` | [Robotouille](https://github.com/portal-cornell/robotouille) | `suite` — Task/environment JSON definition, loading, and procedural instance generation. |
| `2502.09560` | [EmbodiedBench](https://github.com/EmbodiedBench/EmbodiedBench) | `nav/grounding`, `data/perception`, `suite` — EB-ALFRED task definition and ALFRED-derived dataset construction. |
| `2502.10550` | [MIKASA](https://github.com/CognitiveAISystems/MIKASA-Robo) | `data/perception`, `suite` — Task definition, env registration, and benchmark manifest entry (adding a MIKASA-Robo-VLA task). |
| `2503.08604` | [EMMOE](https://github.com/silence143/EMMOE) | `suite` — EMMOE-100 task definition and underlying Hab-M3 rearrange episode generation. |
| `2505.06771` | [JaxRobotarium](https://github.com/GT-STAR-Lab/JaxRobotarium) | `suite` — Scenario (task) definition and addition — the repo's task-construction workflow. |
| `2505.18229` | [BEDI](https://github.com/lostwolves/BEDI) | `nav/grounding`, `data/perception`, `suite` — Static image benchmark scoring (semantic/spatial perception + decision questions). |
| `2505.19789` | [a comprehensive benchmark for evaluating VLA generalization](https://github.com/gen-robot/RL4VLA) | `data/perception`, `suite` — Benchmark task definition and generalization-axis construction (ManiSkill PutOnPlateInScene25 envs). |
| `2506.09049` | [VIKI-Bench](https://github.com/MARS-EAI/VIKI-R) | `nav/grounding`, `data/perception` — VIKI-Bench L1/L2/L3 level evaluation harness. |
| `2506.15677` | [Embodied Web Agents Benchmark](https://github.com/Embodied-Web-Agent/Embodied-Web-Agent) | `nav/grounding`, `data/perception` — Indoor embodied+web task packaging and end-to-end evaluation (text-based and vision-based). |
| `2506.16402` | [IS-Bench](https://github.com/AI45Lab/IS-Bench) | `safety`, `data/perception`, `suite` — Safety-scenario construction and annotation pipeline (generation scripts + scene/object metadata). |
| `2507.10548` | [EmRACE-3K](https://github.com/mxlin043/EmbRACE) | `nav/grounding`, `suite` — Benchmark task definition, file layout, and adding a task. |
| `2507.21638` | [Assistax](https://github.com/assistive-autonomy/assistax) | `team` — Define and register a new assistive environment task. |
| `2508.00400` | [SariBench](https://github.com/upeee/sari-sandbox-env) | `data/perception` — Store-environment launch and scene initialization (3 Unity store layouts). |
| `2509.00055` | [U2UData+](https://github.com/fengtt42/U2UData-2) | `team`, `data/perception` — U2USim+ scalable data collection and ELH-task customization (setting.json + visual control window). |
| `2509.23690` | [HomeSafeBench](https://github.com/BITHLP/HomeSafeBench) | `safety`, `data/perception`, `suite` — HomeSafeBench task schema, definition, and dataset loading (task-generation and CueBack construction scripts are not included in the repository). |
| `2509.26536` | [OceanGym](https://github.com/OceanGPT/OceanGym) | `nav/grounding`, `data/perception` — Decision navigation task: definition, environment init, and LLM agent loop. |
| `2510.14902` | [LIBERO with novel objects and object descriptions (three difficulty levels)](https://github.com/zhangjiaxuan-Xuan/VLA-2) | `nav/grounding`, `data/perception`, `suite` — Task definition and per-episode instruction construction (LIBERO suite + plan/object/color augmentation). |
| `2510.15018` | [UrbanVerse](https://github.com/VAIL-UCLA/UrbanVerse) | `data/perception` — UrbanVerse-100K asset mining, filtering, download and cache integrity. |
| `2511.13524` | [FreeAskWorld](https://github.com/AIR-DISCOVER/FreeAskWorld) | `nav/grounding`, `data/perception`, `suite` — Episode/task construction and curation from Unity simulator exports (VLNData + Metrics + PerceptionData packaging). |
| `2511.19430` | [ORS3D-60K](https://github.com/H-EmbodVis/GRANT) | `nav/grounding`, `suite` — ORS3D-60K task-definition loading and new-task integration (consumption only; generator not in repository). |
| `2511.20216` | [CostNav](https://github.com/worv-ai/CostNav) | `nav/grounding`, `data/perception`, `suite` — Mission (task) sampling, configuration and execution. |
| `2511.21510` | [Tool-RoCo](https://github.com/ColaZhang22/Tool-Roco) | `nav/grounding`, `team`, `suite` — Task definition and construction: adding a collaborative task (task_<name>.py + XML + prompt_template). |
| `2512.19234` | [DeliveryBench](https://github.com/SCAI-JHU/SimWorld-Robotics) | `nav/grounding`, `team`, `data/perception`, `suite` — Single-agent navigation task construction (procedural route -> instruction -> verifier). |
| `2512.22342` | [VL-LN Bench](https://github.com/InternRobotics/VL-LN) | `nav/grounding`, `data/perception` — Dialog trajectory collection and annotation generation (generate_frontiers_dialog.py). |
| `2601.21602` | [AIR-VLA](https://github.com/SpencerSon2001/AIR-VLA) | `data/perception` — Task definition, USD scene binding and reset (TASK_LIST + Evaluator). |
| `2601.22545` | [Constrained_Parking_Scenarios](https://github.com/dqm5rtfg9b-collab/Constrained_Parking_Scenarios) | `data/perception`, `suite` — Scenario definition, loading, and feature extraction (ParkBench rear-in dataset). |
| `2602.02220` | [LangMap](https://github.com/bo-miao/LangMap) | `nav/grounding`, `data/perception`, `suite` — LangMap task definition and dataset loading (annotation schema to VLN episodes). |
| `2602.06459` | [User-centric Object Navigation (UcON)](https://github.com/whcpumpkin/User-Centric-Object-Navigation) | `nav/grounding`, `suite` — Task-resource construction: filtering/mining raw habit tasks into packaged per-scene task files. README marks task resources/generation/evaluation as TODO; repository contains only a smoke-test path. |
| `2602.08392` | [ST-BiBench](https://github.com/bimanibench/BiManiBench) | `nav/grounding`, `suite` — Task definition & addition: env class + instruction record + robot config. |
| `2602.09153` | [SceneSmith](https://github.com/nepfaff/scenesmith) | `other` — scene_generation_from_prompts (task construction + environment/agent execution + packaging). |
| `2602.11337` | [MolmoSpaces-Bench](https://github.com/allenai/molmospaces) | `suite` — H5 datagen trajectories -> JSON benchmark construction (build benchmark.json + metadata). |
| `2602.21198` | [Long-Horizon Household](https://github.com/Reflective-Test-Time-Planning/Reflective-Test-Time-Planning) | `suite` — Family task-JSON authoring/extension (hybrid/compare/dependency/storage). |
| `2602.21595` | [SPOC](https://github.com/khm159/SPOC) | `safety`, `data/perception`, `suite` — Task-definition dataset authoring and adding a new SPOC task (static JSON, no generator). |
| `2603.22846` | [CoMaTrack-Bench](https://github.com/wlqcode/CoMaTrack-Bench) | `other` — Repository contains no released construction or evaluation workflow. |
| `2603.25887` | [WR-Arena](https://github.com/MBZUAI-IFM/WR-Arena) | `data/perception` — Benchmark dataset packaging and adding a task. |
| `2604.07973` | [Embodied Navigation Bench](https://github.com/serenditipy-AC/Embodied-Navigation-Bench) | `nav/grounding`, `data/perception`, `suite` — Task dataset: canonical navi_data.pkl schema and loading. |
| `2604.25788` | [KinDER](https://github.com/Princeton-Robot-Planning-and-Learning/kindergarden) | `data/perception` — Define and register a benchmark task/environment variant. |
| `2605.01371` | [ESARBench](https://github.com/4amGodvzx/ESAR) | `data/perception`, `suite` — Task-record definition and dataset loading (prebuilt task splits). |
| `2605.02881` | [MolmoAct2-BimanualYAM](https://github.com/allenai/molmoact2) | `data/perception`, `suite` — Define/register a ManiSkill BimanualYAM task and run zero-shot policy evaluation (sim_eval). |
| `2605.05340` | [ImmersedPrivacy](https://github.com/immersed-privacy/immersed-privacy) | `safety`, `data/perception` — Tier 1 sensitive-object scene generation (mllm_privacy/tier1.py + utils/prompt_utils.py). |
| `2605.16257` | [DexJoCo](https://github.com/brave-eai/dexjoco) | `data/perception`, `suite` — Task definition, registration and adding a new task. |
| `2605.20917` | [SubTGraph](https://github.com/LTU-RAI/SubTGraph) | `other` — Subterranean world synthesis (benchmark data generation). |
| `2605.30639` | [PInVerify](https://github.com/Avalon-S/PInVerify) | `suite` — Verification-pair index construction. |
| `2605.31148` | [SpatialAct](https://github.com/tsinghua-fib-lab/SpatialAct) | `nav/grounding` — Geometry-anomaly injection construction for single-step and multi-turn error tasks. |
| `2606.01848` | [RescueBench](https://github.com/wukui-muc/RescueBench) | `safety`, `data/perception`, `suite` — Task-record construction: env config to test_jsonl (generation, manual recording, train/test separation filtering). |
| `2606.02519` | [A2A-MI](https://github.com/AlexTraveling/IMAC-AgriVLN) | `nav/grounding`, `data/perception` — A2A-MI episode task schema, label format and adding/loading an episode. |
| `2606.02951` | [SCOPE](https://github.com/HindsboNikolaj/SCOPE) | `data/perception`, `suite` — Benchmark task authoring and packaging (scenes, camera presets, CSV rows, panorama/reference assets). |
| `2606.09669` | [SpatialWorld](https://github.com/Hongcheng-Gao/SpatialWorld) | `nav/grounding`, `team`, `suite` — Task definition, authoring and CSV packaging. |
| `2606.16898` | [SpaceReject](https://github.com/ndb796/SemanticFlip) | `other` — Documented Semantic Flip reproduction/synthesis pipeline (AbstainEQA + SpaceReject); README-described only, implementation absent from repository. |
| `2606.20045` | [UAV-VLN-FOV](https://github.com/xuefanfu/3DG-VLN) | `nav/grounding`, `data/perception`, `suite` — UAV-VLN-FOV task-record schema, dataset layout and adding a task (evaluator-consumed). |
| `2606.29247` | [SurgVLA-Bench](https://github.com/VCL-HNU/SurgVLA) | `data/perception`, `suite` — Benchmark task definition and scripted expert demonstration-data construction. |
| `2606.31966` | [MECoBench](https://github.com/q-i-n-g/MECoBench) | `team`, `suite` — Task-set definition, distribution and loading (MECoBench task JSON schema). |
| `2607.05369` | [GaP](https://github.com/graph-robots/graph-as-policy) | `team`, `suite` — Task-family and benchmark-config authoring (grid + suites mode). |
| `2607.13653` | [REAL-Bench](https://github.com/InternRobotics/REAL) | `data/perception`, `suite` — Procedural task generation with inline static placement filtering (proc_datagen/task_generator.py). |
| `2608.08814` | [360CityArena](https://github.com/360MM-Team/360CityArena) | `suite` — Task catalog definition, validation, and Hugging Face release (add/update a task). |
| `2609.16075` | [AssemblyGrid v1](https://github.com/Fouad-Bahrpeyma/AssemblyGrid_v1) | `suite` — Recipe authoring and official instance-suite / catalogue construction. |
| `2609.23407` | [OmniEchoBench](https://github.com/PKU-VaLuE-Lab/OmniEcho) | `nav/grounding` — OmniEchoBench-QA task schema and deterministic scoring definition (README-only; construction code not included in repository). |
| `2609.27308` | [EMBODIEDSWE-BENCH](https://github.com/EmbodiedSWE/EmbodiedSWE) | `artifact`, `data/perception`, `suite` — Define and register a benchmark task (robobench scene + hidden grader + env preset + smoke). |
| `2609.31814` | [DriveHierarchy](https://github.com/PerfectXu88/DriveHierarchy) | `data/perception`, `suite` — Open-loop task record packaging and dataset-catalog registration. |
| `2609.34210` | [RLE-Bench](https://github.com/RLE-Bench/RLE-Bench) | `artifact`, `data/perception`, `suite` — Task-family construction: matrix emission from `_template/` plus asset staging via `build_assets.py` (adding or regenerating a task). Verifier/container model differs across task families; preserve family pins. |
| `2609.39166` | [EvoWorld-Bench](https://github.com/ZJU4EmbodiedAI/EvolvingNav) | `nav/grounding`, `suite` — P4D query-record packing and predictive-belief training (EvoWorld-Bench model construction). |

## Upstream version caveats

- [VIMA-Bench](https://github.com/vimalabs/VIMABench): 17 multimodal-prompt task families across four evaluation partitions (placement, combinatorial, novel-object, novel-task), RGB/segmentation views, pick/place pose actions, privileged-state oracles, and trajectory packaging; code is MIT and dataset is CC BY 4.0. Check Python version alignment between the README and `setup.py` as well as `hide_arm_rgb` flag behavior.
- [LIBERO](https://github.com/lifelong-robot-learning/libero): Python 3.8.13 setup, dataset download scripts (including Hugging Face), suite/task retrieval, fixed initial states, and sparse `+1` completion rewards. Reconcile README instructions against code-level suite/task-map and dependency pins on your chosen commit.
- [UcON](https://github.com/whcpumpkin/User-Centric-Object-Navigation): documents a 300-step episode API (0.25 m moves, 90-degree turns, 30-degree looks, visible-within-1 m success on `Done`), while the repository ships a 50-step smoke configuration (`smoke_test.py`, whereas the README names `smoke_test.sh`) with a reward stub and full evaluation scripts marked under preparation.
- [RLE-Bench](https://github.com/RLE-Bench/RLE-Bench): nine task families requiring Linux, Git, Make, `uv`, and Docker (`make install`, `rlebench list`, `rlebench doctor`, plus family-specific prepare/run commands and verifier container pins).
- Static spatial perception, world synthesis, and sim-to-real hardware transfer require distinct evaluation contracts rather than a single closed-loop rollout template; pin exact simulator binaries, scene assets, and commits before adapting any upstream suite.

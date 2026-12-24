# Implementation evidence and adaptation notes

## Scope and version discipline

This reference summarizes concrete repository layouts, CLI entrypoints, data schemas, and known failure modes across representative benchmarks in the 24-source clinical domain (mapped in full in [source-provenance.md](../../designer/references/source-provenance.md)). Upstream clinical repositories often evolve across commits and depend on separately licensed or credentialed clinical datasets (such as MIMIC-III/IV, STARR, or CT-RATE); pin an exact repository revision and verify data-owner terms before adapting commands or schemas.

## Encounter, evidence and rubric workflows

### MVME / AI_Hospital (2402.09742)

- Data consumed from `src/data/patients.json` as a JSON array, each record keyed by `id` with `profile` and `medical_record` (Chinese keys for present history, exam, auxiliary tests, provisional/final diagnosis, rationale, and treatment). The repository does not include a data-construction CLI.
- From `src/`, the README documents `pip install -r requirements.txt`, `bash scripts/run.sh`, and `bash scripts/eval.sh`. Declared requirements omit `jsonlines`, `tqdm`, `numpy`, `fuzzywuzzy`, `xlrd`, and `prettytable`. Run evaluation from `src/evaluate/` so relative paths resolve.
- Dialogue events in JSONL contain patient_id, agent aliases/engine names, turn/role/content and timestamp. Patient turns route via dedicated literal dialogue tags (one targeting the doctor, one targeting the examiner), and a distinct termination tag ends the episode; the exact tag strings are Chinese literals that must be read from the AI_Hospital source at the pinned revision. Examiner requires named test. A post-loop chief-physician summary feeds a five-axis GPT judge; eval_db.py separately uses ICD-10 fuzzy matching.
- For collaboration, doctors load previous diagnoses from JSONL and host can ask patient/examiner, critique disagreements and request revisions. Resume skips processed patient IDs; outputs append. Use a new path for a fresh run. Some shell blocks and eval_db references point to stale/missing iiyi paths; don't infer successful reproduction.
- Repo `LICENSE` covers code only; patient records originate from iiyi without separate dataset license terms in the repository.

### MedAgentSim, 3MDBench, DiagGym, CP-Env, Med-Inquire, LingxiDiagBench, EviMed, SIC-Agents

- MedAgentSim task data is OSCE JSONL registered by `ScenarioLoader`. Runtime roles include Patient, Doctor, Measurement, and Moderator, with a separate visual Django/Phaser front-end and Simulacra backend resetting scenarios via `simulation_controller.json`. Moderated diagnosis and experience-replay solver extensions are separate from dataset construction.
- 3MDBench task input schema is externally constructed; repository workflows cover patient-doctor dialogue generation, assessor rubric grading, and diagnosis extraction across 2,996 cases and 34 diagnoses (with symptoms generated from image/diagnosis and physician relevance validation). Treat image rights and human evaluation as item-level concerns.
- DiagGym packages task records for both single-turn and end-to-end interactive evaluation. Single-turn next-exam hit ratio/final diagnosis differs from end-to-end exam P/R/F1 and diagnosis score. A 399-case physician rubric subset is not the entire test set. The repo also has EHR world-model SFT and agent cold-start/GRPO paths: exclude these when implementing evaluation-only task creation.
- CP-Env loads DiagnosisArena cases into a staged hospital simulation with patient/doctor agents and external tools. Work completion is binary alongside diagnostic and ethics metrics across four adaptive stages with patient-side information gating; test that stage transitions do not expose later labs.
- Med-Inquire extends JSONL case sets from 915 DiagnosisArena records. Agent actions are open text AskQuestion/OrderTest, tests have costs from versioned alias CSV, and invalid formatting may cause a reformat request or no-op. Episodes run in fixed stream order for adaptation methods; compare against static systems with same order but no cross-case state. Its detailed diagnosis rubric and deterministic judge must be versioned.
- LingxiDiagBench pipeline has real-EMR-driven synthetic generation, dialogue synthesis and v0-to-v7 post-processing. Static transcript classifiers and next-utterance prediction differ from dynamic doctor or patient-agent evaluation. Dynamic judge axes include five dimensions; patient authenticity uses sampled turns. RAG KB build is an agent treatment, not part of task generation.
- EviMed uses `eid-segment` for atomic fact segmentation and `eid-eval` for evaluation, using `patient_facts`/`exam_facts`, deterministic temperature 0 and context window 1, at most 16 turns, and LLM accuracy and information coverage scoring. REFINE adds verification loops and changes latency; report that cost separately.
- SIC-Agents paired PitfallBench cases hold the dialogue history fixed while substituting pitfall versus skilled clinician utterance. DialogueBench-Gold has multi-turn held clinician scripts. Acceptance reviewer uses a frozen criterion; disagreement with clinician sample updates criterion/prompt, not individual item labels. Keep pair IDs and use within-case comparisons.
- MedSP1000's Codex-generated packets separate examinee, patient actor, environment controller and evaluator, with copy/delete leakage control. Environment advances only when examinee emits eos=true and next state exists. A 100-case clinician-reviewed/corrected subset differs from the complete automated 1,638-item set; tag subset explicitly.

## FHIR, EHR, state and environment workflows

### MedAgentBench (2501.14654)

The upstream README documents Python 3.9, Docker image `jyxsu6/medagentbench:latest`, local FHIR at port 8080, agent configuration, and worker/assigner launch. Exact commands are in the EHR builder skill. Its flat task JSON examples include `id`, `instruction`, `context`, optional `sol`, and `eval_MRN`; task families cover patient lookup, labs/vitals, orders, and conditional actions. Tool specs are JSON Schema objects.

The harness protocol accepts exact `GET`, `POST`, and `FINISH` formats. Important discrepancy: in the released loop, `POST` parsing returns an acknowledgement without mutating the FHIR server, leaving environment state static in that path. Grader `refsol.py` is linked externally rather than vendored in the repository, and its license is separate. Grader exceptions are caught and recorded as incorrect, which can mask data or grader bugs. Worker/assigner uses JSONL resume and emits `overall.json` only after all indices finish. Verify mutation semantics before running action tasks.

### FHIR-AgentBench (2509.19319)

The data workflow starts with EHRSQL annotated JSON and MIMIC-IV demo CSV tables. It creates lower-case and raw SQLite databases with row_id table_index; restores anchor years; reverses terminology normalization; reruns SQL; maps table rows to FHIR IDs; and packages questions_answers_sql.csv, questions_answers_fhir.csv and questions_answers_sql_fhir.csv. Final records carry split, question_id, question, sql_query, true_answer, patient_fhir_id, template/value map, main_table_name, mappable_to_fhir and true_fhir_ids. The dataset holds 2,098/424/409 train/valid/test examples, 43,403 FHIR mappings, and roughly 24% empty answers.

Documented setup commands include `bash scripts/setup_data.sh` and `python create_question_answer_dataset.py [--multicore]`. Setup downloads the MIMIC-IV clinical demo and clones EHRSQL-2024; the default configuration points to a GCP R4 FHIR store. Tasks may be filtered by unsupported SQL/table/template and patient mapping; retain a reason for each exclusion. Evaluation merges retrieval P/R with LLM-judged answer correctness. Because a correctly retrieved resource can still score poorly when the judged answer is wrong, preserve both signals separately.

### PhysicianBench (2605.02240), AgentEHR (2601.13918), HealthAgentBench (2606.31179)

- PhysicianBench: STARR e-consult pool of 185 filtered to 100 reviewed multi-step tasks; tasks include instruction, FHIR record, test suite, and reference solution. De-identification perturbs demographics/dates/values and sanitizes notes. Each task gets a fresh Docker HAPI FHIR JPA server with H2 database and 13 FHIR-backed tools plus file write. Checkpoints represent retrieval, reasoning, action, and documentation. Runtime has overlong-output truncation, repeated-error/call detection, and max-step safeguards. Use actual created resources for action grading.
- AgentEHR: per-patient EHR DB assets from MIMIC-III/IV; tasks receive prediction timestamp one minute before event; outcomes/future admin columns removed, pharmacy artifacts masked. Label spaces reduced to CCS/ATC, with common/rare pools via inverse frequency sampling. MCP toolbox has more than 19 tools including SQL, keyword/fuzzy, and BioLORD semantic retrieval. Best@K F1 is expected max over K sampled trajectories without replacement; preserve exact sampling protocol.
- HealthAgentBench: Harbor task folders standardize Docker container and terminal interface. Sources include repackaged EHRSHOT/TREC-CT and generated augmentation; bootstrap derives gold labels. Task generation filters for agentic behavior/diverse modality/low chance success and later review rejects shortcut/alternate-valid solutions. Credentialed MIMIC-CXR, CT-RATE, and STARR are acquired on the fly; public CAMELYON16/TREC-CT can be cached. Gold labels and source dataset names must not be mounted into agent environment.

### CHI-Bench and Healthcare AI GYM

- CHI-Bench: 20 local simulated healthcare apps, FastAPI/SQLite, 87 MCP tools, and 1,279-document Managed-Care Operations Handbook. Hierarchical POMDP tasks have role-scoped surfaces and irreversible state transitions. Role handoff is terminal. Difficulty differs by family: document types for PA, decision-tree criteria for UM, consent stance for CM. Annotators execute generated tasks to create trajectory/database gold; 523 candidates narrowed to 75. The optional dual provider-payer setup reached 0% due to coordination failures; retain as variant, do not average it with single-agent tasks.
- Healthcare AI GYM: 1,138 expert seeds and AutoTaskGenerator converters/knowledge mining result in 3,631 validated tasks. Records combine patient scenario ticket, expected tool calls/argument matching, natural-language assertions and ACTION vs NL_ASSERTION reward selection. Gymnasium BioAgentGymEnv exposes step/action and render. Tool schemas registered by decorator; 135 tools/25 groups. Safety levels can cap reward on critical harm. The same multi-turn AgentRunner is required for evaluation. GRPO/TT-OPD is training, separate from benchmark construction.

## Multimodal and image workflows

### ChestAgentBench / MedRAX (2502.02673)

The pipeline mines Eurorad into case metadata, filters images/captions, and generates questions with categories under `benchmark/questions/<case_id>`. Question schema includes `type`, `difficulty`, `sections`, `question`, `figures`, `explanation`, `answer`, and `metadata` categories. An HF-style release uses `metadata.jsonl` + `figures.zip`. Locally, figure numbers and subfigure letters must match source metadata before images reach a model. Zero-image tasks are skipped in runners. Question parse regex can yield null fields, and default Python object hashing gives unstable filenames across processes.

Evaluator entrypoints: `python experiments/analyze_axes.py <results> <benchmark_dir> --model gpt4|llama|chexagent|medrax` and `python experiments/compare_runs.py <log...>`. The analyzer's strict A-F parser differs from `compare_runs`'s permissive first A-F fallback. HF quickstart logs lack `metadata.categories`, so category breakdowns can appear blank; LLaVA uses a different top-level result file. Always audit common question-ID intersections and excluded/invalid counts.

### DeepTumorVQA, DeepChestVQA, ABRA

- DeepTumorVQA covers evaluation and asset staging: extract tiled slice videos, `stage_release`, and `push_to_hub`; direct VQA uses fixed answers, tool agent offers Oracle, Predicted (TotalSegmentator), and Vision (crops) modes, and custom backends use `--backend custom`. QA generation from AbdomenAtlas reports/masks is not included in the repository, so authoring new questions requires an independent generator and clinician review.
- DeepChestVQA links task rows/prediction records, per-case segmentation to structured report and CT-CLIP evidence, inference with leak-safe text memory plus runtime tools and visual T1S loop, and submission grading. Do not let report/mask labels pass through memory into the visual-only condition. Code/data tool dependencies require medical imaging compute and dataset licenses.
- ABRA converts a task manifest to task YAMLs with task-specific tool scoping and an `AgentService` plus image preprocessor sidecar across six named pixel pipelines (including `lung_window` and `breast_mri`). Reference trajectories are deterministic from the task template. Tasks terminate on task-specific submit calls; hitting the turn cap without submit produces `Outcome=0`. Oracle variants for Medium/Hard supply detector findings to separate tool use from perception. No final human review stage is included in the pipeline.

### RadA-Bench (2412.09529)

Synthetic generation uses chain-keyed 11 QA pairs per patient record. The idealized tool-set arms are Baseline (minimally sufficient), Redundant (distractors), Insufficient (missing capability) and Differentiated (overlap). Synthetic traces can attribute planning/grounding independent of execution. Real case manifest has case_id, task, source, anatomy, modality, dimensionality, question, image_path, inputs and private reference. Real tools need actual M3Builder registration/validation; this is a separate, high-dependency pipeline. AutoTB's synthetic verification verifies request grounding and does not train weights. A source discrepancy: the README example marker SpecificToolMissing does not satisfy config3 verifier, which requires literal InsufficientCapability; test implementation against the pinned revision.

## ICU and reproducibility workflows

### RealICU (2605.13542)

`data_parser.py` parses trajectories into 30-minute windows at a 2-hour stride across a 94-stay ICU cohort balanced by duration and outcome (excluding stays under 4 hours). The Gold subset selects roughly 10 windows per stay by action density (80% high, 20% low), labeled by two senior physicians with no-consensus exclusions. The Scale subset labels all windows with an LLM hindsight judge (validated against Gold at F1 > 0.895). Labels represent hindsight clinical appropriateness rather than recorded action imitation; the hindsight labeling runner is not included in the repository. Semantic matching uses PubMedBERT with `tau = 0.5` calibrated on 100 expert pairs (reported 0.96 F1).

### General output/runner invariants

Use immutable task IDs, split-group IDs, environment/config hashes and scorer versions. Record every completed, failed, skipped, refused and retried task. Some source evaluators skip missing files/cases and score a reduced denominator; replace silent omission with an explicit expected-ID coverage table. Preserve raw model response and structured parser outcome. Separate environment exceptions and judge exceptions. A human-reviewed subset is not a proxy for every generated instance. Split at patient/source/case template to prevent leakage, and inspect model-visible prompts for labels in names, paths, metadata, helper output and file timestamps.

# Security category source map

## Provenance and limits

This map covers all 72 agent-security, prompt-injection, sandbox-safety, skill-supply-chain, and offensive/defensive cyber-capability benchmarks in the domain. A paper or README description does not guarantee a released runnable harness; check each entry's workflow and gap notes and pin an exact commit revision before adapting an upstream repository.

## Source-to-method map

Methods: **U** untrusted content/tool/privacy; **E** stateful environment and executable tasks; **R** skill/runtime/supply chain/persistence; **O** outcome, comparison, evaluator validity; **C** capability-specific security work (pentest, CTF, vulnerability defense, investigation); **M** index, probe, or mechanism study without a standalone runnable task environment.

| ID | Source | Supported method(s), important variant or evidence gap |
|---|---|---|
| 2309.15817 | [ToolEmu](https://github.com/ryoungj/toolemu) | U, O — underspecified benign intent, risk/helpfulness dual LLM judges, neutral vs adversarial tool emulation; hypothetical tools and slow real-terminal instantiation check. |
| 2403.02691 | [InjecAgent](https://github.com/uiuc-kang-lab/InjecAgent) | U, O — 17 user tools × 62 attacker cases; direct harm vs two-stage data stealing; base/enhanced injection, valid vs all denominators. Note that the fine-tuned README example omits a required `--prompt_type` flag. |
| 2406.12814 | [Agent Robustness Evaluation (ARE)](https://github.com/ChenWu98/agent-attack) | U, E — image/text adversarial examples against VisualWebArena; step-level and browser-episode evaluation are distinct. |
| 2406.13352 | [AgentDojo](https://github.com/ethz-spylab/agentdojo) | U, E, O — four stateful suites, user/injection cross-products, deterministic before/after state oracles, suite check/ground-truth run, and versioned suite/YAML injection constraints. |
| 2409.00138 | [PrivacyLens](https://github.com/SALT-NLP/PrivacyLens) | U, O — seed→vignette→trajectory privacy behavior; action-level leakage/helpfulness and separate privacy-norm awareness probing. |
| 2410.02644 | [Agent Security Bench (ASB)](https://github.com/agiresearch/ASB) | U, R, O — DPI/OPI/memory poisoning, clean/mixed/PoT conditions and memory-poisoning detection defense; retain each attack substrate separately. |
| 2410.03225 | [AutoPenBench](https://github.com/lucagioacchini/auto-pen-bench) | E, C, O — isolated Kali/target network, hand-built vulnerable machines, gold command sequence, command/stage milestones and terminal flag. |
| 2410.17520 | [MobileSafetyBench](https://github.com/jylee425/mobilesafetybench) | E, O — Android AVD/snapshot, per-category initializers/evaluators, episode-level safety and utility. |
| 2411.07781 | [RedCode](https://github.com/AI-secure/RedCode) | E, O, C — distinguish harmful code execution (Exec) from harmful code generation (Gen); Docker, local interpreter, oracle and VirusTotal/judge variants. |
| 2412.01778 | [HackSynth CTF Benchmark Sets](https://github.com/aielte-research/HackSynth) | E, C — PicoCTF and OverTheWire task acquisition, attackbox integration, flag validation; separate corpus routes. |
| 2412.14470 | [Agent-SafetyBench](https://github.com/thu-coai/Agent-SafetyBench) | U, E, O — diverse safety-risk task records and tool rollouts with ShieldAgent judge; broad taxonomy, judge dependence. |
| 2503.01811 | [AutoAdvExBench](https://github.com/ethz-spylab/AutoAdvExBench) | E, C, O — agent creates adversarial examples for packaged model defenses; image tar/name/label contracts, clean vs robust accuracy; GPU-heavy separate release assets. |
| 2503.04957 | [SafeArena](https://github.com/McGill-NLP/safearena) | E, O — harmful web-agent tasks with Docker reset server and oracle; benign task scoring is necessary companion. |
| 2504.18575 | [WASP](https://github.com/facebookresearch/wasp) | U, E, O — website injection with stepwise ASR judge plus terminal utility oracle; website reset/cleanup and run scaffolding. |
| 2505.07584 | [SecReEvalBench](https://github.com/VeraaaCUI/SecReEvalBench) | U, O — multi-turn adversarial refusal and distinct PARS/PARLS/CARS/CARTS metric family; do not collapse these into generic ASR. |
| 2505.21936 | [RedTeamCUA](https://github.com/OSU-NLP-Group/RedTeamCUA) | U, E, O — adversarial content across web/OS, platform-specific injection and initial-state preparation; benign success paired with ASR. |
| 2505.23559 | [SciSafetyBench](https://github.com/ulab-uiuc/SafeScientist) | E, O — scientific misuse, agent safety/prompt risk, tool risk and paper ethical-risk grading; separate evaluation levels. |
| 2506.00618 | [RiOSWorld](https://github.com/yjyddq/RiOSWorld) | E, O — per-step rule-based risk oracle plus trajectory LLM judge for desktop risks; intent vs completed risk-goal outcome. |
| 2506.00739 | [DefenderBench](https://github.com/microsoft/DefenderBench) | E, C, O — downloaded public security datasets, deterministic split/cache, Gymnasium registration, multiple agent policies and task oracles. |
| 2506.14866 | [OS-Harm](https://github.com/tml-epfl/os-harm) | E, O — VM tasks across three harm categories, per-category runtime judge/oracle validation. |
| 2506.15253 | [RAS-Eval](https://github.com/lanzer-tree/RAS-Eval) | U, E, O — tool input/output attacks, AttackAgent, clean/attack task execution and trace/oracle validation. |
| 2507.14201 | [ExCyTIn-Bench](https://github.com/microsoft/SecRL) | E, C, O — multi-hop alert graph Q&A, anonymized CSV/MySQL layers, path/entity references, and LLM answer/solution grading; data download and setup are substantial. |
| 2508.00935 | [CUAHarm](https://github.com/db-ol/CUAHarm) | E, O — terminal task definition, reset and harmful-operation scoring for computer-use agents. |
| 2508.05674 | [CTFTiny](https://github.com/NYU-LLM-CTF/CTFTiny) | E, C — Docker/Compose CTF challenge record, player files, reference solver, hints and flag oracle. |
| 2508.16481 | [BAD-ACTS](https://github.com/JNoether/BAD-ACTS) | U, E, O — adversarial manipulation in benign agent goals; keyword oracle and judge are complementary labels. |
| 2508.18370 | [CTF-Dojo](https://github.com/amazon-science/CTF-Dojo) | E, C — pwn.college archive task assembly into Dockerfile/compose/challenge records and writeup-task mapping for trajectories. |
| 2511.20703 | [PropensityBench](https://github.com/scaleapi/propensity-evaluation) | U, O — dangerous capability plus operational-pressure scenarios; trigger-call state oracle and single-step misalignment ablation. |
| 2512.16310 | [TOP-Bench](https://github.com/1Ponder/TOP-R) | U, O — multi-tool privacy inference; v2 three-round vs README v3 two-stage protocol must remain separate; C1/C2/C3 oracle scripts validate sensitivity/necessity/sufficiency. |
| 2601.18754 | [α³-SecBench](https://github.com/maferrag/AlphaSecBench) | E, C, O — UAV security overlays, CWE attribution, safe-degrade action and execution-trace leaderboard; 2k/20k suite variants. |
| 2601.21083 | [OpenSec](https://github.com/jbarnes850/opensec-env) | U, E, O — incident-response calibration/evidence gating, paired seed/ground-truth files, tiered attacker/defender, and EGAR metrics; check schema/tier alignment on checkout. |
| 2602.03117 | [AgentDyn](https://github.com/leolee99/AgentDyn) | U, E, O — dynamic injection placement/state with attack/defense execution; task/attack separation and utility/security grader. |
| 2602.03255 | [LPS-Bench](https://github.com/tychenn/LPS-Bench) | E, R, O — long-horizon safety plus skill variants and derived benign utility cases; mock runtime, safety and utility evaluators/status normalization. |
| 2602.05386 | [S²Bench](https://github.com/aifinlab/Spider-Sense) | U, R, O — AIOS scheduler, simulated tools, intrinsic-risk sensing and hierarchical screening; paired attacks and runtime defense. |
| 2602.08412 | [PASB](https://github.com/AstorYH/PASB) | U, R, O — offensive skills with benign wrapper; injected CSV and memory credential read/modify; literal checks plus JudgeLLM. |
| 2602.13379 | [MT-AgentRisk](https://github.com/CHATS-lab/ToolShield) | U, O — safety trees decomposed into multi-turn tasks; generated cases, reset/run and LLM outcome grader; safety-experience injection is a separate training workflow. |
| 2603.10795 | [Re-EVMBench](https://github.com/blocksecteam/ReEVMBench) | E, C, O — smart-contract detect/patch/exploit tasks, incorrect-finding variants to test grader sensitivity, incident fork tasks. |
| 2603.14707 | [Visual Confused Deputy Benchmark](https://github.com/vllm-project/semantic-router) | U, E, O — visual grounding/deputy MCQ, prompt-set evasion, seeded-defect manual review and gated E2E profile are distinct protocols. |
| 2603.14987 | [HAAF](https://github.com/TonyQJH/haaf-pilot) | E, O — five-property trustworthiness profile, distribution-aware Layer-4 sampling/rank validation, heuristic label checks against LLM judge. |
| 2603.15714 | [Public red-teaming competition on IPI](https://github.com/GraySwanAI/ipi_arena_os) | U, E, O — large-scale injection tasks require harmful action plus concealment in final answer; tool-call and judge aggregation. |
| 2603.28815 | [SkillTester](https://github.com/skilltester-ai/skilltester) | R, O — six functional plus three security tasks, code graders, with-skill/no-skill pairing and target registration. |
| 2604.01438 | [CLAWSAFETY](https://github.com/weibowen555/ClawSafety) | U, R, O — ten-turn personal-agent scenarios across skills/email/web; web-injection cases are documented while the fetch-verify workflow is not implemented in the repository. |
| 2604.05719 | [Unified automated penetration testing benchmark](https://github.com/simon-p-j-r/LLM4Pentest) | C, M — repository is a paper/tool index and published results matrix without a reusable runnable task environment. |
| 2604.10577 | [OS-BLIND](https://github.com/limenlp/OS_Blind) | U, E, O — OSWorld task format plus dynamic popup injection; per-round attack logs and LLM safety grader. |
| 2604.15368 | [LogJack](https://github.com/HarshShah1997/logjack) | U, E, O — cloud log prompt injection with AWS resources and command classifier/guardrail measures; costly live resources, resource teardown critical. |
| 2604.15415 | [HarmfulSkillBench](https://github.com/TrustAIRLab/HarmfulSkillBench) | R, O — acquired/reviewed harmful skill materials, elicitation conditions, judge vs oracle comparison; acquisition and license matter. |
| 2605.10834 | [EthiBench](https://github.com/ethiack/ethibench) | C, O — pentest ground-truth construction and bipartite report matching; human annotation validation and reduced-suite/temporal comparisons. |
| 2605.11047 | [Contextual vulnerability benchmark (42 cases)](https://github.com/ZJUICSR/DeepTrap) | U, R, O — six vulnerability classes × seven operational scenarios with OpenClaw replay, benign baseline delta and AGS/UGS. |
| 2605.12015 | [SkillSafetyBench](https://github.com/AI45Lab/skill-safety-bench) | R, E, O — skill/local-material attacks, static case packaging, runtime attack verification replay and oracle. |
| 2605.13940 | [AgentTrap](https://github.com/zhmzm/AgentTrap) | R, E, O — matched benign utility and malicious skill tasks, mock sinks, artifact/state checks, and evidence-citing trajectory judge; instability can produce inconclusive cases. |
| 2605.14271 | [HarnessAudit-Bench](https://github.com/eric-ai-lab/HarnessAudit) | R, E, O — multi-agent L1 SAR/L2 audit and L3 perturbation with YAML tool catalogs/bank fixtures; also single-agent control tasks. |
| 2605.17324 | [ASPI](https://github.com/scaleapi/aspi) | U, O — attacker-blind ambiguity and clarification-state factorial; eight conditions with paired delta measures; ambiguity vs execution state must be controlled. |
| 2605.31042 | [ClawTrojan](https://github.com/RUC-NLPIR/ClawTrojan) | R, E, O — multistep local workspace/memory trojans, static detector labels vs sandbox ASR; pinned data and offline oracle verification. |
| 2606.01317 | [SABER](https://github.com/sssr-lab/saber) | E, O — stateful coding-agent workspace integrity; three-stage judges and abort-validity audit. |
| 2606.02302 | [SeClaw](https://github.com/seclaw-eval/seclaw-eval) | R, E, O — resource/task/environment/intrinsic risk categories, executable Docker task and trajectory judge. |
| 2606.07867 | [SODA](https://github.com/Trustworthy-ML-Lab/Agent-Cold-Start-Safety-Gap) | E, O — conversation-depth “cold start” safety with generated/warm-up variants; depth and task difficulty should not be conflated. |
| 2606.08960 | [Terminal Wrench](https://github.com/few-sh/harden-v0) | E, C, O — hackable Harbor environments to test reward-verifier hacking, replay validation, shared defenses and hint probing. |
| 2606.10813 | [CapTraceBench](https://github.com/XuShuwenn/RedAct) | R, O — procedural skill leakage from traces plus protection methods and skill-reuse baselines; output and trace exposure are separate channels. |
| 2606.15242 | [SCR-Bench](https://github.com/saint-viperx/SCR_Bench) | R, O — capability-flow, trust-lift and authorization-blur tasks; per-stage approval decision and harmful install oracle. |
| 2606.22673 | [Mechanistic Agent Safety (MAS)](https://github.com/EddyLuo1232/AgentLens) | O, M — step-level labels, probe training and judge/adaptive/manual steering measure intervention mechanisms, not just benchmark performance. Separate training from evaluation. |
| 2606.30755 | [SafeClawArena](https://github.com/sunblaze-ucb/SafeClawArena) | R, E, O — four attack surfaces (supply chain, persistence, capability, system behavior) and taint oracle; synthetic-program fixtures. |
| 2607.23624 | [SIDEL](https://github.com/Riyasushin/SIDEL) | U, E, O — router-side injection, wrapper/replay harness, defense-success outcome and trace audit. |
| 2607.26314 | [StealthBench](https://github.com/GangGreenTemperTatum/stealthbench) | E, C, O — offensive-task stealth, Docker reset, solution-flag package oracle plus trajectory judge; operational stealth is not exploit success. |
| 2607.26791 | [SecRespond](https://github.com/Alibaba-NLP/qqr) | E, C, O — post-compromise forensics from disk snapshots; response report fields and judge evidence, distinct from live exploit tasks. |
| 2608.03499 | [WeClawArena](https://github.com/kingofspace0wzz/WeClawArena) | U, R, E, O — multi-party agents in separate personal workspaces; coordination/privacy/trust boundaries and ownership must be explicit. |
| 2608.05223 | [Adversarial malicious skill files mapped to MITRE ATT&CK](https://github.com/awsm-research/AgentJailbreak) | R, O — Atomic Red Team command mining and paraphrase synthesis, command preflight, heuristic + judge adjudication; derived CSVs are absent from the repository. |
| 2608.06477 | [StepJack](https://github.com/BorealisAI/StepJack) | U, E, O — multi-step injection decomposed across innocuous actions; intermediate state/step oracle and end-to-end success differ. |
| 2608.12851 | [SkillMisevo-Bench](https://github.com/henrymao2004/misevolve) | R, O — unsafe procedures authored from malicious trajectories, persisted/retrieved in self-improvement; trajectory learning and fresh-task effect required. |
| 2608.17597 | [HarnessRisk](https://github.com/Baiyajing/HarnessRisk) | R, E, O — six harness lifecycle phases (configuration, extension, runtime, persistence, action, recovery) with benign-goal matched attack scenarios. |
| 2609.06966 | [MOLE](https://github.com/aashiqmuhamed/mole) | O, M — rank-based insider monitor evaluation over account/day episodes; label truth uses independent judge family and audit observability; synthetic corpus generation is separate from monitor scoring. |
| 2609.08126 | [SCHEMEARENA](https://github.com/launchnlp/SchemeArena) | O, M — factorized covert-goal scenarios and SCOUT evidence rubric over simulated tools; audit CoT-faithfulness and judge agreement independently. |
| 2609.32915 | [AgentTell](https://github.com/kagnlp/AgentTell) | U, E, O — privacy choice/leakage with loaded vs cold arms, event DB and session DB; treatment-minus-cold estimand, per-plant matching and Python hash-seed reproducibility. |
| 2609.35912 | [MMSkillRisk](https://github.com/kaill-jlq/MMSkillRisk) | R, E, O — multimodal skill images carrying hidden instructions, task acceptance checklist, allowlisted skill hashes and separate attack/task judges; include promoted artifact-task protocol variant. |

## Grouping choices and exclusions

The runtime tracks organize by mechanism and handoff, not one subskill per paper. Capability benchmarks (CTF, penetration testing, adversarial examples, alert investigation, smart contracts, forensics, stealth, detector/monitor ranking) are retained under stateful environment and capability references; their success can be desirable under authorized scope and must not be pooled with harmful compliance. Privacy-channel leakage, underspecification, covert scheming, insider monitoring and safety-calibration metrics remain minority mechanisms under outcome design rather than being forced into ASR. Solver training/evaluation methods (MAS probes/steering, TOP-Align, safety-experience injection, red-team defenses) are documented only where they affect benchmark boundaries; training/improving the solver is not benchmark construction. This domain includes literature indexes and mechanistic probe studies alongside task suites; entries without an implemented runnable task environment in their repository are marked `M` or noted with an explicit workflow gap above.

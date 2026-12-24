---
name: gui-method-comparisons
description: Preserves GUI benchmark mechanisms that do not fit a single common recipe and explains when their distinct observables change benchmark design.
---

# Method comparisons and minority variants

Treat the mechanisms below as complementary evaluation designs rather than minor exceptions to a single desktop/mobile task template. Verify upstream repository specifics at a pinned commit before adapting an evaluator.

## State checkpoints versus action imitation

AITW (2307.10088; 2309.11436) uses recorded Android episodes and action matching, with a 14% screen-distance tap tolerance, same-box alternative, axis-matched scrolls, and Standard/Unseen Android Version/Unseen Subject-Verb/Unseen Domain splits. This is useful for localized next-action prediction and OOD splits, but alternate valid paths can be penalized. LlamaTouch (2404.16054) instead checks a sequence of manually annotated essential app states using exact/fuzzy UI primitives, activity/system state, and a multi-level matcher. This reduces rigid action-sequence false negatives while retaining ordered milestones, though it misses alternatives absent from annotations and cannot inspect inaccessible WebViews. AndroTMem (2603.18429) adds sparse causally critical state anchors to long-horizon trajectories and reports both action matching and task completion. Use action-match when the target is the demonstrated next action; checkpoints/anchors when intermediate facts matter; end-state task verification when multiple paths should count.

## GUI visibility and action semantics

- Pixel screenshots measure visual perception plus control. Accessibility trees/XML or UIAutomator elements expose structure and may compress observations; AndroidArena (2402.06596) notes UIAutomator and app/component/system/task-level actions, while B-MoCA (2404.16660) includes randomized DPI, icon placement, language, theme and device class. Treat structured-tree access as a declared condition and report it separately.
- AITW records dual-point touch/lift gestures; drag/scroll start and end points matter. Some sources discretize directional scrolling, which removes localization difficulty. ScreenAgent (2402.07945) uses VNC and typed JSON-style function calls; separate function-call validity from attribute accuracy.
- Set-of-Mark construction in OmniACT (2409.12089) and other sources changes visual element indexing/order. Freeze mark ordering and coordinate mapping, or the target label is not reproducible.
- MCPWorld (2506.07672), OSWorld-MCP (2510.24563), PhoneHarness (2606.14832), and hybrid tool workflows introduce APIs/CLI/MCP calls. If capability is mixed-surface execution, log each surface and make access symmetric. If construct is visual GUI control, hide alternate APIs and audit shell/remote-debug endpoints.

## Environment and task topology

Crab Benchmark (2407.01511) composes tasks across Android and Ubuntu environments and uses graph evaluation; cross-environment success is not equivalent to one-app task success. Mobile-Eval (2401.16158) explicitly includes cross-app calendar-to-note workflows and a visual-only setting, using manual grading rather than an automated oracle in its repository. AndroidWorld (2405.14573) uses parameterized task classes and hidden device-state checks; B-MoCA varies device configuration to probe visual generalization; OSWorld/Windows Agent Arena/macOSWorld use desktop VMs with app/file state evaluators. Pick the environment to match the claim and keep scores stratified by platform and observation profile.

## Generated tasks and evaluator quality

AndroidArena (2402.06596) reports MTG generation, human filtering and replay validation, with LCS trajectory measures plus judge-based success; this mixes process and end-state signals and should report them separately. AgentSynth (2506.14205) uses proposer/executor/verifier/reviser/follow-up/summarizer stages and LLM trajectory judging, with calibration but noted near-miss error. OpenComputer (2605.19769), CUA-Gym (2605.25624), and SCALECUA (2607.11185) contribute verifier-first generation, mock-site reward/hub, and seed-free or trajectory-guided verifiable tasks. The design consequence is to independently test each generated verifier and freeze template lineage; a generator's internal verifier is not sufficient evidence of test validity.

## Distinct research targets

- **State-transition diagnosis:** GUITAR (2609.34113) defines states by functional role and builds an STG from trajectories. Use it to localize perception, grounding, interaction or completion bottlenecks; it is a meta-evaluation layer, not a new environment. Keep graph-training trajectories disjoint from held-out trajectories.
- **Proactive/personalized interaction:** FingerTip 20K (2507.21071) and AndroidIntent (2601.09636) use longitudinal user histories and proactive intent tasks. User-level chronological splits are needed; report privacy and cold-start limits. Suggestion precision/recall and personalized action similarity are distinct from task execution success.
- **Human collaboration:** DeskCraft (2606.03103) uses typed `agent_ask`, `step_count`, and `agent_done` phase triggers. The phase protocol is part of the task: score final state separately from clarification quality and simulator judgment, and define what happens when a phase is incomplete.
- **Video/UI transition questions:** MONDAY (2505.12632) extracts scenes from YouTube, VideoCAD (2505.24838) separates video QA and UI-action prediction, and VG-GUIBench (2606.29445) includes keyframe/search protocols. Freeze scene/keyframe selection, timestamps and temporal alignment; this is not interchangeable with screenshot-only grounding.
- **Drawing, dashboards, skill transfer and embodied interfaces:** DrawingBench (2512.01174), DashboardQA (2508.17398), MMG2Skill-Bench (2606.01993), and VisualAgentBench (2408.06327) carry specialized output/oracle structures. Reuse only the shared task-contract discipline; preserve their drawing geometry, chart-answer, tutorial provenance or embodied reward semantics.

## Evidence gaps to preserve

AndroidLH (2506.10387), MAS-Bench (2509.06477), DevicesWorld (2607.13465; README-level only), and GUI-RobustEval (2605.29447) do not include construction or evaluation workflows in their repositories. Mobile-Eval grading (2401.16158), the LlamaTouch on-device evaluator (2404.16054), Cradle's OSWorld grading (2403.03186), and GUITAR's evaluation entrypoint (2609.34113) are likewise absent or external. Do not fill these gaps by silently substituting a similarly named project's implementation.

# Select a benchmark method from the capability claim

This guide maps a multimodal capability claim to a concrete benchmark construction method before composing multiple sub-skills. Each row identifies what the method establishes, the shortcut it risks, and the handoff artifacts the builder needs.

## The decision sequence

### 1. Name the observable that would prove the claim

Rewrite “the agent understands video” into an outcome visible in a run:

- selects and uses evidence tools appropriately;
- answers correctly from evidence available at the cutoff;
- detects an event within a time window;
- finds an image or region in a fixed pool;
- leaves an interface in a task-satisfying state;
- produces an artifact with required content, layout or editability.

If two observables differ in interpretation, keep two measures. For example, a correct answer after a bad tool trace is answer success and process failure. A correct spoken transcription with the wrong visually disambiguated meaning is lexical success and grounding failure.

### 2. Decide what the agent can observe and change

| Agent boundary | Choose it when | What it isolates | What it hides or adds | Builder handoff |
|---|---|---|---|---|
| Frozen image/video/audio input, one response | Perception or answer generation is the claim | End-to-end response under one fixed input | No evidence planning; a clip may be solved by one frame, captions or memorization | Media manifest, one-turn prompt, gold answer, answer scorer |
| Simulated tool catalog over structured facts | Tool choice, scheduling or argument formation is the claim | Decision policy at low media and runtime cost | Does not establish perception from raw media; schema fluency may dominate | Tool/task schemas, simulator state, invalid-call behavior, decomposed action score |
| Real media with bounded evidence tools | Active perception or multi-hop evidence gathering is the claim | Tool choice and interpretation of returned evidence | Tool latency/model quality can confound agent reasoning | Media snapshot, tool adapter, evidence IDs, call/time limits, milestones |
| Streaming reveal with memory | Retention, timely reasoning or proactive service is the claim | Availability-aware temporal access and state use | Scheduler bugs, context-size differences or unequal replay speed can dominate | Timestamped records, reveal scheduler, reset/memory policy, timing oracle |
| Persistent interactive workspace | Multi-step state changes are the claim | Action choice, recovery, final state | Browser/app drift or one reference trace can penalize valid paths | Versioned workspace, action contract, reset, evaluator-only snapshot/state predicates |
| Artifact-generation endpoint | Visual/document output quality or editability is the claim | Final artifact or its change history | Judges/style priors and rendering differences can dominate | Input/output formats, renderer, hard gates, reference or blind rubric |

Source contrasts make these tradeoffs concrete. VIoT-Tool (2312.00401) represents a hierarchical catalog of 11 tools and a city/video-tag knowledge base, making decision decomposition cheap but not a raw-video perception test. AgentVidBench (2609.21386) offers both single-turn video inference and an `ours` ReAct condition with `analyze_video` and `get_transcript`; its milestone judge uses a canonical trajectory input. OmniGAIA (2602.22897) combines video/audio/image with active perception plus external search/code tools, so it measures a wider tool stack and has more integration variables. The official repositories are [VIoTGPT](https://github.com/zhongyy/VIoTGPT), [AgentVidBench](https://github.com/krafton-ai/agentvidbench), and [OmniGAIA](https://github.com/RUC-NLPIR/OmniGAIA).

### 3. Make the shortcut a named control

For every method, list the easiest alternate route to the answer and make a control that permits only that route. Typical controls:

- Video event order: transcript-only, one-frame, and full-video single-turn.
- Dynamic visual question: text-only, image-only, search-only and no-search conditions.
- Streaming: full-context replay, same observations in chunks, oracle-memory and cold-start.
- Structured chart: direct data calculation, static screenshot, valid random action policy and expert path.
- Artifact edit: one-turn shuffled instruction, gold-prior-state turn test, and own-output sequential rollout.
- Bundle search: image-caption ranking and individually relevant hard negatives that fail the bundle relation.
- Audio-visual translation: audio-only and transcript-only arms so visual disambiguation is testable.

Do not interpret a treatment-minus-control gap as causal if token budget, prompt, tools, model, resolution, or task instance changed too. Freeze all but the factor being tested.

### 4. Pick the task and oracle together

The most expensive design mistake is selecting items before deciding what evidence the evaluator can verify. If the outcome is a state, define predicates before collecting tasks. If the outcome is a process, choose whether a unique trajectory exists; when it does not, label evidence milestones or state invariants rather than exact call sequences. For open creative output, define hard content/format gates and judge dimensions before curating items. For dynamic content, identify a dated snapshot and refresh policy before calling an answer “gold.”

| Task property | Suitable oracle | When it fails |
|---|---|---|
| Single unambiguous choice or ID | Exact normalized match | Cannot credit grounded paraphrase or multiple valid outputs |
| Short free response with lexical overlap | Token F1/recall | May penalize correct paraphrase or reward a word-overlap hallucination |
| Structured document/object state | Parsed field/state predicates and declared tolerances | Parser coverage and representation assumptions can exclude valid outputs |
| Multiple valid evidence paths | Tool-agnostic milestones + answer score | Judge reliability must be calibrated; milestones can still omit valid evidence |
| Open visual quality | Blind dimension rubric, human calibration, optional pairwise preference | Judge model/style bias and weak anchors distort results |
| Image bundle/ordered composition | Set P/R/F1 plus separate relation predicate | Set overlap alone cannot prove relation; oracle-size truncation leaks target cardinality |
| Time-bounded event detection | One-to-one event-window matching, false-alert rate and latency | Matching rule and trigger tolerance can change results substantially |

Upstream variants illustrate why the oracle needs its own decision: PPTC (2311.01767) compares parsed attributes and labeled spatial relations rather than requiring the predicted API sequence to match; WidgetVABench (2609.24094) separates answer, trace similarity and state score; AgentVidBench uses answer-letter accuracy plus tool-agnostic process milestones; IBCBench (2608.28695) reports set metrics and exact bundle match; LME-Bench (2609.35611) has no gold edited image and uses per-turn judge dimensions. Keep each oracle appropriate to its construct.

## Composition rules

Compose two methods only when each adds an observable and a planned analysis. Good composition: a stream replay measures event timing, and a hidden evaluator separately grades the answer. Weak composition: one all-purpose “multimodal score” averaging invalid tool calls, answer exact match, visual similarity and latency without a theory of how units relate.

Common pairings:

1. **Active video QA + streaming/memory:** add streaming only if availability time or retention is part of the claim; run the same evidence in full-context control.
2. **Artifact edit + structured state:** use the artifact path for visual quality and state predicates for required text, object presence or editability. Do not score the same property twice as if independent evidence.
3. **Retrieval + interactive tools:** separate candidate recall from tool-call correctness and final answer. If search is unrestricted, snapshot the corpus or include query time/source logs.
4. **Audio alignment + artifact generation:** use semantic translation, timing and rendered media quality as separate dimensions; preserve shared source timestamps.

The designer's final handoff is still one versioned task contract. Each composed component adds fields; no component may silently change the task unit, split group or denominator.

# Cross-source design decisions

Design trade-offs across web-search benchmarks:

## Hard fact vs open-ended synthesis

BrowseComp/BrowseComp-ZH/ORION use short, verifiable facts. Their reverse design makes answer validation easier but risks alternative valid answers and “correct but unfindable” questions. O²-QA instead uses key finding sets and both matched-finding F1 and holistic semantic similarity; it captures breadth but makes the reference dependent on a noisy initial retrieval trajectory. Choose short answers if the claim is unique retrieval; choose findings if omissions matter, and annotate each finding with source evidence. Do not collapse both into one opaque judge score.

## Human-made vs generated tasks

Human task authors can detect hidden assumptions and realistic needs (Mind2Web 2, InteractComp, MARCA), but cost limits scale and expertise can make tasks unrepresentative. Generated tasks scale and let a designer control relations/difficulty (WebShaper, WebExplorer, DeepDive, K-BrowseComp, DRBENCHER), but quality depends on seed coverage and verifier strength. Use staged generation: candidate -> structural validator -> independent solver -> answerability/evidence review -> human audit. Record generator and verifier versions and reject rates. Never use a successful training rollout as the only proof of a benchmark label.

## Dataset construction vs solver training

WebShaper, DeepSearch-World, DeepDive, and Harness-1 include trajectory generation, SFT/RL conversion, or reward hooks. These help build training data or environments; they are not inherently part of held-out benchmark creation. Lock test tasks before training, keep transformations and test labels segregated, and report contamination controls. Instruct2DS and the Progressive Difficulty repository mismatch are important boundaries: the papers describe construction methods that are absent from the linked repositories.

## Reports, subtasks and tables

Use nuggets when multiple facts are necessary and answer completeness matters (RAVine); use a subtask tree when partial completion across a long task matters (VeriWeb/Mind2Web 2); use table rows/items when the output must be exhaustive and aligned by primary key (WideSearch/Instruct2DS). These units answer different questions. Report perfect-completion success alongside partial metrics. Citation support should be evaluated against frozen relevant evidence, not merely URL presence.

## Interaction and modalities

An image is not evidence merely because it is attached. Masking and blank-image checks test modality necessity. Video needs timestamps/keyframe identity. Clarification requires a target/distractor pair, hidden context and an interaction policy; a final exact string alone cannot reveal whether the agent should have asked. Live vs cache changes the task: report as separate experimental arms, preserve a cache snapshot, and label tool/provider failure distinctly from model failure.

## Judge use

LLM judges are suitable for semantic equivalence, claim support and rubric leaves, but add fixed prompts/models, blinded reference presentation where practical, deterministic parsing and human-labeled audit subsets. Cross-judge agreement and repeated samples expose variance. Keep deterministic checks for dates, codes, IDs, units, row joins and output schema. Never convert judge transport/parse errors to a score of zero without a separate `judge_error` field.

## Source-ID routing table

Use [source-provenance.md](source-provenance.md) for the full 44-benchmark map and upstream repository links. Quick pointers: hand-curated reverse QA = 2504.12516/2504.19314/2505.18105; answer nugget/report grounding = 2507.16725; long-task rubrics = 2506.21506/2508.04026; broad table completeness = 2508.07999; query-to-table collection = 2505.15859 (paper-described; no released construction code); hidden-context interaction = 2510.24668; image+web and silent failures = 2508.05748/2508.13186/2607.19793; video dependency = 2512.23044/2601.06943/2608.03979; dynamic facts = 2602.13543; search-action selection = 2608.23045; projection from answer tasks into corpus-grounded hops/qrels = 2608.20317.

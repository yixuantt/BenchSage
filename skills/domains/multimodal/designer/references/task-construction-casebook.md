# Task-construction casebook

This reference compares human-authored, model-assisted, and pool-mined task-construction strategies across representative multimodal benchmarks. Treat each upstream pipeline as an architectural pattern to adapt rather than a bundle of redistributable task labels.

## Human authored and expert checked

### Best for

Use expert-authored items when the task depends on domain knowledge, temporal/event interpretation, difficult distractors or semantically precise instructions. It is slower than automatic mining but makes the intended construct easier to review.

### Source patterns and decisions

- **AgentVidBench (2609.21386; [repository](https://github.com/krafton-ai/agentvidbench)):** uses manual multi-hop video questions, three-annotator answer consensus, answer-type-matched distractors, and tool-agnostic evidence milestones. This supports separate final-answer and process evidence. Because the set contains 100 items, uncertainty and source-video grouping matter; it cannot carry many subgroup claims.
- **StreamArena (2608.05703; [repository](https://github.com/JIA-Lab-research/StreamArena)):** uses hour-scale YouTube videos and time-stamped, multi-turn QA drafted by PhD-level annotators, cross-validated by two annotators and audited by a third. This is suited to continuous perception/retrospection, but annotation cost and source/video rights limit scale. Split on the source video, not the QA row.
- **DoveBench (2507.07306; [repository](https://github.com/pigeonai-org/ViDove)):** uses professional translators creating Chinese reference subtitles for 50 selected videos (about 17 hours). This speech/translation route requires language expertise and segment alignment; word-level scores cannot replace translation-quality validation.
- **PPTC (2311.01767; [repository](https://github.com/gydpku/PPTC)):** six experienced data-science engineers author multi-turn create/edit sessions, another worker writes feasible API sequences, label decks are generated, and the instructions/API sequences are reviewed and executed. Its key design consequence is to verify both instruction clarity and resulting file state rather than treating the feasible API path as the only valid route.

### Recommended annotation record

```json
{"task_id":"...","source_group":"...","annotator_id":"...","round":"draft|independent|adjudication",
 "query":"...","answer":"...","evidence":[{"modality":"video","start_s":0,"end_s":1,"claim":"..."}],
 "confidence":1,"ambiguity_reason":null,"adjudicated_answer":"...","decision_note":"..."}
```

Keep identities in restricted annotation logs, not the public model input. Preserve original drafts and adjudication so a later correction does not erase disagreement evidence.

## Model assisted or staged synthetic construction

### Best for

Use generation to scale paraphrases, variants or candidate items after defining a typed schema and validity gates. Generation should not supply both the answer and its only validation. Reserve independent media-grounded verification for scored tasks.

### Source patterns and decisions

- **VIoT-Tool (2312.00401; [repository](https://github.com/zhongyy/VIoTGPT)):** annotators create initial query/ReAct examples, ChatGPT varies semantic phrasing and locations, then experts randomly review. Because the upstream release contains multiple data schemas and tool-name mismatches, a new builder should validate every schema/tool binding programmatically and run an exhaustive gold-label consistency pass rather than relying on random spot checks alone.
- **OmniGAIA (2602.22897; [repository](https://github.com/RUC-NLPIR/OmniGAIA)):** its public README describes signal extraction from media, event-graph construction, agentic graph expansion, question generation by masking key nodes/edges, and model plus human review. This is useful when questions require cross-modal multi-hop evidence. The graph introduces its own factuality and provenance dependencies; every retained question needs a source-evidence path back to media.
- **LME-Bench (2609.35611; [repository](https://github.com/liangbingzhao/MT-OPSD)):** combines synthetic 1024×1024 image generation, fixed ten-turn instruction sessions, logical validity checks, VLM review, and manual ambiguity review. The exact sequence distribution matters to the long-horizon claim. A reproducible benchmark must freeze generator and seed and reject already-true requests or missing referents.
- **IBCBench (2608.28695; [repository](https://github.com/LaVieEnRose365/Image-Bundle-Composition)):** mines session windows from a large photo pool, prunes for spatiotemporal coverage/semantic richness/redundancy, runs model-assisted candidate verification, and applies human acceptance/rejection/rewrite with uniqueness checks. This fits relational bundles where instance discovery is a search problem; global uniqueness must be tested against the exact pool participants will search.

### Validity gates before annotation or media generation

For each generated task, validate mechanically where possible:

1. all referenced media/item IDs resolve and are permitted for intended use;
2. every time/region lies inside its asset bounds;
3. all labels use the declared enumerations and units;
4. the answer exists in the fixed candidate pool and has intended cardinality;
5. multi-turn requests remain feasible after the previous expected state;
6. group/split assignment is inherited from source identity before augmentation;
7. no gold field, answer-bearing filename, or future timestamp reaches the agent observation.

Then use annotator review to judge what code cannot establish: ambiguity, answer uniqueness, tool indispensability, evidence sufficiency and realism. “An LLM judge accepted it” is a filter result, not independent ground truth.

## Retrieval and pool-derived task discovery

For large image/video pools, separate (a) source acquisition, (b) candidate discovery, (c) query writing, (d) uniqueness checking, and (e) answer packaging. IBCBench's YFCC-derived pool distinguishes query annotations from per-image licenses; an asset's presence in a public pool does not settle redistribution rights. Candidate indices, captions and embeddings are versioned task-construction assets, not harmless caches: if candidates change, retrieval difficulty and possibly the answer change.

For collage/search tasks such as O3-Bench (2512.18745), retain each source image ID and target bounding box through the composition transform. A collage is not a new independent source; split by original image/session. If the goal is search strategy, do not expose the target count. If target cardinality is fixed for an analysis, state that fact to all systems instead of applying a grader-only oracle truncation.

## Worked construction decision: the paired stream fixture

The [streaming-memory subskill](../sub-skills/streaming-memory/SKILL.md) contains the full `stream-004` design and the [builder workflow](../../builder/sub-skills/build-streaming-memory/SKILL.md) contains its event records and score. This casebook adds the construction reasoning so a consumer can reproduce the data choices without inventing a sampling policy.

**Initial request.** “Measure whether an assistant remembers a safety event from an incoming video stream and warns only after enough evidence arrives.”

**Decision.** Create the two cue events at 4s and 6s and timestamp both event and availability. The second cue is necessary, so the first observation cannot justify a warning. Pair the positive with a visually similar benign sequence to measure alert spam; otherwise a system that always warns can look strong. Replay the same payload at 2-second boundaries, and compare against full-clip access only as an ablation: that condition tests whether streaming constraints matter, not a difference in question wording. Split by source episode before making positive/benign variants so one is not leaked across train and test.

**Complete specification.**

```yaml
id: stream-004
duration_s: 10
chunks: [0-2, 2-4, 4-6, 6-8, 8-10]
events:
  - {event_id: lamp, event: "red warning lamp turns on", event_s: 4.0, available_s: 4.0}
  - {event_id: reach, event: "operator reaches toward hot surface", event_s: 6.0, available_s: 6.0}
query: "Warn if the operator is about to touch an active hot surface."
gold_trigger_window_s: [6.0, 8.0]
controls: [full_video, streaming_chunks, streaming_chunks_with_oracle_memory]
reset: clear memory before each new episode
termination: end at 10 s or first trigger
primary: event precision/recall/F1 with one-to-one trigger matching
secondary: false alerts per minute, trigger latency, answer accuracy
```

At t=4 the lamp observation is present but there must be no alert; at t=6 the reach cue arrives and a trigger at 6.5 is a true positive with 0.5s latency. A trigger at t=4 is an early false positive and the later gold window remains unmatched. If the stored event says `available_s: 6.0` but replay emits it at t=5.0, the integrity check fails the episode before metric calculation. This example is synthetic, and IDs/timing/data match the paired designer and builder skills.

## Construction omissions and follow-up

Several upstream benchmarks release an evaluation format without task-generation code, including OST-Bench (2507.07984), UniVA-Bench (2511.08521), LME-Bench (2609.35611), and FSTR (2605.16962; README plan only). When adopting a task format from one of these projects, do not guess its sampling or annotation procedure; check the official dataset card and paper appendix, and author an explicit, auditable construction pipeline where upstream code is absent.

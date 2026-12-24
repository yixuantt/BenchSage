---
name: build-trace-grounding-benchmark
description: Convert recorded browser traces and page graphs into leakage-controlled tasks, adapters, predictions, and step/task metrics.
---

# Build Trace and Grounding Benchmarks

The trace and grounding builder implements offline web action prediction, element grounding, and page-graph navigation packages from recorded browser states, ensuring strict observation boundaries, deterministic candidate scoring, and reproducible split manifests.

- **References**: [offline-grounding-runtime](../../references/offline-grounding-runtime.md), [source-boundaries](../../references/source-boundaries.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Designer handoff specifications (`TG-01`), raw MHTML/DOM snapshots, element annotation records, candidate generation shortlists, and split definitions.

### Output Artifacts
- **Output Artifacts**: Structured task manifests (`tasks.jsonl`; worked fixture [trace_grounding_example.json](../../assets/trace_grounding_example.json)), pre-action DOM bundles, candidate element indices, step/task scoring scripts ([grounding_score.py](../../scripts/grounding_score.py)), and builder handoff report `BUILD.md`.

### Role Boundary
- **Role Boundary**: Implements trace extraction, candidate indexing, prediction adapters, and scoring oracles.
  - *Mandatory Duties*: Freeze immutable DOM snapshots with stable backend node IDs; implement strict candidate shortlist validators; enforce private equivalence sets; separate candidate generator recall from ranker accuracy; author negative boundary fixtures.
  - *Strict Prohibitions*: Prohibited from issuing verification admission decisions (reserved for Verifier). Prohibited from leaking gold target IDs or future trajectory steps into model-visible input records.

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate element grounding from frozen DOM snapshots, operation/value classification, and multi-hop link selection in page graphs.

### Observable Evidence
- **Observable Evidence**: Deterministic element selection matching accepted node equivalence IDs, predicted operations matching gold classes, and clean execution logs from offline scoring scripts.

### Construct Smells
- **Construct Smells**:
  - *Candidate Recall Conflation*: Omitting true target nodes from candidate sets and attributing failure to ranker deficiency rather than candidate generator recall caps.
  - *Post-Action State Leakage*: Packaging DOM states captured after action execution, leaking state changes to the evaluated model.
  - *Split Contamination*: Allowing held-out website or domain instances to appear in training or validation splits.
  - *Silent Error Masking*: Swallowing parser exceptions or missing snapshot errors instead of reporting distinct harness failure classes.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Materialize trace archives (e.g., Mind2Web, RUSS, WikiNav). Verify checksums and licensing compliance.
- Parse and clean DOM trees, assigning stable backend node IDs while preserving structural attributes (`tag`, `role`, `text`, `bounding_box`).

### Step 2: Observation & Interface Surface Mapping
- Expose agent input JSONL: `task_id`, `step`, `instruction`, `previous_actions`, `snapshot_hash`, and candidate element list.
- Keep `gold` annotations (target element ID, equivalent children, operation, value) in protected evaluator storage.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Implement step and task scoring logic via `grounding_score.py`: verify candidate recall@k, element selection accuracy, operation F1, and joint task success.
- Author negative controls (e.g. `TG-01` step 1 selecting distractor button `node_id=31` "Save for later"), confirming that operation F1 achieves 1.0 while element and task success score 0.0.

### Step 4: Package Validation & Downstream Handoff
- Validate split exclusivity: assert that no task ID or held-out domain spans multiple dataset partitions.
- Assemble builder package with `tasks.jsonl`, snapshot assets, scoring scripts, and acceptance verification fixtures.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Pre-Action Snapshot Pinning)*: Always freeze the exact pre-action DOM state; retrospective captures or post-action trees leak mutation results and invalidate perception benchmarks.
- *Invariant 2 (Strict Candidate Set Isolation)*: Keep gold element annotations and private equivalence sets in separate evaluator-only files; never include `gold` blocks in agent observation streams.
- *Invariant 3 (Separate Candidate Recall Reporting)*: When the true element is absent from generated candidates, report candidate recall failure separately rather than silently penalizing ranker accuracy.
- *Invariant 4 (Disjoint Split Integrity)*: Enforce that all steps belonging to an episode remain within the same split, and that website-held-out splits share zero host domains with training data.

## 5. Decision Heuristics & Trade-offs

| Trace Construction Paradigm | Input Representation | Key Strengths | Limitations & Risks | Recommended Context |
|:---|:---|:---|:---|:---|
| **Candidate Re-Ranking (Mind2Web)** | Filtered list of top-k candidate DOM nodes + pre-action HTML | Efficient; isolates element ranking from open-vocabulary generation | Truncated candidate lists can artificially cap agent recall | Large-scale web element grounding benchmarks |
| **Dialogue Grounding Pipeline (RUSS)** | Multi-turn WebTalk dialogue + rendered DOM element mapping | Measures conversational intent resolution grounded in UI elements | Higher annotation overhead; dialogue errors compound into UI errors | Interactive voice and dialogue web assistants |
| **Page-Graph Traversal (WikiNav)** | HDF5 graph of page titles, text passages, and hyperlink edges | Evaluates multi-hop information foraging across large web graphs | Sensitive to edge text peeking and memory horizon limits | Structured web search and link navigation agents |

## 6. Self-Verification Checklist

- [ ] Task package generates pre-action DOM snapshots with verified backend node IDs.
- [ ] Gold target annotations are strictly isolated from agent-visible JSONL records.
- [ ] Scorer distinguishes candidate generator recall from ranker element selection accuracy.
- [ ] Dataset splits are strictly disjoint across tasks, websites, and domain partitions.
- [ ] Scoring script (`grounding_score.py`) runs deterministically across positive and negative fixtures.

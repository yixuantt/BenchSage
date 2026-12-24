---
name: design-trace-grounding-benchmark
description: Design offline web action-prediction, element grounding, or page-graph navigation benchmarks from recorded browser states.
---

# Design Trace and Grounding Benchmarks

The trace and grounding designer specifies offline web benchmarks measuring an agent's capability to select target elements, predict operations, and navigate page graphs from captured browser states.

- **References**: [source-provenance](../../references/source-provenance.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Recorded browser interaction traces, DOM and accessibility tree snapshots, candidate element bounding boxes, action histories, and target URL graphs.

### Output Artifacts
- **Output Artifacts**: Structured action prediction and element grounding specifications (`TG-01`), pre-action DOM representations, gold target equivalences, candidate shortlist schemas, and builder handoffs ([build-trace-grounding](../../../builder/sub-skills/build-trace-grounding/SKILL.md)).

### Role Boundary
- **Role Boundary**: Defines grounding evaluation criteria, snapshot formats, and candidate scoring contracts.
  - *Mandatory Duties*: Ground tasks in authentic captured DOM snapshots; specify exact pre-action state capture; define explicit candidate equivalence sets (e.g., nested span vs parent button); define separate recall vs rank metrics.
  - *Strict Prohibitions*: Prohibited from packaging offline dataset bundles or writing ranking evaluation scripts (reserved for Builder). Prohibited from certifying verification admission passes (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate agent visual and textual element grounding, candidate selection from complex DOM hierarchies, and multi-hop page-graph navigation.

### Observable Evidence
- **Observable Evidence**: Selected element ID matching accepted equivalent target set, predicted operation and argument values matching gold action, and candidate recall@k.

### Construct Smells
- **Construct Smells**:
  - *Synthetic Mock HTML*: Authoring flat synthetic HTML strings lacking realistic DOM nesting, attributes, or layout complexity.
  - *Metric Confounding*: Blending candidate generator recall with ranker element selection into a single confounded metric.
  - *Post-Action State Leakage*: Presenting post-action DOM states where mutation deltas reveal the gold action.
  - *Graph Text Peeking*: In graph navigation, exposing full text of neighboring nodes in edge observations, collapsing multi-hop search into trivial string matching.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Curate recorded user interaction sessions across diverse real-world websites (e.g., Mind2Web, RUSS, WikiNav). Verify site diversity and record provenance hashes.
- Freeze pre-action DOM and accessibility trees, stripping volatile session identifiers or external network links.

### Step 2: Observation & Interface Surface Mapping
- Define agent observation: cleaned pre-action DOM, ordered prior action sequence, and optional candidate node shortlist.
- Mask private evaluation data: gold element IDs, target bounding annotations, and future trajectory actions remain strictly hidden.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Define target equivalence rules: allow clickable container and its primary text span (e.g., `Add blue mug` button `node_id=17` and span `node_id=18`), but reject sibling or ancestor nodes.
- Author negative controls: select distractor button (e.g., `Save for later` `node_id=31`); verify element accuracy is 0.0 while operation accuracy may be 1.0.

### Step 4: Package Validation & Downstream Handoff
- Partition datasets across task-random, website-held-out, and domain-held-out splits to measure generalization.
- Assemble builder handoff with snapshot bundles, candidate generator parameters, equivalence sets, and evaluation formulas.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Pre-Action Capture Integrity)*: Evaluation snapshots must capture the DOM state immediately prior to action execution; after-states leak state transitions and invalidate action prediction.
- *Invariant 2 (Element Equivalence Bounding)*: Define strict local equivalence (e.g., clickable button and its direct text span child); never accept sibling or unrelated ancestor containers.
- *Invariant 3 (Separate Recall from Selection)*: Candidate generator recall must be scored independently from ranker accuracy so a truncated candidate set is not penalized as an agent ranking failure.
- *Invariant 4 (Graph Target Leakage Prevention)*: In page-graph navigation, neighbor edge observations must not expose the full text of neighboring nodes if that bypasses multi-hop exploration.

## 5. Decision Heuristics & Trade-offs

| Grounding Paradigm | Mechanism & Input Scope | Key Strengths | Limitations & Risks | Recommended Context |
|:---|:---|:---|:---|:---|
| **Step-Wise Action Prediction (Mind2Web)** | Frozen pre-action DOM snapshot + candidate element shortlist | High reproducibility; isolates single-turn visual/DOM perception | Does not evaluate multi-step reactive recovery | Fine-grained element grounding and click/type classification |
| **Trajectory Replay Sequence Matching** | Cached multi-step trace replay against offline page bundles | Tests multi-action sequential coherence across steps | Penalizes valid alternate action paths reaching identical goals | Workflow imitation and deterministic task execution |
| **Page-Graph Navigation (WikiNav)** | Graph of interconnected pages with neighbor links and query | Evaluates multi-hop information seeking and search strategies | Sensitive to edge observation peek assumptions | Multi-page search and structural navigation benchmarks |

## 6. Self-Verification Checklist

- [ ] Task specification captures exact pre-action DOM rather than post-action state.
- [ ] Candidate element equivalence sets explicitly include valid children and exclude distractors.
- [ ] Candidate recall@k and ranker element accuracy are reported as separate metrics.
- [ ] Held-out website and domain splits prevent cross-split template memorization.
- [ ] Handed-off `TG-01` fixture specifies explicit ground-truth IDs, operations, and negative controls.

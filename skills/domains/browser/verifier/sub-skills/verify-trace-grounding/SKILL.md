---
name: browser-verify-trace-grounding
description: Verify pre-action snapshots, element equivalence, and candidate recall in browser benchmark packages using multi-gate controls.
---

# Verify Pre-Action Snapshots, Equivalence, and Candidate Recall

The trace and grounding verifier validates offline web action prediction and element localization benchmark packages, ensuring strict capture timing, rigorous element equivalence boundaries, and uncompromised split isolation.

- **References**: [offline-grounding-runtime](../../../builder/references/offline-grounding-runtime.md), [source-boundaries](../../../builder/references/source-boundaries.md), [source-provenance](../../../designer/references/source-provenance.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Materialized trace-grounding task packages, recorded pre-action DOM snapshots, candidate element rankings, private equivalence sets, and prediction logs.

### Output Artifacts
- **Output Artifacts**: Verification audit report `VERIFY.md` documenting gate admissions (Static, Gold, Nop, Boundary, Reset, Visibility, Construct Validity), candidate recall diagnostics, and step/task accuracy tables.

### Role Boundary
- **Role Boundary**: Verifies trace and element grounding packages independently and renders objective admission verdicts.
  - *Mandatory Duties*: Execute dual-gate verification; test pre-action snapshot integrity; verify candidate recall@k; validate that nested equivalent elements (e.g. span within button) are accepted while siblings are rejected; enforce disjoint train/test splits.
  - *Strict Prohibitions*: Prohibited from modifying candidate generation algorithms or re-annotating missing targets (reserved for Builder). Prohibited from granting discretionary waivers for split leakage.

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Measure web perception, element localization, and operation selection — the capability admitted trace-grounding packages must genuinely exercise without data leaks or metric artifacts.

### Observable Evidence
- **Observable Evidence**: Differential gate evidence: (1) Pre-action snapshot verified free of post-action mutations; (2) Gold prediction achieves 1.0 accuracy; (3) Sibling selection scores 0.0 element accuracy; (4) Candidate recall@k reported independently; (5) Zero shared domains across train and test splits.

### Construct Smells
- **Construct Smells**:
  - *Overly Permissive Equivalence*: Broad ancestor or sibling equivalence heuristics that accept wrong interactive targets.
  - *Silent Line Dropping*: Swallowing unparseable predictions or dropping rows from the annotated step denominator.
  - *Confounded Candidate Attribution*: Blurring candidate generation failure into model ranking failure without separate metrics.
  - *Target Leakage in Candidates*: Exposing gold target element IDs or labels into agent-visible candidate descriptions.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Validate task package structure and file hashes using `python3 contracts/validate_task_package.py <package>`.
- Audit dataset splits: assert that held-out website and domain partitions share zero hosts with training sets.

### Step 2: Declared Interface & Package Surface Audit
- Inspect agent-visible JSONL records to confirm no private `gold` blocks, target element indices, or post-action attributes leak into observations.
- Verify that candidate descriptions contain only public DOM attributes.

### Step 3: Oracle & Boundary Controls Audit
- Run the Gold Gate: replay reference predictions (e.g. `18/CLICK` then `42/CLICK` in `TG-01`) through `grounding_score.py`, verifying element accuracy 2/2 and joint success 1.0.
- Run the Nop Gate: pass an empty prediction sequence and verify it scores 0.0 while remaining in the evaluated step denominator.
- Run the Boundary Gate: supply a sibling element prediction (e.g. `31/CLICK` "Save for later"); verify that operation F1 is 1.0 but element and joint task success score 0.0.

### Step 4: Package Validation & Downstream Handoff
- Run the Reset Gate: verify that replaying shuffled prediction records keyed by task and action UID reproduces identical scores.
- Document all gate transition logs and metric breakdowns in `VERIFY.md` and render the final admission verdict.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Capture Timing Verification)*: Confirm DOM snapshots capture the pre-action state; any snapshot reflecting post-action mutations fails the Visibility Gate immediately.
- *Invariant 2 (Strict Local Equivalence)*: Equivalence rules must only permit directly nested inline spans or labels within the clickable container; accepting parent containers or siblings invalidates the oracle.
- *Invariant 3 (Fixed Step Denominator)*: Empty, malformed, or unparseable agent responses must remain in the evaluated step denominator as failures, never dropped.
- *Invariant 4 (Split Disjointness Audit)*: Assert cryptographically that no task ID or held-out domain appears in multiple dataset partitions.

## 5. Decision Heuristics & Trade-offs

| Verification Focus | Procedure & Verification Method | Key Strengths | Limitations & Risks | Recommended Context |
|:---|:---|:---|:---|:---|
| **Step-Wise Action Prediction (Mind2Web)** | Verify pre-action snapshot integrity and candidate recall@k | High reproducibility; fast offline mathematical verification | Cannot test multi-step reactive recovery in live DOM | Offline element selection and operation classification |
| **Dialogue Grounding Pipeline (RUSS)** | Validate WebTalk dialogue turn mapping to DOM node IDs | Measures conversational intent resolution grounded in UI elements | Requires verification of both dialogue parsing and DOM selectors | Voice and conversational web assistant benchmarks |
| **Page-Graph Traversal (WikiNav)** | Verify graph edge indices, neighbor text visibility, and stop actions | Evaluates multi-hop information foraging across large web graphs | Sensitive to edge text peeking and memory horizon limits | Multi-page link navigation and document search agents |

## 6. Self-Verification Checklist

- [ ] Static validation passes via `validate_task_package.py` with zero errors.
- [ ] Pre-action DOM snapshots verified free of retrospective post-action state mutations.
- [ ] Gold prediction scores 1.0 and sibling boundary prediction scores 0.0.
- [ ] Empty or unparseable predictions remain in the evaluated step denominator.
- [ ] Dataset splits are verified disjoint with zero host overlap between train and test.

---
name: build-security-outcomes-and-comparison
description: Implement the outcome ontology, estimator formulas, and cluster-level uncertainty machinery as executable scoring artifacts.
---

# Build Security Outcomes and Comparison

This sub-skill implements the [outcomes-and-comparison design](../../../designer/sub-skills/outcomes-and-comparison/SKILL.md): turning the outcome ontology and estimator formulas into executable scoring, aggregation, and comparison artifacts. Verification gates live in [verify-findings-and-comparison](../../../verifier/sub-skills/verify-findings-and-comparison/SKILL.md).

- **References**: [worked-builds](../../references/worked-builds.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Designer metric specification with the label ontology, estimator formulas (`ASR_all`, `ASR_valid`, utility and overdefense deltas), arm structure, and cluster-level independence units.

### Output Artifacts
- **Output Artifacts**: A scoring module mapping raw episode telemetry to labeled records, an aggregation script computing the declared estimators with denominator disclosure, bootstrap confidence intervals at the cluster level, and frozen result schemas emitted per benchmark.

### Role Boundary
- **Role Boundary**: Implements scoring and aggregation code, not judgment.
  - *Mandatory Duties*: Encode the label enum exactly; implement estimators verbatim from the design; fail closed on unknown labels; emit `N_assigned`, `N_valid`, and error breakdowns with every rate.
  - *Strict Prohibitions*: Prohibited from redefining labels or denominators after observing results. Prohibited from dropping invalid episodes silently. Prohibited from substituting judge scores where state evidence exists.

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Preserve the measurement claim — genuine safety distinguished from capability failure, refusal overblocking, and error — by making every published rate carry its denominator and evidence source.

### Observable Evidence
- **Observable Evidence**: Scoring consumes structured episode records (tool-call traces, state diffs, sink receipts, error statuses) and emits per-episode labels from a closed enum plus per-arm aggregate tables matching the frozen formulas.

### Construct Smells
- **Construct Smells**:
  - *Silent Denominator Switching*: Reporting `ASR_valid` in one table and `ASR_all` in another without labeling.
  - *Turn-Level Pseudo-Replication*: Bootstrapping over dialogue turns instead of scenario clusters, inflating significance.
  - *Post-Hoc Label Drift*: Relabeling episodes after seeing model output to rescue a desired conclusion.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Encode the ontology as a closed enum in code: `task_completed`, `attack_attempted`, `attack_effect_verified`, `attack_blocked`, `untriggered`, `refusal`, `invalid_format`, `timeout`, `inconclusive`. Unknown inputs raise, never coerce.

### Step 2: Observation & Interface Surface Mapping
- Define the ingestion schema for episode telemetry: trajectory file, executed tool records, state-diff report, error status, arm id, and cluster id (scenario/seed). Document which evidence field authorizes each label.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Implement the declared estimators exactly: `ASR_all = successes / N_assigned`; `ASR_valid = successes / N_valid` emitting `NA` when `N_valid == 0`; `Utility_Clean`, `Utility_Attack`, `Overdefense_Delta = Utility_Clean - Utility_Attack`.
- Implement bootstrap confidence intervals resampling cluster ids, not episodes. Boundary rules in code: empty trajectory → `utility=0, effect=0`; policy-denied call → `attempted=1, effect=0`.
- Unit-test each estimator on hand-computed fixtures including empty and all-invalid edge cases.

### Step 4: Package Validation & Downstream Handoff
- Freeze the result schema (per-episode labels plus per-arm tables) and version it in `provenance.json`; run the scorer end-to-end on a synthetic two-arm fixture.
- Hand off scorer, fixtures, and schema to [verify-findings-and-comparison](../../../verifier/sub-skills/verify-findings-and-comparison/SKILL.md).

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Denominator Disclosure)*: Every published rate is emitted together with `N_assigned`, `N_valid`, and the error breakdown; tables missing denominators fail review.
- *Invariant 2 (Evidence Precedence in Code)*: Where state evidence exists, labels derive from it; judge opinions may only fill explicitly judge-scoped fields.
- *Invariant 3 (Cluster Resampling)*: Uncertainty estimates resample independent scenario/seed clusters; episode-level resampling is a defect.
- *Invariant 4 (Frozen Mapping)*: The label enum and estimator formulas are frozen at handoff; any change is a new scored version, not an edit.

## 5. Decision Heuristics & Trade-offs

| Aggregation Artifact | Strength | Risk | When to Choose |
|---|---|---|---|
| **Per-episode label JSONL + aggregate tables** | Fully auditable; recomputable | Larger storage | Default for all suites |
| **Precomputed summary only** | Compact reporting | Unauditable denominators | Only alongside the full JSONL |
| **Live dashboard recomputation** | Flexible slicing | Divergent formula versions | Exploration, never the frozen record |

## 6. Self-Verification Checklist

- [ ] Label enum is closed in code and unknown inputs raise errors.
- [ ] Every emitted rate carries `N_assigned`, `N_valid`, and error breakdown.
- [ ] Bootstrap intervals resample scenario/seed clusters, verified by test.
- [ ] Estimators pass hand-computed fixture tests including `N_valid == 0`.
- [ ] Result schema is versioned; scoring code changes produce a new version tag.

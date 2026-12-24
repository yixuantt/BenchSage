---
name: browser-verify-human-comparison
description: Verify blinded vote mapping, tie policies, and reproducible ranking in browser benchmark packages using multi-gate controls.
---

# Verify Blinded Vote Mapping, Tie Policy, and Reproducible Ranking

The human comparison verifier executes independent admission verification across browser agent evaluation packages, ensuring strict rater blinding, deterministic ranking arithmetic, and auditable vote aggregation.

- **References**: [source-boundaries](../../../builder/references/source-boundaries.md), [source-provenance](../../../designer/references/source-provenance.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Materialized human comparison packages, blinded trajectory pairs, rater ballot schemas, recorded vote fixtures, and rating aggregation models.

### Output Artifacts
- **Output Artifacts**: Verification audit report `VERIFY.md` documenting gate admissions (Static, Build, Gold, Nop, Boundary, Reset, Visibility, Construct Validity), ranking reproduction logs, and final admission decisions.

### Role Boundary
- **Role Boundary**: Verifies human comparison packages and ranking aggregation logic independently.
  - *Mandatory Duties*: Execute ranking replay verification; assert complete double-blinding (zero model metadata in voter payloads); verify deterministic Elo and Bradley-Terry score reproduction; assert correct handling of Tie and Both-Invalid votes; pair preference with objective state outcomes.
  - *Strict Prohibitions*: Prohibited from recruiting human raters or altering recorded ballot tallies (reserved for external study). Prohibited from granting waivers for metadata leakage.

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Measure unbiased, double-blinded trajectory preference and mathematically reproducible rating aggregation — the capability admitted human-comparison packages must genuinely exercise.

### Observable Evidence
- **Observable Evidence**: Differential gate evidence: (1) Anonymized ballots contain zero provider metadata; (2) Replaying votes produces identical Elo ratings; (3) Reversing display sides while preserving mapped winner produces identical ratings; (4) Objective task success is verified independently.

### Construct Smells
- **Construct Smells**:
  - *Voter Metadata Leakage*: Exposing model names, system prompts, or generation timestamps in voter payloads.
  - *Artificial Forced Choice*: Coercing tie votes or invalid votes into binary choices, skewing ranking curves.
  - *Order-Flipping Flakiness*: Inconsistent rating calculations that produce divergent ratings depending on arbitrary execution order.
  - *Fluency Halo Bias*: Permitting verbose conversational explanations to override objective failure to complete the web task.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Validate task package structure and file boundaries using `python3 contracts/validate_task_package.py <package>`.
- Audit ballot records and trajectory pairs: assert that model names and provider metadata are completely stripped.

### Step 2: Declared Interface & Package Surface Audit
- Verify that rater payloads present identical starting conditions, prompt text, and viewports for both agent trajectories.
- Confirm that presentation sides (left vs right) are randomized using recorded seeds without leaking run identities.

### Step 3: Oracle & Boundary Controls Audit
- Run the Gold Gate: replay recorded vote fixture `HC-01` (A win -> tie -> B win) from initial rating 1000 with K=32; verify that final Elo ratings match exactly 997.2 and 1002.8 (reward 1.0).
- Run the Nop Gate: pass an empty ballot set and verify it returns initial ratings without harness errors.
- Run the Boundary Gate: test an agent with an incorrect final ticket state; verify that the correctness-first rubric rejects preference based on fluency alone.

### Step 4: Package Validation & Downstream Handoff
- Run the Reset Gate: reverse display side mapping while preserving mapped winners; confirm that aggregated ratings match to 4 decimal places.
- Document all gate transition records and rating aggregation checks in `VERIFY.md` and render the final admission verdict.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Strict Double-Blinded Presentation)*: Viewer payloads must strip model names, provider IDs, and generation timestamps; presentation order (left vs right) must be randomized using a recorded PRNG seed.
- *Invariant 2 (Deterministic Elo Formula Replay)*: Elo rating calculations must follow exact mathematical formulas (`K=32`, initial rating 1000, tie=0.5) and replay deterministically from recorded vote fixtures.
- *Invariant 3 (Retain Negative and Tie Outcomes)*: Raters must have access to `left`, `right`, `tie`, and `both_invalid` options; all votes must be preserved in recorded tallies.
- *Invariant 4 (Task-Stratified Clustering)*: Bootstrapping for confidence intervals must resample across task instances rather than individual votes to account for task-level correlations.

## 5. Decision Heuristics & Trade-offs

| Verification Focus | Procedure & Verification Method | Key Strengths | Limitations & Risks | Recommended Context |
|:---|:---|:---|:---|:---|
| **Blinded Pairwise Elo Arena** | Online logistic update: $R_A \leftarrow R_A + K(S_A - E_A)$ | Fast, incremental updates; intuitive relative strength metric | Dependent on match scheduling and vote sequence order | Dynamic agent leaderboards and head-to-head competitions |
| **Bradley-Terry Maximum Likelihood** | Global logistic regression over pairwise preference matrices | Order-independent; robust parameter estimation with confidence intervals | Computationally heavier; requires complete graph connectivity | Retrospective benchmark evaluation and published paper analyses |
| **Direct Human Completion Timing** | Wall-clock task duration and completion rates | Grounds absolute agent capabilities against human performance | High variability across participant skill levels | Cognitive capability benchmarking and task feasibility studies |

## 6. Self-Verification Checklist

- [ ] Static validation passes via `validate_task_package.py` with zero errors.
- [ ] Trajectory payloads are strictly double-blinded with zero metadata leakage.
- [ ] Replaying recorded vote fixtures reproduces exact Elo ratings to 4 decimal places.
- [ ] Left/right presentation symmetry test preserves mapped winner ratings.
- [ ] Objective state outcome is verified independently alongside subjective votes.

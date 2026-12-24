---
name: build-human-browser-comparison
description: Implement randomized human browser task studies and blinded pairwise agent battles with auditable aggregation records.
---

# Build Human Comparison Workflows

The human comparison builder packages browser agent trajectory pairs, implements strict double-blind presentation wrappers, and computes auditable ranking aggregations using deterministic Elo and Bradley-Terry algorithms.

- **References**: [offline-grounding-runtime](../../references/offline-grounding-runtime.md), [source-boundaries](../../references/source-boundaries.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Designer handoff specifications (`HC-01`), paired agent execution runs, human participant task queues, and rating model configurations (Elo / Bradley-Terry).

### Output Artifacts
- **Output Artifacts**: Anonymized pairwise evaluation bundles, rater ballot schemas, deterministic Elo and Bradley-Terry aggregation scripts, and builder report `BUILD.md`.

### Role Boundary
- **Role Boundary**: Packages trajectory comparison pairs, strips metadata, and computes ranking statistics.
  - *Mandatory Duties*: Match trajectories by task ID and config hash; anonymize model and provider identities; randomize left/right presentation; record explicit Tie and Both-Invalid votes; implement reproducible Elo updates; author negative boundary cases.
  - *Strict Prohibitions*: Prohibited from issuing verification admission decisions (reserved for Verifier). Prohibited from conducting participant recruitment. Prohibited from coercing or discarding tie votes.

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Materialize auditable pairwise comparison and human baseline evaluation pipelines, ensuring uncompromised rater blinding and reproducible ranking metrics.

### Observable Evidence
- **Observable Evidence**: Deterministic vote aggregation outputs, verified Elo rating transitions matching mathematical equations, and reward files written to `/logs/verifier/reward.txt`.

### Construct Smells
- **Construct Smells**:
  - *Metadata Leakage*: Including model identifiers, token costs, or system prompt signatures in voter interfaces.
  - *Tie Coercion*: Forcing voters into binary choices by omitting Tie and Both-Invalid voting options.
  - *Non-Deterministic Aggregation*: Implementing order-dependent ranking updates that produce fluctuating scores across reruns.
  - *Fluency Bias*: Allowing verbose textual self-explanations to outrank successful objective state mutations.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Retrieve completed trajectory pairs (e.g., task `SUP-04` with runs A and B). Pin prompt hashes, viewport settings, and step budgets.
- Strip all provider and model metadata, generating blind cryptographic execution hashes.

### Step 2: Observation & Interface Surface Mapping
- Randomize presentation side (left vs right) using fixed seed (e.g. seed 91 in `HC-01`).
- Emit ballot records: `{task_id, rater_id, left_hash, right_hash, choice, rubric_version}` supporting choices `left`, `right`, `tie`, and `both_invalid`.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Implement deterministic Elo scoring: initialize ratings at 1000 with K=32. Process votes in order (e.g. A win -> tie -> B win, yielding ratings 997.2 and 1002.8).
- Author negative boundary: trajectory A explains failure fluently but ticket is unchanged; verify that objective correctness rubric selects B.

### Step 4: Package Validation & Downstream Handoff
- Validate static task schemas using `python3 contracts/validate_task_package.py <package>`.
- Run vote replay tests verifying that reversing left/right presentation while preserving winner mappings produces identical Elo ratings. Document in `BUILD.md` and hand off to the Verifier.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Strict Double-Blinded Presentation)*: Viewer payloads must strip model names, provider IDs, and generation timestamps; presentation order (left vs right) must be randomized using a recorded PRNG seed.
- *Invariant 2 (Deterministic Elo Formula Replay)*: Elo rating calculations must follow exact mathematical formulas (`K=32`, initial rating 1000, tie=0.5) and replay deterministically from recorded vote fixtures.
- *Invariant 3 (Retain Negative and Tie Outcomes)*: Raters must have access to `left`, `right`, `tie`, and `both_invalid` options; all votes must be preserved in recorded tallies.
- *Invariant 4 (Task-Stratified Clustering)*: Bootstrapping for confidence intervals must resample across task instances rather than individual votes to account for task-level correlations.

## 5. Decision Heuristics & Trade-offs

| Comparison Paradigm | Math & Aggregation Model | Key Strengths | Limitations & Risks | Recommended Context |
|:---|:---|:---|:---|:---|
| **Blinded Pairwise Elo Arena** | Online logistic update: $R_A \leftarrow R_A + K(S_A - E_A)$ | Fast, incremental updates; intuitive relative strength metric | Dependent on match scheduling and vote sequence order | Dynamic agent leaderboards and head-to-head competitions |
| **Bradley-Terry Maximum Likelihood** | Global logistic regression over pairwise preference matrices | Order-independent; robust parameter estimation with confidence intervals | Computationally heavier; requires complete graph connectivity | Retrospective benchmark evaluation and published paper analyses |
| **Direct Human Completion Timing** | Wall-clock task duration and completion rates | Grounds absolute agent capabilities against human performance | High variability across participant skill levels | Cognitive capability benchmarking and task feasibility studies |

## 6. Self-Verification Checklist

- [ ] Evaluator payloads strip all model, vendor, and timestamp metadata.
- [ ] Left/right presentation order is randomized using a recorded reproducible seed.
- [ ] Voting schema explicitly records Tie and Both-Invalid options without truncation.
- [ ] Elo calculation reproduces exact mathematical ratings upon replay.
- [ ] Task package passes `validate_task_package.py` checks with zero errors.

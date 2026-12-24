---
name: design-human-browser-comparison
description: Design human task-completion or pairwise preference evaluation protocols for browser agents with auditable sampling plans.
---

# Design Human Comparison Protocols

The human browser comparison designer specifies evaluation methodologies measuring autonomous agent performance relative to human baselines and peer systems through rigorous pairwise preference battles and calibrated task completion studies.

- **References**: [source-provenance](../../references/source-provenance.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Human participant task trials, pairwise agent trajectories, rater eligibility criteria, presentation randomization schemas, and ranking models.

### Output Artifacts
- **Output Artifacts**: Human evaluation protocols (`HC-01`), rater rubrics, blinded comparison schemas, Elo and Bradley-Terry aggregation scripts, and builder handoffs ([build-human-comparison](../../../builder/sub-skills/build-human-comparison/SKILL.md)).

### Role Boundary
- **Role Boundary**: Defines human evaluation protocols, blinding procedures, and aggregation models.
  - *Mandatory Duties*: Specify participant eligibility, compensation, and device viewport standardization; enforce strict blinding (strip model/vendor identities); include explicit Tie and Both-Invalid options; pair human preference with objective task correctness.
  - *Strict Prohibitions*: Prohibited from recruiting raters or conducting live human trials (external operational boundary). Prohibited from certifying verification admission passes (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate agent usability, interaction efficiency, and subjective quality in comparison to human baselines and peer agent trajectories.

### Observable Evidence
- **Observable Evidence**: Blinded rater choice distributions, inter-annotator agreement statistics (Krippendorff's alpha / Cohen's kappa), and task completion time ratios relative to human performance.

### Construct Smells
- **Construct Smells**:
  - *Unblinded Evaluations*: Exposing model names, token counts, or provider artifacts to evaluators, introducing branding bias.
  - *Forced-Choice Distortions*: Omitting Tie or Both-Invalid voting options, forcing arbitrary choices between equally defective trajectories.
  - *Fluency Halo Effect*: Rewarding eloquent verbal explanations while ignoring underlying failure to update application state.
  - *Uncalibrated Evaluators*: Relying on crowd raters without qualification screening, reference anchors, or sanity-check trap tasks.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Sample representative browser tasks (e.g., BrowserArena, WebGames, CaptchaArena). Pin initial application states, viewports, and action budgets across paired runs.
- Collect trajectory pairs executing under identical starting conditions, logging screenshots, actions, and terminal state.

### Step 2: Observation & Interface Surface Mapping
- Anonymize trajectories: strip model identifiers, timestamps, and provider metadata. Randomize left/right presentation per evaluation session.
- Expose identical task prompts and final state snapshots alongside step-by-step action replays.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Construct structured multi-tier rubric: (1) objective task goal completion; (2) instruction adherence; (3) interaction efficiency and UI clarity.
- Define ranking model (e.g., order-fixed Elo with K=32, tie=0.5, or Bradley-Terry logistic regression). Author sanity check fixture: an agent with incorrect state must lose to one with correct state.

### Step 4: Package Validation & Downstream Handoff
- Stratify task instances across difficulty and domain to prevent single-task dominance in leaderboard ratings.
- Assemble builder handoff with anonymization scripts, voting schema definitions, ranking aggregation routines, and `HC-01` reference vote fixtures.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Strict Double-Blinded Trajectories)*: Present trajectories to raters with completely anonymized model labels and randomized left/right placement.
- *Invariant 2 (Ground-Truth Priority in Rubric)*: Rubrics must prioritize objective state completion over conversational fluency; an agent explaining eloquently why it failed must lose to an agent that completed the goal.
- *Invariant 3 (Explicit Tie & Both-Invalid Handling)*: Never discard ties or both-invalid votes; record them explicitly in the comparison matrix to avoid artificially inflating win rates.
- *Invariant 4 (Counterbalanced Task Presentation)*: Counterbalance task ordering across human participants to control for fatigue and learning effects.

## 5. Decision Heuristics & Trade-offs

| Study Paradigm | Design & Mechanism | Key Strengths | Limitations & Risks | Recommended Context |
|:---|:---|:---|:---|:---|
| **Blinded Pairwise Arena Battles (Elo)** | Side-by-side trajectory presentation; raters select A, B, Tie, or Invalid | Directly captures nuanced human preferences and efficiency differences | Requires high volume of pairwise comparisons; intransitive loops possible | Model leaderboard ranking and comparative usability studies |
| **Human Completion Time & Success Baselines** | Human participants complete tasks under standardized timing and tools | Provides grounded human ceiling and difficulty reference | High recruitment and calibration costs; participant fatigue | Task difficulty calibration and cognitive capability benchmarking |
| **Rubric-Guided Structured Audits** | Detailed checklist of criteria evaluated independently per trajectory | Diagnostic clarity; high inter-rater agreement across dimensions | More labor-intensive per evaluation item | Diagnostic error analysis and detailed system safety reviews |

## 6. Self-Verification Checklist

- [ ] Evaluation protocol strictly blinds model identities, providers, and runtime metadata.
- [ ] Voting schema includes explicit options for Tie and Both-Invalid outcomes.
- [ ] Rubric explicitly ranks objective task completion above explanation fluency.
- [ ] Trajectory presentation order is randomized to prevent left/right position bias.
- [ ] Aggregation formulas (Elo / Bradley-Terry) are deterministically replayable from recorded vote fixtures.

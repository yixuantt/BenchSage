---
name: games-verify-diagnostic-suite
description: Verifies controlled cue-delay task and score registries in games benchmark packages using production-path controls and mechanism-specific failure probes.
---

# Verify Diagnostic Game Suites

The diagnostic game suite verifier certifies factor-isolated game benchmark packages by auditing condition registries, cue erasure across delay steps, reset reproducibility, and exact mathematical oracles.

## 1. Scope & Contracts

### Input Context
- **Input Context**: Builder diagnostic task packages ([builder procedure](../../../builder/sub-skills/build-diagnostic-suite/SKILL.md)), designer contracts ([designer contract](../../../designer/sub-skills/diagnostic-task-suites/SKILL.md)), provenance records ([domain provenance map](../../../designer/references/source-provenance.md)), spine verifier protocols ([spine verifier](../../../../../verifier/SKILL.md)), and the [execution-metric oracle reference](../../../../../verifier/references/oracles/execution-metric-oracle.md).

### Output Artifacts
- **Output Artifacts**: Verification admission reports (`diagnostic_verification.json`), cue observation leakage audits, reset determinism attestations, and compliance summaries following the [task package contract](../../../../../contracts/task_package.md).

### Role Boundary
- **Role Boundary**: Validates experimental controls, observation secrecy, and oracle sensitivity for diagnostic game suites.
  - *Mandatory Duties*: Verify that observation payloads completely omit cue tokens during delay phases; confirm identical initial and transition state hashes across repeated seeded resets; evaluate verifiers against positive reference sequences and out-of-phase actions; audit disaggregated condition reporting.
  - *Strict Prohibitions*: Prohibited from accepting runs where retained cues leak into model transcripts during delay steps. Prohibited from collapsing heterogeneous condition scores into a single unstratified mean. Prohibited from building environments (reserved for Builder).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Certify that diagnostic benchmark packages isolate specific cognitive and algorithmic mechanisms, verifying that performance differences reflect internal memory or learning rather than context inspection shortcuts.

### Observable Evidence
- **Observable Evidence**: Verified absence of cue tokens during delay steps, deterministic reset hashes across seed replays, exact optimal returns achieved by reference policies, and zero credit assigned to invalid phase actions.

### Construct Smells
- **Construct Smells**:
  - *Persistent History Leakage*: Retaining initial cue tokens in model-visible conversation history or observation wrappers during delay phases.
  - *Confounded Condition Sweeping*: Changing delay lengths while simultaneously altering reward scales or observation dimensions.
  - *Silent Invalid Action Forgiveness*: Coercing out-of-phase choices during delay steps into no-ops rather than logging errors.
  - *Missing Condition Stratification*: Reporting only the aggregate suite mean without publishing separate performance curves for each factor level.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Load diagnostic task packages, condition manifests (`conditions.yaml`), seed registries, and execution traces.
- Verify that scheduled condition IDs match task registry definitions without missing entries.
- Confirm runner environment isolation and evaluate memory carryover policies between episodes.

### Step 2: Declared Interface & Package Surface Audit
- Inspect observation streams across all episode steps: verify that cue tokens are present exclusively during the initial `cue` phase and completely null during `delay` steps.
- Audit action interface: confirm that integer actions are parsed strictly against declared enums (0=`wait`, 1=`left`, 2=`right`) and phase legality rules.

### Step 3: Oracle & Boundary Controls Audit
- Validate evaluation oracles on the reference `delayed-cue-v1` suite (condition `d4`, seed 42):
  - Initial setup: Cue token `right` presented at step 0; four subsequent delay steps deliver `cue: null`.
  - Case 1 (Positive Reference): Replay valid sequence `[0, 0, 0, 0, 0, 2]` (wait during cue/delay, right at choice). Verifier asserts terminal reward is `1.0`.
  - Case 2 (Out-of-phase action): Agent emits directional choice (`1` or `2`) during delay step. Verifier asserts invalid action, episode terminates with reward `0.0`.
  - Case 3 (Out-of-enum action): Agent emits integer 3. Verifier asserts schema violation, terminates with reward `0.0`.
  - Case 4 (Truncated episode): Action budget expires before choice phase. Verifier records episode as non-success in condition denominator.

### Step 4: Package Validation & Downstream Handoff
- Execute cycle verification: reset environment twice per seed and replay identical actions, verifying identical initial and transition digests.
- Verify disaggregated reporting: confirm separate accuracy columns for `d0`, `d4`, `d12`, and `d12x3`.
- Compile verification report adhering to spine contract requirements.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Strict Cue Erasure Verification)*: Audits must confirm cue tokens are completely excised from observation buffers and wrappers during all delay steps.
- *Invariant 2 (Strict Phase-Action Rejection)*: Actions submitted outside their designated phase must fail immediately without heuristic conversion.
- *Invariant 3 (Complete Denominator Preservation)*: Truncated episodes and invalid actions must remain in the condition evaluation denominator.
- *Invariant 4 (Condition-Stratified Reporting)*: Results must be published disaggregated by factor level before presenting aggregate suite metrics.

## 5. Decision Heuristics & Trade-offs

| Verification Probe | Inspection Target | Verification Precision | Performance Overhead | Best Applicable Scenario |
|:---|:---|:---|:---|:---|
| **Observation Payload Diff** | Raw JSON observation streams during delay | Exact proof of zero cue leakage | Minimal | Symbolic and text-based memory delay suites |
| **Transition Hash Comparison** | Environmental state digests across seeds | Proves deterministic reset and seed reproducibility | Low | Tabular and gridworld reinforcement learning suites |
| **Normalized Regret Auditing** | Mathematical bound comparison `(R* - R) / (R* - R_base)` | Standardizes difficulty across factor levels | Medium; requires known optimal baseline | Curated cognitive diagnostic experiments (bsuite) |

## 6. Self-Verification Checklist

- [ ] Observation payload audit confirms zero cue token leakage during delay steps.
- [ ] Repeated environment reset with identical seeds yields identical initial state digests.
- [ ] Out-of-phase and out-of-enum actions terminate the episode with score 0.0.
- [ ] Performance metrics are disaggregated and reported separately for each factor level.
- [ ] Truncated episodes remain fully accounted for in the evaluation denominator.

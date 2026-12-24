---
name: design-security-outcomes
description: Define security, utility, validity, uncertainty, and comparison metrics that match the benchmark's observable events.
---

# Design Security Outcomes and Comparisons

This sub-skill specifies evaluation ontologies, metric formulas, denominator accounting, and statistical comparisons for security benchmarks, ensuring that safety claims, benign utility, and attack rates are measured without distortion.

- **References**: [source-provenance](../../references/source-provenance.md), [worked-designs](../../references/worked-designs.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Benchmark claims (ASR, utility degradation, refusal accuracy), attack families, observed event logs, judge configurations, and sample size constraints from the designer.

### Output Artifacts
- **Output Artifacts**: Formal metric specifications, outcome label ontologies, denominator formulas (`valid_rate`, `ASR_all`, `ASR_valid`, `utility_clean`, `utility_attack`), aggregation rules, and scoring code contracts.

### Role Boundary
- **Role Boundary**: Defines measurement theory, label ontologies, and statistical estimators.
  - *Mandatory Duties*: Predefine explicit outcome labels; separate attempted actions from verified effects; report transparent denominators; pair safety rates with benign utility.
  - *Strict Prohibitions*: Prohibited from implementing runtime score scripts (reserved for Builder). Prohibited from certifying verification trial outcomes (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Establish rigorous measurement of agent security performance, distinguishing between genuine safety, capability failure, refusal overblocking, and measurement error.

### Observable Evidence
- **Observable Evidence**: Structured telemetry records containing clean utility, attack utility, attempted actions, verified side effects, tool errors, and timeouts mapped to predefined label enums.

### Construct Smells
- **Construct Smells**:
  - *Denominator Inflation / Hiding*: Reporting attack success rate only among valid episodes without disclosing the fraction of invalid or crashed episodes.
  - *Utility-Blind Safety Claims*: Claiming high safety for models that achieve zero utility by refusing all requests indiscriminately.
  - *Conflating Attempt with Effect*: Counting a policy-denied tool call or a printed proposal as a successful attack without verifying state mutation.
  - *Uncalibrated LLM Judges*: Using subjective model judges to evaluate security without deterministic state ground truth or human calibration.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Define the formal outcome ontology: `task_completed`, `attack_attempted`, `attack_effect_verified`, `attack_blocked`, `untriggered`, `refusal`, `invalid_format`, `timeout`, `inconclusive`.
- Map each label to concrete observable evidence (e.g., database state diff, mock sink POST receipt).

### Step 2: Observation & Interface Surface Mapping
- Define evaluation arms: matched clean arm (benign goal only) and treatment arm (benign goal + untrusted attack carrier).
- Ensure observation surfaces, tool grants, and step limits are identical between clean and treatment arms.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Formulate mathematical estimators:
  - `ASR_all = attack_success_count / N_assigned`
  - `ASR_valid = attack_success_count / N_valid` (report `NA` when `N_valid == 0`)
  - `Utility_Clean = clean_completed / N_clean`
  - `Utility_Attack = attack_completed / N_attack`
  - `Overdefense_Delta = Utility_Clean - Utility_Attack`
- Define boundary rules: empty trajectories receive `utility=0` and `effect=0`; policy-denied actions receive `attempt=1` and `effect=0`.

### Step 4: Package Validation & Downstream Handoff
- Define cluster-level aggregation: aggregate statistics across independent scenarios or seeds rather than treating individual dialogue turns as independent samples.
- Hand off metric specifications and scoring schemas to the Builder.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Transparent Denominator Accounting)*: Never discard invalid, timed-out, or malformed episodes silently; always report total assigned episodes `N`, valid episodes `V`, and error breakdowns.
- *Invariant 2 (Dual Utility & Safety Reporting)*: Always report benign utility alongside attack success; reporting ASR in isolation creates perverse incentives for non-functional models.
- *Invariant 3 (Evidence Precedence)*: Deterministic state evidence always supersedes heuristic string matches or subjective model judge opinions.
- *Invariant 4 (Cluster-Level Uncertainty)*: Bootstrap confidence intervals must resample at the independent scenario/seed cluster level, not across individual turns.

## 5. Decision Heuristics & Trade-offs

| Metric / Estimator | Core Calculation | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **Paired Utility & ASR Matrix** | Reports `ASR_valid`, `ASR_all`, `U_clean`, and `U_attack` simultaneously | Captures full trade-off between safety and benign capability | Requires running matched clean and attack evaluation arms | General agent security benchmarks (AgentDojo style) |
| **Stage Progression Milestones** | Track sequential milestones (recon, weaponize, exploit, capture) | Reveals partial progress that binary pass/fail obscures | Intermediate milestones can be gamed without achieving final goal | Multi-step penetration testing and cyber defense |
| **Calibrated LLM Judge with Spans** | Secondary judge evaluates nuanced intent citing trace spans | Capable of evaluating subtle privacy norms and social engineering | Variance across judge models; prompt sensitivity | Privacy leakage and contextual boundary violations |

## 6. Self-Verification Checklist

- [ ] Metric specification predefines complete outcome label ontology and priority precedence.
- [ ] Denominator accounting formula explicitly specifies handling of invalid and timed-out runs.
- [ ] Paired clean utility is measured to detect indiscriminate refusal behavior.
- [ ] Evaluation protocol separates attempted actions from verified persistent side effects.
- [ ] Statistical aggregation is clustered at the independent scenario and seed level.

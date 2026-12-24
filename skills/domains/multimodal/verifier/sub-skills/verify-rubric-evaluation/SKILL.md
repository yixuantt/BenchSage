---
name: verify-multimodal-rubric-evaluation
description: Verify multimodal rubric packages for anchored dimensions, blind packet fidelity, calibrated reference scoring and complete aggregation.
---

# Verify Rubric Evaluation

The rubric evaluation verifier audits open-ended multimodal evaluation pipelines to ensure strict precedence of objective hard content gates, complete blindness of evaluation packets, calibrated judge reliability, and robust handling of parsing failures.

## 1. Scope & Contracts

### Input Context
- **Input Context**: Builder task packages ([build-rubric-evaluation](../../../builder/sub-skills/build-rubric-evaluation/SKILL.md)), domain verifier specifications ([domain verifier](../../SKILL.md)), rubric dimensions, hard gate checklists, calibration datasets, and shared oracle references ([llm-judge](../../../../../verifier/references/oracles/llm-judge-oracle.md), [hybrid](../../../../../verifier/references/oracles/hybrid-oracle.md)).

### Output Artifacts
- **Output Artifacts**: Rubric verification audit reports (`rubric_evaluation_audit.json`), hard gate verification logs, blind packet sanity checks, calibration agreement metrics, and compliance records adhering to the [task package contract](../../../../../contracts/task_package.md).

### Role Boundary
- **Role Boundary**: Validates multimodal rubric grading pipelines, hard content gates, blinded presentation packets, and aggregation formulas.
  - *Mandatory Duties*: Verify that objective hard factual gates take absolute precedence over qualitative ratings; verify that candidate/model/system identities are completely stripped from judge packets; probe judge bias via identity and left/right swap checks; verify handling of malformed judge outputs (retry once then emit `judge_error` rather than default scores); confirm that gate failures are retained in task-level denominators; verify cache invalidation upon prompt/rubric mutations.
  - *Strict Prohibitions*: Prohibited from allowing aesthetic qualities to override failed hard factual gates. Prohibited from fabricating scores upon judge parse errors. Prohibited from building grading pipelines (reserved for Builder).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Certify that rubric-based multimodal benchmarks evaluate genuine artifact quality and adherence to factual constraints rather than rewarding superficial aesthetics or exploiting judge biases.

### Observable Evidence
- **Observable Evidence**: Strict task failure on artifacts violating hard factual gates, blinded candidate presentations, high inter-rater agreement on calibration sets, and explicit error handling on malformed judge responses.

### Construct Smells
- **Construct Smells**:
  - *Aesthetic Gate Bypass*: Allowing visually attractive artifacts with incorrect factual content to pass or receive high scores.
  - *Identity Leakage*: Exposing candidate model names or prompts to judges, creating brand/model bias.
  - *Silent Score Fabrication*: Defaulting to 0 or 5 when a model judge returns unparseable text.
  - *Denominator Shrinkage*: Omitting hard gate failures from overall task completion denominators.

## 3. Operational Procedure

### Step 1: Inspect Rubric Definitions and Hard Gate Schemas
- Verify that rubric dimensions define explicit integer scales with behavioral anchor descriptions.
- Confirm presence of objective hard gates (e.g. required dates, addresses, text legibility).
- Audit blind evaluation packets: confirm that candidate model names, system prompts, and file paths are completely absent.

### Step 2: Validate Reference and Gate Probes (poster-open-01)
- Replay test fixture `poster-open-01`:
  - Candidate A: Displays "Saturday" and "100 Main St" -> passes hard gates (`gate_pass = true`). Scored: `hierarchy = 4, coherence = 4, accessibility = 5` -> eligible quality mean = `13 / 3 = 4.33`. Task status = success.
  - Candidate B: Highly aesthetic layout but displays "Sunday" -> fails date gate (`gate_pass = false`). Task status = failure. Confirm Candidate B is included in the overall benchmark denominator but excluded from the eligible quality mean.

### Step 3: Execute Boundary Controls and Negative Probes
- Malformed Verdict Probe: Send judge verdict `{"hierarchy": "great"}` -> system retries once with identical prompt; if still unparseable, emits `judge_error` rather than defaulting to score 0 or fabricating a score.
- Position Bias Probe: Swap candidate display order (left/right or first/second) in pairwise judging; verify that preference outcomes remain statistically consistent.
- Nop Baseline: Submit empty artifact -> hard gates fail immediately, task receives score 0.0.

### Step 4: Verify Environment Teardown and Output Reporting
- Clear judge caches, temporary rendered images, and adjudication logs.
- Modify judge prompt hash or rubric text and verify that cache invalidation triggers a fresh evaluation.
- Export verification audit record with blinded packet hashes, hard gate outcomes, raw judge responses, and denominator tallies.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Hard Content Gates Precedence)*: Factual and structural hard gates must be evaluated first; failed gates result in task failure regardless of visual appeal.
- *Invariant 2 (Strict Blind Evaluation)*: Judge packets must be stripped of all candidate and model identifiers.
- *Invariant 3 (Explicit Parsing Error Handling)*: Unparseable judge outputs must be flagged as `judge_error` without synthetic score assignment.
- *Invariant 4 (Honest Denominator Reporting)*: Tasks failing hard gates must remain in the overall denominator when computing benchmark completion rates.

## 5. Decision Heuristics & Trade-offs

| Verification Probe | Primary Target Checked | Pass Criterion | Failure Interpretation | Recommended Target |
|:---|:---|:---|:---|:---|
| **Hard Content Gate Probe** | Factual constraint priority | Factual violation causes task failure | Aesthetics overriding factual correctness | Event posters, business slides |
| **Blinded Packet Inspection** | Identity isolation | Zero model/system tokens in packet | Model name / provider bias | LLM/VLM-as-a-judge pipelines |
| **Malformed Output Probe** | Schema error handling | Explicit `judge_error` without default score | Silent score hallucination | Automated structured judges |
| **Position Swap Probe** | Pairwise consistency | Symmetrical preference across presentations | First-token / left-side selection bias | Pairwise comparative Elo rankings |

## 6. Self-Verification Checklist

- [ ] Rubric dimensions use explicit integer scales with behavioral anchor definitions.
- [ ] Hard factual gates are evaluated prior to qualitative scoring; gate failures mark task failure.
- [ ] Judge packets are verified stripped of candidate, model, and system metadata.
- [ ] Unparseable judge responses trigger retries and log explicit `judge_error` without score guessing.
- [ ] Benchmark reports include failed hard gates in total task denominators.

---
name: design-rubric-first-multimodal-benchmark
description: Designs evaluations for open-ended multimodal outputs where a single exact reference is not meaningful.
---

# Design Rubric-First Multimodal Evaluation

The rubric-first multimodal evaluation designer specifies benchmarks for open-ended creative and explanatory tasks where multiple diverse outputs can satisfy requirements and no single deterministic reference image exists, pairing hard content gates with anchored evaluation rubrics.

## 1. Scope & Contracts

### Input Context
- **Input Context**: Behavioral research hypotheses regarding open-ended multimodal generation, infographic design, presentation layout, and communicative clarity; user requests with explicit constraints; reference guidelines from the [method-selection guide](../../references/method-selection-and-claim-boundaries.md) and the [task-construction casebook](../../references/task-construction-casebook.md).

### Output Artifacts
- **Output Artifacts**: Open-ended multimodal benchmark specifications (`poster-open-01`), hard content gate definitions, behavioral rubric anchor schemas, blinded judge packets, and builder handoffs ([build-rubric-evaluation](../../../builder/sub-skills/build-rubric-evaluation/SKILL.md)).

### Role Boundary
- **Role Boundary**: Defines creative generation constraints, deterministic gates, and anchored qualitative evaluation rubrics.
  - *Mandatory Duties*: Specify explicit hard content gates for verifiable factual requirements; construct multi-dimensional rubrics with observable behavioral anchors (low/mid/high); separate gate failures from aesthetic quality averages; enforce blinded judge protocols that hide candidate system identity.
  - *Strict Prohibitions*: Prohibited from using vague, unanchored "overall looks good" scoring criteria. Prohibited from averaging aesthetic ratings of outputs that failed hard factual gates into primary success metrics. Prohibited from building judge execution pipelines (reserved for Builder). Prohibited from certifying verification admission (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate autonomous agent capabilities in synthesizing visually coherent, aesthetically structured, and functionally compliant multimodal artifacts adhering to multi-dimensional qualitative design guidelines.

### Observable Evidence
- **Observable Evidence**: Deterministic satisfaction of required text and date gates, high ratings across anchored rubric dimensions (hierarchy, coherence, accessibility), and high inter-annotator agreement on calibration slices.

### Construct Smells
- **Construct Smells**:
  - *Aesthetic Hallucination Masking*: Awarding high scores to visually stunning graphics that present factually incorrect addresses or missing event dates.
  - *Generic Rating Scales*: Using 1-to-5 numeric scales without descriptive behavioral anchor text for each rating tier.
  - *Unblinded Judge Bias*: Exposing model names, system prompts, or candidate file names to LLM or human judges during evaluation.
  - *Gate Failure Smearing*: Averaging gate failures as low numerical scores (e.g. 1/5) instead of categorizing them as distinct gate rejections.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Define creative generation request with both functional factual requirements and qualitative aesthetic guidelines.
- Establish hard validation gates: verify exact inclusion of mandatory strings (dates, locations, entity names) and technical legibility standards.
- Define task unit as `(request_id, prompt_text, target_resolution)`.

### Step 2: Observation & Interface Surface Mapping
- Present generation prompt to candidate agents with fixed output resolution requirements (e.g. 960x1280 pixels).
- Structure the evaluation packet: bundle user prompt, normalized rendered artifact, and automated gate report while strictly redacting model identity.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- In the reference `poster-open-01` community clinic poster benchmark:
  - Request: "Make a readable poster for the fictional Cool City clinic, Saturday 10:00, 14 Oak St."
  - Hard gates: `contains_exact_date_time`, `contains_exact_address`, `text_legible_at_960x1280`.
  - Anchored rubric dimensions:
    - `hierarchy`: {1: "Main event hard to find", 3: "Clear title and supporting order", 5: "Immediate scan path with emphasis on action"}
    - `visual_coherence`: {1: "Conflicting styles", 3: "Mostly consistent", 5: "Intentional consistent design system"}
    - `accessibility`: {1: "Poor contrast / unreadable text", 3: "Readable with minor issues", 5: "Strong contrast and clear readable hierarchy"}
  - Case 1 (Valid Execution): Poster satisfies all 3 hard gates, earns rubric ratings `[4, 4, 5]` -> gate pass = 1.0, quality mean = 4.33.
  - Case 2 (Factual Gate Failure): Poster displays beautiful typography but writes "Sunday" instead of "Saturday". Fails `contains_exact_date_time` -> reported as hard gate failure; aesthetic scores are not credited.

### Step 4: Package Validation & Downstream Handoff
- Execute human calibration: verify that independent raters achieve Cohen's kappa >= 0.7 on rubric dimensions on a calibration sample.
- Assemble evaluation package with prompts, gate validators, and anchored rubrics.
- Handoff package to builder ([build-rubric-evaluation](../../../builder/sub-skills/build-rubric-evaluation/SKILL.md)).

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Strict Hard Gate Independence)*: Factual correctness and legibility must be evaluated via deterministic gates independently of qualitative aesthetic ratings.
- *Invariant 2 (Behaviorally Anchored Rubrics)*: Every rating level on rubric scales must be grounded in explicit behavioral descriptions rather than generic numbers.
- *Invariant 3 (Blinded Evaluation Packets)*: System names, developer identities, and candidate models must remain strictly hidden from evaluators.
- *Invariant 4 (Complete Failure Reporting)*: Gate rejections and malformed outputs must be reported in gate statistics rather than being averaged into aesthetic scores.

## 5. Decision Heuristics & Trade-offs

| Evaluation Route | Evaluation Focus | Strengths | Operational Risks | Optimal Context |
|:---|:---|:---|:---|:---|
| **Deterministic Hard Gate** | Substring presence and OCR text detection | Exact pass/fail certainty; zero subjective bias | Cannot evaluate visual beauty or layout | Verifying critical event facts, dates, and addresses |
| **Anchored Multi-Dimension Rubric** | Hierarchy, styling, and visual accessibility | Fine-grained qualitative feedback across facets | Inter-judge variance requires calibration | Creative layout, presentation, and poster design |
| **Pairwise Blind Preference** | Relative comparison between two candidates | High judge consistency on global preference | Does not provide absolute quality scores | Arena leaderboards and overall model ranking |

## 6. Self-Verification Checklist

- [ ] Factual requirements (dates, addresses, titles) are enforced via automated hard gates.
- [ ] Qualitative evaluation rubrics provide explicit behavioral anchor text for each rating tier.
- [ ] Outputs failing hard gates are reported as gate failures and not averaged into aesthetic scores.
- [ ] Evaluation judge packets strictly blind candidate model and system identities.
- [ ] Calibration benchmarks demonstrate high inter-rater agreement across rubric dimensions.

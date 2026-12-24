---
name: build-multimodal-rubric-evaluation
description: Builds blind and calibrated human or model-judge pipelines for open-ended multimodal benchmark outputs.
---

# Build Rubric-First Evaluation Benchmarks

The rubric-first multimodal evaluation builder constructs blinded, calibrated human and model-judge pipelines for open-ended visual and document generation tasks, enforcing hard factual gates before aggregating anchored qualitative scores.

## 1. Scope & Contracts

### Input Context
- **Input Context**: Designer rubric task specifications (`poster-open-01`), candidate multimodal outputs (rendered posters, infographics, slides), objective content criteria, anchored grading rubrics, and reference notes ([source-implementation-notes](../../references/source-implementation-notes.md), [source-provenance](../../../designer/references/source-provenance.md)).

### Output Artifacts
- **Output Artifacts**: Blinded judge packets, calibrated grading pipelines, hard gate validators, multi-dimensional rubric evaluators, adjudication logs, and verifier handoffs ([verify-rubric-evaluation](../../../verifier/sub-skills/verify-rubric-evaluation/SKILL.md)).

### Role Boundary
- **Role Boundary**: Implements blinded evaluation packets and calibrated multi-dimensional grading pipelines.
  - *Mandatory Duties*: Freeze score semantics and integer anchor ranges; separate objective hard content gates (dates, addresses, legibility) from qualitative style scores; strip candidate, model, and prompt identity metadata from judge packets; enforce strict schema validation on judge outputs; emit explicit `judge_error` records on repeated format failures rather than fabricating scores.
  - *Strict Prohibitions*: Prohibited from allowing qualitative aesthetic scores to override failed hard content gates. Prohibited from using vague, unanchored adjective-only grading prompts. Prohibited from fabricating scores upon judge parse errors. Prohibited from certifying verification admission (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate autonomous agent capabilities in producing open-ended multimodal artifacts (posters, infographics, diagrams) that satisfy objective factual constraints and meet high-quality visual/communicative standards.

### Observable Evidence
- **Observable Evidence**: High inter-rater agreement (weighted kappa / ICC >= 0.75), strict filtering of artifacts violating hard content gates, blinded candidate presentations, and reproducible multi-dimensional score distributions.

### Construct Smells
- **Construct Smells**:
  - *Aesthetic Gate Bypass*: Awarding high overall scores to visually appealing artifacts that contain factual errors (e.g. wrong date or location).
  - *Unanchored Rubrics*: Using vague subjective scales (e.g. "poor", "good", "great") without concrete behavioral anchor descriptions.
  - *Identity Leakage*: Exposing model names, system prompts, or creator identifiers to human or VLM judges.
  - *Silent Error Fabrication*: Defaulting to score 0 or score 5 when a model judge produces a malformed JSON response instead of logging a parse failure.

## 3. Operational Procedure

### Step 1: Freeze Score Semantics and Hard Gates
- Define integer rubric dimensions with explicit anchor descriptions (e.g. 1 to 5 scale with behavioral criteria per score).
- Establish objective hard gates:
  - Factual constraints (e.g. correct date, venue address, required sponsor logos).
  - Minimum technical legibility (e.g. contrast ratio, font size >= 12pt).
- Record evaluator metadata: rubric version, judge model/provider, prompt hash, temperature/decoding parameters, and timestamp.

### Step 2: Build Blind Complete Judge Packets
- Render candidate outputs into canonical formats (e.g. 960x1280 PNG).
- Construct blind evaluation packets:
  ```json
  {
    "packet_id": "pkt_poster_01_a",
    "prompt": "Design an event poster for the Saturday Community Workshop at 100 Main St.",
    "rendered_artifact_ref": "renders/cand_a.png",
    "rubric_ref": "rubrics/event_poster_v1.json",
    "hard_gate_checklist": [
      {"field": "date", "required_value": "Saturday"},
      {"field": "address", "required_value": "100 Main St"}
    ]
  }
  ```
- Strip all model names, team IDs, and file system paths. Randomize presentation order for pairwise judging.

### Step 3: Implement Aggregation Framework
- Execute evaluation across two distinct stages:
  1. Stage 1 (Hard Content Gates): Programmatic checks verify presence of required factual strings and legible dimensions. Artifacts failing hard gates receive `gate_pass = false` and are logged as task failures.
  2. Stage 2 (Anchored Rubric Grading): Eligible artifacts are evaluated across qualitative dimensions (e.g. visual hierarchy, coherence, accessibility).
- Strict Parsing & Retries: Parse judge JSON outputs strictly against schemas. A parsing failure triggers one identical retry; persistent failure emits `judge_error` without score fabrication.

### Step 4: Execute Worked Implementation (poster-open-01)
- Packet `poster-open-01` requires an event poster for Saturday at 100 Main St.
- Candidate A: Displays "Saturday, Oct 12" and "100 Main St"; passes hard gates (`gate_pass = true`). Scored: `hierarchy = 4, coherence = 4, accessibility = 5` -> eligible quality mean = `13 / 3 = 4.33`. Overall status = success.
- Candidate B: Visually stunning layout but prints "Sunday, Oct 13"; fails date gate (`gate_pass = false`). Overall status = task failure. Raw qualitative ratings may be retained descriptively but do not override the gate.
- Candidate C: Model judge returns `{"hierarchy": "great"}` instead of an integer. System retries once; if still unparsed, emits `judge_error`.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Hard Content Gates Precedence)*: Objective factual criteria must be satisfied before qualitative rubric scores are considered eligible.
- *Invariant 2 (Strict Blind Evaluation)*: Judge packets must be stripped of all candidate, team, model, and system metadata.
- *Invariant 3 (Explicit Schema Enforcement)*: Judge outputs must strictly adhere to typed numeric schemas; unresolvable format errors must emit `judge_error` rather than default scores.
- *Invariant 4 (Decoupled Gate and Quality Metrics)*: Benchmark reports must publish hard gate pass rates and conditional quality scores as independent metrics.

## 5. Decision Heuristics & Trade-offs

| Evaluation Paradigm | Objective Gate Rigor | Judge Cost & Latency | Agreement Reliability | Recommended Scope |
|:---|:---|:---|:---|:---|
| **Two-Stage Gate + Rubric** | High (exact factual verification first) | Moderate (VLM judge only for gate passes) | High ($\kappa \ge 0.80$ on factual criteria) | Promotional posters, infographics, structured slides |
| **Anchored Direct Scoring** | Moderate (integrated into rubric anchors) | Low (single-pass multi-modal judge) | Moderate ($\kappa \approx 0.65$–$0.75$) | Creative illustrations, visual storytelling |
| **Blind Pairwise Elo** | Low (relative preference comparison) | High ($O(N \log N)$ comparative matches) | High (consistent relative ranking) | Graphic design aesthetics, artistic style transfer |
| **AST / Programmatic Match** | Absolute (direct property extraction) | Minimal (instantaneous code execution) | Deterministic ($1.0$ agreement) | Vector graphics (SVG), presentation slides (PPTX) |

## 6. Self-Verification Checklist

- [ ] Rubric dimensions use explicit integer scales with behavioral anchor definitions.
- [ ] Objective hard factual gates are evaluated prior to qualitative score aggregation.
- [ ] Candidate, model, and system identifiers are completely excluded from judge packets.
- [ ] Judge output schemas are strictly enforced with explicit error logging upon parse failures.
- [ ] Hard gate pass rates and conditional qualitative scores are reported independently.

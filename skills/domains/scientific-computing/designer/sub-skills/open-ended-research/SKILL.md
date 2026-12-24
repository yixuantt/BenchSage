---
name: design-open-ended-scientific-research
description: Design staged open-ended scientific research benchmarks with verifiable hypotheses, experimental artifact requirements, and calibrated rubrics.
---

# Design Open-Ended Scientific Research Benchmarks

This sub-skill specifies evaluations measuring an agent's capability to conduct multi-stage scientific research: generating novel testable hypotheses, designing computational experiments, executing simulations or statistical analyses, and producing structured scientific reports.

- **References**: [design-decisions](../../references/design-decisions.md), [source-provenance](../../references/source-provenance.md), [worked-designs](../../references/worked-designs.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Scientific literature corpora, domain background knowledge, research questions, experimental tool capabilities, and evaluation budgets from the accepted plan.

### Output Artifacts
- **Output Artifacts**: Formal staged research task specifications, literature index references, hypothesis validity criteria, experimental artifact schemas, rubric calibration anchors, and builder handoff documentation.

### Role Boundary
- **Role Boundary**: Specifies research stages, artifact schemas, and rubric calibration anchors.
  - *Mandatory Duties*: Partition open-ended research into verifiable stages (hypothesis -> experiment -> analysis -> conclusion); define concrete artifact schemas for each stage; calibrate rubrics against human domain expert consensus.
  - *Strict Prohibitions*: Prohibited from provisioning computational research clusters (reserved for Builder). Prohibited from certifying verification admission passes (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate scientific reasoning, literature synthesis, hypothesis formulation, experimental design, computational execution, and evidence-grounded scientific writing.

### Observable Evidence
- **Observable Evidence**: Production of verifiable intermediate artifacts: formal hypothesis statements with falsification conditions, executable Python/R experimental scripts, generated plots/data tables, and reports citing concrete data evidence.

### Construct Smells
- **Construct Smells**:
  - *Ungrounded Plausibility Hallucination*: Scientific reports filled with persuasive scientific prose that lack executable experimental scripts or empirical data backings.
  - *Unfalsifiable Hypotheses*: Hypotheses formulated so broadly that no computational experiment could ever disprove them.
  - *Single-Stage Text Generation*: Evaluating scientific research purely as a single-turn paper writing task without requiring tool invocation or data processing.
  - *Uncalibrated LLM Rubrics*: Grading scientific quality using subjective model judges without anchored reference papers or human agreement studies.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Assemble curated scientific literature corpus and background datasets for target research questions (e.g., drug discovery, materials property prediction, astrophysics analysis).
- Pin computational tools (Python data science stack, domain simulation packages).

### Step 2: Observation & Interface Surface Mapping
- Expose research problem statements and literature access tools to the agent.
- Structure the workflow into 4 mandatory milestone checkpoints:
  - Checkpoint 1: Hypothesis statement and literature justification.
  - Checkpoint 2: Executable experiment script and data pipeline.
  - Checkpoint 3: Execution outputs (raw data tables, convergence logs, figures).
  - Checkpoint 4: Final scientific findings synthesis.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Implement deterministic gates for Checkpoints 1-3: verify hypothesis JSON schema, execute the experimental script in an isolated sandbox, and verify output artifact generation.
- Implement calibrated rubrics for Checkpoint 4: require citations to specific numerical results produced in Checkpoint 3; anchor rubrics against expert-graded human reference reports.
- Author negative controls: an unexecutable experiment script fails Checkpoint 2; a report citing fabricated numbers absent from output tables fails evidence validation.

### Step 4: Package Validation & Downstream Handoff
- Group research tasks by domain discipline and data scale.
- Assemble builder handoff package containing literature packages, milestone artifact schemas, and calibration anchors.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Execution-Grounded Claims)*: Every claim made in the final scientific report must be grounded in numerical outputs generated during the execution checkpoint; fabricated numbers trigger immediate task failure.
- *Invariant 2 (Falsifiable Hypothesis Invariant)*: Hypotheses must declare explicit quantitative falsification criteria; vague qualitative statements fail Checkpoint 1.
- *Invariant 3 (Script Reproducibility)*: Experimental scripts produced by the agent must execute cleanly and deterministically in a fresh sandbox without interactive debugging.
- *Invariant 4 (Anchored Rubric Calibration)*: Open-ended evaluation rubrics must be anchored to concrete human expert-graded exemplar reports to prevent judge drift.

## 5. Decision Heuristics & Trade-offs

| Research Benchmark Paradigm | Milestone Architecture | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **Staged Artifact Checkpoints** | Four sequential gates (hypothesis, code, data, report) | Enforces genuine experimental methodology; clear failure attribution | Higher authoring cost for multi-stage harnesses | Autonomous scientific discovery and computational research |
| **Reproducible Script + Metric** | Agent produces a model/algorithm evaluated on held-out test data | 100% objective, execution-grounded score | Measures ML engineering more than broad scientific discovery | Scientific ML benchmarking and competitive modeling |
| **Evidence-Grounded Paper Review** | Agent writes paper; rubric verifies claims against produced data tables | Evaluates scientific communication and contextual synthesis | LLM judge variance; requires human calibration anchors | Multi-disciplinary research and literature synthesis tasks |

## 6. Self-Verification Checklist

- [ ] Open-ended research task is partitioned into structured, verifiable milestone checkpoints.
- [ ] Hypothesis checkpoint requires explicit, quantitative falsification conditions.
- [ ] Experimental script executes cleanly in an isolated sandbox and generates required data artifacts.
- [ ] Final report claims are audited against generated execution data to prevent hallucinated numbers.
- [ ] Scoring rubrics are calibrated against expert-graded human benchmark reports.

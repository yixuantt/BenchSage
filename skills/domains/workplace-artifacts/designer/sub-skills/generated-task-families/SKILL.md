---
name: generated-task-families-design
description: Designs reproducible benchmark construction or task-authoring evaluations using mined, generated, or agent-authored task families.
---

# Design Generated Task Families

Generated task families evaluate an agent's ability to construct valid, calibrated, and novel benchmark tasks, or serve as a methodology for procedurally mining and expanding enterprise evaluation corpora. This design route formalizes family blueprints, lineage tracking, quality gates, and difficulty calibration.

- **References**: [generated-family-worked-design](../../references/generated-family-worked-design.md), [evidence-boundaries](../../references/evidence-boundaries.md), [source-provenance](../../references/source-provenance.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Target capability definitions, seed scenario domains, raw corporate templates, transformation rules, generator configs/prompts, target difficulty bands, and evaluation budgets.

### Output Artifacts
- **Output Artifacts**: Family blueprint specifications, lineage manifests mapping seeds to variants, independent review criteria, reference solutions, negative control definitions, split isolation policies, and builder handoff documentation for [build-generation-split-and-quality-gates](../../../builder/sub-skills/build-generation-split-and-quality-gates/SKILL.md).

### Role Boundary
- **Role Boundary**: Defines family structure, mutation axes, quality gates, and calibration criteria.
  - *Mandatory Duties*: Specify explicit blueprint dimensions and variants; partition splits by source family or template seed before generating variants; require reference solutions and negative controls for every generated task; establish attrition logging.
  - *Strict Prohibitions*: Prohibited from generating container images or materializing runtime packages (reserved for Builder). Prohibited from executing verification trials or certifying release manifests (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate automated benchmark authoring capability, including task specification consistency, oracle precision, valid constraint generation, and difficulty calibration.

### Observable Evidence
- **Observable Evidence**: Generated tasks pass schema validation, execute reference solutions to completion with full reward, fail on no-op or faulty submissions, exhibit measured difficulty within predeclared pass-rate bands across fixed solver models, and produce zero cross-split duplicate leakage.

### Construct Smells
- **Construct Smells**:
  - *Random Row Partitioning*: Shuffling generated variants across train/test splits, leaking scenario structure and template constants across evaluation partitions.
  - *Survivor-Only Reporting*: Discarding failed generator attempts without logging candidate attrition rates, masking benchmark generation fragility.
  - *Self-Scoring Without Independent Oracles*: Relying on the task-authoring agent to evaluate its own generated tasks without external verifier execution.
  - *Ungrounded Parametric Swaps*: Generating tasks via superficial regex name swaps that fail to introduce genuine semantic or computational variation.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Identify authentic seed scenarios and enterprise document templates (e.g., invoices, supply chain ledgers, payroll sheets).
- Define family blueprint parameters: allowable parameter ranges, business logic rules, and structural permutations.

### Step 2: Observation & Interface Surface Mapping
- Define task author interface: scenario prompts, allowable seed assets, target schema definitions, and format constraints.
- Separate candidate generation inputs from held-out evaluation tasks used for downstream solver calibration.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Design sequential admission gates:
  - Format and schema gate: JSON/YAML/TOML syntax and required artifact structure.
  - Solvability gate: verified reference solution achieves full score.
  - Sensitivity gate: empty submission and perturbed boundary solutions fail.
  - Difficulty calibration: target solver achieves pass rate within configured band (e.g., 25% to 75%).
- Author negative controls for authoring agents: tasks with circular formula references or contradictory business requirements must be rejected.

### Step 4: Package Validation & Downstream Handoff
- Group instances by seed lineage and assign immutable family identifiers.
- Hand off family blueprints, verification gates, and calibration manifests to the Builder.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Lineage-Disjoint Partitioning)*: All variants derived from the same scenario seed, template, or prompt lineage must reside within the same split partition. Cross-split sibling leakage invalidates evaluation integrity.
- *Invariant 2 (Independent Solvability Verification)*: Every candidate task must be independently executed with a reference solver and a no-op control before admission. Never assume a generated task is solvable without execution proof.
- *Invariant 3 (Predeclared Calibration Bands)*: Calibration difficulty bands must be established prior to candidate sampling. Post-hoc threshold adjustments to fit observed solver outcomes introduce selection bias.
- *Invariant 4 (Complete Candidate Accounting)*: All generated candidates—including malformed, unsolvable, or out-of-band items—must be recorded in the candidate manifest with explicit rejection reason codes.

## 5. Decision Heuristics & Trade-offs

| Generation Paradigm | Generation Mechanics | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **Mined Authentic Templates** | Extract resolved business workflows and templates from enterprise archives | High ecological validity and authentic workplace edge cases | High licensing and sanitization overhead; limited instance scale | Foundational enterprise benchmark evaluation |
| **Deterministic Procedural Generation** | Parametrically instantiate scenarios via rule-based schema generators | Exact control over ground-truth values and guaranteed solvable states | Risk of synthetic regularities and narrow template diversity | High-volume diagnostic testing of specific calculation rules |
| **LLM-Assisted Generation with Rollout Filtering** | Prompt LLMs to author novel scenarios, filtered by empirical solver rollouts | High linguistic diversity and complex multi-step narrative realism | Requires intensive multi-gate validation to eliminate unsolvable tasks | Broad agent benchmark construction with wide scenario coverage |

## 6. Self-Verification Checklist

- [ ] Family blueprints specify explicit transformation axes, parameter distributions, and exclusion rules.
- [ ] Split partitioning isolates entire seed families to prevent sibling leakage.
- [ ] Multi-gate verification requires independent reference execution and negative control falsification.
- [ ] Calibration criteria specify fixed solver models and preregistered pass-rate bands.
- [ ] Candidate logging infrastructure tracks accepted and rejected task counts with failure attribution.

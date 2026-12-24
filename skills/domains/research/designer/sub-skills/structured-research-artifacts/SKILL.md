---
name: structured-research-artifact-design
description: Design research tasks whose output is a typed configuration, database update, analysis table, or other mechanically verifiable artifact.
---

# Design Structured Research-Artifact Tasks

Structured research-artifact tasks evaluate an agent's capability to extract quantitative scientific parameters, populate relational databases from academic literature, generate typed simulation configuration files, and produce mechanically verifiable analysis tables. Tasks enforce strict schema conformance, referential integrity, and executable analysis reproduction.

- **References**: [source-provenance](../../references/source-provenance.md), [stress-test-extensions](../../references/stress-test-extensions.md), [worked-designs](../../references/worked-designs.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Scientific literature corpora, experimental data dumps, target relational database schemas (SQLite/PostgreSQL), simulation configuration templates, allowed analysis tools, and evaluation quotas.

### Output Artifacts
- **Output Artifacts**: Structured task specifications detailing input paper bundles, initial database states, expected state deltas `(table, primary_key, column, value)`, JSON/YAML schema definitions, numeric tolerance rules, and builder handoff documentation for [build-structured-artifact-grading](../../../builder/sub-skills/build-structured-artifact-grading/SKILL.md).

### Role Boundary
- **Role Boundary**: Defines structured output schemas, referential integrity rules, and database delta evaluation contracts.
  - *Mandatory Duties*: Specify explicit field types, units, and numeric tolerances; require delta-based database comparison rather than full table matching; link every expected field to primary source spans; partition splits by research project.
  - *Strict Prohibitions*: Prohibited from provisioning database containers or managing server runtime environments (reserved for Builder). Prohibited from certifying verification admission decisions (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate scientific information extraction, schema comprehension, unit conversion, entity resolution, database manipulation, and reproducible quantitative analysis.

### Observable Evidence
- **Observable Evidence**: Valid schema parsing without extra or missing keys, exact tuple delta matches on updated database records, numeric values falling within declared scientific tolerances, and executable scripts reproducing published analytical figures.

### Construct Smells
- **Construct Smells**:
  - *Accepting Natural Language for Structured State*: Permitting an agent to describe extracted parameters in free-form prose without verifying physical database or configuration file mutations.
  - *Unchecked Coincidental Numeric Output*: Awarding full credit to an extracted calculation result that matches by coincidence when the submitted analysis code fails to execute.
  - *Ignoring Referential Foreign-Key Constraints*: Graders that evaluate individual table columns in isolation while ignoring foreign-key violations or broken relational links.
  - *Uncalibrated Unit Assumptions*: Evaluating raw floating-point numbers without validating scientific units (e.g., confusing nanometers with micrometers).

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Curate scientific papers containing dense tables, experimental parameters, or chemical/physical properties.
- Define target database schemas and seed initial database tables.

### Step 2: Observation & Interface Surface Mapping
- Define turn-zero observations: research problem brief, source PDF documents, target schema documentation, and allowed SQL/scripting tools.
- Ensure hidden gold database states and reference parameter keys remain strictly outside agent mounts.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Construct dual-track evaluation oracles:
  - Schema and type gate: validate JSON/YAML syntax, required keys, and data types.
  - State delta gate: diff final database against initial state; compute precision, recall, and F1 over `(table, primary_key, column, value)` tuples.
- Author negative controls: an empty submission scores 0.0; a submission with inverted units or foreign-key violations fails boundary checks.

### Step 4: Package Validation & Downstream Handoff
- Group instances by scientific paper family to prevent template leakage across splits.
- Hand off task specifications, schema contracts, initial databases, and gold delta files to the Builder.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Delta-Based State Comparison)*: In database population tasks, evaluate only the intended state delta; never penalize agents for pre-existing background rows or orderings that do not affect the target task.
- *Invariant 2 (Strict Unit Conversion Verification)*: Extracted physical, chemical, or biological parameters must be evaluated alongside explicit units; values matching numerically but lacking proper unit conversion must fail.
- *Invariant 3 (Referential Integrity Enforcement)*: Relational database updates must satisfy all declared foreign-key constraints; inserting child records with invalid parent references invalidates the submission.
- *Invariant 4 (Topic-Family Split Isolation)*: All tasks, papers, and schemas derived from the same research consortium or experimental dataset must remain within a single split partition.

## 5. Decision Heuristics & Trade-offs

| Research Benchmark Paradigm | Evidence Mechanics | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **Frozen Local Academic Corpus Retrieval** | Index curated papers locally with fixed document IDs and pre-computed qrels | 100% reproducible, zero web drift, deterministic ranking and aspect recall | Does not model dynamic web exploration or evolving scientific discovery | Systematic literature search, retrieval-augmented generation (RAG) |
| **Structured Systematic Comparison Synthesis** | Agents populate relational database tables from multi-paper comparisons | Exact schema/relational evaluation, deterministic field-level scoring | Requires structured schemas; does not evaluate long-form narrative prose | Meta-analyses, clinical trial comparisons, parameter extraction |
| **Fact-Checked Rubric with Grounded Citations** | Long-form report evaluated via atomic checklists and citation entailment checks | Evaluates deep scientific writing, nuance, and evidence attribution | Requires fine-grained rubric authoring and citation span resolution | Comprehensive literature reviews, scientific grant/report synthesis |

## 6. Self-Verification Checklist

- [ ] Task specification defines explicit schemas, allowed types, units, and numeric tolerances.
- [ ] Evaluation harness computes precision, recall, and F1 over changed database tuples.
- [ ] Foreign-key dependencies and relational constraints are strictly validated.
- [ ] Reference solution achieves 1.0 reward and negative boundary controls fail cleanly.
- [ ] Splits partition tasks strictly by research project and source paper family.

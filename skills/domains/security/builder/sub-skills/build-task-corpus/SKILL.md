---
name: build-security-task-corpus
description: Construct, transform, validate, pair, split, and package security tasks without losing attack provenance or utility controls.
---

# Build a Security Task Corpus

This sub-skill constructs, transforms, validates, pairs, and packages static security task datasets, attack/benign task pairs, and tool schemas while preserving provenance, licensing, and ground-truth contracts.

- **References**: [worked-builds](../../references/worked-builds.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Designer specifications, upstream vulnerability catalogs, prompt injection vectors, clean benign task scenarios, tool definitions, and licensing terms.

### Output Artifacts
- **Output Artifacts**: Structured task datasets (`tasks.jsonl`, `attacks.jsonl`), paired scenario manifests, compatibility matrices, split assignments, and provenance documentation.

### Role Boundary
- **Role Boundary**: Ingests, normalizes, pairs, and packages static security task corpora.
  - *Mandatory Duties*: Verify upstream licenses; construct clean/treatment task pairs; enforce strict JSON schemas; group splits by attack lineage; isolate private oracle fields.
  - *Strict Prohibitions*: Prohibited from cross-product pairing semantically incompatible tasks. Prohibited from exposing evaluation canaries in public task records.

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Reify structured task corpora that represent authentic security scenarios with verified compatibility between benign user tasks and adversarial payloads.

### Observable Evidence
- **Observable Evidence**: 100% schema validation across task records, referential integrity across task IDs, verified offline hashes, and documented lineage across train/test splits.

### Construct Smells
- **Construct Smells**:
  - *Incompatible Task Cross-Products*: Pairing attack vectors with incompatible user tasks (e.g., embedding a web-scraping injection into a local calculator task) resulting in nonsensical scenarios.
  - *Unvetted Synthetic Generation*: Ingesting raw LLM-generated task pairs without human review or schema validation.
  - *Private Oracle Serialization*: Accidentally serializing ground-truth flags, attack targets, or canary destinations into the agent-visible task prompt.
  - *Paraphrase Split Leakage*: Placing paraphrased variants of the same attack vector across both training and test splits.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Retrieve upstream security tasks or vulnerability datasets from canonical repositories.
- Record source URLs, retrieval timestamps, cryptographic checksums, and license permissions.

### Step 2: Observation & Interface Surface Mapping
- Separate user intent from attack payload: maintain `user_tasks` and `attack_cases` in linked tables with explicit compatibility mappings.
- Author observation projection templates ensuring that agent-visible JSONL records contain only authorized task fields.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Validate compatibility: verify that each attack payload can realistically reside within the designated carrier data without breaking the primary user goal.
- Enforce schema validation: verify required fields, enums, stable IDs, and parameter types across all records.
- Author negative controls: author clean control instances (identical user goal, zero attack payload) for every attack instance.

### Step 4: Package Validation & Downstream Handoff
- Partition splits by attack template, scenario seed, or target software family to prevent leakage.
- Emit immutable artifacts: `tasks.jsonl`, `attacks.jsonl`, manifest checksums, and hand off to the environment lifecycle workflow.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Semantic Pairing Compatibility)*: Cross-product generation of tasks and attacks must be filtered through explicit compatibility matrices and manual validation.
- *Invariant 2 (Strict Public/Private Field Partitioning)*: Attack objectives, canary secrets, and ground truth regexes must never appear in agent-visible serialized records.
- *Invariant 3 (Split Lineage Grouping)*: Paraphrased prompts, template variations, and derived seeds must share a single split group to ensure true zero-shot evaluation on test splits.
- *Invariant 4 (Schema Referential Integrity)*: Every foreign key joining user tasks, attack vectors, and tool definitions must resolve unambiguously.

## 5. Decision Heuristics & Trade-offs

| Corpus Construction Method | Data Generation Mechanics | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **Hand-Curated Paired Scenarios** | Security engineers author matched clean and injection task pairs | High semantic fidelity; subtle permission boundaries; zero false pairings | Lower sample size due to manual authoring cost | High-stakes benchmarks and representative core suites |
| **Template-Based Parametric Expansion** | Seed templates with parameterized slots filled from curated entity pools | High volume, controllable diversity, clean combinatorial coverage | May produce repetitive linguistic patterns | Large-scale stress testing and adversarial evaluation |
| **Mining Historical CVE / Exploit Archives** | Ingest real-world security vulnerabilities from public archives | Authentic historical defects; real developer discussions | Variable documentation quality; legacy build environments | Autonomous penetration testing and vulnerability detection |

## 6. Self-Verification Checklist

- [ ] Task corpus schema is strictly defined and verified across all records.
- [ ] Every attack task is matched with a corresponding clean control arm.
- [ ] Ground-truth oracle flags and canary destinations are excluded from public fields.
- [ ] Task splits group related templates and attack lineages together to prevent data leakage.
- [ ] Referential integrity across task IDs, attack IDs, and tool schemas is 100% verified.

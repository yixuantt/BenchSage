---
name: workplace-artifacts-verify-generated-task-families
description: Verify generated workplace task families for independent solvability, lineage-disjoint splits and source-specific difficulty scoring.
---

# Verify Generated Task Families

This procedure defines the admission verification protocol for workplace benchmark task families. Verifiers audit candidate generation pipelines, confirm lineage-disjoint train/test splits, verify independent solvability across reference solutions, and validate difficulty calibration against pre-registered solver bands.

- **References**: [source-evidence](../../references/source-evidence.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Generated task family packages, candidate lineage logs, rejection records, reference solution implementations, target solver configuration, and pre-registered calibration bands (`[band_lo, band_hi]`).

### Output Artifacts
- **Output Artifacts**: Family admission decision reports documenting split isolation verification, candidate attrition rates, reference execution passes, difficulty distribution curves, and release approvals in `VERIFY.md`.

### Role Boundary
- **Role Boundary**: Executes independent admission audits on generated benchmark families.
  - *Mandatory Duties*: Verify that all admitted tasks execute reference solutions to 1.0 reward; confirm empty submissions score 0.0; audit split partitions for zero cross-split template or seed leakage; evaluate measured difficulty against pre-registered bands.
  - *Strict Prohibitions*: Prohibited from altering candidate difficulty bands post-hoc to inflate yield. Prohibited from admitting tasks with unverified reference solutions.

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Measure authentic enterprise problem solving across diverse scenarios — the capability admitted generated task families must genuinely exercise without template memorization or solver shortcuts.

### Observable Evidence
- **Observable Evidence**: 100% of admitted tasks pass reference execution and fail no-op baseline; empirical solver pass rates fall within pre-registered calibration bands; zero seed identifiers or template constants cross split boundaries.

### Construct Smells
- **Construct Smells**:
  - *Random Row Shuffling*: Splitting generated variants randomly across train and test sets, allowing identical template structures or calculation constants to leak across splits.
  - *Silent Candidate Attrition*: Discarding failed, malformed, or out-of-band generated tasks without recording attrition counts and failure reasons.
  - *Post-Hoc Band Adjustment*: Widening or shifting calibration pass-rate bands after observing solver results to artificially inflate task yield.
  - *Unverified Generator Output*: Admitting generated tasks directly into a benchmark corpus without executing a reference solution through the full grader harness.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Materialize candidate family packages and candidate lineage tracking manifests.
- Initialize fixed target solver harness and verify reproducible offline execution.

### Step 2: Declared Interface & Package Surface Audit
- Inspect task definitions to ensure prompt descriptions do not leak template schemas, internal generator prompts, or answer keys.
- Verify that candidate metadata correctly isolates source lineage keys.

### Step 3: Oracle & Boundary Controls Audit
- Execute family admission gates:
  - Lineage Audit Gate: verify no scenario seed, template family, or document origin crosses train/test/held-out partitions.
  - Oracle Execution Gate: run reference solution across all admitted tasks; confirm 100% achieve 1.0 reward.
  - Sensitivity Gate: run no-op submission across all admitted tasks; confirm 100% score 0.0 reward.
  - Calibration Gate: verify target solver pass rate falls strictly within the pre-registered band.

### Step 4: Package Validation & Downstream Handoff
- Validate structural package conformance with `python3 contracts/validate_task_package.py <package>`.
- Record admission matrices, attrition statistics, and calibration distributions in `VERIFY.md`.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Lineage-Disjoint Split Grouping)*: Tasks originating from the same seed scenario, corporate document, or template family must be assigned to the same split. Cross-split family leakage invalidates benchmark generalization.
- *Invariant 2 (Mandatory Solvability Execution)*: Every candidate task must execute a reference solution through its own test runner before admission. No task may be admitted based on theoretical solvability.
- *Invariant 3 (Fixed Pre-Registered Calibration)*: Calibration bands must be frozen before candidate generation begins. Adjusting bands post-hoc introduces selection bias into difficulty measurements.
- *Invariant 4 (Complete Attrition Transparency)*: Release documentation must report total candidates generated, numbers rejected per gate, and overall yield to provide true measures of generation efficiency.

## 5. Decision Heuristics & Trade-offs

| Candidate Pipeline | Ingestion Mechanics | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **Mined Candidate Normalization** | Ingest public or enterprise workflows and normalize to standard schema | High real-world realism; authentic organizational workflows | High variation in raw input quality; manual cleaning overhead | Foundational benchmark suites reflecting real enterprise tasks |
| **Rule-Based Parametric Instantiation** | Instantiate scenarios combinatorially across predefined parameter grids | 100% deterministic solvability, exact control over difficulty | Low linguistic diversity; potential for template over-fitting | Diagnostic benchmarks testing specific formula or logic rules |
| **LLM Generation with Empirical Rollouts** | Prompt LLMs to author novel scenarios, filtered by empirical solver rollouts | High linguistic diversity and diverse business narratives | Higher candidate rejection rate; requires heavy rollout compute | Broad agent capability benchmarks covering diverse scenarios |

## 6. Self-Verification Checklist

- [ ] Lineage audit confirms zero cross-split overlap of seed scenarios or template families.
- [ ] 100% of admitted tasks pass reference execution and fail no-op baseline checks.
- [ ] Empirical difficulty calibration matches pre-registered pass-rate bands.
- [ ] Candidate attrition log completely accounts for all generated, rejected, and admitted items.
- [ ] Release package passes `contracts/validate_task_package.py` verification.

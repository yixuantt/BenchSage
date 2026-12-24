---
name: build-generation-split-and-quality-gates
description: Builds versioned benchmark task families from mined or generated candidates, with lineage-aware splits, independent oracle/review gates and measured difficulty.
---

# Build Task Families and Quality Gates

This procedure implements the construction, quality gating, difficulty calibration, and split partitioning of workplace benchmark task families. Builders convert candidate tasks from procedural generators or mined repositories into production task packages, ensuring lineage-disjoint train/test splits and empirical solver calibration.

- **References**: [family-builder-run](../../references/family-builder-run.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Family blueprint specifications from designer handoff, candidate generation logs, seed scenarios, raw document templates, target difficulty bands (e.g., `[0.25, 0.75]`), fixed target solver configurations, and evaluation budgets.

### Output Artifacts
- **Output Artifacts**: Versioned task family packages complying with `contracts/task_package.md`, immutable split manifests (`train`, `test`, `held-out`), candidate rejection logs with failure attribution codes, oracle verification reports, and release digest manifests.

### Role Boundary
- **Role Boundary**: Implements automated task generation pipelines, manages candidate filtering gates, and packages calibrated task families.
  - *Mandatory Duties*: Maintain explicit candidate lineage records; enforce lineage-based train/test partitioning; execute sequential admission gates (syntax, oracle, difficulty calibration); record complete candidate attrition statistics.
  - *Strict Prohibitions*: Prohibited from altering the designer's target difficulty bands after observing solver outcomes. Prohibited from certifying package admission decisions (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Construct high-quality, calibrated benchmark task families with verified solvability, diverse scenario manifestations, and zero cross-split contamination.

### Observable Evidence
- **Observable Evidence**: All admitted tasks execute reference solutions to 1.0 reward, fail on no-op baseline (0.0 reward), exhibit target solver pass rates within preregistered calibration bands, and share zero seed identifiers or template constants across train/test partitions.

### Construct Smells
- **Construct Smells**:
  - *Random Row Shuffling*: Splitting generated tasks randomly across train and test sets, allowing identical template structures or calculation constants to leak across splits.
  - *Silent Candidate Attrition*: Discarding failed, malformed, or out-of-band generated tasks without recording attrition counts and failure reasons.
  - *Post-Hoc Band Adjustment*: Widening or shifting calibration pass-rate bands after observing solver results to artificially inflate task yield.
  - *Unverified Generator Output*: Admitting generated tasks directly into a benchmark corpus without executing a reference solution through the full grader harness.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Load scenario blueprints, generator parameters, and seed documents. Configure random seeds and generator versions.
- Initialize candidate tracking database linking `source_seed_id -> candidate_id -> transform_hash -> status`.

### Step 2: Observation & Interface Surface Mapping
- For each generated candidate, author standard task metadata, `instruction.md`, and input data packages.
- Ensure generator prompts, rubric answer keys, and hidden failure modes remain strictly outside agent mounts.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Execute sequential quality gates:
  - Gate 1 (Structure): validate JSON/YAML syntax, file presence, and resource limits.
  - Gate 2 (Oracle & Sensitivity): verify reference solution achieves 1.0 reward and empty submission scores 0.0.
  - Gate 3 (Difficulty Calibration): run target solver over K repeated rollouts; verify pass rate falls within configured band (e.g., `[band_lo, band_hi]`).
  - Gate 4 (Lineage Audit): verify candidate shares no seed family identifier with the opposite split.
- Record failed candidates in the candidate attrition log with specific rejection codes.

### Step 4: Package Validation & Downstream Handoff
- Package accepted tasks conforming to `contracts/task_package.md`.
- Generate release manifest containing task counts, split distributions, calibration statistics, and cryptographic hashes.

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

- [ ] Task packaging conforms strictly to `contracts/task_package.md`.
- [ ] Lineage audit confirms zero cross-split overlap of seed scenarios or template families.
- [ ] All admitted tasks pass reference solution execution and fail no-op baseline checks.
- [ ] Difficulty calibration was evaluated using fixed solver models against pre-registered bands.
- [ ] Release manifest details candidate counts, per-gate attrition, and cryptographic checksums.

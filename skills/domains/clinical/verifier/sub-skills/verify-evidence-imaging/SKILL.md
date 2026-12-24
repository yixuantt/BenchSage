---
name: verify-clinical-evidence-imaging
description: Verify grounded clinical and imaging packages for asset alignment, modality separation, measurement units and complete scoring.
---

# Verify Clinical Evidence and Imaging Tasks

This procedure defines the admission verification protocol for evidence-grounded and multimodal clinical benchmark task packages. Verifiers evaluate image asset resolution, modality isolation between image-only and tool-assisted arms, numeric tolerance calculations, and unit conversion rules across offline container test beds.

- **References**: [implementation-evidence](../../../builder/references/implementation-evidence.md), [offline-ehr-handoff](../../../builder/references/offline-ehr-handoff.md), [source-provenance](../../../designer/references/source-provenance.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Multimodal task packages (`task.toml`, `instruction.md`, `environment/`, `tests/test.sh`, `solution/`, `boundary/`, `oracle.json`), image assets (DICOM/NIfTI), expert segmentation masks, coordinate/spacing parameters, and measurement tolerance specifications.

### Output Artifacts
- **Output Artifacts**: Gate verification records documenting asset integrity checks, modality leakage audits, numeric tolerance evaluations, tool fidelity checks, and admission decisions in `VERIFY.md`.

### Role Boundary
- **Role Boundary**: Executes independent admission trials on multimodal clinical task packages.
  - *Mandatory Duties*: Verify that all referenced image files resolve without broken links or missing bytes; audit image metadata for absence of hidden ground-truth masks; verify numeric measurements against declared absolute/relative error tolerances; test negative boundary values.
  - *Strict Prohibitions*: Prohibited from altering image files or widening error tolerances to make failing measurements pass. Prohibited from accepting unparseable units.

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Validate that the package accurately measures radiological perception, 3D volumetric reasoning, report evidence extraction, and tool-mediated analysis without shortcut leaks.

### Observable Evidence
- **Observable Evidence**: Clean base state scores 0.0; reference measurement passes within declared absolute tolerance (reward 1.0); boundary measurements outside tolerance fail cleanly (reward 0.0); image-only arms contain zero mask metadata; all referenced figures resolve to valid media assets.

### Construct Smells
- **Construct Smells**:
  - *Permissive Rationale Parsers*: Extracting multiple-choice answers using lenient regular expressions that match letter mentions inside unstructured reasoning text rather than enforcing explicit answer fields.
  - *Unlinked Multimodal Evidence*: Distributing tasks where image paths fail to resolve, resulting in environment errors misattributed as model perception failures.
  - *Leakage of Derived Measurements*: Including ground-truth volumetric measurements or segmentation masks in image metadata exposed to image-only evaluation arms.
  - *Unchecked Units*: Accepting numeric answers without validating clinical measurement units (e.g., treating `100 mm³` as `100 mL`).

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Materialize multimodal task packages inside an isolated container environment.
- Confirm image readers and numerical libraries (`nibabel`, `pydicom`, `numpy`) function offline.

### Step 2: Declared Interface & Package Surface Audit
- Inspect `instruction.md` to ensure prompts do not leak reference measurements, segmentation masks, or radiologist annotations.
- Verify agent permissions prevent access to reference masks and evaluator scripts.

### Step 3: Oracle & Boundary Controls Audit
- Execute admission gates:
  - Asset Gate: verify every referenced image file and subfigure resolves with non-zero byte size.
  - Gold Gate: execute reference measurement; verify absolute error is within tolerance (reward 1.0).
  - Nop Gate: run grader without agent outputs; confirm reward 0.0 without harness errors.
  - Boundary Gate: evaluate measurements outside declared tolerance (e.g., error > 0.02 mL); confirm expected failure rewards.
  - Visibility Gate: audit image-only container inputs to confirm absence of segmentation masks or derived volume annotations.

### Step 4: Package Validation & Downstream Handoff
- Validate structural package conformance with `python3 contracts/validate_task_package.py <package>`.
- Record per-gate execution logs, tolerance calculations, and admission decisions in `VERIFY.md`.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Metadata Mask Sanitization)*: Image headers, metadata dictionaries, and EXIF/DICOM tags must be scrubbed of mask-derived measurements, diagnosis codes, or radiologist annotations prior to agent exposure.
- *Invariant 2 (Explicit Unit and Coordinate Conventions)*: Tasks involving 3D volumes must explicitly declare spatial coordinate systems, slice thickness, voxel spacing, and target volume units (e.g., mL vs mm³).
- *Invariant 3 (Paired Tool-Ablation Controls)*: When evaluating tool-assisted reasoning, execute a matched image-only control arm to verify that performance gains are attributable to tool usage rather than image heuristics.
- *Invariant 4 (Case-Family Split Isolation)*: All imaging views, re-sliced series, and derived questions originating from the same patient case must remain within a single split partition.

## 5. Decision Heuristics & Trade-offs

| Clinical Data Paradigm | Sourcing Mechanics | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **De-Identified Real EHR Subsets** | Curate retrospective cohorts from PhysioNet MIMIC-IV or institutional extracts | Maximum ecological realism; authentic messy notes and lab co-morbidities | Strict credentialing and privacy constraints; historical practice bias | Retrospective clinical prediction, ICU deterioration, real-world chart audits |
| **High-Fidelity Synthetic Patient Generators** | Generate standardized FHIR bundles using procedural generators (Synthea) | Zero PHI risk, full open redistribution, controllable disease trajectories | May lack idiosyncratic clinical nuances and subtle doctor note style | Longitudinal EHR tool interaction, benchmark distribution at scale |
| **Simulated Multi-Turn Encounter Personas** | Role-play patient/examiner dialogues via standardized clinical scripts | Evaluates history-taking, active question elicitation, and communication | Requires scripted fact cards to prevent simulator hallucination | Objective structured clinical examinations (OSCE), triage interviews |

## 6. Self-Verification Checklist

- [ ] Task package complies with `contracts/task_package.md`.
- [ ] All referenced medical image files resolve to valid, uncorrupted media assets.
- [ ] Image metadata is audited and verified clean of ground-truth measurements or masks.
- [ ] Numeric evaluations check absolute tolerance and explicit measurement units.
- [ ] Reference measurement scores 1.0, empty submission scores 0.0, and boundary cases fail cleanly.

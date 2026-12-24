---
name: design-clinical-evidence-and-imaging-benchmarks
description: Designs clinical QA and multimodal tasks around what evidence is visible, how references are grounded, and how generated or retrieved answers are validated.
---

# Design Evidence-Grounded and Imaging Benchmarks

Evidence-grounded and imaging tasks evaluate an agent's capability to interpret diagnostic medical imagery (radiographs, CT, MRI, pathology slides), extract structured evidence atoms from clinical reports, and execute tool-mediated volumetric measurements. Tasks enforce explicit evidence grounding, coordinate frame conventions, and strict modality isolation.

- **References**: [source-provenance](../../references/source-provenance.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Clinical multimodal research claims, medical image archives (DICOM series, standardized PNG/NIfTI volumes), structured radiology reports, segmentation masks, tool schemas (lesion measurement, windowing tools), and evaluation quotas.

### Output Artifacts
- **Output Artifacts**: Multimodal task item specifications including stable image-report mapping keys, coordinate systems, voxel spacing parameters, gold reference annotations, tolerance formulas, and builder handoff documentation for [build-evidence-imaging](../../../builder/sub-skills/build-evidence-imaging/SKILL.md).

### Role Boundary
- **Role Boundary**: Defines multimodal evidence contracts, observation channels, and grading metrics.
  - *Mandatory Duties*: Link image series to report text via stable identifiers; define coordinate axes, voxel spacing, and measurement units; isolate tool-assisted from image-only evaluation conditions; partition splits by patient/case family.
  - *Strict Prohibitions*: Prohibited from executing image preprocessing pipelines or building container runtimes (reserved for Builder). Prohibited from certifying verification admission decisions (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate medical image interpretation, volumetric spatial reasoning, multi-modal evidence fusion, and tool-assisted radiological analysis.

### Observable Evidence
- **Observable Evidence**: Deterministic answer extraction matching reference clinical entities, numeric volumetric calculations within declared absolute/relative error bounds, and valid execution traces from image analysis tools.

### Construct Smells
- **Construct Smells**:
  - *Permissive Rationale Regex Bypasses*: Extracting multiple-choice answers using lenient regular expressions that match letter mentions inside unstructured reasoning text rather than enforcing explicit answer fields.
  - *Unlinked Multimodal Evidence*: Referencing image figures or series that do not resolve to valid image assets in the environment, scoring environment defects as model failures.
  - *Leakage of Derived Measurements*: Including ground-truth volumetric measurements or segmentation masks in the metadata of images provided to image-only evaluation arms.
  - *Ignoring Measurement Units*: Evaluating raw floating-point numbers without validating clinical measurement units (e.g., accepting `100 mm³` as `100 mL`).

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Curate diagnostic medical image datasets (e.g., CT volumes, chest radiographs) with clinician annotations or expert segmentation masks.
- Verify patient de-identification, strip private DICOM tags, and record coordinate orientations and voxel spacing.

### Step 2: Observation & Interface Surface Mapping
- Define turn-zero clinician observations: clinical question, patient presentation, visible image assets, and available analysis tools (`segment_lesion(volume_id)`).
- Ensure hidden segmentation masks, derived measurements, and reference diagnostic reports remain strictly outside the agent environment.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Construct dual evaluation metrics:
  - Categorical diagnosis: exact normalized entity or hierarchical code match.
  - Numeric measurements: evaluate absolute and relative error against reference ground truth (e.g., volume derived from mask voxels multiplied by voxel spacing).
- Author negative controls: an empty submission scores 0.0; a measurement outside tolerance fails boundary gates.

### Step 4: Package Validation & Downstream Handoff
- Group instances by patient and case family to prevent identical scan series from crossing splits.
- Hand off structured task manifests, image assets, coordinate specifications, and tolerance rules to the Builder.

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

- [ ] Image assets and report documents are linked by immutable, verified case identifiers.
- [ ] Voxel spacing, slice orientations, and measurement units are explicitly specified.
- [ ] Image metadata is verified clean of hidden ground-truth measurements or diagnostic labels.
- [ ] Paired tool and no-tool control arms share identical case instances and evaluation prompts.
- [ ] All imaging series from the same patient are clustered strictly within a single split partition.

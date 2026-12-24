---
name: build-clinical-evidence-and-imaging-tasks
description: Builds grounded clinical QA, multimodal item sets, and tool-mediated imaging evaluations with stable case assets, explicit evidence visibility, strict grading, and failure accounting.
---

# Build Evidence-Grounded and Imaging Tasks

This procedure specifies how builders package clinical multimodal, evidence-grounded, and radiological benchmark tasks conforming to `contracts/task_package.md`. Builders align image series with structured report findings, configure tool-mediated imaging execution harnesses, enforce coordinate and spacing conventions, and implement strict numeric/categorical evaluation oracles.

- **References**: [implementation-evidence](../../references/implementation-evidence.md), [offline-ehr-handoff](../../references/offline-ehr-handoff.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Designer multimodal task handoffs (`SYN-IMG-01` schema), medical image volumes (DICOM/NIfTI), expert segmentation masks, structured report records, coordinate and spacing metadata, tool schemas, and tolerance rules.

### Output Artifacts
- **Output Artifacts**: Complete multimodal task package conforming to `contracts/task_package.md`, containing `task.toml`, `instruction.md`, `environment/` (Dockerfile, image assets, tool daemons), `tests/test.sh` (image/measurement evaluator), `solution/` (reference answer and tool call trace), `boundary/` (out-of-tolerance measurements), and `oracle.json`.

### Role Boundary
- **Role Boundary**: Implements image preprocessors, tool adapters, and multimodal evaluation harnesses.
  - *Mandatory Duties*: Link image volumes and report findings via stable case identifiers; verify coordinate axes and voxel spacing definitions; strip hidden segmentation masks and derived measurements from agent-visible headers; implement format-aware numeric tolerance checking.
  - *Strict Prohibitions*: Prohibited from modifying designer reference measurement values or loosening error tolerance thresholds. Prohibited from certifying verification admission decisions (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate radiological perception, 3D volumetric reasoning, report evidence extraction, and tool-mediated analysis on clinical multimodal evidence.

### Observable Evidence
- **Observable Evidence**: Grader scripts independently parse agent answers and tool logs, verifying that parsed numeric values meet declared absolute/relative tolerance thresholds (e.g., error <= 0.02 mL), required units match, and tool trace logs record valid execution without harness crashes.

### Construct Smells
- **Construct Smells**:
  - *Lenient Regular Expression Parsers*: Extracting multiple-choice letters from unstructured chain-of-thought text using loose regular expressions rather than enforcing explicit structured output fields.
  - *Unlinked Multimodal Evidence*: Distributing tasks where image paths fail to resolve, resulting in environment errors misattributed as model perception failures.
  - *Leakage of Derived Measurements*: Including ground-truth volumetric measurements or segmentation masks in image metadata exposed to image-only evaluation arms.
  - *Unchecked Units*: Accepting numeric answers without validating clinical measurement units (e.g., treating `100 mm³` as `100 mL`).

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Materialize medical image volumes and expert segmentation masks into `environment/assets/`. Ensure patient identifying metadata is stripped.
- Verify coordinate systems, slice thickness, voxel spacing, and image file integrity.

### Step 2: Observation & Interface Surface Mapping
- Author `instruction.md` detailing the clinical presentation, question, expected answer format, and units (e.g., JSON `{value, unit}`).
- Ensure reference masks, gold measurements, and evaluator scripts remain strictly in protected directories (`/solution/`, `/tests/`).

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Implement `tests/test.sh`:
  - Enforce `set -eo pipefail`.
  - Parse agent submission: extract numeric value and validate units.
  - Compute absolute error `|pred - gold|` and relative error against reference measurement.
  - Confirm error falls within declared tolerance (e.g., abs_error <= 0.02 mL).
  - Write outcome reward (`1.0` or `0.0`) to `/logs/verifier/reward.txt`.
- Author reference solution under `solution/` achieving 1.0 reward.
- Author negative boundary controls under `boundary/` (e.g., out-of-tolerance volume `0.15 mL`, wrong units) and verify expected failure rewards in `oracle.json`.

### Step 4: Package Validation & Downstream Handoff
- Validate package structure with `python3 contracts/validate_task_package.py <package>`.
- Perform trial run verifying base falsification, reference passage, and boundary rejection.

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

- [ ] Task packaging conforms strictly to `contracts/task_package.md`.
- [ ] Image assets resolve correctly without missing files or broken paths.
- [ ] Image metadata is verified clean of hidden ground-truth measurements or diagnostic labels.
- [ ] Numeric evaluations check both absolute error tolerance and explicit measurement units.
- [ ] Reference measurement achieves 1.0 reward, empty run scores 0.0, and boundary cases fail cleanly.

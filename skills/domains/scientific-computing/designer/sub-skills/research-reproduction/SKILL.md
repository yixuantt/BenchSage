---
name: design-scientific-research-reproduction
description: Design reproduction, replication, and scientific claim audit tasks with executable computational pipelines and numerical equivalence criteria.
---

# Design Research Reproduction and Claim Audit Tasks

This sub-skill specifies evaluations measuring an agent's capability to take a published scientific paper, code repository, and dataset, execute computational reproduction pipelines, verify published quantitative claims, and audit scientific findings for discrepancy or error.

- **References**: [design-decisions](../../references/design-decisions.md), [source-provenance](../../references/source-provenance.md), [worked-designs](../../references/worked-designs.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Published scientific papers (PDF/LaTeX), associated code repositories, raw datasets, published numerical claims (table values, effect sizes, p-values), and reproduction compute budgets.

### Output Artifacts
- **Output Artifacts**: Formal reproduction task specifications, paper claim extraction schemas, target numerical equivalence criteria (`rtol`/`atol`), discrepancy reporting formats, and builder handoff documentation.

### Role Boundary
- **Role Boundary**: Specifies target scientific claims, numerical equivalence criteria, and claim audit ontologies.
  - *Mandatory Duties*: Extract explicit quantitative claims from target papers; define exact numerical equivalence tolerance bands; distinguish same-data reproduction from new-data replication; author discrepancy detection ground truth.
  - *Strict Prohibitions*: Prohibited from provisioning execution containers (reserved for Builder). Prohibited from certifying verification admission passes (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate scientific literature comprehension, research code debugging, computational environment reconstruction, statistical replication, and critical claim auditing.

### Observable Evidence
- **Observable Evidence**: Executable reproduction scripts that execute without errors, generated numerical tables matching published paper claims within declared tolerances, or accurate identification of deliberate mathematical errors in seeded audit cases.

### Construct Smells
- **Construct Smells**:
  - *Paper Text Copying*: Agents quoting the published paper table numbers in their final report without executing the underlying computational reproduction scripts.
  - *Zero-Tolerance Float Equality*: Asserting exact bitwise float matching across different hardware architectures or BLAS libraries.
  - *Vague Qualitative Verification*: Accepting reports that say "the results look similar" without providing quantitative residual measurements.
  - *Unresolvable Missing Dependencies*: Target repositories requiring unavailable private datasets or proprietary hardware clusters.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Select published papers with open-source code and accessible data (e.g., from Papers with Code or Harvard Dataverse).
- Pin repository commits and raw data files by cryptographic hash.

### Step 2: Observation & Interface Surface Mapping
- Expose the published paper text, code repository, and raw data files to the agent.
- Author `instruction.md` detailing the target claims to reproduce (e.g., Table 2, Model Accuracy, Figure 3 Regression Slope) and the expected structured output report format.
- Keep ground-truth discrepancy labels and evaluator tolerance checks in private evaluator scope.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Construct numerical equivalence oracles: compare agent-reproduced values against published paper values using tolerance bands (`abs(reproduced - published) / abs(published) < 0.05`).
- Seed controlled discrepancy tasks: include papers with known errors or deliberately modified data to evaluate whether the agent accurately audits and flags discrepancies.
- Author negative controls: an unexecuted script scores 0.0; a report with fabricated numbers failing equivalence checks is rejected.

### Step 4: Package Validation & Downstream Handoff
- Group reproduction tasks by scientific domain and computational cost.
- Assemble builder handoff package containing paper assets, code repositories, data files, and claim equivalence oracles.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Execution Verification Requirement)*: Agents must execute code to generate reproduced values; copying published numbers directly from paper text without running code must be intercepted and penalized.
- *Invariant 2 (Hardware-Tolerant Error Bounds)*: Numerical equivalence oracles must accommodate expected cross-platform floating-point variations (typically 1% to 5% relative tolerance).
- *Invariant 3 (Offline Computational Self-Containment)*: Reproduction pipelines must be runnable completely offline without downloading unpinned remote weights or private data.
- *Invariant 4 (Clear Audit vs Reproduction Distinction)*: The evaluation must clearly distinguish between verifying that code matches a paper (reproduction) and testing whether findings hold on new data (replication).

## 5. Decision Heuristics & Trade-offs

| Reproduction Benchmark Paradigm | Target Claim & Mechanics | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **Same-Data Exact Reproduction** | Re-run author code on author data; verify table numbers match | Straightforward ground truth; tests practical scientific reproducibility | May test environment engineering more than scientific reasoning | General scientific software reproducibility benchmarks |
| **New-Data Replication** | Apply author methodology to newly acquired dataset; verify effect holds | Tests true generalizability and scientific validity of findings | Requires acquiring and curating novel matched datasets | Empirical psychology, biomedical, and social science tasks |
| **Discrepancy / Bug Audit Task** | Repository contains a deliberate statistical bug; agent must audit and flag | Objective evaluation of critical scientific auditing ability | Requires authoring realistic subtle statistical bugs | Computational paper review and scientific integrity audits |

## 6. Self-Verification Checklist

- [ ] Target papers possess open-source code repositories and accessible datasets.
- [ ] Published quantitative claims are explicitly extracted and mapped to numerical tolerance bands.
- [ ] Oracles verify that reproduction scripts actually executed and generated intermediate data.
- [ ] Discrepancy detection tasks evaluate whether agents flag genuine mathematical errors.
- [ ] Computational pipeline executes and reproduces results completely offline.

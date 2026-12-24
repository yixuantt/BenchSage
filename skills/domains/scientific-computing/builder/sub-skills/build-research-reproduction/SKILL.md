---
name: build-research-reproduction
description: Implements paper-centered packages with pinned environments, protected evidence, independent execution, and deterministic or calibrated rubric grading.
---

# Build reproduction and replication packages

## 1. Scope & Contracts
### Input Context
- **Input Context**: Scientific paper excerpts, focal claims, empirical datasets, methodology descriptions, and reference statistical outputs.

### Output Artifacts
- **Output Artifacts**: Packaged reproduction tasks, lockfiles and container configs, deterministic parsing evaluators, and rubric grading harnesses.

### Role Boundary
- **Role Boundary**: Implement and package scientific reproduction task suites and isolated grading oracles; do not reinterpret original paper findings without designer guidance.

## 2. Construct Validity Criteria
### Target Capability
- **Target Capability**: Evaluate scientific paper reproduction capability, including executable fidelity, claim-aligned numerical outputs, and evidence-backed replication reporting.

### Observable Evidence
- **Observable Evidence**: Deterministic parameter estimation matching published scientific findings within confidence intervals, isolated execution traces, and reproducible artifact deliverables.

### Construct Smells
- **Construct Smells**:
  - *Hardcoded Constant Submissions*: Accepting reproduction deliverables that print known paper coefficients without executing data pipelines or matching sample sizes.
  - *Unbounded Numerical Drift*: Failing to enforce strict relative and absolute tolerance thresholds on estimated regression coefficients and standard errors.
  - *Uncontained Multi-Language Toolchains*: Executing complex R, Stata, Python, or Julia pipelines directly on host machines without sandboxing.
  - *Subjective Ungrounded Rubrics*: Qualitative judges scoring reproduction reports without citing exact line numbers and tables from submitted logs.

## 3. Operational Procedure
### Step 1: Ingest and Curate Paper Assets
- Retain paper citation, focal claim, task classification (same-data reproduction, new-data replication, or artifact audit), and licensed empirical datasets.
- Pin git commits, dependency lockfiles, execution timeouts, random seeds, and compute requirements.
- Verify repository licensing and separate public paper narrative excerpts from private evaluation assets.

### Step 2: Construct Structured Task Schema and Reference Baseline
- Formulate instance schemas pairing task ID, focal claim, visible assets, required deliverables, and private gold references:
  ```json
  {"id":"rep-01","claim":"adjusted coefficient in [1.7,2.3]","type":"reproduction","visible":["paper_excerpt.md","data.csv","method.md"],"deliverables":["analysis.py","result.json","run.log"],"grader":"private/rep-01/grade.py","expected":{"n":200,"estimate":2.0,"tol":0.3}}
  ```
- Encode stable grading criterion IDs, weights, observable pass rules, and evidence paths.

### Step 3: Execute in Isolated Reproduction Sandbox
- Mount declared assets into ephemeral, resource-bounded containers (Docker/Podman); prevent network access during reproduction.
- Enforce execution timeouts; capture full stdout, stderr, process return codes, and generated output checksums.
- Reference [implementation B: secure coefficient reproduction](../../references/implementation-examples.md) for sandbox isolation, output parsing, and error-state management.

### Step 4: Run Deterministic and Calibrated Rubric Grading
- Parse deterministic numeric outputs first: verify sample size ($N$), parameter estimates, p-values, and statistical bounds.
- Apply calibrated rubric judges for qualitative analysis only after deterministic numerical checks pass; require explicit artifact citations.
- Penalize fabricated results, incomplete analyses, or hardcoded constants that do not derive from the underlying data files.

## 4. Critical Invariants & Pitfalls
- **Sample Size ($N$) Verification**: Always verify that the computed model processed the correct sample size ($N$) to prevent superficial constant guessing.
- **Strict Environment Pinning**: Pin all numerical packages (NumPy, SciPy, statsmodels, R packages) via lockfiles to avoid floating-point divergence.
- **Containerized Isolation**: Always isolate multi-language scientific scripts in secure execution containers rather than the host shell.

## 5. Decision Heuristics & Trade-offs
| Architectural Paradigm | Best Suited For | Strengths | Trade-offs & Limitations |
| --- | --- | --- | --- |
| **Direct Same-Data Reproduction** | Empirical economics, clinical trials, social science | Exact baseline matching against published statistics | Susceptible to data memorization if papers are in pre-training data |
| **Held-Out Data Replication** | Machine learning, bioinformatics, observational studies | Validates generalizability of scientific methodologies | Requires acquiring and harmonizing fresh secondary datasets |
| **Static Code & Proof Audit** | Theoretical physics, pure mathematics, formal proofs | Fast verification without compute-heavy simulations | Cannot verify empirical data processing robustness |

## 6. Self-Verification Checklist
- [ ] Dependency lockfiles, random seeds, and container images are pinned for deterministic re-execution.
- [ ] Reference reproduction script executes cleanly offline and matches target sample size ($N$), estimates, and intervals.
- [ ] Hardcoded constant stubs that skip data processing or miss sample size ($N$) fail deterministic gates.
- [ ] Qualitative rubric judges run only after deterministic numerical checks pass and cite concrete log/table outputs.
- [ ] Public paper excerpts and datasets exclude private evaluator scripts and hidden replication ground truth.

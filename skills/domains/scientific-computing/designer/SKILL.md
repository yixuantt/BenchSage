---
name: scientific-computing-benchmark-designer
description: Turns scientific-computing research questions into observable benchmark tasks, protocols, oracles, comparisons, and buildable handoffs.
---

# Design Scientific-Computing Benchmarks

The scientific-computing designer specifies benchmarks assessing models and autonomous agents on numerical algorithm development, simulation calibration, differential equation solving, bioinformatics pipelines, and scientific data discovery. Ground all designs in rigorous numerical mathematics, stability bounds, convergence tolerances, and physical conservation laws.

- **References**: [design-decisions](references/design-decisions.md), [source-provenance](references/source-provenance.md), [worked-designs](references/worked-designs.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Scientific research questions, numerical problem domains (PDEs, molecular dynamics, numerical linear algebra, statistics), mathematical invariants, precision tolerances, and compute budgets from `contracts/plan.schema.json`.

### Output Artifacts
- **Output Artifacts**: Formal task specifications across sub-skills ([protected-experiments](sub-skills/protected-experiments/SKILL.md), [research-reproduction](sub-skills/research-reproduction/SKILL.md), [data-discovery](sub-skills/data-discovery/SKILL.md), [interactive-science](sub-skills/interactive-science/SKILL.md), [open-ended-research](sub-skills/open-ended-research/SKILL.md)), mathematical formulations, numerical tolerance bounds (`rtol`/`atol`), oracle specifications, split manifests, and builder handoff documentation.

### Role Boundary
- **Role Boundary**: Specifies scientific problem formulations, numerical invariants, and validation contracts.
  - *Mandatory Duties*: Formulate mathematically well-posed problems; define rigorous convergence criteria and error bounds; pin random seeds across stochastic libraries; isolate private test parameters and ground-truth analytical solutions.
  - *Strict Prohibitions*: Prohibited from authoring container environments or numerical solver implementations (reserved for Builder). Prohibited from certifying verification admission passes (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate mathematical reasoning, numerical algorithm implementation, floating-point stability management, simulation convergence, and scientific data pipeline construction.

### Observable Evidence
- **Observable Evidence**: Convergence within specified iteration limits, numerical residuals satisfying relative and absolute tolerance bounds (`rtol`/`atol`), conservation law satisfaction (energy, mass, momentum), and reproducible statistical estimates across fixed random seeds.

### Construct Smells
- **Construct Smells**:
  - *Scalar Math Loops*: Evaluating scientific computing on trivial scalar math puzzles or textbook quadratic equation solvers lacking numerical depth.
  - *Exact Floating-Point Assertions*: Asserting bitwise equality (`float_a == float_b`) on floating-point results instead of appropriate numerical tolerances (`math.isclose`, `np.allclose`).
  - *Uncalibrated Divergence*: Accepting non-converging or unstable numerical solvers without verifying residual error thresholds.
  - *Unseeded Stochasticity*: Running Monte Carlo or MCMC benchmarks without fixed PRNG seeds, producing non-reproducible variance across trials.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Select authentic scientific algorithms or datasets (e.g., SciPy optimization benchmarks, PDE discretization grids, molecular dynamics trajectories, climate data).
- Pin mathematical formulations, library versions (NumPy, SciPy, PyTorch, JAX), compiler flags, and deterministic PRNG seeds.

### Step 2: Observation & Interface Surface Mapping
- Define agent observation scope: mathematical problem statements, input parameter bounds, dataset manifests, and permitted libraries.
- Specify resource limits: maximum wall-clock time, iteration limits, and memory quotas.
- Keep analytical solutions, hidden test boundary inputs, and evaluator verification scripts isolated in private scope.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Formulate tolerance-bounded oracles: define explicit relative (`rtol`) and absolute (`atol`) error limits against high-precision references or analytical solutions.
- Author negative controls: an unmodified baseline failing convergence criteria; a divergent or truncated solver failing boundary checks; an empty submission scoring 0.0.

### Step 4: Package Validation & Downstream Handoff
- Group tasks by mathematical discipline and numerical complexity to ensure balanced evaluation splits.
- Assemble builder handoff package containing problem descriptions, tolerance bounds, verification scripts, and acceptance fixtures.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Explicit Tolerance Bounds)*: Every floating-point check must specify explicit relative (`rtol`) and absolute (`atol`) tolerances; bitwise exact float equality is strictly prohibited.
- *Invariant 2 (Stochastic Seed Pinning)*: Random seeds must be explicitly pinned across all stochastic engines (`numpy.random`, `scipy`, `torch`) to ensure 100% reproducible numerical residuals.
- *Invariant 3 (Conservation Law Invariants)*: Physical simulation tasks must enforce physical conservation laws (e.g., energy, mass, momentum); violating physical invariants causes task failure.
- *Invariant 4 (Convergence Verification)*: Solvers must converge within a bounded iteration count; running to maximum iterations without meeting residual thresholds is classified as non-convergence.

## 5. Decision Heuristics & Trade-offs

| Scientific Paradigm | Core Mechanism | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **Strict Numerical Tolerance Oracle** | Evaluate computed solution against high-precision reference using `rtol`/`atol` | Fast, deterministic, mathematically rigorous | Reference solution must be verified against analytical ground truth | PDE solvers, numerical linear algebra, optimization algorithms |
| **Dynamical Simulation Verification** | Execute numerical simulator, checking stability and conservation laws | Captures multi-step dynamical behavior and physical invariants | Higher compute requirements per evaluation episode | Molecular dynamics, astrophysics, climate modeling, robotics |
| **Reproducible Data Pipeline Evaluation** | Process noisy raw experimental data through filtering and regression | Evaluates statistical reasoning, outlier filtering, and error analysis | Requires curated noisy empirical datasets | Bioinformatics, experimental physics, and observational astronomy |

## 6. Self-Verification Checklist

- [ ] Problem formulation enforces authentic numerical algorithms with convergence criteria.
- [ ] Floating-point assertions use explicit relative and absolute tolerances (`rtol`/`atol`).
- [ ] Random seeds are locked across all numerical libraries for 100% reproducible results.
- [ ] Baseline unmodified code fails numerical convergence criteria.
- [ ] Divergent and truncated solvers fail declared boundary gates.

---
name: scientific-computing-benchmark-builder
description: Builds scientific-computing benchmarks from designer handoffs, including task and data packages, environments, strict grading, and reproducible result records.
---

# Build scientific-computing benchmarks

- **References**: [formats-and-grading](references/formats-and-grading.md), [implementation-examples](references/implementation-examples.md), [resources-and-interfaces](references/resources-and-interfaces.md).

## 1. Scope & Contracts
### Input Context
- **Input Context**: Designer handoff specifications, computational domain models, scientific datasets, and numerical tolerances.

### Output Artifacts
- **Output Artifacts**: Executable benchmark task suites, pinned data substrates, grading harnesses with numerical oracles, and environment configs.

### Role Boundary
- **Role Boundary**: Implement and package executable benchmarks and verification oracles; do not invent high-level evaluation contracts without designer alignment.

## 2. Construct Validity Criteria
### Target Capability
- **Target Capability**: Evaluate mathematical reasoning, numerical algorithm implementation, floating-point stability management, simulation convergence, and scientific data pipeline construction.

### Observable Evidence
- **Observable Evidence**: Convergence within specified iteration limits, numerical residuals satisfying relative and absolute tolerance bounds (`rtol`/`atol`), conservation law satisfaction (energy, mass, momentum), and reproducible statistical estimates across fixed random seeds in solver outputs.

### Construct Smells
- **Construct Smells**:
  - *Trivial Arithmetic Scripts*: Simple 2-variable arithmetic or basic single-loop summation without numerical depth or ill-conditioning challenges.
  - *Zero-Tolerance Equality Checks*: Asserting exact float equality (`float_a == float_b`) rather than domain-appropriate relative and absolute tolerance bounds (`np.allclose`).
  - *Unpinned Stochastic Seeds*: Monte Carlo or MCMC pipelines without deterministic seed pinning resulting in flaky convergence tests.
  - *Excessive Runtime Overhead*: Simulations that run for hours instead of parameterized miniature convergence runs under 60 seconds.

## 3. Operational Procedure
### Step 1: Ingest Design Specification & Sub-Skill Routing
- Receive task design specification from the [designer track](../designer/SKILL.md).
- Route to appropriate builder sub-skill: [protected experiments](sub-skills/build-protected-experiments/SKILL.md), [research reproduction](sub-skills/build-research-reproduction/SKILL.md), [data discovery](sub-skills/build-data-discovery/SKILL.md), [interactive science](sub-skills/build-interactive-science/SKILL.md), or [open-ended research](sub-skills/build-open-ended-research/SKILL.md).
- Pin external mathematical and scientific library dependencies (e.g., NumPy, SciPy, PyTorch, JAX).

### Step 2: Establish Scientific Data Substrates & Environments
- Acquire, clean, and cryptographically pin authentic empirical datasets, sensor feeds, or physical calibration meshes.
- Package deterministic environments with locked floating-point arithmetic libraries.
- Inject controlled perturbations, missing timesteps, or sensor noise where robust estimation is evaluated.

### Step 3: Implement Computational Models & Solvers
- Construct baseline solver scripts, partial differential equation (PDE) integrators, or statistical estimation modules.
- Ensure solvers manage conditioning numbers, matrix sparsity, and floating-point precision.
- Provide clear execution interfaces and entrypoints for candidate agent patches.

### Step 4: Construct Numerical Grading Oracles & Tolerance Checks
- Implement automated grading scripts with dual tolerance thresholds (`rtol`, `atol`).
- Verify solutions against analytical closed-form solutions or pre-computed high-precision reference states.
- Run baseline verification to ensure unmodified agent fails and reference implementation passes deterministically.

## 4. Critical Invariants & Pitfalls
- **Floating-Point Non-Determinism**: Different CPU architectures and BLAS implementations can yield slightly different floating-point results; grading oracles must use realistic `rtol`/`atol` margins rather than strict bitwise checks.
- **Ill-Conditioned Systems**: Setting up matrix inversions with extreme condition numbers ($> 10^{14}$) without preconditioning causes numerical chaos unrelated to agent capability.
- **Seed Management**: Random number generators across `random`, `np.random`, and `torch.manual_seed` must be explicitly initialized.

## 5. Decision Heuristics & Trade-offs
| Implementation Strategy | How It Materializes the Task | Key Strengths | Trade-offs & Limitations |
| --- | --- | --- | --- |
| **Pinned Container with Locked Numerical Stack** | Build images with exact NumPy/SciPy/BLAS versions and compiler flags | Bitwise-stable grading; no platform drift | Large images; slow rebuilds when stacks update |
| **Scripted Analytical Mock vs Full Simulator** | Implement closed-form references or miniature discretizations instead of full physical simulators | Sub-second deterministic grading; small artifacts | Risk of losing numerical depth and conditioning challenges if oversimplified |
| **Precomputed High-Precision Reference States** | Generate gold states offline with extended precision (mpmath) and ship checksums | Exact tolerance anchoring without shipping the reference solver | References must be regenerated on any formulation change |
| **Procedural Seeded Data Generation** | Synthesize noisy datasets and perturbations from pinned seeds at build time | Controllable difficulty and infinite variants; reproducible | Requires calibration so noise levels reflect real instrument behavior |

## 6. Self-Verification Checklist
- [ ] Baseline unmodified code fails numerical convergence criteria.
- [ ] Reference solver converges within iteration budget and achieves error < tolerance.
- [ ] Divergent or truncated solver fails boundary gate.
- [ ] Random seeds pinned across numpy, scipy, and torch for 100% reproducible residuals.
- [ ] Execution memory and CPU timeout limits strictly enforced.

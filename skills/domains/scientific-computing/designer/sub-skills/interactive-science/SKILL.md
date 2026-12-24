---
name: design-interactive-science
description: Design interactive scientific tasks with stateful simulators, measurement instruments, action loops, and physical invariant oracles.
---

# Design Interactive Scientific Simulation Tasks

This sub-skill specifies evaluations measuring an agent's capability to interact with physical or biological simulators, calibrate experimental parameters, optimize multi-step experimental protocols, and satisfy dynamical conservation laws.

- **References**: [design-decisions](../../references/design-decisions.md), [source-provenance](../../references/source-provenance.md), [worked-designs](../../references/worked-designs.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Numerical simulator models (molecular dynamics, chemical reaction kinetics, fluid mechanics, orbital mechanics), instrument interfaces, state variables, physical constants, and step limits.

### Output Artifacts
- **Output Artifacts**: Formal interactive simulation task specifications, simulator configuration manifests, observation/action schemas, physical invariant assertions, and builder handoff documentation.

### Role Boundary
- **Role Boundary**: Specifies physical simulation dynamics, action surfaces, and conservation law oracles.
  - *Mandatory Duties*: Ground tasks in realistic numerical simulators; define physical invariants (energy conservation, non-negative concentrations, mass balance); define step/reset lifecycles.
  - *Strict Prohibitions*: Prohibited from provisioning simulation software daemons (reserved for Builder). Prohibited from certifying verification admission passes (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate interactive experimental exploration, closed-loop parameter tuning, physical invariant preservation, and multi-step simulation trajectory optimization.

### Observable Evidence
- **Observable Evidence**: Simulation trajectory reaching designated physical target states within step budgets while preserving physical conservation laws across all intermediate steps.

### Construct Smells
- **Construct Smells**:
  - *Synthetic In-Memory Mocks*: Evaluating scientific simulation on trivial scalar arithmetic formulas without dynamical state transitions.
  - *Violating Physical Invariants*: Achieving target metrics while violating basic laws of physics (e.g., negative mass, unbounded energy generation, non-physical velocities).
  - *Unstable Numerical Divergence*: Simulation trajectories blowing up to NaN or infinity due to uncalibrated timestep integration.
  - *Teleportation Shortcuts*: Allowing agents to set arbitrary simulator state variables directly rather than driving the simulation via legitimate actuator inputs.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Select verified open-source physical/chemical simulators (e.g., OpenMM for molecular dynamics, Cantera for combustion kinetics, PyBullet/MuJoCo for physics).
- Pin simulation timesteps, integrator algorithms, and physical parameters.

### Step 2: Observation & Interface Surface Mapping
- Expose typed action interfaces (e.g., adjust temperature, inject chemical reagent, apply external force) and measurement sensors (e.g., pressure sensor, spectrometer readout).
- Define observation space: state vector, sensor readings, and execution timestamps.
- Ensure private ground-truth target trajectories and evaluation assertions remain hidden.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Implement trajectory oracles: verify target state arrival within tolerance while continuously asserting conservation laws (e.g., `abs(delta_energy) < epsilon`).
- Author negative controls: an uncalibrated open-loop control sequence fails target convergence; an explosive parameter choice causes physical invariant violation and scores 0.0.

### Step 4: Package Validation & Downstream Handoff
- Group simulation tasks by physical discipline and system dimensionality.
- Assemble builder handoff package containing simulator configuration files, initial state fixtures, and trajectory validation rules.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Continuous Physical Invariants)*: Physical conservation laws (energy, mass, momentum) must be validated across every simulation step, not merely at the terminal state.
- *Invariant 2 (Numerical Integrator Stability)*: Simulation timesteps must satisfy the Courant-Friedrichs-Lewy (CFL) condition or equivalent stability criteria to prevent numerical explosion.
- *Invariant 3 (Actuator-Driven State Transitions)*: Agents must interact with the simulator exclusively through declared actuator/control tools; direct mutation of internal state variables is prohibited.
- *Invariant 4 (Deterministic Simulator Reset)*: Simulator environments and particle states must reset to identical initial coordinates and velocities before every episode.

## 5. Decision Heuristics & Trade-offs

| Simulation Architecture | Numerical Engine | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **Continuous Physics Simulator** | Headless ODE/PDE engine with Runge-Kutta / Verlet integration | High physical fidelity, captures continuous dynamics and chaos | Sensitive to timestep choice and numerical drift | Robotics, molecular dynamics, and astrophysics |
| **Discrete Chemical State Machine** | Kinetic Monte Carlo / Gillespie stochastic simulation engine | Exact representation of discrete molecular reaction events | High compute cost for large molecule counts | Systems biology, chemical reaction kinetics, and genomics |
| **Analytical Dynamical Model** | Closed-form equations with parameterized boundary conditions | Ultra-fast execution, zero numerical drift, instantaneous reset | Limited to analytically tractable physical systems | Control theory, orbital transfers, and classic mechanics |

## 6. Self-Verification Checklist

- [ ] Simulation environment enforces authentic continuous numerical physics or chemical kinetics.
- [ ] Physical conservation laws (energy, mass, momentum) are asserted continuously across trajectories.
- [ ] Reference control sequence achieves target state within declared step and tolerance budgets.
- [ ] Open-loop or uncalibrated actions trigger instability or fail target arrival gates.
- [ ] Simulator state and random seeds reset cleanly and deterministically between trials.

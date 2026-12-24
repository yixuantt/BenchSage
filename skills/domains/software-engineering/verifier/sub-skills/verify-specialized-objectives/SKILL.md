---
name: software-engineering-verify-specialized-objectives
description: Verify software tasks with optimization or specialized metrics by checking functional feasibility before source-specific objective computation.
---

# Verify Specialized Objectives and Performance Validity

This procedure verifies specialized software benchmark packages involving numerical optimization, latency benchmarking, resource minimization, RTL simulation, or hardware-specific targets by enforcing functional constraint feasibility prior to metric calculation.

- **References**: [source-evidence](../../references/source-evidence.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Specialized task packages (`task.toml`, `instruction.md`, `environment/`, `solution/`, `boundary/`, `tests/test.sh`, `oracle.json`), canonical problem instances, feasibility checkers, objective direction (minimize/maximize), reference baselines, and resource caps.

### Output Artifacts
- **Output Artifacts**: Gate verification records documenting constraint feasibility, objective values, timing samples, optimality gaps, and admission decisions in `VERIFY.md`.

### Role Boundary
- **Role Boundary**: Verifies specialized and optimization task packages independently.
  - *Mandatory Duties*: Verify constraint feasibility before computing objective metrics; pin hardware, toolchain, and CPU governor settings for performance measurements; evaluate known-feasible and known-infeasible solutions.
  - *Strict Prohibitions*: Prohibited from accepting candidate-reported objective values without running the trusted checker. Prohibited from treating invalid solutions as valid scores.

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Validate that the package accurately evaluates performance engineering, combinatorial optimization, or specialized hardware/runtime synthesis without rewarding constraint violations.

### Observable Evidence
- **Observable Evidence**: 100% constraint satisfaction verified by a trusted feasibility checker, reproducible objective scores across repeated trials, and documented performance improvements over baseline implementations.

### Construct Smells
- **Construct Smells**:
  - *Infeasible Metric Illusions*: Awarding high scores to solutions that achieve superior objective numbers by violating capacity, latency, or memory constraints.
  - *Uncalibrated Timing Measurements*: Measuring execution speed without warmup runs, on unpinned hardware, or with variable background system loads.
  - *Self-Reported Metric Exploits*: Oracles that parse execution metrics from candidate stdout or log statements rather than measuring them externally.
  - *Inverted Optimization Objectives*: Manifests that specify the wrong objective direction (e.g., maximizing latency rather than minimizing).

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Initialize container sandbox on dedicated hardware with pinned CPU frequency, thread affinity, and memory allocations.
- Verify toolchain, compiler optimization flags, and benchmark datasets match pinned digests.

### Step 2: Declared Interface & Package Surface Audit
- Verify `instruction.md` explicitly defines problem constraints, objective functions, measurement protocols, and hardware limits.
- Confirm agent has no ability to manipulate host clock or measurement instrumentation.

### Step 3: Oracle & Boundary Controls Audit
- Feasibility Gate: run reference solution through the trusted feasibility checker; confirm 100% constraint satisfaction.
- Metric Gate: compute objective value across multiple warmup and measurement repetitions, recording mean and variance; confirm reference meets or exceeds target threshold (reward 1.0).
- Boundary Gate: run candidate with optimal objective value but violated constraint (e.g., capacity breach); verify the checker marks it infeasible (reward 0.0).

### Step 4: Package Validation & Downstream Handoff
- Verify execution sandbox resets cleanly between trials.
- Record feasibility status, raw objective measurements, and admission decisions in `VERIFY.md`.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Feasibility Precedes Optimality)*: Constraint feasibility must be strictly evaluated before computing objective metrics; any constraint violation results in immediate failure.
- *Invariant 2 (Trusted Metric Instrumentation)*: Execution metrics (latency, memory, throughput) must be measured by the trusted harness; never trust candidate-printed numbers.
- *Invariant 3 (Hardware & Governor Pinning)*: Benchmarks measuring execution speed must pin CPU affinity, disable frequency scaling, and execute fixed warmup iterations.
- *Invariant 4 (Feasibility Counterexample Testing)*: Every optimization task must include at least one counterexample exhibiting a superior objective value achieved via an invalid constraint.

## 5. Decision Heuristics & Trade-offs

| Optimization Evaluation | Execution Mechanics | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **Feasibility + Objective Checker** | Dedicated checker verifies constraints, then computes mathematical objective | Robust, deterministic, independent of hardware timing jitter | Requires formal mathematical specification of problem constraints | Operations research, linear programming, combinatorial search |
| **Statistical Latency Benchmarking** | Multiple warmup runs followed by pinned timing measurements | Measures real-world execution speed and system performance | Sensitive to hardware architecture and host system noise | Compiler optimizations, systems engineering, high-throughput code |
| **Hardware Simulator Verification** | Execute design in cycle-accurate RTL/hardware simulator (e.g., Verilator) | Precise, hardware-independent cycle count measurement | Higher simulation latency per trial | Hardware description languages (Verilog, VHDL), FPGA synthesis |

## 6. Self-Verification Checklist

- [ ] Task package passes `validate_task_package.py` validation.
- [ ] Trusted checker verifies 100% constraint feasibility before computing objective metrics.
- [ ] Infeasible solution with superior objective value is correctly rejected with reward 0.0.
- [ ] Performance measurements execute across multiple runs with pinned hardware settings.
- [ ] Objective direction (minimize vs maximize) is explicitly declared and verified.

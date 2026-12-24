---
name: verify-scientific-computing-interactive-science
description: Verify scientific measurement and simulator packages for update phases, budgets, explicit submission and reproducible state.
---

# Verify interactive science

## 1. Scope & Contracts
### Input Context
- **Input Context**: Interactive scientific environments, simulator adapters, state transition schemas, budget policies, and evaluation oracles.

### Output Artifacts
- **Output Artifacts**: Verification logs, state transition traces, reset fidelity audit reports, and admission determinations.

### Role Boundary
- **Role Boundary**: Execute independent verification on interactive simulation packages; do not alter simulation dynamics or environment implementations directly.

## 2. Construct Validity Criteria
### Target Capability
- **Target Capability**: Verify interactive scientific simulation packages for strict update phases, legal action schemas, budget enforcement, terminal submit handling, and clean reset determinism.

### Observable Evidence
- **Observable Evidence**: Full step-by-step state transition traces, successful reference execution within action budget, zero reward on empty nop, rejection of out-of-budget calls, and bitwise state reset.

### Construct Smells
- **Construct Smells**:
  - *Leaked Evaluation State*: Exposing private simulation ground truth or objective functions in `step()` return objects or debug logs.
  - *Unenforced Interaction Caps*: Permitting agents to query experimental measurements beyond the declared budget quota.
  - *Implicit Submission Inferences*: Awarding partial or full credit without an explicit terminal `submit()` action.
  - *Persistent VM or Container Overlays*: Reusing dirty containers or VM overlays across sequential evaluation episodes.

## 3. Operational Procedure
### Step 1: Input Interface and Contract Audit
- Verify seed and initial-state snapshots, legal action schemas, update phases, measurement return schemas, budget policies, and terminal predicates.
- Review GUI and desktop requirements (display resolution, application snapshots, observation channels) where visual or OS interactions are evaluated.
- Align verification mechanics with shared oracle contracts: [state-check](../../../../../verifier/references/oracles/state-check-oracle.md) and [execution-metric](../../../../../verifier/references/oracles/execution-metric-oracle.md).

### Step 2: Reference Replay and State Transition Verification
- Replay the reference action sequence through the production adapter; verify every observation delta and state transition independently.
- Verify that accepted measurement operations debit the action budget exactly as declared, while illegal or rejected actions preserve remaining budget units.
- Confirm that reference execution achieves terminal success within the declared step allowance.

### Step 3: Action Budget, Boundary, and Nop Mutation Testing
- Test boundary scenarios: malformed action payloads, duplicate measurement queries, calls attempted after budget exhaustion, and post-terminal actions.
- Verify that an agent stopping after observations without executing an explicit terminal `submit()` command fails terminal evaluation.
- Run an empty nop submission through the environment; confirm that it achieves zero score even if initial states exhibit baseline diagnostic values.

### Step 4: Environment Reset and Hidden State Auditing
- Mutate simulation state, invoke `reset()`, and verify that all observable and internal variables restore to initial conditions.
- Execute the gold-reset-nop test cycle to verify absence of state accumulation across sequential runs.
- Inspect observation dictionaries, exception messages, and log files to guarantee that hidden ground truth or utility functions are not exposed to the agent.

## 4. Critical Invariants & Pitfalls
- **Explicit Submission Requirement**: Never infer candidate intent or award terminal points without an explicit, valid `submit()` invocation.
- **Budget Invariance on Rejected Calls**: Invalid actions must not decrement the available measurement budget unless explicitly configured in task contracts.
- **Clean Environment Reset**: Consecutive runs must execute in completely refreshed containers or unbaked VM overlays.

## 5. Decision Heuristics & Trade-offs
| Architectural Paradigm | Best Suited For | Strengths | Trade-offs & Limitations |
| --- | --- | --- | --- |
| **Discrete Turn-Based Action Protocol** | Scientific tool-use, parameter exploration, lab protocols | Reproducible step traces, low latency, fine-grained control | Lacks real-time asynchronous physics dynamics |
| **Continuous ODE/PDE Solver Environment** | Trajectory optimization, physical modeling, dynamic control | Realistic time-stepping and continuous physics integration | Requires bounded simulation timesteps and tight numerical tolerances |
| **Full OS/VM Simulation Sandbox** | Multi-tool GUI scientific packages, legacy bioinformatics | Complete native desktop and software fidelity | High startup overhead, heavy storage footprint, slower resets |

## 6. Self-Verification Checklist
- [ ] Reference action trace replays deterministically through `reset`/`step`, debiting budgets as declared.
- [ ] Stopping after measurements without an explicit terminal `submit()` fails terminal evaluation (0.0 reward).
- [ ] Malformed, duplicate, out-of-budget, and post-terminal actions reject cleanly without state corruption.
- [ ] `gold -> reset -> nop` sequence restores initial state bit-for-bit and scores 0.0 on empty nop.
- [ ] Observation payloads, debug logs, and exception messages expose zero hidden ground truth or utility tables.

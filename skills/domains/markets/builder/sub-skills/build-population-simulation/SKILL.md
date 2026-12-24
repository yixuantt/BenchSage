---
name: build-population-simulation
description: Constructs auditable paired population trials with reproducible seeds, exposure logs, explicit missing-agent behavior, and trial-level analysis.
---

# Build a Population Simulation Benchmark

## 1. Scope & Contracts

### Input Context
- **Input Context**: Designer specifications for agent populations, network topology definitions, persona demographic profiles, communication interaction rules, treatment/control intervention schedules, and random seed configurations.

### Output Artifacts
- **Output Artifacts**: Executable multi-agent simulation runtime (`population_runtime.py`), causal exposure loggers (`exposure_logs.jsonl`), paired treatment/control execution engines, and population-level statistical aggregators (`aggregate_trial.py`).

### Role Boundary
- **Role Boundary**: Builder implements the agent scheduler, network message router, state transition engine, and statistical aggregators according to designer specifications. Verifier independently audits simulation invariants, seed reproducibility, and gate controls.

## 2. Construct Validity Criteria
- **Trial-Level Statistical Unit Rigor**: Evaluators must treat the seeded trial or paired model-topic-seed block as the fundamental unit of statistical inference. Treating interacting individual agent messages or turns as independent samples is invalid.
- **Strict Causal Exposure Logging**: Every agent observation must be backed by an immutable causal exposure record documenting the transmitting agent, receiving agent, message payload, network edge, and timestamp. Messages must not propagate outside authorized graph edges.
- **Idempotent Seed Reproducibility**: Executing the simulation twice under the same random seed without external API interventions must produce bit-for-bit identical network states and agent activation sequences.
- **Explicit Deterministic Drop-Out Handling**: When an individual agent generation times out or returns malformed data, the runtime must apply a deterministic policy (e.g. hold previous state) and record the failure in the evaluation denominator rather than halting or silently discarding the agent.

## 3. Operational Procedure
1. **Initialize Population Rosters and Graph Topologies**:
   - Ingest demographic profiles, persona attributes, and initial belief states.
   - Construct network adjacency lists and verify connectivity parameters (clustering coefficient, average path length).
2. **Implement Agent Scheduling and Message Bus**:
   - Implement discrete-event or round-based agent activation scheduler with deterministic tie-breaking.
   - Route communication strictly along active network edges, appending each event to an immutable exposure log.
3. **Deploy Paired Counterfactual Execution Engine**:
   - Execute paired trials sharing identical random seeds, persona assignments, and network topologies:
     - Run baseline control arm.
     - Run intervention treatment arm applying the isolated causal mechanism (e.g. counter-narrative injection, feed dampening).
4. **Implement Macro-Level Metric Evaluators**:
   - Compute population-level distributional outcomes from structured states:
     $$\text{Adoption Rate} = \frac{1}{N} \sum_{i=1}^N \mathbb{I}(\text{State}_i = \text{Target}), \quad \text{Polarization} = \text{Var}(\text{Beliefs})$$
   - Compute treatment effect contrasts: $\Delta = \text{Metric}_{\text{treatment}} - \text{Metric}_{\text{control}}$.
5. **Boundary Fixture Verification**:
   - Test against offline fixtures: verify identical seed reproducibility, verify treatment changes only the intended variable, confirm exposure logs match agent observations, and verify deterministic state-holding on simulated agent generation failure.

## 4. Critical Invariants & Pitfalls
- **Treating Agent Turns as Independent Samples**: Inflating sample size by analyzing each agent message independently artificially inflates statistical confidence and produces false positive conclusions.
- **Global Broadcast Leakage**: Allowing agents to inspect global population state or unlinked peers bypasses network structure and collapses network diffusion into well-mixed pools.
- **Silent Dropping of Failed Agents**: Excluding agents whose LLM calls timed out changes population size and invalidates denominator consistency.
- **Confounding Multiple Simultaneous Interventions**: Modifying message prompt tone and network topology in the same treatment arm prevents identifying the true causal mechanism.

## 5. Decision Heuristics & Trade-offs

| Population Execution Architecture | Primary Advantages | Latent Risks & Trade-offs | Recommended Context |
| :--- | :--- | :--- | :--- |
| **Deterministic State Machine + Rule Agents** | 100% reproducible; instant simulation of millions of interactions; zero API cost | Lacks authentic human-like linguistic and psychological nuance | Algorithmic diffusion, contagion thresholds, and network topology benchmarks |
| **LLM-Based Network Simulation (Round-Robin)** | High semantic realism; captures emergent social persuasion and nuanced debate | Substantial API costs; latency bottlenecks; sensitive to model version updates | Small-to-medium scale social intervention and information diffusion studies |
| **Distributed Multi-Agent Architecture (Ray / Celery)** | Scales to tens of thousands of concurrent interactive agents across clusters | Complex cluster orchestration; non-deterministic message delivery race conditions | Large-scale virtual society and platform recommendation benchmarks |

## 6. Self-Verification Checklist
- [ ] Simulation runtime enforces trial-level statistical aggregation across paired seed blocks.
- [ ] Message diffusion is strictly confined to declared network graph edges with complete exposure logging.
- [ ] Identical random seeds produce bit-for-bit identical state transitions and event schedules.
- [ ] Deterministic drop-out policies preserve previous state and record failure counts on agent errors.
- [ ] Paired counterfactual blocks isolate the single declared intervention mechanism.
- [ ] Follows reference [worked paired-trial implementation](../../references/implementation-examples.md#population-simulation).

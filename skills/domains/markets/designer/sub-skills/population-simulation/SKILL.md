---
name: population-simulation-design
description: Designs agent-population and social-intervention benchmarks with defensible calibration, paired trials, aggregate outcomes, and uncertainty units.
---

# Design a Population Simulation Benchmark

## 1. Scope & Contracts

### Input Context
- **Input Context**: Multi-agent population hypotheses, social network topology graphs, agent persona demographic profiles, information diffusion dynamics, recommendation algorithms, and intervention policies (e.g. counter-messaging, algorithmic feed filtering, fraud containment).

### Output Artifacts
- **Output Artifacts**: Population trial specifications (`trial_manifest.json`), network edge matrices, initial agent belief/state distributions, treatment/control intervention schedules, and statistical aggregation scorecards.

### Role Boundary
- **Role Boundary**: Designer defines the network topology, agent persona distribution, interaction dynamics, treatment interventions, and statistical inference units. Builder implements the agent scheduler, network message bus, and statistical aggregators; verifier validates simulation gates.

## 2. Construct Validity Criteria
- **Trial-Level Statistical Independence**: The primary inferential unit is the seeded trial or paired model-topic-seed block, not individual agent messages or agent rounds. Treating interacting agents as independent samples is statistically invalid.
- **Strict Network Exposure Provenance**: Environments must maintain explicit causal exposure logs recording who observed which message and at what timestamp. Messages must propagate strictly along defined network edges.
- **Paired-Seed Counterfactual Controls**: Causal intervention evaluations must execute paired trials sharing identical random seeds, agent persona rosters, and network topologies, varying strictly the intervention mechanism.
- **Aggregate Distribution Fidelity**: Simulation validity is measured by comparing emergent macroeconomic or social distributions (e.g. Gini coefficient, opinion polarization index, cascade depth) against empirical reference data.

## 3. Operational Procedure
1. **Define Population Roster and Network Graph**:
   - Sample agent demographic attributes, personality traits, and baseline belief states.
   - Construct interaction topology: scale-free graph, small-world network, bipartite consumer-merchant graph, or dynamic recommendation feed.
2. **Formulate Interaction Dynamics & Information Diffusion**:
   - Define message generation and consumption rules: probability of posting, reading, resharing, or modifying private belief states.
   - Enforce discrete turn scheduling or asynchronous event queues with deterministic tie-breaking.
3. **Design Paired Treatment and Control Interventions**:
   - Establish treatment pairs sharing identical initial configurations:
     - *Control arm*: Baseline organic network diffusion.
     - *Treatment arm*: Specific intervention applied (e.g. debunking fact-check injected, feed ranking filtered).
   - Isolate interventions to single distinct mechanisms to avoid confounding effects.
4. **Define Macro-Level Metric Aggregators**:
   - Formulate population-level outcome metrics:
     $$\text{Adoption Rate} = \frac{1}{N} \sum_{i=1}^N \mathbb{I}(\text{State}_i = \text{Target}), \quad \text{Polarization} = \text{Var}(\text{Beliefs})$$
   - Implement bootstrap resampling at the trial level to compute confidence intervals.
5. **Establish Drop-Out and Failure Handlers**:
   - Define deterministic rules for agent API timeouts or generation failures (e.g. hold previous state, no-op).
   - Log all failure events as simulator friction metrics.

## 4. Critical Invariants & Pitfalls
- **Pseudoreplication Fallacy**: Treating $10,000$ agent interactions within a single simulation run as $10,000$ independent data points inflates statistical significance and produces false scientific claims.
- **Uncontrolled Confounding Bundles**: Modifying both message content and algorithmic feed ranking simultaneously makes it impossible to determine which factor caused the observed population shift.
- **Uncalibrated Persona Homogeneity**: Instantiating thousands of agents with superficial prompt variations that collapse into identical default LLM sycophancy destroys population behavioral diversity.
- **Network Edge Bypass**: Allowing agents to interact globally without respecting network graph topology invalidates structural diffusion benchmarks.

## 5. Decision Heuristics & Trade-offs

| Population Simulation Strategy | Primary Advantages | Latent Risks & Trade-offs | Recommended Context |
| :--- | :--- | :--- | :--- |
| **Paired Seeded Network Block Trial** | Rigorous causal inference; isolates exact treatment effect; controls for network noise | Requires running twice the number of simulation episodes | Causal policy interventions, counter-messaging, and misinformation diffusion |
| **Empirically Calibrated Agent Cohort** | Anchors agent personas to real demographic survey data and census distributions | Complex persona engineering; risk of stereotyping or caricature | Consumer market research, macroeconomic consumer choice, and voting behavior |
| **Closed-World Micro-Agent Economy** | Fully observable closed-loop resource and financial exchange dynamics | High sensitivity to initial wealth distribution and transaction rules | Market equilibrium, inflation dynamics, and tokenomic ecosystem design |

## 6. Self-Verification Checklist
- [ ] Statistical analysis treats the seeded trial or paired block as the primary unit of inference.
- [ ] Network exposure logs verify messages propagate strictly along authorized graph edges.
- [ ] Paired-seed counterfactual blocks verify that treatment and control arms differ by exactly one factor.
- [ ] Agent generation timeouts or malformed outputs follow deterministic state-preservation rules.
- [ ] Aggregate metrics (cascade size, polarization, adoption) are computed at the population level.
- [ ] References [worked rumor-resistance design](../../references/worked-designs.md#population-simulation) and [source provenance map](../../references/source-provenance.md).

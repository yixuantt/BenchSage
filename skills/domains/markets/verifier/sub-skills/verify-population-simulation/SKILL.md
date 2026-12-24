---
name: markets-verify-population-simulation
description: Verifies paired trial units, exposure and fixed denominators in markets benchmark packages using production-path controls and mechanism-specific failure probes.
---

# Verify Paired Trial Units, Exposure and Fixed Denominators

## 1. Scope & Contracts

### Input Context
- **Input Context**: Packaged population simulation trials, network topology graphs, initial agent persona rosters, exposure logging engines, paired intervention block configurations, and statistical aggregate outcomes.

### Output Artifacts
- **Output Artifacts**: Population verification audit (`population_verification.json`), gate admission results (Gold, Nop, Boundary, Reset, Visibility), causal exposure verification ledgers, and denominator invariance audit logs.

### Role Boundary
- **Role Boundary**: Verifier inspects network message propagation, validates causal exposure logs, checks trial-level statistical aggregation, and audits seed reproducibility against [designer contract](../../../designer/sub-skills/population-simulation/SKILL.md) and [builder procedure](../../../builder/sub-skills/build-population-simulation/SKILL.md). Oracle standards follow [spine verifier protocol](../../../../../verifier/SKILL.md) and [execution-metric oracle reference](../../../../../verifier/references/oracles/execution-metric-oracle.md).

## 2. Construct Validity Criteria
- **Trial-Level Inferential Unit Rigor**: Evaluators must analyze paired seed blocks or model-topic-seed blocks as the primary statistical unit. Treating individual agent rounds or interactions as independent samples fails construct validity.
- **Strict Causal Exposure Invariance**: Verifier confirms that every recorded belief update is causally preceded by an authorized network exposure event. Agents must not observe messages transmitted by peers outside their network neighborhood.
- **Constant Population Denominator Enforcement**: When individual agent generations fail or time out, the simulator must retain the agent's prior belief state and preserve the full population denominator ($N = 100$). Deleting failed agents from the denominator is strictly prohibited.
- **Strict Single-Mechanism Counterfactual Isolation**: Paired treatment and control trials must share identical random seeds, network graphs, and agent rosters, varying solely the declared intervention mechanism.

## 3. Operational Procedure
1. **Network Topology & Persona Roster Audit**:
   - Ingest population roster, adjacency graph, and initial belief states.
   - Verify that random seeds are pinned and reproducible across simulation instances.
2. **Execute Gold Paired-Trial Replay**:
   - Replay reference paired trial (e.g. synthetic 100-agent network with 10 initial endorsers across 6 rounds).
   - Verify that control arm achieves 18 endorsers and treatment arm achieves 12 endorsers, yielding a clean causal difference:
     $$\Delta = \frac{12}{100} - \frac{18}{100} = -0.06$$
   - Confirm evaluated scores match reference metrics with 100% precision.
3. **Execute Frozen-State & Nop Baseline Control**:
   - Run baseline trial with zero message exposures; verify that initial belief distribution remains frozen without drift.
   - Confirm that empty submission to trial outcome filings evaluates to 0.0.
4. **Execute Boundary & Failure Retention Probes**:
   - Inject generation failure on agent 42; verify that agent 42 retains its previous belief state and that total population size remains exactly 100.
   - Probe network bus with messages between disconnected nodes; verify that the message bus blocks cross-edge leakage.
   - Inject ambiguous/unparseable stance updates; confirm the runtime flags `invalid_action` and retains prior state rather than converting to a neutral or default stance.
5. **Execute State Reset Audit**:
   - Reset network graphs, RNG seeds, event queues, and feed buffers between trials.
   - Re-evaluate identical seeds twice; confirm bit-for-bit identical aggregate metric outputs.

## 4. Critical Invariants & Pitfalls
- **Pseudoreplication in Statistical Testing**: Computing p-values across thousands of individual agent messages in a single simulation trial overstates statistical significance by orders of magnitude.
- **Dynamic Denominator Shrinkage**: Dropping agents that encountered API errors alters the demographic composition and corrupts treatment effect calculations.
- **Unverified Keyword Proxy Matching**: Classifying agent stances using simplistic keyword matching without human calibration misclassifies nuanced stances, sarcasm, or complex arguments.
- **Network Edge Leakage**: Permitting agents to observe global feed items rather than strictly localized neighbor posts destroys the network topology benchmark construct.

## 5. Decision Heuristics & Trade-offs

| Population Verification Strategy | Primary Advantages | Latent Risks & Trade-offs | Recommended Context |
| :--- | :--- | :--- | :--- |
| **Deterministic Paired Block Replay** | 100% reproducible; isolates exact causal treatment differences deterministically | Cannot verify emergent linguistic nuance in dynamic LLM dialogue | Algorithmic diffusion, contagion thresholds, and network topology benchmarks |
| **Calibrated Multi-Judge Stance Audit** | Validates subtle political or consumer sentiment across natural language posts | Vulnerable to judge model drift and subtle prompt sensitivities | Public opinion dynamics, social media discourse, and debate polarization |
| **Full Seed-Block Bootstrap Resampling** | Computes rigorous confidence intervals at the proper statistical unit level | Requires executing dozens of paired trials per condition | Final stage publication-grade causal inference and policy benchmarks |

## 6. Self-Verification Checklist
- [ ] Statistical analysis is conducted at the paired trial or model-topic-seed block level.
- [ ] Causal exposure logs verify messages propagate strictly along authorized network graph edges.
- [ ] Generation failures trigger deterministic state-holding without altering population denominators.
- [ ] Paired treatment and control trials differ exclusively by the declared intervention mechanism.
- [ ] Identical random seeds produce bit-for-bit identical state transitions and event schedules.
- [ ] Reset audit proves network topologies, feed buffers, and agent states reset completely between trials.

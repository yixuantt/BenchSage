---
name: benchsage-planner
description: Turn a benchmark measurement request into a feasible build plan with justified coverage, task construction criteria, evaluation controls, domain method routes, and source or split policies where relevant.
---

# Plan an Agent Benchmark

Input: a measurement request specifying the target capability, population, scale and budget. Output: `plan.json`, `dependencies.json` and `plan.md` in `{handoff_dir}`, as defined in the [handoff contract](../contracts/handoff.md). The [Builder](../builder/SKILL.md) consumes one sub-direction at a time. Design the benchmark and construction handoff here; task implementation belongs to the Builder.

Use the [planner digest](../references/planner-digest.md) for relevant source examples. Its methods and numerical settings illustrate context-dependent choices, not requirements for every benchmark.

## 1. Scope & Contracts

### Input Context
- **Input Context**: Measurement request, supplied prior work or source material, scope and budget constraints, and available role-specific environment observations.

### Output Artifacts
- **Output Artifacts**:
  - `plan.json` conforming to [plan.schema.json](../contracts/plan.schema.json).
  - `dependencies.json` conforming to [dependencies.schema.json](../contracts/dependencies.schema.json), with registered probe names and external prerequisites; executable commands belong to operator-owned setup, not this declaration.
  - `plan.md` explaining the design rationale, important assumptions and unresolved feasibility questions.

### Role Boundary
- **Role Boundary**: Define the measurement claim, feasible coverage and construction criteria; route implementation to domain methods and submit the plan for review. Task code, reference implementations and runtime admission certification belong to later roles.

Use available environment observations to distinguish verified dependencies from assumptions. Seek preflight evidence for essential uncertain capabilities; do not assume a host installation is accessible to a Builder or solver role. Unavailable evidence should be disclosed with its construction consequence.

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: State what successful behavior would establish, for which population, and at what reporting unit (task, repository, session or episode). Identify dependence among units when it matters to the claim.

### Observable Evidence
- **Observable Evidence**: Specify which outputs, computations, state changes or trajectories demonstrate competence, and how a trusted evaluator can observe them through the declared task interface.

### Construct Smells
- A shortcut or superficial match substitutes for the intended work.
- Incidental formatting, setup difficulty or network behavior dominates the target capability.
- Proposed difficulty labels are presented as calibrated without empirical evidence.
- Coverage counts repeated instances as independent capabilities or sources.

Choose realism and complexity criteria that support the claim. Multi-module repositories, realistic schemas and authentic application runtimes are useful where those properties matter. A compact task or controlled synthetic system may support a narrower claim; describe that scope and any limits on transfer. File counts and source labels alone do not establish validity.

## 3. Operational Procedure

### Understand the request and choose coverage

Use supplied context and relevant prior work to identify established machinery, nearby measurements and known limitations. Search further when important design choices remain uncertain or depend on current knowledge. The depth of this survey should serve the request; there is no fixed benchmark count or required novelty claim for a reproduction or diagnostic suite.

Define the reporting unit and requested scale. Allocate sub-direction quotas according to capability coverage, independent source units and construction/verification budgets; preserve explicit user scope and require `sum(quota) == target_scale`. A single focused sub-direction is acceptable when it serves the request.

Choose sourcing methods appropriate to the task: mining a population, generating controlled instances, or combining real seeds with transformations. Describe selection or validation criteria and relevant deduplication keys. Source-specific star counts, filter funnels and corpus sizes are examples, not minimums. For interactive tasks, define what constitutes an episode and which conditions vary across episodes.

### Specify task demands and evaluation controls

Define the properties that make a task measure the capability, then route to domain methods that can construct and verify those properties. Choose difficulty parameters or source-selection criteria with an explanation of the reasoning demand they change. Chain length, interacting constraints or information availability may be useful; additional files or longer prompts alone do not establish difficulty.

The schema requires `difficulty_tiers`; one declared construction stratum is sufficient for a focused or uncalibrated suite. Use multiple tiers when the request calls for a range of demands. Separate prospective tier design from empirical difficulty: model trials can inform calibration when available, with the models and selection effects disclosed. Do not silently redefine tiers from observed solver outcomes.

Plan diagnostic controls that answer concrete evaluation questions. Preserve the package contract's executable gold and empty-nop controls; weak baselines, human anchors or optimality ceilings are additional choices when relevant and feasible. Distinguish an attainable reference score from a proven ceiling. Solver panels are needed when the requested claims require them, and should not be added to a construction-only request by default.

When execution feasibility is uncertain, schedule a representative Builder/Verifier pilot before large-scale expansion and state what evidence would trigger revision. The Planner may inspect prerequisites without implementing or running an unbuilt task.

### Decide which source and split policies apply

Assess contamination, data leakage and dependence against the intended use. Train/test overlap, exposure to public answers and correlated source instances are different issues; choose controls for the risks that can undermine this claim.

When training, tuning or held-out generalization is part of the design, define the relevant grouping boundary and allocate source groups before deriving tasks that could cross splits. Repository, entity/patient, scene, session or question lineage may be appropriate. A temporal claim may require a cutoff; a private-evaluation claim may require a protected holdout. Neither policy is universal, and a source cutoff alone does not prove absence from model training.

A diagnostic suite or evaluation-only dataset may need no train/test split or special contamination intervention. State why and disclose any remaining familiarity or dependence limits. The current schema requires `contamination_policy.split_unit`: when no split applies, use `"not_applicable"` and explain the rationale in `contamination_policy.notes`. This records the applicability decision without inventing a split. Protection of declared evaluator-only answers and grading assets still applies independently.

Use canaries or other exposure checks only when their mechanism addresses a relevant risk. Output grading alone does not justify a canary, and a canary is not proof that all contamination is absent.

### Route, validate and hand off

Route each sub-direction using `domain` and `method` to an existing designer sub-skill under `domains/<domain>/designer/sub-skills/`. Specify exclusions when they prevent scope drift, unverifiable scoring or unsupported claims.

Save `dependencies.json` alongside the plan. Declare only required registered tools in their intended roles; optional conveniences do not belong in `required_tools`. Document essential external prerequisites and the evidence still needed.

From the skill-library root run `python3 contracts/validate_plan.py <plan.json>` (Python 3.11+). Check unique IDs, quota conservation, route resolution and the dependencies declaration. Static validation does not establish environment feasibility or runtime quality. Submit the complete plan to the [plan reviewer](../plan-reviewer/SKILL.md) before construction.

## 4. Critical Invariants & Pitfalls

- **Scope and quota conservation**: Sub-direction quotas sum to `target_scale`; later changes to scope or measurement objectives need a plan revision.
- **Claims match evidence**: Construction tiers are hypotheses until calibrated. A source policy, simulator result or reference solution supports only the claims its evidence establishes.
- **Conditional split discipline**: Where splits apply, group related source objects before derivation so they cannot leak across partitions. Where they do not, record the rationale.
- **Executable handoff**: Method routes resolve, required dependencies name the intended roles, and unresolved feasibility assumptions have explicit consequences for construction.

## 5. Decision Heuristics & Trade-offs

| Design choice | Useful when | Main limitation |
|---|---|---|
| Population-first mining | The claim concerns an identifiable real source population | Filtering and executable survivors can bias coverage |
| Controlled generation | Isolation of specific mechanisms or scalable variation matters | Transfer beyond the generated distribution needs evidence |
| Hybrid sourcing | Real contexts need controlled transformations | Shared seeds can create dependence or cross-split leakage |
| Held-out groups or temporal cutoff | The claim requires unseen units or future-source generalization | Boundaries must match the claim; they do not prove training-data absence |
| No dataset split | The request is a bounded diagnostic or evaluation-only suite | Avoid unsupported unseen-data or independence claims |

## 6. Self-Verification Checklist

- [ ] The plan supports the requested claim and scope, with justified coverage and observable task success.
- [ ] Static validation passes, quotas sum correctly, and domain method routes resolve.
- [ ] Construction demands and any proposed difficulty tiers are distinguished from empirical calibration.
- [ ] Source/split policies address relevant risks, or record why a control is inapplicable.
- [ ] Required dependencies, evidence gaps and the Builder/Verifier handoff are clear.

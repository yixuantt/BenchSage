---
name: benchsage-skills
description: Construct agent benchmarks through a four-phase spine — plan the benchmark, independently review the design, build task packages, verify the built benchmark through an executed three-check floor plus domain-specific review and a suite-level discrimination/diversity check before scale-up — routing construction methods into fifteen domain skill packages.
---

# Design, build, and verify an agent benchmark

Work in phases; each phase consumes the previous phase's contract together with the selected domain methods, source evidence and declared environment resources:

1. **Plan** — turn the measurement request into sub-directions with quotas,
   construction-side task demands, source material, and split boundaries where relevant.
   Read [planner](planner/SKILL.md) first; its output follows
   [contracts/plan.schema.json](contracts/plan.schema.json).
2. **Review the plan** — independently assess measurement alignment, difficulty
   rationale, evaluation design, coverage, leakage and construction feasibility.
   Read [plan reviewer](plan-reviewer/SKILL.md); return defects to the Planner
   before admitting a version for construction. Difficulty remains a hypothesis
   until empirical solver trials exist.
3. **Build** — materialize each sub-direction as task packages in the shared
   layout. Read [builder](builder/SKILL.md); the package shape is
   [contracts/task_package.md](contracts/task_package.md), statically checkable
   with `python3 contracts/validate_task_package.py <package>`.
4. **Verify** — independently review and exercise what the Builder produced:
   an executed three-check floor for every package (the reference solves the
   task through the production participant path, a plausible wrong control
   fails, protected assets stay inaccessible to participant channels), with
   method-specific checks coming from the domain verifier track, and a
   suite-level review (solver-pilot discrimination on the calibration split,
   diversity against declared strata) before any scale-up. Read
   [verifier](verifier/SKILL.md); defects return to the builder as actionable
   repairs.

Model-based IRT screening (difficulty, discrimination panels) is downstream
of this library and intentionally not covered; empirical floor/ceiling
discrimination screening is not deferred — it is part of the verifier's
suite review, executed on a development/calibration split so the scored
evaluation split stays untouched.

## Construct Validity and Structural Invariants Contract

To ensure benchmark tasks measure genuine cognitive and technical capabilities rather than superficial artifacts that satisfy mechanical gates while measuring zero realistic capability, benchmark engineering adheres to the following psychometric principles and declarative structural invariants:

- **Construct Validity:** The degree to which benchmark tasks operationalize and evaluate the targeted latent capability. A benchmark item is valid only if successful completion causally requires the target cognitive or technical capability. Tasks solvable through superficial shortcuts (prompt inspection, metadata heuristics, unconstrained text matching, or model parametric recall) violate construct validity.
- **Preventing Construct Under-representation:** Tasks need enough complexity to exercise the claimed capability. Check the relevant reasoning, dependencies, state or error handling; file count and implementation size alone do not establish validity. A compact task can support a focused claim when its successful completion provides the required evidence.
- **Minimizing Construct-Irrelevant Variance:** Measurement noise introduced by extraneous variables unrelated to the evaluated capability (such as network timeouts, unstated system dependencies, or brittle formatting requirements) must be eliminated through pinned recipes, explicit contracts, and isolated environments.
- **Operational Closure & Observability:** Evaluation must be bounded and connect participant behavior to trusted observations through the declared interface. Use deterministic execution or an explicit stochastic repeatability protocol as appropriate. Relevant evidence can include computed outputs, filesystem changes, database commits or protocol responses.
- **Ecological Validity & Authentic Target Grounding:** Require authentic target systems or material when the measurement claim depends on them. Controlled synthetic tasks can support bounded mechanism studies; disclose limits on transfer and do not present synthetic success as evidence of real-system performance.
- **Structural Invariants:** Choose validity criteria that support the capability claim. Dependency interactions, state changes, realistic schemas and runtime toolchains are useful where relevant; superficial script length or arbitrary file counts cannot substitute for substantive evidence.
- **Preserve Agent Autonomy:** Do not enforce rigid repository whitelists or dogmatic execution scripts. Provide representative architectural archetypes, structural invariants, and clear construct smells, leaving the agent autonomous to select suitable target instances, languages, and tools.
- **Observable Runtime Interaction Surface & State Mutation Closure:** For interaction tasks, verify that actions affect the declared environment and that trusted observations establish completion. An application-runtime claim requires that runtime; a simulator task should state its scope. Reject tasks whose interface or scoring bypasses the capability they claim to measure.

## Domain method routing

Construction methods live in the fifteen domain packages under `domains/`. The
spine fixes the package contract and the gates; the domain library supplies the
method. The category routing table (Design/Build/Verify links per domain) lives
at [domains/ROUTES.md](domains/ROUTES.md) as a routing aid; the library
entrypoint is this file. Each domain package has `designer/` (method choice, worked
designs), `builder/` (construction workflows, oracles) and `verifier/` (domain
method routing with subskills for method-specific verification) entrypoints. The shared verifier is one skill; its oracle-type details are supporting references. Category names are
routing aids, not boundaries. On conflicts: domain packages win on method
specifics, the spine contracts win on package shape and gates.

## Evidence basis

Method guidance traces to the 1,167-benchmark corpus across papers and public repositories; authored contracts and synthetic worked fixtures are labeled separately. Role-level evidence digests with
per-claim source IDs are in the [planner](references/planner-digest.md), [builder](references/builder-digest.md) and [verifier](references/verifier-digest.md) evidence digests. The
[plan reviewer](plan-reviewer/SKILL.md) carries no digest by design: it is an analytical pre-construction review protocol built on the shared contracts.

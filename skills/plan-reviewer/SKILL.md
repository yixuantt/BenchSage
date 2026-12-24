---
name: benchsage-plan-reviewer
description: Independently audit a proposed benchmark plan against construct validity, difficulty rationale, evaluation design, contamination boundaries, and feasibility before authorizing construction.
---

# Review a Benchmark Plan Before Construction

Input: the original measurement request and one frozen proposed plan with its supporting artifacts (`plan.json`, `plan.md`, `dependencies.json`). Output: a version-bound review `report.md` with structured check records and a binding decision (`accept`, `revise`, or `blocked`). Acceptance authorizes the Builder to proceed; it does not establish empirical difficulty or certify an executable benchmark. The [benchmark verifier](../verifier/SKILL.md) checks built packages later.

Its checks build on the shared [planner contract](../contracts/plan.schema.json) and [task-package contract](../contracts/task_package.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Original measurement request, frozen proposed candidate plan (`plan.json`, `plan.md`, `dependencies.json`), runner preflight environment report, and the archived candidate plan copy under `{plan_review_dir}/candidates/<n>/` (see `contracts/handoff.md`).

### Output Artifacts
- **Output Artifacts**: Review report `report.md` and check evidence records saved in `{plan_review_dir}`, accompanied by a binding decision (`accept`, `revise`, or `blocked`) and structured feedback for the Planner.

### Role Boundary
- **Role Boundary**: Independent pre-construction design auditor. Evaluates measurement alignment, feasibility, and adherence to contracts.
  - *Mandatory Duties*: Audits proposed plans across eight design dimensions; verifies preflight tool accessibility per role; isolates defects and provides actionable resolution criteria; binds reports to the archived candidate plan copy.
  - *Strict Prohibitions*: Prohibited from rewriting, patching, or editing proposed plans directly. Prohibited from authoring tasks, building packages, or implementing code. Prohibited from executing unbuilt tasks or certifying empirical difficulty before solver trials exist.

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Verifies that planned task families exhibit direct, causal alignment with the claimed capability construct without confounds.

### Observable Evidence
- **Observable Evidence**: Checks that proposed evaluation contracts specify observable behaviors, deterministic state changes, and unambiguous ground truth rather than unconstrained LLM judge opinions.

### Construct Smells
- **Construct Smells**:
  - *Shortcut Exploitation*: Tasks solvable via prompt inspection, superficial metadata, or simple heuristics without exercising target capability.
  - *Construct Under-representation*: Plans proposing standalone single-file scripts or artificial mock data without authentic domain grounding.
  - *Floor/Ceiling Risks*: Difficulty knobs varying along trivial axes (e.g. repeated templates) that fail to separate strong from weak models.
  - *Uncalibrated Claims*: Misrepresenting uncalibrated difficulty hypotheses as empirically established facts.

## 3. Operational Procedure

### Step 1: Contract Consistency & Preflight Verification
- Run `python3 contracts/validate_plan.py <plan.json>` from the library root with the candidate plan path. Passing validates contract consistency only.
- Read `dependencies.json` and the plan's preflight report. Required tool probes must pass in every declared role before accepting the plan. A host pass or a possible installation path is not a role pass. Revise an avoidable dependency choice, or report blocked when a necessary external prerequisite cannot be provided. Check run-local setup and external requirements separately; version probes do not certify their availability.

### Step 2: Eight-Point Design Inspection
Review these eight design dimensions and document supporting plan sections, source observations, or calculations:

1. **Measurement alignment:** Trace each task family to the claimed capability. Describe plausible agent shortcut strategies that earn credit without that capability (answer lookup, guessing from metadata, exploiting reference artifacts, or satisfying superficial formatting). Check that the design addresses each shortcut. Distinguish capability from confounds (unavailable tools, hidden prerequisites, language fluency).
2. **Difficulty rationale:** Identify concrete knobs and their expected mechanisms (e.g., repair scope and interacting invariants for coding; conflicting sources and evidence synthesis for research). Check that proposed tiers change those demands while maintaining comparable scoring. More tokens, obscure facts, slow setup, and repeated templates do not support a harder capability claim. Label difficulty as a design hypothesis; name future solver trials needed if calibrated difficulty is promised.
3. **Evaluation contract:** Determine what the agent sees, submits, and can change, and what remains evaluator-controlled. Check that correctness has observable evidence, valid alternatives, partial credit if used, and explicit failure treatment. The plan must explain how a valid reference, an empty nop, and a plausible wrong answer will be distinguished by the production interface. An unconstrained LLM opinion is an unresolved oracle.
4. **Coverage and independence:** Check that quotas and family counts agree with the requested scope, and repeated instances do not masquerade as distinct capabilities. When counts are autonomous, review their justification rather than imposing an arbitrary minimum. Identify the grouping unit for duplicates and leakage; require split boundaries only when splits apply.
5. **Visibility and provenance:** Trace task sources and protected answers through collection, generation, and delivery. Examine contamination claims, reference leakage, and source versioning. Public source material can be agent-visible when research is the task; hidden gold claims and scoring assets need strict boundaries.
6. **Construction feasibility:** Check source access, licenses, environment reproduction, reset behavior, dependency availability, and verification scale. Identify which assumptions were inspected and which remain unresolved. Check small representative assumptions without implementing the benchmark or solving planned tasks.
7. **Construct validity & structural invariants:** Establish what share of tasks draws on authentic repositories, datasets, or documents versus material handwritten during construction, and judge whether that share supports the requested measurement claim. Handwritten diagnostic fixtures are legitimate; a measurement release built mostly from sourceless invention or standalone synthetic mocks lacking authentic domain complexity must be rejected. Require the plan to ground tasks in authentic systems/corpora with property-based complexity criteria (interacting invariants, realistic dependencies).
8. **Discrimination and pilot evidence:** Check whether difficulty knobs will spread scores across the target model population or predict a ceiling or floor effect; identical templates reparameterized numerically do not spread scores. Require the plan to schedule a small-scale pilot — gold plus at least one weak baseline and, where available, one target-population model — whose observed spread triggers revision before full construction.

### Step 3: Defect Isolation & Impact Attribution
- For each material defect, cite the affected section and explain the consequence for the measurement or build.
- Formulate concrete resolution criteria, not a replacement benchmark. Preserve the user's goal and explicit scope during revisions. Do not turn optional refinements into mandatory gates just to make a plan more elaborate.

### Step 4: Decision Synthesis & Handoff
- Write `report.md` and evidence files under `{plan_review_dir}`, then return structured check records and binding decision:
  - **Accept:** Required design checks are supported, consequential decisions are specified, and remaining risks have concrete construction-time checks. Authorizes Builder to proceed.
  - **Revise:** The Planner can resolve an ambiguous contract, unsupported design claim, scope mismatch, leakage path, or missing feasible construction strategy.
  - **Blocked:** An external dependency prevents an informed review and cannot be resolved within available resources.
- Bind the report to the archived candidate plan copy under `{plan_review_dir}/candidates/<n>/` (archived-copy binding per `contracts/handoff.md`; the runner may additionally supply a hash identity). Never edit that frozen plan. Re-review revised versions to verify that resolving one issue did not change the objective or introduce another.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Input Immutability)*: The reviewer never modifies frozen inputs; review reports are permanently bound to the archived candidate plan copy they audited.
- *Invariant 2 (Hypothesis vs Fact)*: Missing empirical difficulty calibration is a revision ONLY when the plan claimed it was established; otherwise difficulty is treated as a valid design hypothesis.
- *Invariant 3 (Role-Specific Dependency Probing)*: Required tools must pass in every declared role under preflight probes before plan acceptance; a host installation does not imply role access.
- *Invariant 4 (Resolution Criteria over Replacement)*: Reviewer feedback must provide actionable resolution criteria, never a replacement benchmark specification.
- *Invariant 5 (Budget Discipline)*: If the controller's revision budget ends with unresolved design failures, retain the rejected plan and review; never authorize construction merely to finish the run.

## 5. Decision Heuristics & Trade-offs

| Decision Verdict | Trigger Conditions | Downstream Action |
|---|---|---|
| **Accept** | All required design checks pass; construct validity verified; risks have concrete build-time mitigations | Authorize Builder to proceed with materialization |
| **Revise** | Ambiguous contracts, unsupported difficulty claims, scope drift, construct smells, or missing feasibility strategy | Return actionable defect list to Planner for next round |
| **Blocked** | Indispensable external prerequisites or environment permissions are permanently unobtainable | Quarantine run; notify controller of environment blocker |

## 6. Self-Verification Checklist

- [ ] Verified `python3 contracts/validate_plan.py` passes on the candidate plan.
- [ ] Confirmed all 8 design audit dimensions have explicit findings backed by cited plan sections.
- [ ] Confirmed all required preflight tool dependencies pass for declared roles.
- [ ] Verified that feedback provides actionable resolution criteria without rewriting the plan.
- [ ] Saved `report.md` and check records in `{plan_review_dir}` bound to the archived candidate plan copy.

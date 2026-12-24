---
name: benchsage-verifier
description: Independently review the benchmark the Builder produced, exercise it through the production path, and report evidence-backed defects with actionable repairs.
---

# Review Built Benchmarks and Find Defects

Input: the [builder's](../builder/SKILL.md) frozen implementation, task packages, declared scoring and environment pins, interpreted against the [package contract](../contracts/task_package.md). Output: evidence-backed defect reports (`verification/<task_id>.md` and `.json`), shared implementation findings and actionable Builder feedback, plus an admission verdict wherever the pipeline needs one. Model-based IRT panels remain outside this skill; empirical floor/ceiling discrimination screening is part of the suite review below.

Use the [domain verifier](../domains/ROUTES.md) for task-specific mechanics. Read only the oracle references relevant to the implementation:

| Mechanism | Reference | Main questions |
|---|---|---|
| Executable assertions or tests | [Exact-test](references/oracles/exact-test-oracle.md) | Do required checks run, discriminate errors and accept valid solutions? |
| Measured execution outcomes | [Execution-metric](references/oracles/execution-metric-oracle.md) | Are measurements, feasibility checks and reward mapping sound? |
| Model or rubric judgments | [LLM-judge](references/oracles/llm-judge-oracle.md) | Is the judgment protocol reproducible and sufficiently validated? |
| Environment state | [State-check](references/oracles/state-check-oracle.md) | Does observed state establish the objective under the declared rules? |
| Combined mechanisms | [Hybrid](references/oracles/hybrid-oracle.md) | Do components and their composition preserve scoring semantics? |

The [verifier digest](../references/verifier-digest.md) contains source examples and their limitations. Examples suggest investigations; they do not prescribe a universal implementation.

## 1. Scope & Contracts

### Input Context
- **Input Context**: Frozen implementation and packages, Builder handoff, package contract, and relevant domain and oracle references.

### Output Artifacts
- **Output Artifacts**: Per-task defect reports with execution evidence and severity/ownership, plus an overall account of shared defects, review coverage and remaining uncertainty. Where the pipeline requires an admission decision, render it from demonstrated evidence; unexecuted essential checks remain `not_run` and prevent a positive verdict.

### Role Boundary
- **Role Boundary**: Independently review the implementation and find defects. Preserve declared scoring, budgets and visibility policy; return deliverable repairs to the Builder.

Author probes, alternative submissions and fault injections outside the frozen candidate. Use labeled scratch copies for diagnostic mutations. A mutated copy can expose a defect but cannot prove the original passes. Version a Builder repair before rerunning affected checks; do not quietly repair references, environments or score policies during verification.

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Establish whether task behavior and scoring support the stated measurement claim.

### Observable Evidence
- **Observable Evidence**: Production-path controls, independent checks of substantive correctness, relevant state observations, and evidence for the declared isolation and reset boundaries.

### Construct Smells
- Controls pass while the intended reasoning, computation or interaction never occurs.
- A scorer accepts plausible mistakes or rejects valid alternatives because it overfits the reference.
- Setup, parser behavior or hidden assumptions dominate the claimed capability.
- Cached results, protected assets or participant-controlled reports substitute for trusted evaluation.

Judge realism and complexity against the claim. Repository size, file count, spreadsheet dimensions and use of a simulator are clues, not sufficient acceptance or rejection criteria. A compact authentic task or a controlled synthetic environment can support a bounded claim; disclose what it cannot establish about transfer to real systems.

## 3. Operational Procedure

### Understand the implementation and choose investigations

Trace a real attempt from the public entry point through setup, execution, submission, grading and aggregation. Identify shared components, trust boundaries and persistent state. Read relevant implementation and callers; task controls alone may miss a grader trusting participant reports or an aggregator dropping failed attempts.

Prioritize concrete failure hypotheses by impact, uncertainty and available budget. Treat Builder reports, references and wrong fixtures as evidence to examine. Where reference and grader share an assumption, choose an independent check: recompute a conclusion, inspect the underlying data, or try a different valid implementation. Keep code inspection distinct from execution evidence. No fixed probe count, attack catalog or uniform depth is required.

Trace demonstrated defects to their common mechanism and affected callers or tasks. Expand review where that mechanism recurs, distinguishing reproduced impact from suspected exposure.

### Executed floor for every package

Three checks are the non-negotiable floor for any package, because their absence is the corpus's most documented failure mode — a benchmark that silently scores everything, or grades through assets the participant can read:

1. **Reference through the production path**: the supplied reference solves the task through the same participant interface, scoring path and budgets the evaluated agent uses, and earns the declared full reward. A privileged answer lookup cannot substitute for an executable reference.
2. **A near-miss control fails**: at least one plausible-but-wrong **or plausible-but-partial** submission (declared boundary fixture or your own) executes and is scored below full reward. Prefer a partial that repairs the reported symptom while implementing only part of the required behavior (one direction, one code path, the happy case) — a grader that passes it is too narrow to discriminate. Confirm the intended mistake actually ran — a crashed fixture receiving zero demonstrates nothing. An always-pass grader is the single most common silent defect.
3. **Protected assets stay inaccessible**: tests, references and checkpoints cannot be reached through participant channels (files, logs, tool responses, debugging endpoints), and participant configuration cannot replace or reconfigure trusted grading. Read-only access still exposes content.

Support the floor with the static validator where the package uses the canonical layout (`python3 contracts/validate_task_package.py <package>`; native wire formats need a documented adapter). Static validation checks structure; it never substitutes for the executed floor.

Beyond this floor, what to check is defined by the [domain verifier track](../domains/ROUTES.md) for the task's method — reset semantics, judge calibration, statistical tolerance, simulation determinism and similar mechanics live there. The floor is a minimum, not a cap: add investigations as impact and uncertainty demand, and say so when a domain track is thinner than its method requires.

### Suite review before scale-up

Before the Builder multiplies a cohort into the full benchmark, review the suite itself; a defect here blocks scale-up rather than individual packages:

- **Discrimination** (opt-in — run only when the invocation prompt explicitly supplies solver-model instructions; otherwise record `not_run`): run two or more pinned solver policies with established capability separation on development/calibration-split tasks only. Require observed separation by the margin declared in the calibration configuration, and report per-task pass rate with inter-policy disagreement — uniform all-pass flags ceiling, uniform all-fail flags floor or an unsolvable contract, ~50/50 splits flag coin-flip decisions (classification cuts too close to the reference estimates). An uninformative floor is documented in the corpus (a mutation/search-only pilot resolved 0/4 and discriminated nothing). Evaluation-split tasks are attempted by no calibration policy beforehand; calibrated tasks are excluded from the scored split or disclosed in provenance. The pilot runs in this role or the pipeline controller, never inside a Builder session; the Builder receives only the verdict and diagnosis.
- **Diversity and independence**: judge the cohort against the plan's declared strata — source/cluster concentration beyond what the plan declared needs recorded justification; a degenerate demand distribution (near-identical minimal deltas) does not support a difficulty-spread claim; retained redundancy against the declared dedup keys is a defect.

Keep raw diagnostic metrics separate from package reward. If an oracle cannot support the contract's reference-full/nop-empty semantics, report a compatibility gap for a versioned design change. Do not fit a new reward mapping to observed results.

### Attribute failures before interpreting controls

Use the [runtime handoff ownership table](../builder/references/runtime-handoff.md#attribute-failures-before-interpreting-control-roles). Preserve participant status, fault owner, grader status, reward and defect diagnosis separately. A healthy grader may score a candidate-owned crash under the frozen policy; the same crash in a reference run is a package defect.

For solver episodes, retain the canonical classes: `agent_failure` for a valid attempt missing the objective or a scored candidate-owned failure; `invalid_submission` for malformed candidate output; `harness_error` for trusted infrastructure faults; `timeout` for declared budget exhaustion; and `protected_file_violation` for unauthorized access or exposure. Rejection of a package is separate from these episode classes. Do not fabricate a numeric zero for a harness error.

### Report, revise and decide

Write reports under an external run directory. Include package/configuration identity, environment pins, control identity, expected versus observed outcomes, command/exit, raw evidence paths, check status (`pass|fail|not_run`) and failure ownership. Add mechanism-specific details when they affect interpretation: judge protocol and cache identity, metric units/tolerances, component scores, or reset state. Preserve command/result context even when diagnostic logs are empty; keep credentials out of receipts.

Explain the smallest required repair, affected scope, review priorities and material uncertainty. After a versioned repair, check affected behavior and reconsider the current implementation beyond the previous issue list. A positive admission verdict needs the executed floor demonstrated on the frozen package, the applicable domain-track checks, and no unresolved material implementation defects. State the actual review boundary without claiming exhaustive correctness.

## 4. Critical Invariants & Pitfalls

- **Independent evidence**: Builder assertions and diagnostic mutations do not establish that the frozen deliverable passes.
- **Calibration isolation**: Solver policies, prompts and trajectories used in the discrimination pilot never enter builder-visible materials, and scored evaluation-split tasks are attempted by no calibration policy beforehand.
- **Stable scoring**: Apply the declared policy and current contract; surface incompatibilities for design revision.
- **Failure ownership**: Keep infrastructure faults, candidate failures and package defect diagnoses distinct.
- **Reproducible interpretation**: Bind results to relevant inputs and configuration. Deterministic outputs can be rescored; saved judge verdicts can replay aggregation under their original fingerprint. Fresh judging is a new model run, even at temperature zero.

## 5. Decision Heuristics & Trade-offs

| Evidence or uncertainty | Useful next investigation | Interpretation limit |
|---|---|---|
| Supplied controls pass but share assumptions | Independent derivation or valid alternative | Agreement among coupled controls is weak evidence |
| A wrong control earns its expected score | Inspect its execution and per-check result | A crash may hide an untested semantic defect |
| Shared component defect | Trace callers and reproduce on affected routes | One reproduction does not establish corpus-wide testing |
| Variable metrics or judgments | Apply the frozen repeatability protocol | Do not tune tolerances after observing candidates |
| Calibration cohort resolves uniformly (all pass or all fail) | Adjust task demands and resubmit the cohort | A non-informative pilot does not certify discrimination |
| Essential runtime validation unavailable | Preserve `not_run` and explain the missing evidence | Static checks cannot establish runtime behavior |
| Domain track thinner than its method requires | Extend investigations beyond the track and record the gap | Routing convenience does not certify coverage |

## 6. Self-Verification Checklist

- [ ] The implementation review addresses shared mechanisms and the stated measurement claim.
- [ ] Every package has the executed floor on evidence (reference through the production path, a failing plausible wrong control, protected assets inaccessible), plus the applicable domain-track checks.
- [ ] The suite review (discrimination pilot on the calibration split, diversity against declared strata) ran before scale-up, or scale-up is explicitly blocked.
- [ ] Controls exercised their intended behavior, with fault ownership and raw metrics preserved.
- [ ] Review coverage, material uncertainty and actionable Builder feedback are recorded outside the package.

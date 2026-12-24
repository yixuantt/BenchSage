---
name: browser-benchmark-verifier
description: Verify browser benchmark task packages using multi-gate execution, production browser replays, counterexamples, and state reset checks.
---

# Verify Browser Packages

The browser benchmark verifier executes independent, objective admission gate verification across all web task packages produced by the builder, ensuring task reproducibility, construct validity, and robust oracle behavior before benchmark release.

## 1. Scope & Contracts

### Input Context
- **Input Context**: Materialized web benchmark packages conforming to `contracts/task_package.md` (`task.toml`, `instruction.md`, `environment/`, `solution/`, `tests/`, `oracle.json`, `provenance.json`), `BUILD.md` reports, and declared gate rewards from the Builder.

### Output Artifacts
- **Output Artifacts**: Comprehensive verification report `VERIFY.md` documenting trial outcomes across all gates (Static, Build, Gold, Nop, Boundary, Reset, Visibility, Construct Validity), gate transition logs, and final package admission decisions (PASS / REJECT) across sub-skills ([verify-trace-grounding](sub-skills/verify-trace-grounding/SKILL.md), [verify-stateful-sites](sub-skills/verify-stateful-sites/SKILL.md), [verify-interactive-tasks](sub-skills/verify-interactive-tasks/SKILL.md), [verify-generated-artifacts](sub-skills/verify-generated-artifacts/SKILL.md), [verify-robustness](sub-skills/verify-robustness/SKILL.md), [verify-human-comparison](sub-skills/verify-human-comparison/SKILL.md)).

### Role Boundary
- **Role Boundary**: Verifies packages independently and renders objective admission verdicts.
  - *Mandatory Duties*: Execute independent multi-gate evaluation; test clean initial state and reference browser solution; run empty/no-op and boundary controls; verify atomic browser context and database resets; enforce construct validity gates.
  - *Strict Prohibitions*: Prohibited from authoring missing test files or fixing broken reference solutions (reserved for Builder). Prohibited from granting discretionary waivers for failing admission gates.

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Measure autonomous web agents across DOM tree parsing, multi-step goal decomposition, stateful form entry, cross-view navigation, and resilient recovery under dynamic client-side rendering — the capability admitted benchmark packages must genuinely exercise.

### Observable Evidence
- **Observable Evidence**: Differential gate evidence: (1) Static validation passes cleanly; (2) Web service boots and responds to health checks; (3) Clean initial state fails target postconditions; (4) Reference Playwright solution achieves reward 1.0; (5) Empty/no-op action sequence scores 0.0; (6) Boundary case scores within declared oracle range; (7) Database and browser sessions reset completely between trials.

### Construct Smells
- **Construct Smells**:
  - *Synthetic Mock Pages*: Packages structured around static single-page HTML files lacking dynamic scripts or multi-view navigation.
  - *Harness Error Masking*: Test runners that swallow nonzero exit codes or mask browser crashes as 0.0 candidate scores.
  - *Locator Leakage*: Leaking target element locators, answer masks, or gold action steps into agent observation channels.
  - *Incomplete Resets*: Residual cookies, session tokens, or unrolled database mutations persisting into subsequent trials.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Validate task package structure using `python3 contracts/validate_task_package.py <package>`.
- Boot the local container environment, waiting for application readiness endpoints before initiating browser processes.

### Step 2: Declared Interface & Package Surface Audit
- Inspect `instruction.md` against `task.toml` to ensure strict visibility boundary compliance: no hidden selectors, answer keys, or evaluator scripts exposed.
- Verify that agent observation filters sanitize private metadata while preserving necessary visual and DOM cues.

### Step 3: Oracle & Boundary Controls Audit
- Run the Gold Gate: verify initial state fails goal assertions, replay reference solution through the public browser adapter, trigger reload, and verify state assertions pass scoring 1.0.
- Run the Nop Gate: supply an empty action sequence and verify it scores 0.0 reward without harness crashes.
- Run the Boundary Gate: execute declared boundary actions (e.g., partial form completion or distractor button clicks) and verify the oracle rejects them with declared reward.

### Step 4: Package Validation & Downstream Handoff
- Run the Reset Gate: verify browser context, storage, cookies, and database state reset completely between consecutive trials.
- Run the Construct Validity Gate: scan the package against Section 2 smells (synthetic mock pages, unrendered substring graders, trivial single-click shortcuts) and confirm the task genuinely requires multi-step browser interaction via the public interface.
- Document all gate transition logs and admission decisions in `VERIFY.md` and render the final admission verdict.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Live Replay Verification)*: Replaying the reference solution must execute actual browser events through the production adapter; verifying static database rows without driving the browser fails admission.
- *Invariant 2 (Reload-After-Write Inspection)*: State verifiers must reload the page or query backend databases directly to confirm persistent mutations rather than transient client state.
- *Invariant 3 (Complete Ephemeral Reset)*: Browser cookies, local storage, indexedDB, background processes, and database rows must reset atomically between trials.
- *Invariant 4 (Harness Error Distinction)*: Browser launch timeouts, unhandled driver exceptions, and crashes must be classified as `harness_error`, never as 0.0 agent failures.

## 5. Decision Heuristics & Trade-offs

| Verification Focus | Procedure & Mechanics | Key Strengths | Limitations & Risks | Recommended Context |
|:---|:---|:---|:---|:---|
| **Database & State Persistence** | Query backend database after browser reload | Robust against superficial DOM hacks; measures authentic business outcome | Requires direct DB connection and schema awareness | E-commerce checkout, CMS edits, user account configuration |
| **DOM Element & Trajectory Match** | Match action selectors against ground-truth target nodes | Fast evaluation; fine-grained diagnostic feedback per step | Sensitive to selector variations and valid alternative controls | Action prediction, web navigation, candidate element selection |
| **Visual & Screenshot Verification** | Compare rendered page snapshots via perceptual hash / SSIM | Evaluates rendered visual correctness and layout fidelity | Can be sensitive to anti-aliasing and font rendering variance | Canvas applications, web generation, responsive design tasks |

## 6. Self-Verification Checklist

- [ ] Static validation passes via `validate_task_package.py` with zero errors.
- [ ] Clean initial state fails goal assertions and reference solution scores 1.0.
- [ ] Empty or no-op action sequence scores 0.0 without harness errors.
- [ ] Boundary action sequence is rejected with score matching `oracle.json`.
- [ ] Browser context, local storage, and database state reset completely between trials.

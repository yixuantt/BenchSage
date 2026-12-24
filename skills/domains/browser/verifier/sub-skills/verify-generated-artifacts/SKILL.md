---
name: browser-verify-generated-artifacts
description: Verify build, functional behavior, and visual appearance evidence in generated web artifact benchmark packages using multi-gate controls.
---

# Verify Independent Build, Behavior, and Appearance Evidence

The generated web artifact verifier executes independent admission verification across web synthesis benchmark packages, ensuring offline sandbox containment, rigorous functional interaction testing, and calibrated visual evaluation.

- **References**: [source-boundaries](../../../builder/references/source-boundaries.md), [source-provenance](../../../designer/references/source-provenance.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Materialized generated artifact packages, submission directories, functional Playwright test scripts, screenshot capture configs, and visual appearance rubrics.

### Output Artifacts
- **Output Artifacts**: Verification audit report `VERIFY.md` documenting gate admissions (Static, Build, Gold, Nop, Boundary, Reset, Visibility, Construct Validity), independent build/functional/visual metric logs, and final admission decisions.

### Role Boundary
- **Role Boundary**: Verifies generated web artifact packages independently and renders objective admission verdicts.
  - *Mandatory Duties*: Execute multi-tier verification; assert offline dependency constraints; verify service startup readiness; run functional interaction assertions; evaluate visual appearance against calibrated anchors; enforce server process teardown.
  - *Strict Prohibitions*: Prohibited from authoring missing functional tests or hand-editing broken artifact code (reserved for Builder). Prohibited from granting waivers for build failures.

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Measure full-stack code synthesis, functional event handling, and visual aesthetics — the capability admitted generated-artifact packages must genuinely exercise.

### Observable Evidence
- **Observable Evidence**: Differential gate evidence: (1) Submitted bundle builds and responds on HTTP port; (2) Gold reference artifact passes all functional assertions; (3) Inert button artifact passes build but fails functional assertions; (4) Rendered screenshots conform to visual rubric anchors; (5) All server processes terminate cleanly.

### Construct Smells
- **Construct Smells**:
  - *Inert Visual Lookalikes*: Accepting a screenshot-only static mock page with inert buttons as a functional pass.
  - *Unready Server Certification*: Conflating successful compilation with live server readiness when the HTTP port is not open.
  - *Remote Asset Leakage*: Permitting remote font or script downloads during offline evaluation.
  - *Process Leakage Flakiness*: Reusing dirty server processes or leaked port bindings across consecutive evaluations.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Validate task package structure and file boundaries using `python3 contracts/validate_task_package.py <package>`.
- Audit submission bundle for unauthorized network links, external CDN URLs, and filesystem escape vulnerabilities.

### Step 2: Declared Interface & Package Surface Audit
- Inspect agent prompt brief against hidden evaluation fixtures: verify that functional test selectors and reference screenshots remain private.
- Confirm that the agent interacts solely through the declared submission directory interface.

### Step 3: Oracle & Boundary Controls Audit
- Run the Gold Gate: build reference artifact, poll healthcheck endpoint until HTTP 200, execute Playwright functional suite (`GA-01`), and verify all five assertions pass scoring 5/5 (1.0).
- Run the Nop Gate: pass an empty submission directory; verify `build_ok=0` and functional score 0.0 without harness errors.
- Run the Boundary Gate: test an artifact with an inert Add button; verify `build_ok=1` and `server_ready=1`, but functional score is 2/5 (0.40) due to failed item row assertions.

### Step 4: Package Validation & Downstream Handoff
- Run the Reset Gate: stop server processes, confirm port is released, purge temporary workspaces, and verify consecutive runs start from identical base states.
- Compile gate transition records into `VERIFY.md` and render the final admission verdict.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Live Readiness Before Testing)*: Compile success alone does not constitute build pass; verify that the HTTP server responds with status 200 before launching test runners.
- *Invariant 2 (Strict Multi-Stage Metric Separation)*: Always report `build_ok`, `server_ready`, `functional_score`, and `appearance_score` as independent fields with distinct denominators.
- *Invariant 3 (Missing Prerequisite Assertion Failure)*: In functional interaction sequences, missing prerequisites must fail dependent assertions rather than skipping them.
- *Invariant 4 (Complete Ephemeral Process Teardown)*: Stop prior web servers, discard temporary work directories, and clear browser caches before evaluating subsequent artifacts.

## 5. Decision Heuristics & Trade-offs

| Verification Focus | Procedure & Verification Method | Key Strengths | Limitations & Risks | Recommended Context |
|:---|:---|:---|:---|:---|
| **Automated Playwright Assertion Suite (IFS)** | Headless browser executing scripted user actions against live DOM | Objective, fast, and binary; tests stateful event handling | Does not evaluate aesthetic design quality or layout balance | Functional UI components, calculators, forms, and shopping lists |
| **Anchored Visual Rubric Grader (VFS)** | Multi-criteria rubric evaluated against reference anchor screenshots | Measures typography, whitespace, and visual hierarchy | Sensitive to judge model drift and subtle font rendering differences | Visual landing page design and dashboard benchmarks |
| **Combined Functional and Visual Metric (IWR)** | Weighted score blending functional test pass rate and visual similarity | Balanced evaluation of both interactive utility and presentation | Score weighting requires domain-specific empirical calibration | End-to-end full-stack web application generation |

## 6. Self-Verification Checklist

- [ ] Static validation passes via `validate_task_package.py` with zero errors.
- [ ] Application builds and passes HTTP 200 healthcheck before functional testing.
- [ ] Gold reference artifact achieves 5/5 on automated Playwright functional tests.
- [ ] Negative boundary artifact with inert controls receives expected partial score (2/5).
- [ ] Server process and port bindings are completely destroyed after evaluation.

---
name: build-generated-web-artifact-benchmark
description: Sandbox submitted websites and apps, verify build readiness, execute functional tests, and apply appearance scoring.
---

# Build Generated Web Artifact Evaluation

The generated web artifact builder implements evaluation pipelines that sandbox agent-generated websites and applications, verify build and startup readiness, execute deterministic browser interaction tests, and capture rendered screenshots for appearance grading.

- **References**: [offline-grounding-runtime](../../references/offline-grounding-runtime.md), [source-boundaries](../../references/source-boundaries.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Designer handoff specifications (`GA-01`), submission directory contracts, functional test sequence scripts, visual appearance rubrics, and execution timeouts.

### Output Artifacts
- **Output Artifacts**: Sandboxed task packages, build and startup test runners, automated Playwright assertion suites, visual screenshot capturers, and builder report `BUILD.md`.

### Role Boundary
- **Role Boundary**: Manages sandboxed artifact execution, functional test harnesses, and visual scoring adapters.
  - *Mandatory Duties*: Execute submitted code in an isolated container sandbox with zero network egress; enforce build and start timeouts; capture deterministic screenshots at fixed viewports; report build status, functional score, and visual score independently; author negative controls.
  - *Strict Prohibitions*: Prohibited from issuing verification admission decisions (reserved for Verifier). Prohibited from running unvetted installation scripts with access to host environments. Prohibited from replacing failed builds with hand-fixed code.

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Measure agent-generated web artifacts on build execution, interactive DOM functionality, and aesthetic quality, as exercised by the built grading pipeline.

### Observable Evidence
- **Observable Evidence**: Clean container startup logs, HTTP port readiness responses, Playwright assertion logs, rendered viewport screenshots, and reward logs.

### Construct Smells
- **Construct Smells**:
  - *Premature Build Certification*: Declaring build success because compilation exited with 0, without verifying that the HTTP server actually serves requests.
  - *External Resource Leakage*: Allowing web artifacts to pull external CDN stylesheets, fonts, or scripts during offline evaluation.
  - *Metric Conflation*: Collapsing build failure and functional assertion defects into an undifferentiated 0.0 reward without reporting build rates.
  - *Server Process Leakage*: Failing to terminate previous server instances, causing port collision errors on subsequent evaluation runs.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Configure isolated container sandboxes with pre-installed Node.js, Python, and Chromium runtimes. Enforce `--network=none` and local asset bundling.
- Validate incoming submission bundles (`src/`, `index.html`, `start.sh`) for path traversal risks and disallowed file formats.

### Step 2: Observation & Interface Surface Mapping
- Execute `start.sh` under resource and timeout limits (e.g. 60 seconds). Poll local readiness endpoint until HTTP 200 is received.
- Record `build_ok=1` and `server_ready=1` upon successful startup; if the process fails or times out, record `build_ok=0` and terminate grading.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Execute automated Playwright functional tests: for `GA-01`, enter "tea", click Add, verify row count == 1, click Remove, verify row count == 0, submit empty, verify row count == 0. Score functional pass rate (e.g. 5/5 = 1.0).
- Author negative boundary case: artifact with inert Add button starts successfully (`build_ok=1`, `server_ready=1`), but fails dependent assertions, yielding functional score 2/5 (0.40).

### Step 4: Package Validation & Downstream Handoff
- Validate static task schemas using `python3 contracts/validate_task_package.py <package>`.
- Capture fixed-viewport screenshots (1280x800) and assemble builder report `BUILD.md` containing build logs, test traces, and handoff assets.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Network Egress Prohibition)*: Artifact evaluation must execute with `--network=none`; any reliance on external CDNs or remote dependencies is strictly prohibited.
- *Invariant 2 (Strict Multi-Stage Metric Reporting)*: Always report `build_ok`, `server_ready`, `functional_score`, and `appearance_score` as independent fields with distinct denominators.
- *Invariant 3 (Complete Process Teardown)*: Prior web server processes, background daemons, and open port bindings must terminate completely before evaluating the next artifact.
- *Invariant 4 (Fixed Rendering Environment)*: Viewport resolution (1280x800), device pixel ratio, and local font configurations must remain pinned to ensure reproducible screenshot comparisons.

## 5. Decision Heuristics & Trade-offs

| Evaluation Paradigm | Infrastructure & Harness | Key Strengths | Limitations & Risks | Recommended Context |
|:---|:---|:---|:---|:---|
| **Automated Playwright Assertion Suite (IFS)** | Headless browser executing scripted user actions against live DOM | Objective, fast, and binary; tests stateful event handling | Does not evaluate aesthetic design quality or layout balance | Functional UI components, calculators, forms, and shopping lists |
| **Anchored Visual Rubric Grader (VFS)** | Multi-criteria rubric evaluated against reference anchor screenshots | Measures typography, whitespace, and visual hierarchy | Sensitive to judge model drift and subtle font rendering differences | Visual landing page design and dashboard benchmarks |
| **Combined Functional and Visual Metric (IWR)** | Weighted score blending functional test pass rate and visual similarity | Balanced evaluation of both interactive utility and presentation | Score weighting requires domain-specific empirical calibration | End-to-end full-stack web application generation |

## 6. Self-Verification Checklist

- [ ] Artifact evaluation runs completely offline with network access disabled.
- [ ] Build readiness and server readiness are verified via HTTP health checks before testing.
- [ ] Automated Playwright tests exercise all declared functional requirements.
- [ ] Negative fixture with inert controls receives expected partial functional score.
- [ ] Container processes and port bindings are completely destroyed after evaluation.

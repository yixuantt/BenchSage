---
name: browser-benchmark-builder
description: Materialize browser-agent benchmark tasks into reproducible containerized environments, Playwright adapters, oracles, and task packages.
---

# Build Browser Benchmarks

The browser benchmark builder materializes accepted web design specifications into self-contained, reproducible task packages conforming to `contracts/task_package.md`. Builders instantiate realistic web runtime environments, implement browser automation adapters, construct robust state oracles, and package verification evidence.

- **References**: [offline-grounding-runtime](references/offline-grounding-runtime.md), [source-boundaries](references/source-boundaries.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Designer handoff specifications, target web application repositories or Docker images, database seed snapshots, DOM/action protocols, and resource budgets from the accepted plan.

### Output Artifacts
- **Output Artifacts**: Self-contained task packages structured according to `contracts/task_package.md` (`task.toml`, `instruction.md`, `environment/`, `solution/`, `tests/`, `oracle.json`, `provenance.json`), passing `python3 contracts/validate_task_package.py <package>`, and builder report `BUILD.md` across sub-skills ([build-trace-grounding](sub-skills/build-trace-grounding/SKILL.md), [build-stateful-sites](sub-skills/build-stateful-sites/SKILL.md), [build-interactive-tasks](sub-skills/build-interactive-tasks/SKILL.md), [build-generated-artifacts](sub-skills/build-generated-artifacts/SKILL.md), [build-robustness](sub-skills/build-robustness/SKILL.md), [build-human-comparison](sub-skills/build-human-comparison/SKILL.md)).

### Role Boundary
- **Role Boundary**: Implements web environments, execution adapters, and grading hooks.
  - *Mandatory Duties*: Instantiate reproducible local containers; implement standard browser execution adapters (Playwright/Puppeteer); author reference solutions operating strictly via public browser interfaces; construct boundary cases; ensure atomic environment resets.
  - *Strict Prohibitions*: Prohibited from issuing verification admission decisions (reserved for Verifier). Prohibited from modifying design scopes or macro quotas. Prohibited from leaking gold interaction sequences into agent-visible observation channels.

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Measure autonomous web agents on DOM tree parsing, multi-step goal decomposition, stateful form entry, cross-view navigation, and resilient recovery under dynamic client-side rendering, as exercised by the built task packages.

### Observable Evidence
- **Observable Evidence**: Deterministic Playwright execution traces, captured HTTP network exchanges, verified database state deltas after browser reloads, and reward outcomes written to `/logs/verifier/reward.txt`.

### Construct Smells
- **Construct Smells**:
  - *Synthetic Mock Pages*: Packaging flat in-memory HTML files without dynamic scripts, styling, or authentic DOM trees.
  - *Unrendered Substring Graders*: Asserting raw source text rather than rendered element state, computed styles, or database records.
  - *Backdoor Solution Shortcuts*: Authoring gold solutions that bypass the browser to directly modify backend databases or file stores.
  - *Unpinned Network Drift*: Relying on live remote web services during evaluation rather than frozen local container replicas.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Materialize target web application stacks using pinned Dockerfiles or pre-built images. Initialize clean database seeds, user credentials, and session fixtures.
- Configure local network bindings and verify that application readiness probes return HTTP 200 before launching browsers.

### Step 2: Observation & Interface Surface Mapping
- Author `instruction.md` detailing the user goal, starting URL, allowed actions, and submission contracts. Ensure no references to private test selectors or database schemas leak into instructions.
- Expose standardized browser interaction hooks via Playwright or Gymnasium-style APIs (`reset()`, `step()`). Configure observation serializers (cleaned DOM, accessibility tree, or screenshot).

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Implement `tests/test.sh` and evaluation scripts: execute browser actions, trigger page reload, query backend persistence layers, capture exit codes, and write the oracle-defined reward to `/logs/verifier/reward.txt` (gold `1.0`, nop `0.0`, and boundary rewards matching the numeric values declared in `oracle.json`).
- Author reference solution under `solution/` operating strictly through the declared browser interface.
- Author known-wrong boundary implementations under `boundary/` (e.g., partial form completion, missing final confirmation click) and declare expected rewards in `oracle.json`.

### Step 4: Package Validation & Downstream Handoff
- Validate static package structure using `python3 contracts/validate_task_package.py <package>`.
- Perform end-to-end trial runs confirming clean base failure, reference solution success, and boundary rejection. Compile `BUILD.md` and hand off to the Verifier.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Readiness Probe Gate)*: Web service containers must provide a deterministic health endpoint (`/healthz` or HTTP 200 on base URL); never start browser interactions before services are fully initialized.
- *Invariant 2 (Browser Session Isolation)*: Each execution trial must run in a clean browser context with isolated cookies, local storage, cache, and downloads directory.
- *Invariant 3 (Public Interface Parity)*: The reference solution must interact with the application strictly through the public browser action surface (clicks, typing, navigation) without evaluator shortcuts.
- *Invariant 4 (Atomic Database Reset)*: Multi-step write tasks must completely roll back or restore seed database snapshots between trials to prevent state accumulation.

## 5. Decision Heuristics & Trade-offs

| Implementation Paradigm | Architecture & Setup | Key Strengths | Limitations & Risks | Recommended Context |
|:---|:---|:---|:---|:---|
| **Local Containerized Web Service** | Multi-container stack (app + database) with Playwright headless harness | High fidelity; true client-server interaction and DB persistence | Slower boot times; requires strict container readiness polling | Stateful site intent completion and workflow automation tasks |
| **Immutable DOM Snapshot & Action Oracle** | Frozen HTML/MHTML bundle with accessibility tree and bounding boxes | Instant startup; 100% reproducible offline execution; zero service overhead | Cannot test dynamic multi-step state mutations or live page reactions | Offline action prediction, element grounding, and candidate ranking |
| **Lightweight Headless Interactive Sandbox** | Node.js / Express static-dynamic server serving procedural interactive widgets | Fast boot, small memory footprint, deterministic event loop | Lacks legacy CMS/E-commerce idiosyncrasies | Bounded component tasks, CAPTCHA solvers, and UI mini-games |

## 6. Self-Verification Checklist

- [ ] Web application boots cleanly and responds to readiness probes before browser launch.
- [ ] Task package passes `python3 contracts/validate_task_package.py <package>` with zero errors.
- [ ] Reference solution interacts exclusively via the public browser interface and scores 1.0.
- [ ] Boundary case executes a partial or out-of-order sequence and scores within `[0.0, 1.0)`.
- [ ] Browser context and database state reset completely between consecutive execution trials.

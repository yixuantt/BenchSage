---
name: build-stateful-browser-benchmark
description: Materialize stateful browser task handoffs into resettable site instances, agent adapters, protected state verifiers, and reproducible scores.
---

# Build Resettable Stateful Site Tasks

The stateful site task builder materializes accepted multi-step web designs into reproducible local containerized applications, implementing robust browser interaction adapters, deterministic database reset hooks, and verified postcondition evaluators.

- **References**: [offline-grounding-runtime](../../references/offline-grounding-runtime.md), [source-boundaries](../../references/source-boundaries.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Designer handoff specifications (`SS-01`), Docker compose recipes, database seed fixtures, site URL host template maps, and evaluation budgets.

### Output Artifacts
- **Output Artifacts**: Self-contained task packages, container orchestration configs, Playwright agent execution adapters, database reset scripts, and builder report `BUILD.md`.

### Role Boundary
- **Role Boundary**: Builds containerized web applications, interaction adapters, and state verifiers.
  - *Mandatory Duties*: Instantiate local containerized services; substitute `__SITE__` URL placeholders; enforce service healthcheck probes; author reference Playwright solutions; implement idempotent database reset hooks; author negative boundary cases.
  - *Strict Prohibitions*: Prohibited from issuing verification admission decisions (reserved for Verifier). Prohibited from modifying task intents or database schemas. Prohibited from running evaluations against public internet sites.

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Measure multi-step autonomous browsing, form submission, and verified persistent database mutations on realistic dynamic web applications.

### Observable Evidence
- **Observable Evidence**: Deterministic Playwright execution traces, captured HTTP network exchanges, verified database state deltas after browser reloads, and reward outcomes written to `/logs/verifier/reward.txt`.

### Construct Smells
- **Construct Smells**:
  - *Static Mock Pages*: Deploying flat static HTML mockups without backend databases, dynamic AJAX, or session authentication.
  - *Superficial URL Matching*: Grading success solely by browser URL navigation without inspecting persisted backend database state.
  - *State Contamination*: Failing to reset database seeds between consecutive trials, causing state mutations to accumulate.
  - *Masked Infrastructure Failures*: Reporting container startup failures or browser driver crashes as 0.0 agent failures rather than distinct harness errors.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Deploy pinned Docker Compose application stacks (e.g., WebArena shopping, forum, GitLab, classifieds). Substitute all `__SITE__` URL template tokens with local port mappings.
- Poll service readiness endpoints, verifying HTTP 200 before initiating browser processes.

### Step 2: Observation & Interface Surface Mapping
- Expose standardized Gymnasium or Playwright adapters: `reset(task) -> observation` and `step(action) -> (observation, reward, terminated, info)`.
- Configure observation streams: accessibility tree, sanitized DOM, or screenshots. Enforce turn budgets (e.g., 12 actions / 180 seconds).

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Implement postcondition verifier: reload page and execute protected SQL/API queries (e.g. for `SS-01`, verify `display_name == "Sam Rivera" AND city == "Boise" AND id == 7 AND role == "member"`).
- Author reference solution under `solution/` executing clean form updates. Author known-wrong boundary under `boundary/` (e.g., modifying `role` to admin) scoring 0.0.

### Step 4: Package Validation & Downstream Handoff
- Execute static package validation via `python3 contracts/validate_task_package.py <package>`.
- Run internal trial runs validating seed reset idempotence, base failure, gold success, and boundary rejection. Document in `BUILD.md` and hand off to the Verifier.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Deterministic Service Readiness)*: Containers must expose a readiness endpoint; polling must confirm HTTP 200 before initiating browser sessions.
- *Invariant 2 (Reload-After-Write Inspection)*: State verifiers must reload the page or query backend databases directly to confirm persistent mutations rather than transient client state.
- *Invariant 3 (Idempotent Database Reset)*: Every task execution must start by restoring the clean database seed snapshot (`seed-ss01.json`).
- *Invariant 4 (Complete Ephemeral Sandbox Cleanup)*: Browser contexts, cookies, and temporary downloads must terminate cleanly on teardown.

## 5. Decision Heuristics & Trade-offs

| Implementation Paradigm | Architecture & Infrastructure | Key Strengths | Limitations & Risks | Recommended Context |
|:---|:---|:---|:---|:---|
| **Docker Compose Multi-Tier Replica (WebArena)** | Multi-container LAMP/Node stack + MySQL database + Playwright | High fidelity; authentic multi-page session workflows | High resource footprint; requires DB seed reset scripts | Complex business workflows (shopping, code management, forums) |
| **Gymnasium Browser Adapter (BrowserGym/AgentLab)** | Standardized Gym wrapper around Playwright with step/reset hooks | Modular, reusable harness across multiple benchmark tasks | Requires careful synchronization with external container lifecycles | Cross-benchmark agent evaluation suites |
| **Simulated In-Memory Store (WebShop)** | Flask backend + BM25 search engine + static product catalog | Lightweight and fast; zero Docker overhead | Lacks full browser rendering and JavaScript execution | Search, filtering, and conversational shopping agents |

## 6. Self-Verification Checklist

- [ ] Target container stack boots completely offline and passes readiness probes.
- [ ] Database reset script restores seed data idempotently before every trial.
- [ ] Task package passes `validate_task_package.py` with zero errors.
- [ ] Reference Playwright solution solves the task through public browser actions.
- [ ] Boundary case altering protected fields fails postcondition checks with 0.0 reward.

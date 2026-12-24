---
name: build-bounded-interactive-benchmark
description: Build bounded component, game, visual puzzle, and CAPTCHA browser tasks with tool adapters and scoring.
---

# Build Bounded Interactive Tasks

The bounded interactive task builder materializes short, highly focused browser challenges evaluating visual grounding, coordinate precision, sequential target hitting, and puzzle solving within strict turn budgets.

- **References**: [offline-grounding-runtime](../../references/offline-grounding-runtime.md), [source-boundaries](../../references/source-boundaries.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Designer handoff specifications (`BI-01`), canvas natural/display dimensions, target hit masks, tool schemas, and action limits.

### Output Artifacts
- **Output Artifacts**: Self-contained interactive task packages ([bi01_task.json](../../assets/bi01_task.json), [bi01_actions.json](../../assets/bi01_actions.json), [bi01_answer.json](../../assets/bi01_answer.json)), Playwright canvas adapters, offline coordinate scoring scripts ([interactive_score.py](../../scripts/interactive_score.py)), and builder report `BUILD.md`.

### Role Boundary
- **Role Boundary**: Implements canvas environments, coordinate transforms, and hit-testing oracles.
  - *Mandatory Duties*: Instantiate local canvas and component runtimes; implement exact display-to-natural coordinate scalers; enforce strict Euclidean hit radii; verify sequential ordering; author negative boundary cases.
  - *Strict Prohibitions*: Prohibited from issuing verification admission decisions (reserved for Verifier). Prohibited from calling third-party live CAPTCHA servers. Prohibited from granting discretionary hit tolerance leniency.

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate agent visual grounding, spatial coordinate precision, sequential execution, and budget compliance on bounded interactive UI surfaces.

### Observable Evidence
- **Observable Evidence**: Deterministic coordinate click events landing within target masks, valid ordering of sequential submissions, and reward files written to `/logs/verifier/reward.txt`.

### Construct Smells
- **Construct Smells**:
  - *Live Third-Party Challenges*: Querying external live CAPTCHA servers subject to rate limits, CAPTCHA farm detection, and network drift.
  - *Unscaled Viewport Evaluators*: Comparing raw browser viewport coordinates directly to unscaled asset masks without applying dimension normalization.
  - *Permissive Sequence Bypasses*: Crediting out-of-order clicks when the task specification explicitly requires sequential target hitting.
  - *Budget Leakage*: Allowing unlimited action attempts, infinite retries, or unmetered invalid tool calls.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Package local visual assets, canvas configurations, and target coordinate dictionaries (e.g., natural 640x360 rendered at 1280x720 in `BI-01`).
- Verify asset paths remain strictly within the task directory and that images load reliably before starting interaction timers.

### Step 2: Observation & Interface Surface Mapping
- Expose standardized browser canvas interface: provide screenshot observation and coordinate click tools (`click(x, y)`, `submit`).
- Convert viewport coordinates to natural coordinates: `x_nat = x_view * 640 / 1280` and `y_nat = y_view * 360 / 720`.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Implement offline scoring via `interactive_score.py`: calculate Euclidean distance from click to target center, enforcing radius threshold (e.g. 24px) and sequence order.
- Author reference solution executing star `(200, 160)` then moon `(1000, 560)` then `submit` (reward 1.0).
- Author negative boundary executing moon first, then star (reward 0.0 due to order violation).

### Step 4: Package Validation & Downstream Handoff
- Validate static task schemas using `python3 contracts/validate_task_package.py <package>`.
- Run coordinate transform unit tests and order violation boundary fixtures. Document in `BUILD.md` and hand off to the Verifier.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Single-Point Coordinate Normalization)*: Always apply coordinate scaling exactly once at the entry adapter: `x_nat = x_view * natural_w / display_w`.
- *Invariant 2 (Strict Order Enforcement)*: When a target sequence is specified, require targets to be hit in exact sequence; reversed or shuffled clicks must score 0.0.
- *Invariant 3 (Self-Contained Offline Runtimes)*: All puzzle, game, and verification challenges must execute completely offline on local container servers.
- *Invariant 4 (Budget Enforcement on All Action Types)*: Non-click actions, malformed tools, and out-of-canvas clicks must consume turns from the total action budget.

## 5. Decision Heuristics & Trade-offs

| Implementation Paradigm | Architecture & Infrastructure | Key Strengths | Limitations & Risks | Recommended Context |
|:---|:---|:---|:---|:---|
| **Coordinate Canvas Grounding (MiniWoB++)** | Headless browser + canvas element + Python coordinate grader | Pure visual perception test; independent of DOM tree markup | Coordinate scaling sensitive to window resize and CSS styling | Visual puzzles, icons, and non-DOM interactive canvases |
| **Self-Hosted CAPTCHA Challenge (CaptchaArena)** | Static image challenge + local mask and ground-truth JSON | High reproducibility; fast offline scoring | Generator scripts often proprietary or static | Visual puzzle solvers and automated bot detection research |
| **Incidental Visual Memory (DMV-Bench)** | Cross-session browsing flow with cached product sequences | Tests visual working memory persistence across session resets | Multi-session orchestration increases test duration | Longitudinal browsing assistants and visual memory agents |

## 6. Self-Verification Checklist

- [ ] Target assets load completely offline from local package storage.
- [ ] Coordinate transform matches display-to-natural canvas aspect ratios.
- [ ] Scoring script (`interactive_score.py`) strictly enforces target sequence order.
- [ ] Reference solution executes through public browser tools and achieves score 1.0.
- [ ] Out-of-order boundary fixture is deterministically rejected with score 0.0.

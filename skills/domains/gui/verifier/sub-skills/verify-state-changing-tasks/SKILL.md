---
name: gui-verify-state-changing-tasks
description: Verify GUI state-changing tasks against independently read state, reset predicates and source-specific action interfaces.
---

# Verify State-Changing GUI Tasks

The state-changing GUI task verifier certifies interactive desktop and mobile benchmarks by validating sandbox reset determinism, out-of-band state inspection oracles, and independent task completion predicates.

## 1. Scope & Contracts

### Input Context
- **Input Context**: Builder task packages ([build-state-changing-tasks](../../../builder/sub-skills/build-state-changing-tasks/SKILL.md)), domain verifier entry ([domain entry](../../SKILL.md)), execution traces, environment reset logs, and application database/filesystem snapshots.

### Output Artifacts
- **Output Artifacts**: Verification admission verdicts (`PASS`/`FAIL`), predicate evaluation audits, reset determinism attestations, and compliance reports referencing the [state-check oracle](../../../../../verifier/references/oracles/state-check-oracle.md).

### Role Boundary
- **Role Boundary**: Validates environment isolation, reset fidelity, and oracle robustness for state-changing GUI tasks.
  - *Mandatory Duties*: Verify that application state is inspected out-of-band via persistent storage rather than client screenshots; confirm environment reset restores identical cryptographic state hashes; evaluate verifiers against positive reference runs, untouched initial states, and one-field near-miss mutations; audit negative variants.
  - *Strict Prohibitions*: Prohibited from relaxing predicate criteria to admit borderline agent trajectories. Prohibited from accepting agent self-reported completion (`DONE`) without persistent state verification. Prohibited from building runner scripts or modifying tasks (reserved for Builder).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Measure autonomous multi-step application control through public display and input interfaces — the capability admitted state-changing packages must genuinely exercise rather than satisfy via surface heuristics.

### Observable Evidence
- **Observable Evidence**: Independent database and filesystem query results, cryptographic state hash matches across sequential resets, verified failure on near-miss and untouched states, and complete action logs.

### Construct Smells
- **Construct Smells**:
  - *Readiness-As-Success Conflation*: Treating environment startup readiness or smoke test passes as task completion.
  - *Unverified Snapshot Rolled-Back Claim*: Claiming snapshot reset occurred when only superficial window closes were executed without clearing background databases.
  - *Trajectory Over-Fitting*: Mandating exact pixel coordinate paths instead of validating declarative postcondition system states.
  - *Oracle Leakage in Container*: Storing expected validation files in guest filesystems where candidate agents can discover them.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Ingest task packages, pinned container/VM images, initial state fixtures, and private evaluation schemas.
- Execute baseline environment startup: verify display manager resolution (1280x800), locale settings, and application dependencies.
- Confirm that evaluation scripts execute outside the guest sandbox with isolated communication channels.

### Step 2: Declared Interface & Package Surface Audit
- Inspect observation and action interfaces exposed to agents: confirm that only declared modalities (screenshot, accessibility tree) are accessible.
- Audit input logging to ensure shell access or bypass APIs are strictly disabled during interactive evaluation.

### Step 3: Oracle & Boundary Controls Audit
- Validate the evaluation oracle across deterministic test states:
  - Reference `OrchidHandoff-v0` case: Calendar contains event `{title: "Orchid review", date: "2026-04-14"}`.
  - Test 1 (Positive Gold): Replay valid trajectory writing `Review: 2026-04-14` into Notes. Verifier asserts exactly one note created matching target date -> verifies score is `1.0`.
  - Test 2 (Untouched State / Nop): Execute zero agent actions. Verifier evaluates Notes database -> asserts score is `0.0`.
  - Test 3 (One-Field Near Miss): Seed Notes with note body `Review: 2026-04-15`. Verifier evaluates state -> asserts score is `0.0`.
  - Test 4 (Unauthorized Extra Edit): Seed Notes with valid note plus an unrequested second note. Verifier asserts conjunction failure -> score is `0.0`.
  - Test 5 (Negative Infeasible Variant): Calendar contains no matching event. Agent outputs `FAIL` without creating notes. Verifier asserts score is `1.0`. Agent guessing a date scores `0.0`.

### Step 4: Package Validation & Downstream Handoff
- Execute cycle verification: `gold -> reset -> nop -> reset -> gold` to verify that environment reset is completely idempotent without state leaks.
- Compile comprehensive verification verdict and archive evaluation audit logs.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Independent State Querying)*: Task verification must read application databases, files, or backend APIs directly; never accept model self-assertions or screenshot heuristics alone.
- *Invariant 2 (Strict Reset Idempotence)*: Sequential environment resets must generate identical state digests; stale files or leftover database rows must fail verification.
- *Invariant 3 (Conjunction Invariant Enforcement)*: All required postconditions must hold simultaneously, and unintended side effects must trigger score invalidation.
- *Invariant 4 (Discriminative Near-Miss Sensitivity)*: Verifiers must produce score `0.0` on near-miss states (e.g. incorrect date string or unrequested file creation).

## 5. Decision Heuristics & Trade-offs

| Verification Mechanism | Data Inspection Target | Verification Precision | Performance Overhead | Best Applicable Scenario |
|:---|:---|:---|:---|:---|
| **Direct Database/File Inspection** | SQLite records, JSON files, document bytes | Exact deterministic state matching; zero perceptual noise | Minimal overhead; requires known data schema | Standard desktop and office productivity applications |
| **Out-of-Band IPC / D-Bus Query** | Application IPC bus (D-Bus, UNO, CDP) | Real-time object model inspection without file polling | Medium overhead; requires IPC proxy support | Complex desktop suites (LibreOffice, browser tabs) |
| **Calibrated Perceptual Verification** | Screenshot pixel diffs with tolerance masks | Catches visual layout changes and rendering defects | Susceptible to rendering engine font smoothing noise | Canvas drawing, graphic design, and UI styling tasks |

## 6. Self-Verification Checklist

- [ ] Oracle reads application state out-of-band via persistent storage rather than agent-visible windows.
- [ ] Verification suite runs gold -> reset -> nop sequence confirming idempotent state restoration.
- [ ] Near-miss state mutations (e.g. date off by one day) evaluate to score 0.0.
- [ ] Conjunction logic detects and penalizes extraneous side effects or additional modified files.
- [ ] Negative infeasible task variants require explicit `FAIL` signaling with zero state changes.

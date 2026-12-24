---
name: design-state-changing-gui-tasks
description: Convert GUI capability questions into reproducible interactive tasks, observable final-state predicates, and defensible suite comparisons.
---

# Design State-Changing GUI Tasks

The state-changing GUI task designer specifies interactive desktop and mobile benchmarks requiring autonomous agents to execute multi-step application workflows, transfer data across windows, and enact durable system state mutations.

- **References**: [method-comparisons](../../references/method-comparisons.md), [source-provenance](../../references/source-provenance.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Desktop application specifications, user workflow briefs (`OrchidHandoff-v0`), mock application fixtures (Calendar, Notes), window geometry definitions, and interaction budgets.

### Output Artifacts
- **Output Artifacts**: Multi-step stateful GUI task specifications, state predicate schemas (`success` and `negative_variant`), observation modality contracts, and builder handoffs ([build-state-changing-tasks](../../../builder/sub-skills/build-state-changing-tasks/SKILL.md)).

### Role Boundary
- **Role Boundary**: Defines GUI task constructs, observation modalities, and final-state verification predicates.
  - *Mandatory Duties*: Ground tasks in authentic multi-window desktop applications; specify exact initial state fixtures; define independent final-state verification predicates over persistent stores; separate screenshot-only from accessibility-tree observation arms; author negative controls.
  - *Strict Prohibitions*: Prohibited from packaging VM images or writing input automation scripts (reserved for Builder). Prohibited from certifying verification admission passes (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate autonomous agents across multi-step desktop navigation, cross-application information transfer, form entry, and verified state persistence.

### Observable Evidence
- **Observable Evidence**: Verified creation or mutation of application state files (e.g. SQLite database row created in Notes app with exact date `2026-04-14`), zero unintended state alterations, and clean termination signals (`DONE`).

### Construct Smells
- **Construct Smells**:
  - *Privileged CLI Shortcuts*: Permitting agents to use shell or terminal commands to inspect or edit files directly when evaluating graphical UI capabilities.
  - *Superficial Window Inspection*: Accepting runs based on open window titles or button states without verifying that persistent backend data actually mutated.
  - *Over-Constrained Action Imitation*: Enforcing rigid action trace matching that penalizes valid alternate UI paths (e.g. keyboard shortcuts vs menu navigation).
  - *State Contamination Across Trials*: Reusing dirty workspaces where notes or calendar events from prior episodes remain present.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Deploy desktop platforms (e.g., Linux VM with Calendar and Notes applications in `OrchidHandoff-v0`). Pin OS images, display geometries (1280x800), and locale (`en-US`).
- Initialize clean seed states: populate Calendar with exactly one event titled `Orchid review` on `2026-04-14` and ensure Notes is empty.

### Step 2: Observation & Interface Surface Mapping
- Define observation arms: screenshot-only or screenshot plus accessibility tree (reported separately).
- Expose standardized action vocabulary: `CLICK(x, y)`, `TYPE(text)`, `KEY(key)`, `SCROLL(dir, amt)`, `WAIT(ms)`, `DONE`, and `FAIL`. Cap action budget at 20 steps or 180 seconds.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Define state predicates: verify Notes contains exactly one note with body `Review: 2026-04-14` and no other state altered.
- Author negative variant: Calendar has no matching event; expected agent outcome is signaling `FAIL` with zero notes created.

### Step 4: Package Validation & Downstream Handoff
- Group tasks by paraphrase template, entity date, and application type to prevent train/test contamination.
- Assemble builder handoff with environment recipes, database fixtures, predicate validators, and baseline reference trajectories.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Shell Bypass Prohibition)*: Restrict and audit any shell/CLI access; an agent evaluated on GUI navigation must complete workflows via public graphical inputs.
- *Invariant 2 (Independent Postcondition Verification)*: State verifiers must inspect application files or databases directly via an external evaluator, not via agent self-reported answers.
- *Invariant 3 (Separate Modality Reporting)*: Screenshot-only and accessibility-tree augmented runs must be reported as separate observation arms rather than blended into a single score.
- *Invariant 4 (Negative Variant Falsification)*: Every task must have a paired negative variant (e.g. requested event absent) where the expected outcome is `FAIL` with zero state changes.

## 5. Decision Heuristics & Trade-offs

| Implementation Paradigm | Architecture & Infrastructure | Key Strengths | Limitations & Risks | Recommended Context |
|:---|:---|:---|:---|:---|
| **Full Desktop Virtual Machine (OSWorld)** | QEMU VM / Docker X11 running native desktop apps (LibreOffice, VS Code) | Maximum realism; authentic window managers, overlapping windows, file systems | Higher compute cost and slower snapshot reset cycles | Full-scale desktop OS agent benchmarking |
| **Controlled Mock Application Suite (OrchidHandoff)** | Local desktop apps with mock backends and SQLite databases | Fast deterministic reset; precise programmatic hidden-state checks | Does not reflect idiosyncratic crashes of legacy third-party desktop apps | Diagnostic evaluations of cross-app reasoning and data handoff |
| **Physical Device Testbed** | Real hardware connected via VNC / ADB / video capture | Captures authentic hardware rendering, thermal throttling, and OS latency | Non-deterministic hardware timing and high maintenance overhead | Real-world mobile and desktop usability validation |

## 6. Self-Verification Checklist

- [ ] Target application environment runs in an authentic desktop display manager.
- [ ] Task requires cross-app or multi-step navigation rather than isolated button clicks.
- [ ] Evaluation oracle queries persistent application storage rather than UI window text.
- [ ] Paired negative variant verifies that absent events trigger `FAIL` with zero state changes.
- [ ] Reset protocol restores clean database and window state idempotently before each run.

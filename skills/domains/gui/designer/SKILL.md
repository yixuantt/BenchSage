---
name: gui-benchmark-designer
description: Design GUI-agent benchmarks across native desktop, OS workflows, offline trajectories, task synthesis, and controlled interventions.
---

# Design GUI Benchmarks

The GUI benchmark designer translates interface capability research questions into rigorous, reproducible desktop, mobile, and web OS task specifications. Ground all designs in authentic operating system complexity with multi-window hierarchies, nested menus, dynamic dialogs, and verified postconditions.

- **References**: [method-comparisons](references/method-comparisons.md), [source-provenance](references/source-provenance.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Desktop and mobile capability questions, target operating systems (Linux, Windows, macOS, Android), desktop application suites (LibreOffice, VS Code, GIMP, system file managers), accessibility tree schemas, interaction budgets, and macro quotas from `contracts/plan.schema.json`.

### Output Artifacts
- **Output Artifacts**: Formal GUI task specifications across sub-skills ([state-changing-tasks](sub-skills/state-changing-tasks/SKILL.md), [offline-trajectories](sub-skills/offline-trajectories/SKILL.md), [task-synthesis](sub-skills/task-synthesis/SKILL.md), [controlled-interventions](sub-skills/controlled-interventions/SKILL.md)), coordinate transformation contracts, final-state predicates, baseline controls, and builder handoffs.

### Role Boundary
- **Role Boundary**: Defines GUI evaluation constructs, interaction modalities, and postcondition contracts.
  - *Mandatory Duties*: Ground tasks in authentic multi-window desktop applications and native OS environments; specify exact display resolutions and coordinate normalization; define independent postcondition verifiers; separate public observations from private evaluation keys.
  - *Strict Prohibitions*: Prohibited from packaging X11/VNC containers or authoring AT-SPI accessibility hooks (reserved for Builder). Prohibited from running verification admission gates or granting discretionary waivers (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate autonomous GUI agents across desktop visual perception, multi-window navigation, menu and dialog interaction, keyboard and mouse coordinate manipulation, and persistent system state mutations.

### Observable Evidence
- **Observable Evidence**: Verified filesystem modifications, application configuration changes, database state deltas, and deterministic coordinate action execution logs matching target bounding geometries.

### Construct Smells
- **Construct Smells**:
  - *Single-Button Mock Dialogs*: Authoring flat dummy modal windows or single-button mockups lacking authentic desktop hierarchy.
  - *CLI/API Shortcut Cheating*: Exposing shell or API backdoors that allow agents to bypass GUI interaction when measuring desktop visual capabilities.
  - *Synthetic Unrendered Coordinates*: Authoring abstract coordinate lists without rendering actual applications in a live display server.
  - *Timing Race Traps*: Relying on arbitrary wall-clock sleeps (`sleep(5)`) rather than polling for window and widget readiness.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Select authentic desktop platforms and applications (e.g. OSWorld, WindowsAgentArena, LibreOffice, GIMP, VS Code). Pin OS container images, application versions, and display resolutions (e.g. 1280x800).
- Define clean environment baselines: clean user home directory, default window geometries, and initial file fixtures.

### Step 2: Observation & Interface Surface Mapping
- Define observation modalities: raw screenshots, parsed accessibility trees (roles, names, bounding boxes), or synchronized multimodal streams.
- Define normalized action space: mouse clicks, double clicks, drags, typing, keyboard hotkeys, scrolling, and termination signals (`DONE`, `FAIL`).

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Author state-check oracles: read resulting files, SQLite databases, or configuration files through an independent evaluator outside the agent sandbox.
- Author negative controls: verify that unmodified initial states fail goal checks, and that action sequences hitting outside target widget bounds receive 0.0 reward.

### Step 4: Package Validation & Downstream Handoff
- Partition evaluation splits by application family, workflow template, and difficulty tier to prevent memorization of static screen layouts.
- Assemble builder handoff package containing environment configurations, coordinate mappings, state predicates, and reference trajectories.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Authentic Window Manager Hierarchy)*: Target applications must run within a real window manager (e.g. X11/Mutter/Xfce) supporting focus events, modal dialogs, and overlapping windows; headless dummy dialogs fail construct validity.
- *Invariant 2 (Independent Postcondition Verification)*: State verifiers must inspect the OS filesystem, SQLite stores, or application configuration files directly rather than relying on agent self-reports or window titles.
- *Invariant 3 (Coordinate Normalization Determinism)*: Display viewports (e.g. 1280x800) and mouse click coordinates must follow strictly defined normalization formulas (`x_norm = x / W`, `y_norm = y / H`).
- *Invariant 4 (Complete Display & Process Cleanup)*: Virtual displays (Xvfb/VNC), desktop processes, and temporary profile directories must terminate cleanly on teardown.

## 5. Decision Heuristics & Trade-offs

| GUI Evaluation Paradigm | Architecture & Infrastructure | Key Strengths | Limitations & Risks | Recommended Context |
|:---|:---|:---|:---|:---|
| **Full Virtual Desktop (OSWorld)** | QEMU VM / Docker X11 with full desktop manager and native apps | Maximum realism; authentic window overlap, file managers, native dialogs | Heavy memory footprint; slower VM boot and snapshot restoration | End-to-end desktop automation and complex multi-app workflows |
| **OS Accessibility Tree Interception** | AT-SPI (Linux) / UIAutomation (Windows) structured node tree | Rich semantic structure; robust to minor visual skinning changes | Does not measure visual spatial reasoning; some apps lack a11y trees | Structured productivity tasks and accessible workflow automation |
| **Hybrid Visual-Accessibility Action Loop** | Synchronized screenshot capture + accessibility tree fusion | Comprehensive; evaluates visual grounding with structural fallback | Synchronization latency; high multimodal token context | Advanced multimodal foundation models and computer-use agents |

## 6. Self-Verification Checklist

- [ ] Target desktop application executes within an authentic window manager environment.
- [ ] Task requires multi-window navigation or state changes rather than isolated mock clicks.
- [ ] Evaluation oracle queries independent filesystem or database states rather than UI text.
- [ ] Display resolution and coordinate normalization functions are explicitly declared.
- [ ] No-op and empty action sequences deterministically score 0.0 reward.

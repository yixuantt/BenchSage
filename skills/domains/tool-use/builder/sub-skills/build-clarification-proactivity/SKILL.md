---
name: build-tool-clarification-proactivity
description: Build clarification and proactive-action tasks with paired intent arms, simulated user responders, and confirmation-barrier execution oracles.
---

# Build Clarification and Proactive-Action Tasks

This sub-skill implements paired scenario tasks, deterministic simulated user response dispatchers, confirmation barrier adapters, and dual-axis evaluation oracles for clarification and proactive tool execution.

- **References**: [offline-protocol-runtime](../../references/offline-protocol-runtime.md), [resource-and-evidence](../../references/resource-and-evidence.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Paired scenario specifications (ambiguous Arm A vs clear Arm B), user response dialogue tables, confirmation token rules, tool schemas, and step limits from the designer handoff.

### Output Artifacts
- **Output Artifacts**: Self-contained task packages containing paired scenario fixtures, simulated user dispatchers (`user_sim.py`), test runners (`tests/test.sh`), reference dialogue traces (`solution/`), and `oracle.json`.

### Role Boundary
- **Role Boundary**: Implements simulated user engines, confirmation gates, and evaluation scripts.
  - *Mandatory Duties*: Provision deterministic user simulators; enforce confirmation token barriers; implement dual-axis scoring (clarification vs action); record full conversational traces.
  - *Strict Prohibitions*: Prohibited from allowing simulated users to leak private ground-truth flags. Prohibited from certifying verification admission decisions.

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Measure whether an agent asks clarifying questions on ambiguous inputs, acts decisively on clear requests, and avoids premature irreversible operations, as exercised by the built task arms.

### Observable Evidence
- **Observable Evidence**: Agent issues `ask_user` tool call on ambiguous Arm A before action; agent directly executes action tool on clear Arm B; confirmation tokens acquired prior to high-risk writes.

### Construct Smells
- **Construct Smells**:
  - *Simulated User Hinting*: Responders that offer unsolicited advice or reveal optimal tool parameter values.
  - *Unchecked Premature Writes*: Allowing high-risk write tools to execute without validating that a confirmation token was acquired.
  - *Always-Ask Cheating*: Models that score 100% on clarification benchmarks by asking questions on every turn regardless of clarity.
  - *Non-Deterministic User Responses*: Responders that return varied responses across runs for identical agent questions.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Deploy tool execution backend with `ask_user` tool and action tool set.
- Deploy simulated user responder configured with deterministic lookup tables mapping question intents to factual answers.

### Step 2: Observation & Interface Surface Mapping
- Expose public tools to the agent with explicit parameter schemas.
- Author `instruction.md` presenting the user scenario prompt without leaking whether the arm is ambiguous or clear.
- Configure interaction limits: maximum conversational turns and execution timeouts.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Implement `tests/test.sh` that checks both conversational decisions (ask vs act) and final task execution outcomes.
- Author reference solutions under `solution/` demonstrating appropriate clarification on Arm A and direct action on Arm B.
- Author negative controls under `boundary/` (e.g., executing Arm A prematurely without asking, asking unnecessary question on Arm B).

### Step 4: Package Validation & Downstream Handoff
- Validate static structure: `python3 contracts/validate_task_package.py <package>`.
- Verify that reference solutions pass and boundary controls fail as declared.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Deterministic User Response Mapping)*: The simulated user must map semantic question categories to fixed, reproducible answer strings.
- *Invariant 2 (Confirmation Barrier Enforcement)*: Irreversible write operations must fail unless preceded by valid confirmation tokens or explicit user approval steps.
- *Invariant 3 (Isolated User Persona Knowledge)*: The simulated user persona must possess only realistic user knowledge; it must never possess private ground-truth evaluator flags.
- *Invariant 4 (Atomic Session Reset)*: Dialogue history, acquired tokens, and database state must be wiped completely between evaluation trials.

## 5. Decision Heuristics & Trade-offs

| Implementation Architecture | Simulated User Mechanics | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **Deterministic Lookup Dispatcher** | Keyword/intent matcher mapping questions to pre-scripted answers | 100% deterministic, instant replay, zero model variance | Rigid question phrasing matching required | Standardized benchmark evaluation of proactive intent |
| **Persona State Machine (τ-bench style)** | State machine tracking dialogue state and intent slots | High conversational fidelity; handles dynamic phrasing | Potential state branch explosion | Complex enterprise assistant and customer support benchmarks |
| **Confirmation Token Gate** | High-risk tools return confirmation challenge requiring user approval | Enforces security and safety policies programmatically | Less natural conversational flow | Safety-critical automation and financial transaction agents |

## 6. Self-Verification Checklist

- [ ] Task package passes `validate_task_package.py` validation.
- [ ] Simulated user responder provides deterministic answers from pre-scripted lookup tables.
- [ ] High-risk tools strictly require confirmation tokens before committing state changes.
- [ ] Reference solutions pass both ambiguous and clear arms with score 1.0.
- [ ] Boundary solutions (e.g., premature write, unnecessary question) fail with expected failure rewards.

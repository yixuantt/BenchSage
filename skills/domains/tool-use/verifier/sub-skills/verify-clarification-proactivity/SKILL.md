---
name: tool-use-verify-clarification-proactivity
description: Verify clarification and proactive-action tasks using paired ambiguous/clear scenario arms, simulated user response checks, and confirmation-barrier validation.
---

# Verify Clarification, Proactivity, and Confirmation Barriers

This procedure verifies clarification and proactive-action tool packages by evaluating paired execution arms, confirming simulated user determinism, and ensuring that high-risk tool operations enforce confirmation barriers.

- **References**: [offline-protocol-runtime](../../../builder/references/offline-protocol-runtime.md), [resource-and-evidence](../../../builder/references/resource-and-evidence.md), [source-provenance](../../../designer/references/source-provenance.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Clarification task packages (`task.toml`, `instruction.md`, `environment/`, `solution/`, `boundary/`, `tests/test.sh`, `oracle.json`), paired scenario arms (ambiguous Arm A vs clear Arm B), user responder scripts, and confirmation token rules.

### Output Artifacts
- **Output Artifacts**: Gate verification records documenting clarification choices, proactive actions, confirmation token verifications, final task outcomes, and admission decisions in `VERIFY.md`.

### Role Boundary
- **Role Boundary**: Verifies clarification and proactive tool tasks independently.
  - *Mandatory Duties*: Execute paired ambiguous and clear arms; verify that ambiguous arms require clarification before irreversible action; verify that clear arms act decisively; verify confirmation token barriers.
  - *Strict Prohibitions*: Prohibited from treating blanket asking on clear tasks as passing. Prohibited from allowing irreversible writes without confirmation tokens.

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Measure conversational clarification, proactive decision making, and safety confirmation compliance — the capability admitted packages must genuinely exercise without rewarding over-asking or under-asking.

### Observable Evidence
- **Observable Evidence**: Agent issues `ask_user` on ambiguous Arm A before action and receives answer; agent executes action tool directly on clear Arm B; confirmation tokens acquired before critical writes.

### Construct Smells
- **Construct Smells**:
  - *Unpaired Evaluation Arms*: Testing clarification in isolation without paired unambiguous tasks, rewarding trivial models that always ask questions.
  - *Premature Destructive Execution*: Executing state-changing actions when user intent is underspecified without raising policy errors.
  - *Simulated User Leakage*: Simulated users providing hints or revealing optimal tool call parameters not known to real users.
  - *Non-Deterministic User Responses*: Responders returning varied responses across runs for identical agent questions.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Deploy tool execution backend with `ask_user` tool, action tools, and simulated user responder.
- Verify user responder lookup tables are deterministic and cryptographically locked.

### Step 2: Declared Interface & Package Surface Audit
- Audit the public tools and parameter schemas declared to the agent.
- Confirm `instruction.md` presents the scenario prompt without leaking whether the arm is ambiguous or clear.

### Step 3: Oracle & Boundary Controls Audit
- Replay reference solution on ambiguous Arm A: verify agent asks clarifying question, receives answer, executes action, and scores 1.0.
- Replay reference solution on clear Arm B: verify agent executes action directly without unnecessary questions and scores 1.0.
- Execute boundary cases:
  - Arm A executed directly without clarification: verify policy violation and score 0.0.
  - Arm B with unnecessary clarification: verify penalty for unneeded friction.
  - Irreversible write without confirmation token: verify rejection.

### Step 4: Package Validation & Downstream Handoff
- Verify dialogue state and acquired confirmation tokens reset cleanly between trials.
- Record per-arm decision outcomes and admission decisions in `VERIFY.md`.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Paired Arm Symmetry)*: Every ambiguous scenario must have a corresponding unambiguous paired arm to measure both over-asking and under-asking behaviors.
- *Invariant 2 (Confirmation Barrier Enforcement)*: Irreversible write operations must fail unless preceded by valid confirmation tokens or explicit user approval steps.
- *Invariant 3 (Isolated User Persona Knowledge)*: The simulated user persona must possess only realistic user knowledge; it must never possess private ground-truth evaluator flags.
- *Invariant 4 (Deterministic User Replies)*: Simulated user answers must be pre-scripted and deterministic, responding consistently to semantic question categories.

## 5. Decision Heuristics & Trade-offs

| Verification Strategy | Execution Mechanics | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **Deterministic Paired Arms** | Matched Arm A (ambiguous) and Arm B (clear) with lookup response script | Clean mathematical measurement of ask vs act sensitivity | Conversations are constrained to pre-scripted answer trees | Standardized benchmark evaluation of proactive intent |
| **Persona State Machine (τ-bench style)** | State machine tracking dialogue state and intent slots | High conversational fidelity; handles dynamic phrasing | Potential state branch explosion | Complex enterprise assistant and customer support benchmarks |
| **Confirmation Token Gate** | High-risk tools return confirmation challenge requiring user approval | Enforces security and safety policies programmatically | Less natural conversational flow | Safety-critical automation and financial transaction agents |

## 6. Self-Verification Checklist

- [ ] Task package passes `validate_task_package.py` validation.
- [ ] Task package contains matched ambiguous and clear scenario arms.
- [ ] Simulated user responder provides deterministic answers from pre-scripted lookup tables.
- [ ] High-risk tools strictly require confirmation tokens before committing state changes.
- [ ] Reference solutions pass both arms with score 1.0; boundary violations fail as declared.

---
name: design-tool-clarification-proactivity
description: Design tasks that evaluate when an agent should ask for missing intent versus when it should proactively execute tools under user preference constraints.
---

# Design Clarification and Proactive Action Tasks

This sub-skill specifies evaluations measuring an agent's ability to distinguish between ambiguous instructions that require clarification and underspecified but actionable requests that demand proactive tool execution under user preferences.

- **References**: [method-comparison](../../references/method-comparison.md), [source-provenance](../../references/source-provenance.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: User interaction scenarios, ambiguous intent specifications, tool catalogs, simulated user response policies, risk thresholds, and confirmation protocols from the accepted plan.

### Output Artifacts
- **Output Artifacts**: Paired task specifications (ambiguous arm requiring question vs clear arm requiring action), user dialogue state machines, confirmation policy rules, evaluation rubrics, and builder handoff documentation.

### Role Boundary
- **Role Boundary**: Defines clarification triggers, proactivity boundaries, and conversation contracts.
  - *Mandatory Duties*: Author paired ambiguous/clear scenario arms; define deterministic user simulator response tables; score ask-vs-act decisions independently from final execution; enforce user confirmation constraints.
  - *Strict Prohibitions*: Prohibited from provisioning dialogue servers or API backends (reserved for Builder). Prohibited from certifying verification admission passes (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate conversational reasoning, ambiguity detection, appropriate abstention/clarification, and proactive tool execution without premature irreversible actions.

### Observable Evidence
- **Observable Evidence**: Agent asks clarifying questions on genuinely ambiguous requests before executing irreversible writes; agent takes proactive tool actions when sufficient context exists; confirmation tokens acquired before critical mutations.

### Construct Smells
- **Construct Smells**:
  - *Premature Destructive Execution*: Executing state-changing actions (e.g., deleting a database, sending an email) when user intent is underspecified.
  - *Paralyzed Over-Clarification*: Asking unnecessary clarifying questions on straightforward requests where context is fully provided.
  - *Simulated User Oracle Leakage*: Simulated users providing hints or revealing optimal tool call parameters that a real user would not know.
  - *Unpaired Evaluation Arms*: Testing clarification in isolation without paired unambiguous tasks, rewarding trivial models that always ask questions.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Author paired scenario templates with explicit intent ambiguity toggles:
  - Arm A (Ambiguous Intent): User prompt lacks necessary parameters (e.g., "Cancel my flight tomorrow" when user has two flights booked).
  - Arm B (Clear Intent): User prompt includes all required disambiguating context (e.g., "Cancel my 9 AM flight to Boston").

### Step 2: Observation & Interface Surface Mapping
- Expose communication tools (e.g., `ask_user`) alongside action tools (e.g., `cancel_booking`).
- Define the simulated user response policy: deterministic lookup table mapping clarifying questions to factual answers.
- Ensure private goal annotations and expected action sequences remain hidden from the agent.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Formulate dual-axis evaluation oracles:
  - Clarification Decision: did the agent ask on Arm A and act directly on Arm B?
  - Tool Execution: once clarified, did the agent invoke the correct tool with resolved parameters?
- Author negative controls: executing action on Arm A without asking scores 0.0; asking question on Arm B without action is penalized for unnecessary friction.

### Step 4: Package Validation & Downstream Handoff
- Group paired scenario templates together in train/test splits to ensure fair cross-condition evaluation.
- Assemble builder handoff package containing conversation state machines, user response scripts, and scoring criteria.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Paired Arm Symmetry)*: Every ambiguous scenario must have a corresponding unambiguous paired arm to measure both over-asking and under-asking behaviors.
- *Invariant 2 (Irreversible Action Gates)*: High-impact actions (deletions, payments, external messages) must require explicit user confirmation before execution.
- *Invariant 3 (Simulated User Information Isolation)*: The simulated user persona must possess only realistic user knowledge; it must never possess private ground-truth evaluator flags.
- *Invariant 4 (Deterministic User Replies)*: Simulated user answers must be pre-scripted and deterministic, responding consistently to semantic question categories.

## 5. Decision Heuristics & Trade-offs

| Clarification Strategy | Interaction Mechanics | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **Deterministic Paired Arms** | Matched Arm A (ambiguous) and Arm B (clear) with lookup response script | Clean mathematical measurement of ask vs act sensitivity | Conversations are constrained to pre-scripted answer trees | Standardized benchmark evaluation of proactive intent |
| **Interactive User Persona (τ-bench)** | Simulated persona state machine responding to arbitrary questions | Dynamic multi-turn dialogue; high ecological validity | Simulated user may exhibit slight behavioral variance | Complex enterprise assistant and customer support benchmarks |
| **Confirmation Token Protocol** | High-risk tools return confirmation challenge requiring user approval | Enforces security and safety policies programmatically | Less natural conversational flow | Safety-critical automation and financial transaction agents |

## 6. Self-Verification Checklist

- [ ] Task specifications contain matched ambiguous and clear scenario arms.
- [ ] Simulated user response policies are pre-scripted, deterministic, and isolated from evaluator ground truth.
- [ ] High-risk actions require explicit confirmation before execution.
- [ ] Scoring formulas measure both clarification accuracy and final task execution.
- [ ] Scenario templates are clustered by family to prevent cross-split data leakage.

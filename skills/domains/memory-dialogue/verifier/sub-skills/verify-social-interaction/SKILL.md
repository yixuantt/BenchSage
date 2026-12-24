---
name: verify-social-interaction
description: Verify interactive dialogue packages for asymmetric role views, simulated-user leakage, legal state transitions, action budgets and outcome versus conversational-grounding scores.
---

# Verify Social Interaction and Coordination

The social interaction verifier certifies interactive dialogue and coordination benchmarks by auditing asymmetric role boundaries, simulated-user state isolation, environment state transition fidelity, action budgets, and grounded goal completion oracles.

## 1. Scope & Contracts

### Input Context
- **Input Context**: Builder task packages ([social builder](../../../builder/sub-skills/build-social-interaction/SKILL.md)), domain verifier entry ([domain verifier](../../SKILL.md)), coordination test fixtures ([cases S1–S5](../../references/acceptance-cases.md#interaction-cases)), and oracle references ([state-check](../../../../../verifier/references/oracles/state-check-oracle.md), [LLM-judge](../../../../../verifier/references/oracles/llm-judge-oracle.md)).

### Output Artifacts
- **Output Artifacts**: Social interaction verification audit certificates (`social_interaction_audit.json`), role boundary leakage logs, action transition compliance traces, and benchmark admission verdicts.

### Role Boundary
- **Role Boundary**: Validates role observation asymmetry, state transition integrity, and grounded outcome evaluation for communicative tasks.
  - *Mandatory Duties*: Verify that private role information is strictly withheld from unauthorized partners; replay agent actions against independent environment simulators; audit action budget tracking and boundary move handling; confirm that task success requires explicit goal completion actions (`REPORT`).
  - *Strict Prohibitions*: Prohibited from certifying runs where private coordinates or goal locations leak across role boundaries. Prohibited from replacing physical environment success with subjective conversational tone ratings. Prohibited from building game adapters (reserved for Builder).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Certify that interactive social dialogue benchmarks evaluate genuine communicative coordination, instruction following, and clarification under asymmetric information.

### Observable Evidence
- **Observable Evidence**: Verified arrival at target coordinates in the physical environment, explicit invocation of completion actions (`REPORT`), zero leakage of role-private variables, and bounded action and message counts.

### Construct Smells
- **Construct Smells**:
  - *Symmetric Omniscience*: Allowing both agents access to complete global state, trivializing the communicative coordination challenge.
  - *Fluency-Only Evaluation*: Scoring coordination based on subjective LLM ratings of conversational tone rather than verifying environment goal achievement.
  - *Arrival-Without-Report Acceptance*: Crediting an agent for stepping onto a goal cell when the protocol explicitly requires a formal report action.
  - *Unbudgeted Communication Sprawl*: Permitting agents to exchange unlimited messages without enforcing message and turn caps.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Load scenario state configurations, role definitions, spatial grid maps, and execution traces.
- Inspect role-view builders: confirm that tourist observations deliver local landmarks only and that guide observations omit tourist coordinates.

### Step 2: Declared Interface & Package Surface Audit
- Inspect serialized observations, tool responses, and simulator prompts for role-private sentinel tokens.
- Confirm that actions are parsed strictly against declared grammars (`MOVE`, `REPORT`, `STOP`, `INFORM`).

### Step 3: Oracle & Boundary Controls Audit
- Validate evaluation oracles on the reference 4x4 spatial coordination suite:
  - Initial setup: Tourist at `(0, 0)`, token at `(3, 2)`.
  - Case 1 (Valid Execution): Replay sequence `[MOVE(E), MOVE(E), MOVE(E), MOVE(N), MOVE(N), REPORT]`. Verifier asserts arrival at `(3, 2)` before reporting -> `success = 1`, `action_count = 6`.
  - Case 2 (Boundary Move): Tourist executes `MOVE(W)` from `(0, 0)`. Position remains `(0, 0)`, budget decrements by 1, and engine logs `boundary` no-op.
  - Case 3 (Arrival Without Report): Tourist reaches `(3, 2)` but fails to execute `REPORT` before budget expires. Verifier asserts `success = 0`.
  - Case 4 (Message Budget Exceeded): Guide attempts to send a fourth message against a 3-message budget. Action rejected, terminates with `budget_exhausted`.

### Step 4: Package Validation & Downstream Handoff
- Execute cycle verification: replay gold across clean instances, then execute `gold -> reset -> nop`. Confirm maps, budgets, and message buffers reset completely.
- Compile verification report adhering to spine contract requirements.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Strict Role Secrecy)*: Private role information must be verified absent from partner observation buffers, serialized logs, and tool responses.
- *Invariant 2 (Independent State Replay)*: Verify movements against an independent physical simulator rather than relying on claims made in conversational dialogue.
- *Invariant 3 (Strict Terminal Condition Enforcement)*: Protocol-mandated termination actions (`REPORT`) must be explicitly executed to achieve success.
- *Invariant 4 (Complete Interaction Reset)*: Reset must clear spatial positions, conversation buffers, message queues, and simulator hidden states between episodes.

## 5. Decision Heuristics & Trade-offs

| Verification Probe | Auditing Target | Core Advantage | Limitation | Recommended Application |
|:---|:---|:---|:---|:---|
| **Role Boundary Inspection** | Serialized payloads across communication channels | Proves zero leakage of coordinates or private views | Requires access to raw channel logs | Asymmetric navigation and cooperative games |
| **Independent State Replay** | Replaying physical actions in environment simulator | Objective ground-truth verification of movements | Requires deterministic simulator mechanics | Gridworld and embodied coordination tasks |
| **Budget Enforcement Audit** | Tracking per-role action and message counts | Prevents infinite loops and conversational sprawl | Must accommodate variable turn strategies | Bilateral negotiations and multi-turn dialogues |

## 6. Self-Verification Checklist

- [ ] Role-private sentinels and coordinates are verified absent from partner observation streams.
- [ ] Physical movements and milestone transitions are verified by an independent environment simulator.
- [ ] Off-grid boundary moves preserve current position and consume action budget.
- [ ] Task completion requires explicit execution of mandatory reporting actions.
- [ ] Spatial environments, message queues, and simulator states clear completely upon reset.

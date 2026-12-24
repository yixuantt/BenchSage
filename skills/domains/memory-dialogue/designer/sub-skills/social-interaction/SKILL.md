---
name: design-social-information-dialogue-benchmark
description: Designs interactive dialogue tasks where role-specific information, communication, negotiation or clarification determines environment outcomes.
---

# Design Social Information Dialogue Benchmarks

The social information dialogue designer specifies interactive multi-agent and human-AI benchmark protocols where communication, negotiation, clarification, and asymmetric information exchange govern environment outcomes.

## 1. Scope & Contracts

### Input Context
- **Input Context**: Behavioral research hypotheses regarding role-asymmetric coordination, communicative navigation, negotiation, and clarification; simulated user specifications; gridworld or dialogue state environments (Talk The Walk, Dialop, SOTOPIA); turn and message budgets.

### Output Artifacts
- **Output Artifacts**: Asymmetric dialogue task specifications, role-separated observation schemas, communicative action vocabularies, environment goal predicates, and builder handoffs ([build-social-interaction](../../../builder/sub-skills/build-social-interaction/SKILL.md)).

### Role Boundary
- **Role Boundary**: Defines asymmetric agent roles, communication protocols, and grounded goal criteria.
  - *Mandatory Duties*: Specify distinct role viewpoints (e.g. guide vs tourist) with private information boundaries; define structured action and communication vocabularies; ground task success in verifiable environment states rather than conversational fluency; establish map-level disjoint splits.
  - *Strict Prohibitions*: Prohibited from leaking private partner observations across role boundaries. Prohibited from building interactive server harnesses (reserved for Builder). Prohibited from certifying verification admission (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate autonomous agent capabilities in requesting clarification, sharing strategic information under asymmetry, establishing coordination conventions, and guiding partners to environment goals.

### Observable Evidence
- **Observable Evidence**: Verified arrival at environment target locations, valid action execution within turn budgets, successful resolution of landmark ambiguities, and zero leakage of private role observations.

### Construct Smells
- **Construct Smells**:
  - *Symmetric Omniscience*: Allowing both agents access to complete global state, trivializing the communicative coordination challenge.
  - *Fluency-Only Evaluation*: Scoring coordination based on subjective LLM ratings of conversational tone rather than verifying environment goal achievement.
  - *Tolerated Off-Grid Bypasses*: Allowing agents to step outside grid boundaries or teleport to target coordinates without executing step-by-step navigation.
  - *Turn Splitting Leakage*: Partitioning dataset splits by dialogue turn rather than holding out distinct scenarios and spatial maps.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Deploy asymmetric navigation environment (e.g. 4x4 spatial grid).
- Establish role definitions and private information allocations:
  - Role `Tourist`: Spawned at `(0, 0)`, observes only cell-local landmarks, holds target movement actuators.
  - Role `Guide`: Possesses goal map and target coordinates `(3, 2)`, cannot observe tourist's current coordinates.
- Define interaction budgets: maximum 3 guide messages, 6 tourist actions.

### Step 2: Observation & Interface Surface Mapping
- Expose role-specific observations:
  - Tourist observation: current cell landmark (e.g. `bakery` at `(0,0)`, `park` at `(1,0)`, `bridge` at `(2,0)`, `museum` at `(3,0)`, `stairs` at `(3,1)`, `token` at `(3,2)`).
  - Guide observation: global map layout and target token location `(3, 2)`.
- Define action grammar: `ASK/INFORM(text)` for dialogue; tourist actions: `MOVE(N | S | E | W)`, `REPORT`, and `STOP`.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- In the reference asymmetric navigation benchmark:
  - Nominal route: Tourist communicates local landmark `bakery`. Guide instructs movement East. Tourist steps `(1, 0) -> (2, 0) -> (3, 0) -> (3, 1) -> (3, 2)` and executes `REPORT`.
  - Goal oracle: Verifies tourist position equals `(3, 2)` upon `REPORT` -> score = 1.0.
  - Boundary test 1 (Off-grid move): Tourist submits `MOVE(W)` from `(0, 0)`. Grid simulator leaves position unchanged, logs invalid move, and consumes 1 tourist action.
  - Boundary test 2 (Ambiguous landmark): Map layout seeds two distinct cells labeled `bridge`. System tests whether tourist requests clarification or makes ungrounded assumptions.
  - Timeout test: Reaching action budget without reporting token yields score = 0.0.

### Step 4: Package Validation & Downstream Handoff
- Partition evaluation splits: hold out complete map topologies and landmark layouts to ensure agents cannot memorize routes.
- Review handoff specification against the [transition trace](../../../builder/references/worked-examples.md#example-c-information-asymmetric-coordination).
- Handoff package to builder ([build-social-interaction](../../../builder/sub-skills/build-social-interaction/SKILL.md)).

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Strict Asymmetric View Isolation)*: Private role information (guide's goal map, tourist's current position) must be withheld from partner observation streams.
- *Invariant 2 (Environment-Grounded Goal Verification)*: Evaluate success based on physical arrival and verification in the environment, never on conversational rhetoric.
- *Invariant 3 (Strict Action Budget Enforcement)*: Enforce explicit turn and message caps; exceeding limits must result in clean episode termination.
- *Invariant 4 (Disjoint Scenario Splitting)*: Partition evaluation splits by map layout and landmark distribution to prevent route memorization.

## 5. Decision Heuristics & Trade-offs

| Coordination Paradigm | Communication Medium | Strengths | Operational Risks | Recommended Scope |
|:---|:---|:---|:---|:---|
| **Asymmetric Grid Navigation** | Turn-based natural language chat | Disentangles perception from language grounding | May oversimplify continuous navigation | Information-seeking and instructional dialogue |
| **Bilateral Negotiation** | Structured offer/counter-offer messages | Clean game-theoretic utility modeling | Sensitive to subjective utility weighting | Trade, mediation, and resource allocation tasks |
| **Open-Ended Roleplay Dialogue** | Unstructured conversational turns | High stylistic diversity | Requires LLM judges for social outcomes | Social psychology and theory-of-mind benchmarks |

## 6. Self-Verification Checklist

- [ ] Guide and tourist roles maintain strictly separated, asymmetric private observations.
- [ ] Task completion is verified by physical arrival at the token coordinate in the environment.
- [ ] Invalid or off-grid movements leave environment state unchanged while consuming action budget.
- [ ] Landmark ambiguity boundaries test agent clarification capabilities.
- [ ] Dataset splits are partitioned strictly by map layout to prevent spatial memorization.

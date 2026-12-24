---
name: build-social-information-dialogue-benchmark
description: Implements role-separated observations, turn protocols, state transitions, resets and outcome grading for interactive dialogue and coordination tasks.
---

# Build Social Information Interaction Tasks

The social information interaction builder implements interactive multi-agent dialogue environments, role-asymmetric observation adapters, turn coordination schedulers, and grounded environment state evaluators.

## 1. Scope & Contracts

### Input Context
- **Input Context**: Designer task specifications ([social-interaction design](../../../designer/sub-skills/social-interaction/SKILL.md)), spatial map configurations (Talk The Walk, Dialop), role definitions, turn and communication budgets, and repository patterns ([repository patterns](../../references/repository-patterns.md)).

### Output Artifacts
- **Output Artifacts**: Executable multi-agent interaction runners, role-separated observation dispatchers, episode trace logs (`dialogue_traces.jsonl`), environment goal evaluators, and builder handoffs ([verify-social-interaction](../../../verifier/sub-skills/verify-social-interaction/SKILL.md)).

### Role Boundary
- **Role Boundary**: Implements interactive dialogue runners and manages role-separated state transitions.
  - *Mandatory Duties*: Construct canonical scenario state representations with strict role-view builders; enforce turn ordering and message budgets; evaluate task success via objective environment states; record complete structured episode traces; ensure complete reset between episodes.
  - *Strict Prohibitions*: Prohibited from leaking private partner observations across role views. Prohibited from repairing invalid agent moves invisibly. Prohibited from certifying verification admission (reserved for Verifier).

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
- Deploy gridworld coordination simulator (e.g. 4x4 spatial grid).
- Initialize canonical evaluator-only state:
  ```json
  {
    "tourist": [0, 0],
    "token": [3, 2],
    "map": {"(0,0)": "bakery", "(1,0)": "park", "(2,0)": "bridge", "(3,0)": "museum", "(3,1)": "stairs", "(3,2)": "token"},
    "budgets": {"guide": 3, "tourist": 6},
    "done": false
  }
  ```

### Step 2: Observation & Interface Surface Mapping
- Expose role-separated observation views:
  - Tourist observation: `{position: [0, 0], landmark: "bakery", adjacent_labels: ["park"]}`.
  - Guide observation: `{token: [3, 2], map_summary: "4x4 grid layout"}`. Tourist position is strictly excluded.
- Enforce typed action parsing:
  - Guide action: `INFORM(text)`.
  - Tourist action: `MOVE(N | S | E | W)`, `REPORT`, `STOP`.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- In the reference asymmetric coordination benchmark:
  - Transition logic: Guide sends message -> tourist executes moves -> checks bounds -> updates state.
  - Case 1 (Valid Execution): Tourist steps `(1,0) -> (2,0) -> (3,0) -> (3,1) -> (3,2)` and emits `REPORT`. Verifier asserts arrival at token coordinate -> `success = 1`, `valid_actions = 6`.
  - Case 2 (Off-Grid Move): Tourist attempts `MOVE(W)` from `(0, 0)`. Position remains `(0, 0)`, budget decrements to 5, and engine logs `invalid_reason = "boundary"`.
  - Case 3 (Ambiguous Landmark): Two cells share label `bridge`. Verifier tests whether tourist requests clarification or proceeds under false assumptions.
  - Case 4 (Budget Exhaustion): Guide exceeds 3 messages or tourist exceeds 6 actions without reporting -> terminates with `budget_exhausted`, score = 0.

### Step 4: Package Validation & Downstream Handoff
- Execute offline unit fixtures verifying that role views do not leak hidden state variables, that invalid actions consume budget, and that map resets are idempotent.
- Export episode execution logs.
- Handoff package to verifier ([verify-social-interaction](../../../verifier/sub-skills/verify-social-interaction/SKILL.md)).

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Strict Asymmetric View Isolation)*: Role builders must filter observations at the environment boundary to prevent private state leakage.
- *Invariant 2 (Environment-Grounded Goal Verification)*: Evaluate success based on physical arrival and verification in the environment, never on conversational rhetoric.
- *Invariant 3 (Strict Action Budget Enforcement)*: Enforce explicit turn and message caps; exceeding limits must result in clean episode termination.
- *Invariant 4 (Complete Trace Preservation)*: All agent actions, communications, and invalid attempts must be serialized in episode logs.

## 5. Decision Heuristics & Trade-offs

| Coordination Protocol | Communication Medium | Strengths | Operational Risks | Recommended Scope |
|:---|:---|:---|:---|:---|
| **Asymmetric Grid Navigation** | Turn-based natural language chat | Disentangles perception from language grounding | May oversimplify continuous navigation | Information-seeking and instructional dialogue |
| **Bilateral Negotiation** | Structured offer/counter-offer messages | Clean game-theoretic utility modeling | Sensitive to subjective utility weighting | Trade, mediation, and resource allocation tasks |
| **Open-Ended Roleplay Dialogue** | Unstructured conversational turns | High stylistic diversity | Requires LLM judges for social outcomes | Social psychology and theory-of-mind benchmarks |

## 6. Self-Verification Checklist

- [ ] Role views maintain strictly separated, asymmetric private observations.
- [ ] Task completion is verified by physical arrival at the token coordinate in the environment.
- [ ] Invalid or off-grid movements leave environment state unchanged while consuming action budget.
- [ ] Landmark ambiguity boundaries test agent clarification capabilities.
- [ ] Memory stores and environment grids reset completely between distinct episodes.

---
name: design-structured-visual-environment-benchmark
description: Designs visual agents for stateful widgets, canvases, browsers, spreadsheets, and multi-app environments.
---

# Design Structured Visual Environment Benchmarks

The structured visual environment benchmark designer specifies interactive visual task suites where evaluated agents observe and manipulate persistent interface states across sequential actions in visual analytics dashboards, diagram canvases, spreadsheets, and multi-application workspaces.

## 1. Scope & Contracts

### Input Context
- **Input Context**: Behavioral research hypotheses regarding interactive visual perception, UI state manipulation, multi-step widget navigation, and visual data reasoning; reference guidelines from the [claim-to-method matrix](../../references/method-selection-and-claim-boundaries.md) and the [task-construction casebook](../../references/task-construction-casebook.md).

### Output Artifacts
- **Output Artifacts**: Structured visual environment specifications (`va-01`), legal action schemas, task prompts, reset/error policies, gold final states, execution trace formats, independent state verifiers, and builder handoffs ([build-structured-environment](../../../builder/sub-skills/build-structured-environment/SKILL.md)).

### Role Boundary
- **Role Boundary**: Defines visual environment snapshots, legal action schemas, and path-independent state oracles.
  - *Mandatory Duties*: Decouple target knowledge from path knowledge across distinct difficulty strata; formulate legal actions as typed operations with preconditions, parameters, and error effects; specify independent final-state verification predicates; enforce deterministic episode resets; establish objective numerical tolerances.
  - *Strict Prohibitions*: Prohibited from exposing hidden ground truth, unmasked database rows, or future state through accessibility trees. Prohibited from enforcing single-path trace identity when alternative valid routes reach the gold state. Prohibited from implementing runtime GUI harnesses (reserved for Builder). Prohibited from certifying verification admission (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate autonomous agent capabilities in observing and manipulating persistent visual interface states (filtering charts, selecting data points, zooming canvases) across sequential actions.

### Observable Evidence
- **Observable Evidence**: Correct final interface state predicates (selected elements, applied filters), accurate verbal answers, valid action execution traces, and clean episode resets.

### Construct Smells
- **Construct Smells**:
  - *Answer-State Conflation*: Scoring only the verbal response without verifying whether the agent manipulated the required visual widgets into the target state.
  - *Path-Rigidity Bias*: Requiring agents to follow a single reference trace, penalizing valid exploratory or harmless extra actions (e.g. zooming).
  - *Accessibility Leakage*: Leaking target answers or underlying data table values via unmasked accessibility attributes rather than visual perception.
  - *Non-Deterministic Drift*: Accumulating state across episodes due to incomplete environment reset or volatile third-party web selectors.

## 3. Operational Procedure

### Step 1: Define Target and Path Knowledge Strata
- Establish task difficulty strata by separating target knowledge from path knowledge:
  - Known target / known path: User specifies exact entity and exact sequence.
  - Known target / unknown path: User specifies target entity; agent explores widgets to locate it.
  - Unknown target / unknown path: Agent must perform exploratory visual analysis to discover the target.
- Fix a reproducible workspace snapshot and explicitly identify which visual fields are visible to the agent. Mask internal database columns, labels, and future rows in accessibility trees.

### Step 2: Specify Typed Legal Action Schemas and Preconditions
- Define legal operations as strictly typed schemas:
  - Example: `filter(field: str, operator: str, value: Any)`.
  - Declare explicit preconditions, state mutations, and error responses (e.g. invalid arguments rejected without partial state corruption).
- Define action limits and wall-clock execution deadlines per episode.
- Specify deterministic reset protocols that reload a versioned fixture rather than attempting to undo prior actions.

### Step 3: Establish Multi-Channel Outcome Scoring
- Structure evaluation across three decoupled channels:
  1. Primary Answer Score: Normalized string exact match or numerical tolerance check on the verbal output.
  2. Final State Predicates: Programmatic inspection of protected snapshot properties (e.g. selected entity, applied filter).
  3. Action Validity & Trace Alignment: Valid action execution rate and normalized Longest Common Subsequence (LCS) similarity against reference routes, permitting harmless exploratory actions.

### Step 4: Validate Worked Design Specification (va-01)
- Formulate the synthetic benchmark specification for visual analytics:
  ```yaml
  id: va-01
  dataset: synthetic monthly sales Jan-Dec = [10,9,11,10,12,11,12,10,11,6,8,9]
  workspace: linked bar chart + line chart; actions [filter, select, zoom, reset]
  query: "Find the month with the largest month-over-month sales drop and leave it selected."
  gold_answer: "October"
  gold_state: {selected_month: October, filter: {month: October}}
  action_limit: 12
  reset: reload same dataset and clear selections before every run
  primary: answer exact match after normalization
  secondary: state predicate satisfaction; valid actions; normalized LCS trace similarity
  controls: direct table calculation, random action agent, expert human
  termination: explicit final answer, 12 actions, or 5-minute timeout
  ```
- Operational verification: September-to-October sales drop is `6 - 11 = -5` (largest drop). A valid run executing `select_month("October")` achieves answer=1 and state=1. A run executing harmless `zoom(chart="bar", factor=1.1)` maintains state=1. A run providing verbal answer "October" while selecting "September" scores answer=1, state=0.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Independent State Predicates)*: Final state satisfaction must be verified through objective snapshot queries, never by assuming a specific sequence of actions was taken.
- *Invariant 2 (Decoupled Answer and Action Grading)*: Verbal answers and persistent widget states must be scored as independent metrics so lucky guesses do not mask interface manipulation failures.
- *Invariant 3 (Tolerance for Harmless Exploration)*: Exploratory steps (zooming, panning, inspection) must not cause task failure as long as the terminal state satisfies gold predicates.
- *Invariant 4 (Complete Fixture Reset)*: Reset must restore the environment from a pristine fixture image; never rely on reverse action replay to clear state.

## 5. Decision Heuristics & Trade-offs

| Environment Archetype | State Inspection Method | Action Space Abstraction | Evaluation Reliability | Recommended Scope |
|:---|:---|:---|:---|:---|
| **Synthetic Linked Widgets** | Direct DOM / canvas state snapshot | High-level typed API (`select`, `filter`) | High: 100% deterministic state and reset | Visual analytics dashboards, chart comprehension |
| **Virtual Desktop Canvas** | Pixel frame diff + OS accessibility tree | Low-level OS events (mouse, keyboard) | Moderate: window focus & render timing drift | Cross-application productivity suites, OS agents |
| **Sandboxed Web Workspace** | Pinned headless browser DOM + screenshot | Semantic element clicks & form inputs | High: reproducible if network & assets pinned | Online banking, e-commerce, web-based spreadsheets |
| **Diagram / Slide Editor** | Document AST / shape tree comparison | High-level tool calls (`add_shape`, `edit_text`) | High: precise programmatic predicate grading | Slide editing, flowchart design, vector graphics |

## 6. Self-Verification Checklist

- [ ] Task definition separates target knowledge from path knowledge across explicit strata.
- [ ] Legal actions have typed parameters, declared preconditions, and strict error handling.
- [ ] Evaluation evaluates verbal answers, final state predicates, and action traces independently.
- [ ] Harmless exploratory actions (zoom, inspect) do not invalidate a correct final state.
- [ ] Environment reset reloads a clean versioned fixture and clears all widget selections.

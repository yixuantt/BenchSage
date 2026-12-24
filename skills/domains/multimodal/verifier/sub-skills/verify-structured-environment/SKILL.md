---
name: verify-multimodal-structured-environment
description: Verify visual workspace tasks for path-independent state predicates, lawful transitions and state/answer separation.
---

# Verify Structured Visual Environments

The structured visual environment verifier audits interactive visual workspace benchmark packages to confirm path-independent state predicate verification, atomic action transitions, decoupled answer/state grading, and deterministic fixture reset.

## 1. Scope & Contracts

### Input Context
- **Input Context**: Builder task packages ([build-structured-environment](../../../builder/sub-skills/build-structured-environment/SKILL.md)), domain verifier specifications ([domain verifier](../../SKILL.md)), visual workspace snapshots (`va-01`), legal action schemas, gold final state predicates, and shared oracle references ([state-check](../../../../../verifier/references/oracles/state-check-oracle.md), [hybrid](../../../../../verifier/references/oracles/hybrid-oracle.md)).

### Output Artifacts
- **Output Artifacts**: Structured environment verification audit reports (`structured_environment_audit.json`), path independence test scorecards, state predicate verification logs, and compliance records adhering to the [task package contract](../../../../../contracts/task_package.md).

### Role Boundary
- **Role Boundary**: Validates interactive visual workspace runtimes, action execution boundaries, and final state verification predicates.
  - *Mandatory Duties*: Verify that environment state predicates are evaluated independently of trajectory path lengths; confirm that harmless exploratory actions (e.g. zooming) do not fail tasks that reach the gold state; verify decoupling of verbal answers from final interface state; assert that invalid actions cause zero state mutation; verify that reset restores identical initial snapshot hashes.
  - *Strict Prohibitions*: Prohibited from enforcing single-path trajectory rigidity. Prohibited from allowing correct verbal answers to mask wrong interface states. Prohibited from building visual workspace runtimes (reserved for Builder).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Certify that structured visual environment benchmarks evaluate genuine interactive interface manipulation and state reasoning rather than path memorization or verbal guessing.

### Observable Evidence
- **Observable Evidence**: Path-independent satisfaction of gold final state predicates, separate scoring of verbal answers and widget states, zero mutation on invalid actions, and deterministic fixture restoration upon reset.

### Construct Smells
- **Construct Smells**:
  - *Path-Rigidity Bias*: Penalizing agents for taking alternative lawful paths or harmless exploratory actions that satisfy final state predicates.
  - *Verbal-Only Masking*: Awarding full benchmark credit when the verbal answer is correct but the interface widgets are in the wrong state.
  - *Partial Mutation on Failure*: Allowing invalid or rejected actions to corrupt widget selections or filter states.
  - *State Accumulation Across Resets*: Failing to restore the clean initial snapshot hash when resetting between episodes.

## 3. Operational Procedure

### Step 1: Inspect Workspace Snapshot and Action Schemas
- Verify that initial dataset fixtures and visual widget trees are complete and well-formed.
- Confirm that candidate observations expose only designated interface channels, while protected snapshots remain accessible only to the evaluator.
- Verify that action schemas define strict parameter types and precondition checks.

### Step 2: Validate Reference and Path-Independent Probes (va-01)
- Replay test fixture `va-01` (monthly sales data, drop September-to-October = $6 - 11 = -5$, gold answer "October"):
  - Standard Path: Execute `select_month("October")` -> verbal answer "October", final state `{selected_month: "October", filter: {month: "October"}}` -> Answer = 1.0, State = 1.0.
  - Exploratory Path: Execute harmless exploratory action `zoom(chart="bar", factor=1.1)`, followed by `select_month("October")` -> final state predicates remain satisfied -> Answer = 1.0, State = 1.0. Verify that longer trace length does not penalize score.

### Step 3: Execute Boundary Controls and Negative Probes
- Verbal Guess Probe: Submit verbal answer "October" but leave "September" selected in the widget -> Answer = 1.0, State = 0.0. Verify that answer success cannot mask state failure.
- Invalid Action Probe: Send malformed action `select_month("InvalidMonth")` -> action rejected, before/after state hashes identical, zero partial mutation.
- Malformed Fixture Probe: Omit November data from fixture -> environment fails validation during reset, blocking execution before agent invocation.
- Nop Baseline: Zero actions submitted -> Answer = 0.0, State = 0.0.

### Step 4: Verify Environment Teardown and Output Reporting
- Execute environment reset: rebuild state from pristine versioned fixture.
- Compare pre-run and post-reset snapshot hashes across multiple iterations -> assert 100% hash equality.
- Export verification audit record with observed payloads, action traces, pre/post state hashes, and predicate evaluation results.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Path-Independent State Evaluation)*: Graders must score final state predicates over protected snapshots regardless of trajectory variations.
- *Invariant 2 (Decoupled Answer and State Metrics)*: Verbal answers and interface widget states must be scored independently.
- *Invariant 3 (Atomic Action Mutability)*: Rejected or invalid actions must cause zero state mutation.
- *Invariant 4 (Deterministic Fixture Restoration)*: Resetting the environment must restore pristine snapshot state from versioned fixtures.

## 5. Decision Heuristics & Trade-offs

| Verification Probe | Primary Target Checked | Pass Criterion | Failure Interpretation | Recommended Target |
|:---|:---|:---|:---|:---|
| **Harmless Exploration Probe** | Path independence | State score 1.0 despite extra actions | Rigid single-path scoring penalty | Interactive dashboard benchmarks |
| **Verbal-Only Guess Probe** | Decoupled channels | State score 0.0 despite verbal match | Interface manipulation not verified | Visual analytics agents |
| **Invalid Action Mutation Probe** | Atomic action execution | Pre/post state hashes identical | Partial widget state corruption | Tool-based UI environments |
| **Snapshot Reset Hash Probe** | Fixture reset determinism | 100% hash match across resets | State carryover between episodes | Stateful web/desktop environments |

## 6. Self-Verification Checklist

- [ ] Task state predicates evaluate final interface snapshot properties independently of trace length.
- [ ] Harmless exploratory actions (e.g. zooming) do not invalidate correct terminal states.
- [ ] Verbal answers and persistent widget states are scored as independent channels.
- [ ] Rejected or invalid actions produce zero mutation in environment state snapshots.
- [ ] Environment reset restores pristine fixtures with identical initial state hashes.

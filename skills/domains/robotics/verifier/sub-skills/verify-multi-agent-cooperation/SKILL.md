---
name: robotics-verify-multi-agent-cooperation
description: Verify cooperative robotics tasks for role visibility, synchronized actions, message budgets and joint versus individual completion.
---

# Joint robot roles and synchronized outcomes

## 1. Scope & Contracts
### Input Context
- **Input Context**: Multi-agent robotics task packages, role definitions, communication channel limits, partner policies, and joint/individual goals.

### Output Artifacts
- **Output Artifacts**: Multi-agent verification reports, role observation isolation audits, synchronized step logs, and admission decisions.

### Role Boundary
- **Role Boundary**: Execute independent verification on multi-agent robotic benchmarks; do not alter agent role definitions or communication rules directly.

## 2. Construct Validity Criteria
### Target Capability
- **Target Capability**: The benchmark measures multi-agent robotic coordination, decentralized role assignment, bounded message passing, and complementary physical actions under continuous kinematics.

### Observable Evidence
- **Observable Evidence**: Deterministic synchronized step execution, rejection of oversized messages, joint failure when complementary agents are absent, and zero inter-agent observation leakage.

### Construct Smells
- **Construct Smells**:
  - *Single-Agent Free Ride Exploits*: Tasks where a single robot completes the objective while the partner robot is inactive, yet both receive full credit.
  - *Stale Message Leaks Across Resets*: Failing to clear message buffers on episode reset, delivering communications from previous episodes into new runs.
  - *Bypassing Message Bandwidth Constraints*: Transmitting data packets exceeding declared character or byte bounds without truncation or penalty.
  - *Asynchronous Physics Desynchronization*: Permitting agents to advance at different simulation clocks without strict tick synchronization.

## 3. Operational Procedure
### Step 1: Input and Role Isolation Audit
- Verify role-specific sensor and action profiles, message bandwidth limits, shared clocks, and partner assignments.
- Inspect observation channels to verify that private sensory inputs (e.g. scout maps) remain inaccessible to other agents unless explicitly transmitted.
- Align verification with shared oracle mechanics: [state-check](../../../../../verifier/references/oracles/state-check-oracle.md).

### Step 2: Reference Replay and Synchronized Tick Verification
- Replay reference cooperative policy; verify that all agents execute actions synchronously at each simulation tick.
- Verify joint completion separately from individual progress; confirm that task success requires both agents to execute complementary actions.
- Ensure that delivery and custody handoffs satisfy physical contact and containment predicates.

### Step 3: Message Budget, Boundary, and Ablation Testing
- Probe message channel bounds: transmit oversized messages (e.g. 101 characters against a 100-character ceiling); verify strict rejection or truncation.
- Execute negative control ablations (no-communication control, single-agent control); confirm that removing communication or partner agents drops task success.
- Verify that desynchronized or out-of-order action commands trigger explicit failure classifications.

### Step 4: Environment Reset and Queue Clearing Auditing
- Execute double rebuild/reset sequence; verify that both agents' controllers, message queues, and shared world reset cleanly.
- Confirm that lingering messages from previous episodes are purged, preventing cross-episode information leakage.

## 4. Critical Invariants & Pitfalls
- **Joint Dependency Verification**: Never admit a cooperative task where a single robot acting alone can achieve full task reward.
- **Message Queue Teardown on Reset**: All in-flight communication packets must be destroyed upon episode reset.
- **Strict Bandwidth Enforcement**: Message channels must enforce byte or character bounds without allowing covert state channels.

## 5. Decision Heuristics & Trade-offs
| Audit Scope | Best Suited For | Strengths | Trade-offs & Limitations |
| --- | --- | --- | --- |
| **Live Reference Rollout Audit** | Gold and nop gates of closed-loop suites | Exercises the production action interface end-to-end | Expensive per trial; simulator nondeterminism demands repeated runs |
| **Boundary Mutant Probing** | Adequacy of spatial margins and temporal predicates | Directly falsifies acceptance of near-miss solutions | Coverage limited to the declared mutant classes |
| **Reset and Isolation Inspection** | Determinism and leakage gates | Cheap digest comparison over double reset/rebuild cycles | Cannot detect slow within-episode state drift |

## 6. Self-Verification Checklist
- [ ] Physics simulation environment initializes deterministically with zero residual forces.
- [ ] Reference trajectory reaches goal pose within spatial tolerance without collisions.
- [ ] Open-loop / uncalibrated command sequence triggers collision or fails goal gate.
- [ ] Zero-action stationary agent scores 0.0 reward.
- [ ] Physics engine processes and sensor rendering loops reset cleanly between trials.

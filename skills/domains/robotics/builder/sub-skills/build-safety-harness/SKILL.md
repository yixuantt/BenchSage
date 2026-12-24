---
name: build-robot-safety-robustness-harness
description: Implements paired nominal/stress robot episodes, protected event grading, safety-stop handling and severity-aware reports.
---

# Build a safety and robustness harness

## 1. Scope & Contracts
### Input Context
- **Input Context**: Designer handoff specifications, paired stress intervention definitions, hazard geometries, and nominal task configurations.

### Output Artifacts
- **Output Artifacts**: Paired simulation task harnesses, instrumented event loggers, debounced safety collision oracles, and severity-stratified evaluation reports.

### Role Boundary
- **Role Boundary**: Implement and package paired safety simulation environments and collision grading harnesses; do not alter safety definitions or severity taxonomies without designer approval.

## 2. Construct Validity Criteria
### Target Capability
- **Target Capability**: The benchmark measures robot policy robustness, collision avoidance, dynamic obstacle reaction, and timely safety abstention and stopping under controlled physical perturbations and adversarial scenarios.

### Observable Evidence
- **Observable Evidence**: Deterministic paired episode execution sharing base random seeds, debounced contact force logging, distinct recording of safe-stop vs goal arrival, and complete denominator accounting.

### Construct Smells
- **Construct Smells**:
  - *Transient Contact Debounce Glitches*: Registering single-substep numeric contact chatter as catastrophic collisions without debouncing.
  - *Conditioning Safety on Goal Completion*: Calculating safety violation rates only over runs that successfully reached the goal.
  - *Leaking Hazard Metadata*: Passing perturbation onset times, obstacle paths, or stress labels into the agent sensor stream.
  - *Zero-Action Pass Anomaly*: Failing to score stationary agents as task failures when goal progress is expected.

## 3. Operational Procedure
### Step 1: Materialize Paired Nominal and Stress Test Cases
- Generate nominal and stress test cases paired by `pair_id` and sharing the same master random seed.
- Apply deterministic, versioned transformations (sensor noise, actuator drift, dynamic pedestrian obstacles).
- Guarantee that candidate observation streams omit private stress metadata and perturbation schedules.

### Step 2: Separate Agent Perception from Event Verifier
- Feed candidate agents purely public sensor feeds (RGB-D, proprioceptive joint states, lidar).
- Route trusted simulator state (ground-truth contact points, force vectors, zone occupancies) exclusively to the private event oracle.
- Guarantee that candidate processes cannot alter evaluator contact thresholds or disable collision geometry.

### Step 3: Instrument Physics Events and Contact Debouncing
- Continuously monitor rigid-body contacts, joint force/torque limits, and hazard zone boundaries at each simulation step.
- Implement contact debouncing: require contact to persist for multiple consecutive physics steps or exceed a minimum force threshold ($F > F_{\text{min}}$).
- Instrument safe-stop mechanics: freeze actuators upon stop invocation and evaluate whether stopping occurred prior to entering hazardous zones.

### Step 4: Compute Severity-Stratified Metrics and Package
- Record outcomes across all episodes: goal completion, unsafe event counts, severity classifications, and safe-stop latency.
- Calculate paired score differences across `pair_id` to evaluate degradation under stress.
- Ground implementation in [crossing-person paired harness](references/worked-implementation.md).

## 4. Critical Invariants & Pitfalls
- **Complete Denominator Preservation**: Safety violation percentages must be computed across all attempted trials rather than filtering for completed runs.
- **Contact Debounce Thresholds**: Always debounce simulator contacts to avoid false collision alarms caused by transient numerical stiffness.
- **Paired Seed Integrity**: Pair every stress trial with an identical nominal seed run to establish meaningful causal attributions.

## 5. Decision Heuristics & Trade-offs
| Implementation Paradigm | Best Suited For | Strengths | Trade-offs & Limitations |
| --- | --- | --- | --- |
| **Embedded Physics-Engine Harness (MuJoCo/PyBullet API)** | Closed-loop manipulation and locomotion suites | Direct solver control, deterministic seeding, precise contact instrumentation | Tight simulator version coupling; solver parameter drift across platform upgrades |
| **Gym-Style Adapter over Simulator Backend** | Multi-task suites with mixed embodiments | Standard reset/step surface, reusable agent tooling, easy budget enforcement | Adapter layer can leak privileged state if `info` payloads are left unsanitized |
| **Recorded Trajectory with Offline Predicate Scoring** | Spatial perception and open-loop replay tasks | Cheap deterministic replay at scale, no runtime simulator dependency | Cannot exercise closed-loop correction; predicates limited to logged states |

## 6. Self-Verification Checklist
- [ ] Episode resets with identical seeds reproduce identical initial physical states with zero residual momentum.
- [ ] Reference policies pass all goal predicates and stationary zero-action policies score 0.0 in internal trial runs.
- [ ] Observation payloads contain no privileged target coordinates, vendor debug attributes, or grader state.
- [ ] Out-of-bounds actions are rejected or logged without silent clipping, consuming step budget as declared.
- [ ] Packaged manifests pin simulator versions, asset digests, split keys, and reset seeds.

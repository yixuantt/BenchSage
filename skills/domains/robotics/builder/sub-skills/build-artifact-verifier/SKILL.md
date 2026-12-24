---
name: build-robotics-artifact-verifier
description: Builds a constrained agent workspace and isolated hidden verifier for robotics code, models and design artifacts with harness-owned scoring.
---

# Build a robotics artifact verifier

## 1. Scope & Contracts
### Input Context
- **Input Context**: Designer specifications, artifact path and schema contracts, public development environments, and hidden physics verification tests.

### Output Artifacts
- **Output Artifacts**: Constrained agent development containers, isolated physics verification harnesses, harness-owned `reward.json` logs, and reproducibility records.

### Role Boundary
- **Role Boundary**: Implement and package containerized artifact development sandboxes and isolated evaluation harnesses; do not redefine artifact acceptance contracts without designer sign-off.

## 2. Construct Validity Criteria
### Target Capability
- **Target Capability**: The benchmark measures physical reasoning, closed-loop manipulation, navigation grounding, safety abstention, and multi-agent coordination under continuous physics constraints.

### Observable Evidence
- **Observable Evidence**: Deterministic container builds, isolated artifact copying to clean verification sandboxes, evaluator-instrumented metric capture in `reward.json`, and zero leakage of grader assets.

### Construct Smells
- **Construct Smells**:
  - *Grader Assets in Agent Workspace*: Leaving hidden grading scripts, private seeds, or reference solutions in candidate development file trees.
  - *Accepting Self-Reported Metrics*: Reading agent-generated reward logs or summary CSVs rather than generating evaluations from simulator instrumentation.
  - *Permissive Network Access*: Allowing candidate containers outbound internet access where solutions or pre-trained models can be downloaded during test runs.
  - *Unchecked Mesh Replacement*: Allowing candidate code to replace canonical robot collision meshes with pass-through dummy geometries.

## 3. Operational Procedure
### Step 1: Package Task Cell and Artifact Contract
- Store task instructions, `task.toml` configs, agent development environments, grader test entries, and reference solutions in separate directory structures.
- Formulate the artifact interface contract: exact filesystem path, file format, callable function signatures, and memory/disk size bounds.
- Provide a lightweight static schema linter to validate submitted file structures prior to invoking heavy simulation runs.

### Step 2: Build Constrained Agent Container from Allowlist
- Construct agent development images including only explicit public assets: instructions, public APIs, and required starter code.
- Prevent inclusion of grader code, gold assets, private rollout seeds, or git histories.
- Disable outbound network access and enforce container resource caps (CPU cores, GPU memory, wall-clock limits).

### Step 3: Execute Candidate Artifact and Enforce Budgets
- Execute agent authoring runs in disposable containers; capture exit codes, terminal output, artifact digests, and resource traces.
- Enforce strict compute and interaction step limits, terminating execution immediately upon budget exhaustion.
- Verify protocol compliance (valid classes, callable hooks) before proceeding to physics simulation.

### Step 4: Run Isolated Physics Verifier and Export Harness Metrics
- Copy only the declared artifact into a freshly instantiated verifier container.
- Mount private simulation scenes and held-out evaluation seeds; overlay canonical robot collision meshes to prevent mesh tampering.
- Capture physics evaluation metrics directly through simulator instrumentation and write canonical evaluation logs to `/logs/verifier/reward.json`.
- Ground implementation in [controller verifier implementation](references/worked-implementation.md).

## 4. Critical Invariants & Pitfalls
- **Harness-Owned Metric Export**: All reward values and success booleans must be computed and written exclusively by the evaluator harness.
- **Grader File Isolation**: Evaluation scripts, private seeds, and gold baselines must never mount inside candidate containers.
- **Mesh Asset Integrity**: Always overwrite submitted robot mesh files with canonical collision geometries to eliminate collision cheating.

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

---
name: build-protected-experiments
description: Implements protected experiment tasks through task registration, isolated validation/test execution, metric normalization, and run reporting.
---

# Build protected experiment tasks

## 1. Scope & Contracts
### Input Context
- **Input Context**: Experiment task specifications, baseline performance records, public training/validation datasets, and protected private test suites.

### Output Artifacts
- **Output Artifacts**: Isolated workspace environments, versioned task packages, private evaluation containers, and direction-aware normalized benchmark records.

### Role Boundary
- **Role Boundary**: Implement and package protected experiment task runners and secure evaluation containers; do not alter experimental targets or baseline metrics without designer sign-off.

## 2. Construct Validity Criteria
### Target Capability
- **Target Capability**: Evaluate disciplined empirical experiment management, including train/validation/test split isolation, test data leakage avoidance, and reproducible metric reporting.

### Observable Evidence
- **Observable Evidence**: Deterministic environment provisioning, isolated test execution outside agent workspaces, auditable validation checkpoint tracking, and direction-aware normalized scoring.

### Construct Smells
- **Construct Smells**:
  - *Test Split Mounting in Agent Workspace*: Mounting private test datasets or gold test labels directly inside the agent container where shell commands can inspect them.
  - *Feedback-Driven Test Overfitting*: Returning private test loss or accuracy scores to the agent during iterative development loops.
  - *Non-Discriminative Scoring Gates*: Setting target equal to baseline ($p = b$) or failing to clip normalized progress scores to $[0, 1]$.
  - *Discarding Failed Runs from Summary*: Omitting crashed or unparseable agent runs from overall macro-averaged leaderboards.

## 3. Operational Procedure
### Step 1: Package Task Specification and File Layouts
- Create a dedicated versioned task directory containing `task.json`, public train/validation directories, starter code, protected test split, and private grader.
- Specify task ID, source repository commit, target metric name/direction, baseline threshold ($b$), target threshold ($p$), compute budgets, and file checksums.
- Validate filesystem paths, guaranteeing that private test paths are strictly excluded from the agent container mount configuration.

### Step 2: Acquire and Partition Experimental Datasets
- Download datasets from official providers, recording retrieval timestamp, licenses, file digests, row counts, and column schemas.
- Maintain strict partition isolation; audit IDs and metadata to verify absence of data leakage between public and private splits.
- If data access is restricted, provide reproducible download scripts with pinned revisions rather than checking unverified mutable archives into source control.

### Step 3: Implement Lifecycle Hooks and Validation Checkpoints
- Expose clear execution lifecycle interfaces:
  ```python
  setup(task) -> workspace
  validate(candidate) -> validation_metric_or_failure
  finalize(best_snapshot) -> test_metric
  ```
- Track validation attempts and resource consumption; preserve stdout, stderr, execution duration, and intermediate artifact hashes.
- Reference [implementation A: protected classifier run](../../references/implementation-examples.md) for public/private mounts, snapshot restoration, and test execution workflows.

### Step 4: Run Private Evaluation and Compute Normalized Metrics
- Execute final evaluation in an ephemeral isolated container mounting only the submitted candidate snapshot and protected test data.
- Calculate direction-aware normalized scores:
  - Higher is better: `clip((x - b) / (p - b), 0.0, 1.0)`
  - Lower is better: `clip((b - x) / (b - p), 0.0, 1.0)`
- Report raw domain metrics alongside normalized values; record timeouts and submission errors as zero-credit completions without removing them from macro averages.

## 4. Critical Invariants & Pitfalls
- **Private Mount Isolation**: The private evaluation split must never be accessible via environment variables, parent directory traversing, or runtime inspectability.
- **Zero Test Feedback**: Never leak intermediate test scores or error traces back to the agent; only the final unassisted checkpoint may be evaluated against the test set.
- **Discriminative Thresholds**: Enforce $p \neq b$ to ensure the scoring formula possesses positive gradient and distinguishes capable models from baseline stubs.

## 5. Decision Heuristics & Trade-offs
| Architectural Paradigm | Best Suited For | Strengths | Trade-offs & Limitations |
| --- | --- | --- | --- |
| **Protected Private Test Split** | Competitive ML modeling, scientific parameter tuning | Completely eliminates test leakage and gaming | Requires multi-stage orchestration and hidden evaluation harness |
| **Public Cross-Validation Verification** | Fast algorithmic prototyping, open benchmarks | Low orchestration complexity, fully reproducible locally | Vulnerable to prompt overfitting and validation data snooping |
| **Code-Only Offline Static Submission** | Large-scale compute clusters, high-cost simulations | Zero agent execution overhead during benchmark runtime | Cannot grade dynamic agent exploration or iterative convergence |

## 6. Self-Verification Checklist
- [ ] Private test splits and grading scripts are physically excluded from agent container mounts.
- [ ] Iterative validation hooks return public validation metrics only, with zero hidden-test feedback leakage.
- [ ] Baseline ($b$) and target ($p$) thresholds satisfy $p \neq b$ and normalize directionally into $[0.0, 1.0]$.
- [ ] Reference submission beats baseline on the isolated hidden test split while empty/nop scores 0.0.
- [ ] Truncated, malformed, or timed-out runs record explicit failure statuses and remain in macro denominators.

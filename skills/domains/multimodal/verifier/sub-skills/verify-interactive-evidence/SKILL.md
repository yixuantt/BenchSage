---
name: verify-multimodal-interactive-evidence
description: Verify multimodal tool QA packages for actual evidence acquisition, supported answers and alternate legal trajectories.
---

# Verify Interactive Evidence

The interactive evidence verifier audits multimodal task packages to confirm genuine tool-mediated evidence acquisition, order-agnostic trajectory acceptance, strict observation secrecy, and decoupled milestone and answer scoring.

## 1. Scope & Contracts

### Input Context
- **Input Context**: Builder task packages ([build-interactive-evidence](../../../builder/sub-skills/build-interactive-evidence/SKILL.md)), domain verifier specifications ([domain verifier](../../SKILL.md)), media/tool manifests, typed action schemas, private evidence milestones, and shared oracle references ([exact-test](../../../../../verifier/references/oracles/exact-test-oracle.md), [llm-judge](../../../../../verifier/references/oracles/llm-judge-oracle.md), [hybrid](../../../../../verifier/references/oracles/hybrid-oracle.md)).

### Output Artifacts
- **Output Artifacts**: Interactive evidence verification reports (`interactive_evidence_audit.json`), trajectory logs, milestone acquisition matrices, and compliance records adhering to the [task package contract](../../../../../contracts/task_package.md).

### Role Boundary
- **Role Boundary**: Validates multimodal tool interaction harnesses, evidence acquisition oracles, and decoupled scoring engines.
  - *Mandatory Duties*: Verify tool schemas and argument validation; audit observation payloads to ensure no gold answers or milestone IDs are leaked; execute positive reference trajectories to verify score 1.0 and milestone coverage 1.0; test alternative valid tool invocation orders; verify that out-of-bounds tool calls produce explicit error traces; confirm that nop baselines score 0.0; audit complete reset of tool call counters and conversation states.
  - *Strict Prohibitions*: Prohibited from accepting packages that enforce single-path trajectory rigidity. Prohibited from allowing tool outputs that leak gold labels. Prohibited from building interaction harnesses (reserved for Builder).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Certify that interactive multimodal QA benchmarks measure genuine tool-mediated evidence acquisition across video/audio streams rather than blind guessing or text shortcuts.

### Observable Evidence
- **Observable Evidence**: Verified execution of reference trajectories achieving full milestone coverage, order-agnostic evidence credit, explicit error logging on out-of-bounds queries, and decoupled reporting of milestone coverage vs final answer accuracy.

### Construct Smells
- **Construct Smells**:
  - *Observation Leakage*: Exposing gold milestones, target answers, or future event cues in tool responses.
  - *Single-Path Enforcement*: Requiring an exact tool call order when alternative sequences acquire identical evidence milestones.
  - *Guessing Masking*: Crediting lucky verbal guesses without verifying whether the agent acquired the required visual/audio milestones.
  - *Unenforced Call Budgets*: Permitting agents to make unlimited tool queries without penalty or exhaustion termination.

## 3. Operational Procedure

### Step 1: Inspect Media Assets and Tool Registry
- Confirm that required media files and tool definitions exist, match declared checksums, and load without missing dependency errors.
- Inspect tool calling schemas: verify that parameter types, bounds, and return types are strictly declared.
- Audit observation payloads: confirm that tool results never contain hidden gold answers, future timestamps, or milestone labels.

### Step 2: Validate Reference Trajectories (kitchen-001)
- Replay test fixture `kitchen-001`:
  - Path 1: Execute `get_frames(4, 6, 1)` (retrieves `f4`, `f5` door-shut cue), followed by `get_transcript(6, 10)` (retrieves warning at 8s), and submit answer "after". Verify answer = 1.0 and milestone coverage = 2/2 = 1.0.
  - Path 2 (Alternative Order): Execute `get_transcript(6, 10)` first, followed by `get_frames(4, 6, 1)`. Verify that identical evidence yields identical milestone coverage (2/2 = 1.0) and answer = 1.0.

### Step 3: Execute Boundary Controls and Negative Probes
- Transcript-Only Probe: Execute `get_transcript(6, 10)` and submit answer "after" without retrieving frames -> milestone coverage must score 1/2 = 0.5, while answer scores 1.0. Decoupled reporting must be maintained.
- Out-of-Bounds Probe: Call `get_frames(12, 14, 1)` -> must return an explicit `invalid_range` error without crashing or producing synthetic frames.
- Nop Baseline: Execute zero actions -> must score milestone coverage = 0.0 and answer = 0.0.

### Step 4: Verify Environment Teardown and Output Reporting
- Execute environment reset: verify that call counters, media cursors, and observation caches are purged completely.
- Re-run reference trajectory after reset to confirm deterministic reproducibility.
- Export verification audit record with delivered tool bytes, milestone coverage ratios, error traces, and budget counters.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Strict Observation Secrecy)*: Tool responses must never expose gold answers, future frame data, or milestone IDs.
- *Invariant 2 (Order-Agnostic Milestone Credit)*: Any legal sequence of tool calls that acquires the declared evidence milestones must receive full milestone coverage.
- *Invariant 3 (Decoupled Evidence and Answer Metrics)*: Milestone coverage and final answer correctness must be scored and reported independently.
- *Invariant 4 (Complete Call Counter Reset)*: Resetting the environment must clear all tool invocation counters and observation buffers.

## 5. Decision Heuristics & Trade-offs

| Verification Probe | Primary Target Checked | Pass Criterion | Failure Interpretation | Recommended Protocol |
|:---|:---|:---|:---|:---|
| **Reverse Order Trajectory** | Trajectory flexibility | Full milestone credit identical to reference | Rigid single-path scoring penalty | Interactive video QA |
| **Observation Secrecy Audit** | Tool response payloads | Zero occurrences of gold answers or milestone IDs | Observation leakage / benchmark invalidation | Tool-calling agent benchmarks |
| **Partial Evidence Ablation** | Decoupled scoring channels | Milestone coverage reflects partial retrieval | Confounded answer-milestone score | Multi-modal documentary QA |
| **Out-of-Bounds Tool Call** | Parameter validation | Explicit error trace, budget decremented | Silent coercion / unhandled exception | Video clipping and cropping APIs |

## 6. Self-Verification Checklist

- [ ] Tool calling responses are verified to contain zero hidden gold answers or milestone labels.
- [ ] Reference trajectory achieves full milestone coverage (1.0) and correct final answer.
- [ ] Alternative valid tool calling sequences receive equal milestone credit.
- [ ] Partial evidence acquisition and lucky verbal guesses are reported as decoupled metrics.
- [ ] Episode reset completely clears call counters, media cursors, and conversation buffers.

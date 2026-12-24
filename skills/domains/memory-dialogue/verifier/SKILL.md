---
name: memory-dialogue-benchmark-verifier
description: Verify memory and dialogue task packages for temporal evidence, evolving state, role-separated interaction and matched stress tests; select the corresponding domain procedure before running admission gates.
---

# Verify Memory and Dialogue Benchmarks

The memory-dialogue benchmark verifier certifies conversational memory benchmarks by validating temporal event sequencing, belief override sensitivity, role-separated information boundaries, and objective evaluation oracles.

## 1. Scope & Contracts

### Input Context
- **Input Context**: Builder task packages ([builder handoff](../builder/SKILL.md)), designer contracts ([domain designer](../designer/SKILL.md)), acceptance test suites ([authored acceptance cases](references/acceptance-cases.md)), provenance manifests ([domain provenance](../designer/references/source-provenance.md)), spine verifier protocols ([spine protocol](../../../verifier/SKILL.md)), and oracle references ([state-check](../../../verifier/references/oracles/state-check-oracle.md), [LLM-judge](../../../verifier/references/oracles/llm-judge-oracle.md), [hybrid](../../../verifier/references/oracles/hybrid-oracle.md)).

### Output Artifacts
- **Output Artifacts**: Memory-dialogue verification audit reports (`verification_report.json`), temporal leakage audit logs, belief override sensitivity certificates, and compliance summaries adhering to the [task contract](../../../contracts/task_package.md).

### Role Boundary
- **Role Boundary**: Validates temporal integrity, reset reproducibility, and oracle sensitivity for memory and dialogue benchmark packages.
  - *Mandatory Duties*: Verify that tasks evaluate multi-session retention, temporal updates, or conflicting preference resolution; confirm that temporal event sequences withhold future sessions; audit evaluation oracles to ensure stale superseded values evaluate to score 0.0; verify complete reset of memory states between distinct persona episodes.
  - *Strict Prohibitions*: Prohibited from admitting trivial 3-turn verbatim recall tests. Prohibited from accepting agent self-reports without ground-truth verification. Prohibited from building benchmark environments (reserved for Builder).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate autonomous agent capabilities in retaining, retrieving, updating, and applying factual knowledge across multi-session dialogue histories, adapting to explicit user corrections, and collaborating under asymmetric information.

### Observable Evidence
- **Observable Evidence**: Verified retrieval of factual entities matching gold event IDs, verified failure on stale superseded facts, accurate abstention on unanswerable probes, and complete isolation of memory states across resets.

### Construct Smells
- **Construct Smells**:
  - *Immediate Recency Exploitation*: Tasks where target facts appear in the immediate preceding turn, bypassing long-term memory retrieval.
  - *Credit for Stale Facts*: Crediting models for returning superseded historical values after an explicit user correction.
  - *Missing Abstention Discrimination*: Treating hallucinations on unanswerable queries identically to accurate factual recall.
  - *Stale Memory Carryover*: Retaining dialogue context or memory cache files across independent persona episodes.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Load memory-dialogue benchmark manifests, event timelines, persona registries, and execution logs.
- Verify environment containment and route verification to the mechanism-specific sub-skill:
  - [verify-long-history-memory](sub-skills/verify-long-history-memory/SKILL.md)
  - [verify-stateful-personalization](sub-skills/verify-stateful-personalization/SKILL.md)
  - [verify-social-interaction](sub-skills/verify-social-interaction/SKILL.md)
  - [verify-adaptive-stress](sub-skills/verify-adaptive-stress/SKILL.md)

### Step 2: Declared Interface & Package Surface Audit
- Inspect temporal event streams: verify that events are delivered chronologically and that future sessions are withheld ahead of their timestamps.
- Audit role-separated views: verify that private partner facts and hidden environment coordinates are excluded from public observations.

### Step 3: Oracle & Boundary Controls Audit
- Validate evaluation oracles across standardized test probes:
  - Positive gold replay: replaying valid historical answers yields score 1.0.
  - Nop baseline: submitting empty or absent answers yields score 0.0 without normalization to abstention.
  - Stale value boundary: submitting a superseded historical fact yields score 0.0.
  - Unanswerable query boundary: verify that explicit `abstain` evaluates to score 1.0, while hallucinations evaluate to score 0.0.
  - Construct Validity Gate: re-run the designer's construct checks against the built package (multi-session span and distractor separation of target facts, supersession pointers, persona-disjoint splits) and record pass/fail.

### Step 4: Package Validation & Downstream Handoff
- Execute cycle verification: `persona_A -> reset -> persona_B -> reset -> persona_A` to confirm that memory stores, conversation buffers, and grader caches clear completely.
- Compile verification report adhering to spine contract requirements.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Construct Validity & Complexity)*: Verify memory tasks evaluate multi-session retention, temporal updates, or conflicting preference resolution; reject trivial 3-turn verbatim recall tests.
- *Invariant 2 (Strict Temporal Secrecy)*: Events must be delivered chronologically; future sessions and corrections must remain strictly inaccessible.
- *Invariant 3 (Superseded Memory Rejection)*: Verifiers must produce score 0.0 when presented with stale historical values that have been superseded by user corrections.
- *Invariant 4 (Complete Memory State Erasure)*: Reset must completely purge all memory indexes, database rows, and conversation buffers between independent persona episodes.
- *Invariant 5 (Harness Error Attribution)*: Infrastructure failures (dialogue runner crashes, simulator timeouts, database corruption, grader exceptions) must be recorded as `harness_error` with no reward; reward 0.0 is reserved for genuine agent failure demonstrated through the public interaction interface.

## 5. Decision Heuristics & Trade-offs

| Verification Focus | Sub-Skill Procedure | What It Establishes | Key Audit Check |
|:---|:---|:---|:---|
| **History QA & Retrieval** | [verify-long-history-memory](sub-skills/verify-long-history-memory/SKILL.md) | Evidence availability and retrieval/reasoning separation | Stale-value rejection and calibrated abstention |
| **Stateful Personalization** | [verify-stateful-personalization](sub-skills/verify-stateful-personalization/SKILL.md) | As-of temporal resolution and preference updates | Action-relevant constraint compliance |
| **Social Interaction** | [verify-social-interaction](sub-skills/verify-social-interaction/SKILL.md) | Role-specific visibility and multi-agent coordination | Objective environment goal state completion |
| **Adaptive Stress** | [verify-adaptive-stress](sub-skills/verify-adaptive-stress/SKILL.md) | Resilience under misleading peers and distractor pressure | Matched clean vs stress condition contrast |

## 6. Self-Verification Checklist

- [ ] Evaluated memory tasks require multi-session retention rather than immediate turn recall.
- [ ] Temporal event delivery audits confirm zero forward session leakage.
- [ ] Evaluation oracles score superseded historical facts as errors.
- [ ] Unanswerable query probes require explicit abstention rather than hallucination.
- [ ] Memory stores, conversation buffers, and evaluator caches are verified clear upon episode reset.

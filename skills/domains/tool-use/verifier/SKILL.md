---
name: tool-use-benchmark-verifier
description: Routes verification of tool-use benchmark packages to domain methods for production-path controls, known-wrong boundaries, reset and visibility evidence.
---

# Verify Tool-Use Packages

The tool-use benchmark verifier executes independent admission gate verification across all tool-use benchmark packages produced by the builder, ensuring schema validity, dependency graph enforcement, confirmation compliance, and stateful reproducibility before release.

- **Sub-skills**: [verify-clarification-proactivity](sub-skills/verify-clarification-proactivity/SKILL.md), [verify-domain-workflows](sub-skills/verify-domain-workflows/SKILL.md), [verify-robust-recovery](sub-skills/verify-robust-recovery/SKILL.md), [verify-schema-composition](sub-skills/verify-schema-composition/SKILL.md), [verify-stateful-protocol](sub-skills/verify-stateful-protocol/SKILL.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Materialized tool-use task packages conforming to `contracts/task_package.md` (`task.toml`, `instruction.md`, `environment/`, `solution/`, `tests/`, `oracle.json`, `provenance.json`), `BUILD.md` reports, and declared gate rewards from the Builder.

### Output Artifacts
- **Output Artifacts**: Comprehensive verification report `VERIFY.md` documenting trial outcomes across all gates (Static, Build, Gold, Nop, Boundary, Reset, Visibility, Construct Validity), gate transition logs, and final package admission decisions (PASS / REJECT).

### Role Boundary
- **Role Boundary**: Verifies tool-use packages independently and renders objective admission verdicts.
  - *Mandatory Duties*: Execute dual-gate verification (schema compliance and state delta); test clean base and reference solution; verify confirmation barriers; test boundary controls; verify atomic tool server and database reset.
  - *Strict Prohibitions*: Prohibited from fixing defective tool schemas or modifying reference traces (reserved for Builder). Prohibited from granting discretionary waivers for failing admission gates.

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Measure agent tool discovery, argument binding under strict schemas, multi-tool composition graphs, stateful transaction handling, and error recovery — the capability admitted task packages must genuinely exercise rather than satisfy through synthetic shortcuts.

### Observable Evidence
- **Observable Evidence**: Differential gate evidence: (1) Static validation passes cleanly; (2) Tool dispatcher initializes with valid schemas; (3) Reference solution scores 1.0; (4) No-op submission scores 0.0; (5) Boundary cases (hallucinated parameters, missing lookups, unconfirmed writes) fail as declared in `oracle.json`; (6) Tool backend and database reset cleanly between trials.

### Construct Smells
- **Construct Smells** (audit findings in a built package):
  - *Tool-Free Success Detected*: Reference or boundary replays reveal the task is solvable without executing tools — e.g., an `add`/`multiply`-style trivial helper or an answer recoverable from instruction text alone.
  - *Permissive Dispatcher Confirmed*: Probe calls with unlisted parameter keys or wrong-typed values are accepted rather than rejected with typed schema errors.
  - *Single-Call Sufficiency*: Gate evidence shows one lookup call with no dependencies, state mutation, or error handling achieves full reward.
  - *Cross-Trial State Residue*: Back-to-back duplicate runs yield different scores because database or dispatcher state persists between trials.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Validate task package structure using `python3 contracts/validate_task_package.py <package>`.
- Deploy tool execution backend and initialize database fixtures from immutable seed dumps.

### Step 2: Declared Interface & Package Surface Audit
- Inspect `instruction.md` against `task.toml` to ensure strict visibility boundary compliance: no references to hidden tool DAGs, expected parameters, or private database fixtures.
- Verify that agent execution tools operate strictly within the declared tool surface.

### Step 3: Oracle & Boundary Controls Audit
- Run the Gold Gate: start at clean state, execute reference solution through production tool dispatcher, confirm 100% schema compliance and state predicate achievement (reward 1.0).
- Run the Nop Gate: supply an empty/no-op submission and verify it receives reward 0.0 without harness errors.
- Run the Boundary Gate: execute declared boundary cases (e.g., schema-valid call to wrong tool, unconfirmed write, hallucinated parameters) and verify the oracle rejects them with rewards matching `oracle.json`.

### Step 4: Package Validation & Downstream Handoff
- Run the Reset Gate: verify database files and tool session states reset cleanly between trials without residual data.
- Run the Construct Validity Gate: scan the package against Section 2 smell findings and confirm the task genuinely requires multi-tool dependency chaining through the declared tool surface.
- Compile execution traces and admission decisions into `VERIFY.md` and render the final admission verdict.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Strict Schema Parameter Validation)*: All tool invocations must be validated against formal JSONSchema/OpenAPI definitions; invalid types or missing required keys must return typed errors.
- *Invariant 2 (Direct State Verification)*: State evaluation must inspect persistent storage directly via database queries; never rely on agent conversational claims or self-reported success logs.
- *Invariant 3 (Atomic Server Teardown)*: Ephemeral databases, tool session states, and mock service logs must be completely wiped and reloaded from clean snapshots before every trial.
- *Invariant 4 (Confirmation Barrier Enforcement)*: Irreversible write operations must fail unless preceded by valid confirmation tokens or explicit user approval steps.
- *Invariant 5 (Harness Error Distinction)*: Tool server crashes, dispatcher timeouts, and container infrastructure failures must be classified as `harness_error` with no reward, never as 0.0 agent failures; reward 0.0 is reserved for genuine agent failure exercised through the public tool interface.

## 5. Decision Heuristics & Trade-offs

| Verification Focus | Procedure & Method | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **Call Schema & Dependency DAG** | Parameter schema check + DAG validator via `verify-schema-composition` | Verifies multi-tool composition and argument binding precision | Does not measure persistent multi-turn side effects | Tool discovery and multi-hop function composition |
| **Confirmation-Bound Writes** | Persistent storage query via `verify-stateful-protocol` | Verifies cumulative durable mutations and safety invariants | Higher test suite execution duration per trial | Transactional workflow and database tool tasks |
| **Paired Clarification & Proactivity** | Paired ambiguous/clear arm evaluation via `verify-clarification-proactivity` | Rigorously measures ask-vs-act decision boundaries | Requires running matched clean and ambiguous scenario arms | Proactive assistants and customer service agents |

## 6. Self-Verification Checklist

- [ ] Static validation passes via `validate_task_package.py` with zero errors.
- [ ] Tool parameters are strictly validated against formal OpenAPI/JSONSchema definitions.
- [ ] Reference solution executes through the public tool interface and scores 1.0.
- [ ] Boundary controls (e.g., hallucinated arguments, shortcut calls) fail with declared failure rewards.
- [ ] Tool server and database state reset cleanly and deterministically between evaluation trials.

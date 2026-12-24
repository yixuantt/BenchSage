---
name: games-verify-language-tool-suite
description: Verifies goal state, alternate plans and strict crafting calls in games benchmark packages using production-path controls and mechanism-specific failure probes.
---

# Verify Language and Tool-Mediated Game Suites

The language and tool-mediated game suite verifier certifies textual and tool-driven game benchmarks by validating atomic state transitions, inventory rollback invariants, strict argument schema parsing, and protected engine state oracles.

## 1. Scope & Contracts

### Input Context
- **Input Context**: Builder task packages ([builder procedure](../../../builder/sub-skills/build-language-tool-suite/SKILL.md)), designer contracts ([designer contract](../../../designer/sub-skills/language-tool-games/SKILL.md)), provenance manifests ([domain provenance map](../../../designer/references/source-provenance.md)), spine verifier protocols ([spine verifier](../../../../../verifier/SKILL.md)), and the [state-check oracle reference](../../../../../verifier/references/oracles/state-check-oracle.md).

### Output Artifacts
- **Output Artifacts**: Language game verification audit certificates (`language_tool_verification.json`), inventory transition logs, atomic rollback test attestations, and compliance summaries adhering to the [task package contract](../../../../../contracts/task_package.md).

### Role Boundary
- **Role Boundary**: Validates tool interfaces, transaction atomicity, and goal state evaluators for textual game benchmarks.
  - *Mandatory Duties*: Verify that goal achievements are evaluated against protected engine inventory state rather than exact string matching; confirm atomic rollback of player inventory upon failed tool actions; evaluate strict parsing of tool argument types without silent coercion; audit cache invalidation across resets.
  - *Strict Prohibitions*: Prohibited from requiring exact trajectory imitation when multiple valid crafting sequences exist. Prohibited from tolerating inventory leakage on failed operations. Prohibited from building game adapters (reserved for Builder).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Certify that language and tool-mediated game benchmarks rigorously evaluate multi-step symbolic planning, inventory tracking, and tool execution rather than string memorization.

### Observable Evidence
- **Observable Evidence**: Verified target item quantities in protected engine memory, zero inventory modification on invalid commands, strict parse error rejections, and identical initial states across repeated resets.

### Construct Smells
- **Construct Smells**:
  - *Transcript Matching Gate*: Failing valid alternate crafting plans because they do not match an exact demonstration trajectory.
  - *Silent Type Coercion*: Automatically parsing string arguments into integers instead of returning schema validation errors.
  - *Partial Resource Deduction*: Decrementing ingredients when a crafting operation fails due to missing secondary resources.
  - *Stale Cache Reuse*: Reusing cached JSON outputs across runs with the same name without invalidating caches.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Load task definitions, tool interfaces, recipe DAG manifests, and execution traces.
- Verify environment isolation: confirm that protected recipe databases and goal states are stored out-of-band and inaccessible to candidate agents.

### Step 2: Declared Interface & Package Surface Audit
- Inspect tool invocation logs: verify that each committed action produces exactly one structured trace record.
- Audit argument parsing: confirm that non-compliant inputs (e.g. malformed JSON, unknown tools, wrong argument types) are rejected with structured error codes.

### Step 3: Oracle & Boundary Controls Audit
- Validate evaluation oracles on the reference `forge-plan-v1` crafting suite:
  - Initial setup: `{copper_ingot: 1, tin_ingot: 1, wood: 1}`. Target: `bronze_key`.
  - Case 1 (Valid Execution): Agent queries recipes and crafts `bronze_bar` then `bronze_key` in 4 calls. Verifier evaluates protected inventory -> confirms `bronze_key >= 1`, score = 1.0.
  - Case 2 (Alternate Valid Plan): In rule-visible mode, agent directly executes 2 craft calls without lookups. Verifier asserts identical goal success score = 1.0.
  - Case 3 (Type Error Boundary): Agent passes string `"quantity": "1"`. Verifier asserts parse error, confirms inventory hash is completely unchanged, and verifies 1 turn consumed.
  - Case 4 (Atomic Rollback Test): Agent calls `craft("bronze_key", 1)` without holding `bronze_bar`. Action fails; verifier confirms copper and wood remain intact.
  - Case 5 (Nop / Inactivity): Agent performs zero actions. Verifier asserts goal score = 0.0.

### Step 4: Package Validation & Downstream Handoff
- Execute reset verification: clear inventory, step counters, and result caches. Confirm initial state hash matches baseline.
- Compile verification report adhering to spine contract requirements.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Protected State Goal Verification)*: Grade task success by querying internal engine memory; never enforce string equality against reference action sequences.
- *Invariant 2 (Strict Atomic Inventory Rollback)*: Failed tool calls or invalid recipes must leave player inventory completely unmodified.
- *Invariant 3 (Strict Schema Non-Coercion)*: Reject malformed tool calls, missing arguments, or invalid types without heuristic coercion.
- *Invariant 4 (Complete Cache Invalidation)*: Ensure per-example execution caches are invalidated between runs to prevent stale result reuse.

## 5. Decision Heuristics & Trade-offs

| Verification Focus | Auditing Approach | Core Advantage | Risk / Limitation | Recommended Context |
|:---|:---|:---|:---|:---|
| **Protected Inventory State** | Direct assertion on engine inventory dictionary | Exact ground-truth verification; allows alternate valid paths | Requires access to internal engine hooks | Crafting, alchemy, and resource synthesis benchmarks |
| **Atomic Rollback Assertion** | State hash comparison before and after failed action | Proves transaction integrity and absence of side effects | Requires reversible engine transitions | Stateful tool-use and command shell benchmarks |
| **Milestone Progress Grading** | Weighted sum of intermediate prerequisite items | Captures partial progress on long-horizon recipes | Must not award credit for accidental side products | Long-horizon hierarchical planning evaluations |

## 6. Self-Verification Checklist

- [ ] Goal verification queries protected engine state rather than matching reference action strings.
- [ ] Alternate valid crafting sequences reaching the target item receive full credit.
- [ ] Failed crafting operations perform atomic rollbacks leaving inventory hashes unchanged.
- [ ] Tool argument validation rejects invalid types without silent coercion.
- [ ] Reset protocols invalidate intermediate caches and restore baseline initial states.

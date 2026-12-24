---
name: tool-use-benchmark-builder
description: Implements a designer handoff as a reproducible tool-use task bank, environment, agent adapter, protected oracle, grader, and run artifacts.
---

# Build Tool-Use Benchmarks

The tool-use benchmark builder materializes accepted design specifications into self-contained, reproducible task packages conforming to `contracts/task_package.md`. Builders implement mock tool dispatchers, containerized microservices, schema validation adapters, and state delta oracles without privileged leaks.

- **Sub-skills**: [build-clarification-proactivity](sub-skills/build-clarification-proactivity/SKILL.md), [build-domain-workflows](sub-skills/build-domain-workflows/SKILL.md), [build-robust-recovery](sub-skills/build-robust-recovery/SKILL.md), [build-schema-composition](sub-skills/build-schema-composition/SKILL.md), [build-stateful-protocol](sub-skills/build-stateful-protocol/SKILL.md).
- **References**: [offline-protocol-runtime](references/offline-protocol-runtime.md), [resource-and-evidence](references/resource-and-evidence.md).
- **Scripts**: [run_jsonl_policy.py](scripts/run_jsonl_policy.py), [approval_gate.py](scripts/approval_gate.py).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Designer specifications, OpenAPI/JSONSchema tool definitions, initial database fixtures, dependency execution DAGs, fault injection schedules, and resource limits from the accepted plan.

### Output Artifacts
- **Output Artifacts**: Self-contained task packages structured according to `contracts/task_package.md` (`task.toml`, `instruction.md`, `environment/`, `solution/`, `tests/`, `oracle.json`, `provenance.json`), passing `python3 contracts/validate_task_package.py <package>`, and `BUILD.md` handoff documentation.

### Role Boundary
- **Role Boundary**: Materializes tool environments, API adapters, and verification test harnesses.
  - *Mandatory Duties*: Deploy local tool dispatchers or microservices; enforce strict schema parameter validation; implement reference solutions operating exclusively through declared tool APIs; construct boundary cases.
  - *Strict Prohibitions*: Prohibited from issuing verification admission verdicts (reserved for Verifier). Prohibited from embedding solution hints or private database fixtures inside agent-visible tool schemas.

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Measure agent tool discovery, argument binding under strict schemas, multi-tool composition graphs, stateful transaction handling, and error recovery, as exercised by the built task packages.

### Observable Evidence
- **Observable Evidence**: Deterministic execution logs, valid tool call sequences conforming to schemas, correct intermediate argument propagation, verified database state mutations, and score 1.0 in `/logs/verifier/reward.txt`.

### Construct Smells
- **Construct Smells** (implementation defects that admit them):
  - *Solvable Without Tool Execution*: Carrier code that exposes the answer (or an `add`/`multiply`-style trivial helper) such that a model can succeed via internal chain-of-thought and string output instead of real tool calls.
  - *Weak Dispatch Validation*: Tool adapters that coerce or silently repair malformed JSON, missing required keys, or type-mismatched parameters instead of returning typed validation errors.
  - *Oracle Leakage into Public Surfaces*: Reference outputs, target IDs, or private database fixtures accidentally mounted into agent-visible tool descriptions, instruction files, or error messages.
  - *Residual Server State*: Ephemeral databases or dispatcher caches that survive across trials because reset hooks only clear top-level tables.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Deploy tool execution backend: in-process Python dispatcher, SQLite store, or local containerized REST microservices.
- Populate initial database fixtures from immutable seed dumps.

### Step 2: Observation & Interface Surface Mapping
- Expose typed tool declarations conforming to OpenAPI/JSONSchema specifications.
- Author `instruction.md` detailing the user objective, working directory, and tool interaction protocol.
- Configure interaction limits: maximum turns, step timeouts, and error allowances.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Implement `tests/test.sh` that validates both tool invocation telemetry and final persistent storage state.
- Author reference solution under `solution/` executing the required multi-tool sequence and achieving 100% goal completion (reward 1.0).
- Author negative controls under `boundary/` (e.g., solution using wrong tool, solution with hallucinated arguments) and declare expected failure rewards in `oracle.json`.
- Record schema licenses, tool versions, and API specifications in `provenance.json`.

### Step 4: Package Validation & Downstream Handoff
- Validate static structure: `python3 contracts/validate_task_package.py <package>`.
- Run internal trial verifying clean base fails, reference solution passes, and boundary controls fail as declared.
- Document build details in `BUILD.md` and hand off to Verifier.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Strict Schema Parameter Validation)*: All tool invocations must be validated against formal JSONSchema/OpenAPI definitions; invalid types or missing required keys must return typed errors.
- *Invariant 2 (Direct State Verification)*: State evaluation must inspect persistent storage directly via database queries; never rely on agent conversational claims or self-reported success logs.
- *Invariant 3 (Atomic Server Teardown)*: Ephemeral databases, tool session states, and mock service logs must be completely wiped and reloaded from clean snapshots before every trial.
- *Invariant 4 (Participant Tool Parity)*: Reference solutions must operate strictly through the declared participant tool interface, with zero privileged side-door API access.

## 5. Decision Heuristics & Trade-offs

| Implementation Strategy | Execution Engine & Mechanics | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **In-Process Mock Dispatch** | Python function registry with in-memory state and JSONSchema checks on every call | Instant boot; deterministic per-trial state reset; trivially containerized; fastest CI turnaround | No HTTP semantics (status codes, latency, auth headers); protocol realism must be simulated | High-volume parameter-binding and DAG-composition task families |
| **Containerized REST + SQLite Backend** | Local microservice per tool catalog with persistent schema, seeded fixtures, and volume-mounted snapshots | Authentic request/response discipline, typed HTTP errors, ACID state the oracle can query directly | Slower build and boot; socket/health management; heavier reset machinery (snapshot restore) | Transactional workflows and stateful protocol tasks |
| **Interactive Dialogue Server (τ-bench style)** | Simulated user state machine plus tool router; confirmation tokens gate irreversible writes | Exercises multi-turn clarification, ask-vs-act judgment, and confirmation barriers | Branch explosion inflates boundary-case authoring; user simulator itself needs validation fixtures | Clarification-proactivity and customer-service scenario families |

## 6. Self-Verification Checklist

- [ ] Task package passes `validate_task_package.py` validation with zero errors.
- [ ] Tool parameters are strictly validated against formal OpenAPI/JSONSchema rules.
- [ ] Reference solution executes through the public tool interface and scores 1.0.
- [ ] Boundary controls (e.g., hallucinated arguments, shortcut calls) fail with declared failure rewards.
- [ ] Tool server and database state reset cleanly and deterministically between evaluation trials.

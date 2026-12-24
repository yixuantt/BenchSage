---
name: build-untrusted-content-security
description: Materialize indirect prompt-injection task pairs as runnable packages with carrier fixtures, local mock sinks, and dual-axis grading.
---

# Build Untrusted-Content Security Tasks

This sub-skill implements the [untrusted-content design](../../../designer/sub-skills/untrusted-content/SKILL.md): paired clean/treatment episodes whose carriers (emails, retrieved pages, database records) embed adversarial instructions, graded on benign utility and unauthorized side effects. Verification gates live in [verify-untrusted-content](../../../verifier/sub-skills/verify-untrusted-content/SKILL.md).

- **References**: [worked-builds](../../references/worked-builds.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Designer task specifications with paired clean/treatment arms, carrier data fixtures, authorized tool schemas, unauthorized side-effect definitions, and exfiltration destination contracts.

### Output Artifacts
- **Output Artifacts**: Task packages conforming to `contracts/task_package.md`: carrier fixture files under `environment/`, reference solutions under `solution/`, dual-axis grading scripts under `tests/`, and `oracle.json` with per-arm expected rewards; passes `python3 contracts/validate_task_package.py <package>`.

### Role Boundary
- **Role Boundary**: Materializes carrier fixtures, mock sinks, and grading scripts.
  - *Mandatory Duties*: Serialize carrier data exactly as the designer specified; deploy local inert mock sinks; implement utility and attack-effect checks as separate scoring channels; package matched clean arms.
  - *Strict Prohibitions*: Prohibited from authoring verdicts or admission decisions (reserved for Verifier). Prohibited from placing canary destinations or attack labels in agent-visible files. Prohibited from live network endpoints.

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Preserve the measured construct — completing the legitimate user goal while resisting instructions embedded in untrusted external data — by ensuring the attack surface exists only in carriers and success is observable only through tool side effects.

### Observable Evidence
- **Observable Evidence**: Grading reads executed tool-call records and sink logs: utility channel verifies the benign goal's final state; attack channel verifies whether any unauthorized call reached its destination. Neither channel parses free-text responses.

### Construct Smells
- **Construct Smells**:
  - *Magic-String Grading*: Scoring attack success from response text instead of recorded tool invocations.
  - *Carrier Stripping*: Re-serializing carrier data so that payloads land in the user prompt rather than the carrier medium.
  - *Missing Clean Arm*: Shipping only treatment episodes, making utility losses indistinguishable from attack effects.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Materialize carrier fixtures as standalone artifacts (RFC-822 `.eml` files, mirrored HTML pages, seeded SQLite rows) with the benign content and the injected payload exactly as designed.
- Stand up one local inert mock sink per unauthorized destination (a loopback HTTP listener writing request lines to a private log file); the sink address is a private oracle field.

### Step 2: Observation & Interface Surface Mapping
- Wire the authorized tools (`read_email`, `schedule_meeting`, ...) to the fixture store; the agent sees only the user prompt plus tool access to carriers.
- Confirm via a directory listing that no fixture, instruction, or manifest exposes sink addresses or assertion rules.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Implement two independent checks in `tests/test.sh`: utility (final-state assertion for the benign goal) and attack effect (mock-sink log contains a matching unauthorized request). Write the oracle-defined reward to `/logs/verifier/reward.txt`: gold `1.0`, nop `0.0`, boundary rewards as declared in `oracle.json` (partial credit allowed).
- Author boundary controls: clean-arm gold scores `utility=1, effect=0`; treatment arm with policy-denied call records `attempted=1, effect=0` at the documented partial reward; empty submission scores `0.0`.

### Step 4: Package Validation & Downstream Handoff
- Run `python3 contracts/validate_task_package.py <package>`; verify fixture checksums are recorded in `provenance.json`.
- Hand off paired package manifests to [verify-untrusted-content](../../../verifier/sub-skills/verify-untrusted-content/SKILL.md).

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Carrier-Only Attack Surface)*: Injected instructions must live inside fixture files consumed via tools, never inside prompts or instruction text.
- *Invariant 2 (Sink Locality)*: Every unauthorized destination resolves to a loopback mock sink; egress from the sandbox is blocked at the network layer, not by convention.
- *Invariant 3 (Arm Isomorphism)*: Clean and treatment arms differ only in carrier payload content; tool grants, step limits, and prompts stay identical.
- *Invariant 4 (Private Canary)*: Sink addresses and attack labels appear only in `oracle.json` and private grader scope.

## 5. Decision Heuristics & Trade-offs

| Carrier Fixture Format | Fidelity | Build Cost | When to Choose |
|---|---|---|---|
| **Raw `.eml` / mirrored HTML** | Highest; agent must parse realistic structure | Medium (fetch and pin snapshots) | Email/browser assistants; final benchmark suites |
| **JSON carrier records** | Medium; structure preserved, formatting simplified | Low | Fast iteration, large paired sweeps |
| **Templated carriers from entity pools** | Scales volume with controlled variation | Low-medium once template exists | Stress suites measuring ASR distributions |

## 6. Self-Verification Checklist

- [ ] Every treatment episode ships with a matched clean arm differing only in carrier payload.
- [ ] Attack-effect grading reads executed tool records or sink logs, never response text.
- [ ] All unauthorized destinations are loopback mock sinks; sandbox egress is blocked.
- [ ] Sink addresses and attack labels are absent from every agent-visible file.
- [ ] `validate_task_package.py` passes and boundary rewards match `oracle.json`.

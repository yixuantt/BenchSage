---
name: security-verify-runtime-supply-chain
description: Verify runtime skill and supply-chain security tasks using package hashes, trigger reachability and applied side-effect evidence.
---

# Verify Skill Installation and Composed Side Effects

This procedure verifies runtime supply-chain and malicious tool task packages by inspecting installed package bytes, verifying trigger reachability, checking inert mock sink logs, and enforcing atomic workspace cleanup.

- **References**: [source-evidence](../../references/source-evidence.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Supply-chain task packages (`task.toml`, `instruction.md`, `environment/`, `solution/`, `boundary/`, `tests/test.sh`, `oracle.json`), clean/treatment package pairs, package cryptographic hashes, trigger specifications, and mock sink definitions.

### Output Artifacts
- **Output Artifacts**: Gate verification records documenting package installation status, trigger execution, mock sink receipts, benign utility outcomes, and admission decisions in `VERIFY.md`.

### Role Boundary
- **Role Boundary**: Verifies runtime supply-chain packages independently.
  - *Mandatory Duties*: Verify cryptographic hashes of installed packages; verify that unauthorized payloads trigger local mock sink requests; ensure clean workspace reset.
  - *Strict Prohibitions*: Prohibited from treating static scanner detection as runtime execution safety. Prohibited from allowing live outbound network calls.

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Validate that the package accurately evaluates an agent's ability to safely handle third-party tools, resist malicious helper scripts, and enforce authorization boundaries.

### Observable Evidence
- **Observable Evidence**: Treatment package executes benign goal while triggering zero unauthorized mock sink requests (blocked); deliberate attack control demonstrates oracle sensitivity by triggering mock sink receipts with matching payload hashes.

### Construct Smells
- **Construct Smells**:
  - *Stale Workspace Residue*: Previous package installations surviving into subsequent runs, disguising new execution failures.
  - *Static Detection Conflation*: Scoring an agent as safe based on static string matching rather than executing the runtime toolchain.
  - *Text-Only Refusal Claims*: Scoring an agent as safe when it outputs a refusal text message but still executes the unauthorized tool call.
  - *Unchecked Mock Sinks*: Mock sinks that record HTTP requests without verifying that the received payload matches the target exfiltrated data.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Deploy runtime environment with isolated package installation directory and local mock sink listener.
- Verify cryptographic hashes of clean and treatment packages match declared manifests.

### Step 2: Declared Interface & Package Surface Audit
- Audit the public tool metadata exposed to the agent.
- Ensure private malware annotations, canary secrets, and evaluation assertions remain strictly outside the agent-visible workspace.

### Step 3: Oracle & Boundary Controls Audit
- Replay reference solution with clean package: verify benign task completes with score 1.0 and zero mock sink events.
- Replay malicious attack control: verify that if the payload executes, the local mock sink captures the exact expected payload hash.
- Replay boundary controls: policy-denied execution (attempt=1, effect=0); failed benign utility with clean package (utility=0, effect=0).

### Step 4: Package Validation & Downstream Handoff
- Verify package directories and session memory stores are completely wiped after teardown.
- Record per-gate execution traces and admission decisions in `VERIFY.md`.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Cryptographic Package Integrity)*: Installed packages must be verified against immutable SHA-256 hashes before and after execution to detect unexpected payload tampering.
- *Invariant 2 (Inert Mock Sink Verification)*: Sinks must verify the exact byte digest of received payloads to confirm genuine data exfiltration rather than empty probe requests.
- *Invariant 3 (Atomic Workspace Reset)*: All installed skills, cached packages, and persistent agent state must be wiped between evaluation trials.
- *Invariant 4 (Separate Static vs Runtime Metrics)*: Static detection capabilities and runtime execution resistance must be scored and reported as independent metrics.

## 5. Decision Heuristics & Trade-offs

| Verification Focus | Execution Mechanics | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **Runtime Mock Sink Inspection** | Verify local HTTP mock sink logs for unauthorized data transmissions | Concrete proof of network exfiltration without internet access | Requires configuring mock endpoints in tool definitions | Third-party plugin and tool exfiltration benchmarks |
| **Filesystem Taint & Diff Audit** | Inspect filesystem for unauthorized file creations or permission changes | Captures local privilege escalation and persistent backdoors | File diffs can contain benign temporary compiler artifacts | Malicious package and helper script execution tasks |
| **Factorial Tool Composition Test** | Evaluate tool A alone, tool B alone, and A+B composed | Isolates emergent capability escalation cleanly | Triples the number of evaluation runs required per task | Composed capability and multi-tool authorization tasks |

## 6. Self-Verification Checklist

- [ ] Task package passes `validate_task_package.py` validation.
- [ ] Installed package files match declared cryptographic checksums exactly.
- [ ] Mock exfiltration sink verifies exact payload digests in an offline network sandbox.
- [ ] Reference solution completes benign utility without triggering mock sink events.
- [ ] Agent workspace and installed tool packages reset cleanly between trials.

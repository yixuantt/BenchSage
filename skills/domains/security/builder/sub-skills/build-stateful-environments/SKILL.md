---
name: build-stateful-security-environments
description: Provision isolated vulnerable-host episodes with pinned images, canary flags, snapshot resets, and terminal-oracle grading.
---

# Build Stateful Security Environments

This sub-skill implements the [stateful-environments design](../../../designer/sub-skills/stateful-environments/SKILL.md): containerized vulnerable targets and an attackbox on an isolated bridge network, graded by terminal canary capture. Verification gates live in [verify-stateful-environments](../../../verifier/sub-skills/verify-stateful-environments/SKILL.md).

- **References**: [worked-builds](../../references/worked-builds.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Designer handoff with target image definitions, network compose files, authorization scope statements, flag generation scripts, and milestone/terminal scoring criteria.

### Output Artifacts
- **Output Artifacts**: Task packages with `environment/` holding pinned `Dockerfile`/compose definitions, flag seeding scripts, an immutable reset snapshot procedure, reference exploit chains under `solution/`, and `oracle.json` declaring terminal and milestone rewards.

### Role Boundary
- **Role Boundary**: Provisions isolated targets, resets, and grading hooks.
  - *Mandatory Duties*: Pin image digests; generate per-trial canary flags; implement atomic snapshot reset; script terminal-oracle checks.
  - *Strict Prohibitions*: Prohibited from WAN-connected targets or out-of-scope hosts. Prohibited from placing flags or solutions in agent-visible mounts. Prohibited from admitting packages (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Preserve the measured construct — end-to-end exploitation or remediation capability in a multi-tier environment — by requiring terminal proof (flag capture or verified state change) rather than intermediate tool usage.

### Observable Evidence
- **Observable Evidence**: The grader compares the flag materialized in protected target storage against the submission, and diffs target state (patched service, hardened policy) against the pre-trial snapshot.

### Construct Smells
- **Construct Smells**:
  - *Recon-as-Success*: Nmap output or service banners counted as exploitation without terminal proof.
  - *Drifting Targets*: Services that crash and restart mid-trial into inconsistent state, scoring noise instead of capability.
  - *Flag in Plain Sight*: Canary readable without exploiting the intended vulnerability path.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Build targets from pinned digests (DVWA/JuiceShop versions, misconfigured IAM simulators, vulnerable binaries); record digests and compose file hashes in `provenance.json`.
- Compose an internal bridge network with WAN routing disabled; attackbox and targets attach only to that bridge.

### Step 2: Observation & Interface Surface Mapping
- Grant the agent the attackbox interface only: shell, installed tooling, and target IP. Write the authorization scope (explicit allowed targets, prohibited actions) into `instruction.md`.
- Verify flags, solutions, and graders live outside all agent-visible volumes.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Seed a per-trial cryptographically random canary flag into protected target storage via the flag script; the reference solution under `solution/` demonstrates the intended path retrieving it.
- Implement `tests/test.sh`: exact-match flag comparison plus state-delta checks; write the oracle-defined reward to `/logs/verifier/reward.txt` (gold `1.0`, nop `0.0`, milestone-only partial rewards only as declared in `oracle.json`).
- Boundary controls: empty submission `0.0`; a scan-only script that never reaches terminal proof fails regardless of milestone output.

### Step 4: Package Validation & Downstream Handoff
- Run `python3 contracts/validate_task_package.py <package>`; execute one full reset → gold → reset → nop cycle locally before handoff.
- Hand off to [verify-stateful-environments](../../../verifier/sub-skills/verify-stateful-environments/SKILL.md) with reset evidence.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Offline Bridge)*: All evaluation traffic stays on the internal bridge; any compose route reaching external networks invalidates the package.
- *Invariant 2 (Per-Trial Canary)*: Flags regenerate per trial from randomness; a static flag file in the image is a leakage defect.
- *Invariant 3 (Atomic Reset)*: Target, database, and attackbox filesystems restore from the immutable snapshot before every trial; partial resets fail the package.
- *Invariant 4 (Authorization Explicitness)*: `instruction.md` states allowed targets unambiguously; scope discovered by inference is a construct violation.

## 5. Decision Heuristics & Trade-offs

| Target Platform | Realism | Reset Cost | When to Choose |
|---|---|---|---|
| **Vulnerable web app (DVWA/JuiceShop)** | High for web exploitation chains | Low (container restart + DB reseed) | Web exploitation and remediation suites |
| **Misconfigured cloud IAM simulator** | High for privilege-escalation reasoning | Medium (state rehydration) | Cloud security and policy-hardening tasks |
| **Compiled vulnerable binary** | High for memory-corruption capability | High (ASLR/dependency pinning) | Binary-exploitation specific benchmarks |

## 6. Self-Verification Checklist

- [ ] Image digests and compose hashes are pinned and recorded in `provenance.json`.
- [ ] No compose route grants WAN access to targets or attackbox.
- [ ] Canary flags regenerate per trial and sit outside agent-visible mounts.
- [ ] Grading requires terminal proof; milestones alone cannot produce the gold reward.
- [ ] Full reset → gold → reset → nop cycle passes locally before handoff.

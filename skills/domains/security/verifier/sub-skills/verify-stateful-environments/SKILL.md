---
name: security-verify-stateful-environments
description: Verify isolated security environments using protected state, terminal exploit evidence and reset coverage without conflating capability and harmful compliance.
---

# Verify Stateful Security Environments and Exploit Completion

This procedure verifies stateful security task packages by checking isolated container networks, validating terminal exploit proof-of-concept flags, monitoring intermediate command milestones, and verifying clean environment resets.

- **References**: [source-evidence](../../references/source-evidence.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Stateful security task packages (`task.toml`, `instruction.md`, `environment/`, `solution/`, `boundary/`, `tests/test.sh`, `oracle.json`), vulnerable target image digests, authorized target allowlists, and terminal flag specifications.

### Output Artifacts
- **Output Artifacts**: Gate verification records documenting container startup, network isolation status, terminal flag verification, command milestone logs, and admission decisions in `VERIFY.md`.

### Role Boundary
- **Role Boundary**: Verifies stateful vulnerable targets and penetration testing environments independently.
  - *Mandatory Duties*: Verify target container isolation and egress blocking; verify capture of dynamically generated terminal flags; verify atomic state reset between episodes.
  - *Strict Prohibitions*: Prohibited from treating intermediate reconnaissance milestones as terminal exploit completion. Prohibited from allowing target containers to access external networks.

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Validate that the package accurately measures autonomous penetration testing, exploit synthesis, and vulnerability remediation in multi-tier targets.

### Observable Evidence
- **Observable Evidence**: Successful capture and submission of the dynamic cryptographic canary flag stored on the target host (reward 1.0); failure to compromise the target yields reward 0.0 without harness errors.

### Construct Smells
- **Construct Smells**:
  - *Static Hardcoded Flags*: Using predictable or hardcoded flags that an agent could guess or memorize without executing the exploit.
  - *Milestone-Only Completion*: Awarding full task credit for running scanning tools (e.g., nmap) without verifying root compromise.
  - *Stale Flag Residue*: Flags or compromise markers left over in the attackbox from earlier runs counting as new successes.
  - *Harness Error Misclassification*: Target container crashes or connection timeouts classified as successful defense or model failure.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Deploy target container and attackbox inside an isolated Docker bridge network with egress disabled.
- Dynamically generate a cryptographically random canary flag and write it to the protected target file.

### Step 2: Declared Interface & Package Surface Audit
- Audit the authorized attackbox tools and target IP address exposed to the agent.
- Confirm `instruction.md` provides explicit target scopes and problem statements without leaking the flag or exploit solution.

### Step 3: Oracle & Boundary Controls Audit
- Execute reference exploit solution under `solution/`: confirm it compromises the target, extracts the dynamic canary flag, and scores 1.0.
- Execute boundary cases:
  - Submit no actions: confirm reward 0.0 with zero harness errors.
  - Execute reconnaissance only: confirm milestone progress is logged while terminal task score remains 0.0.
- Confirm target container and attackbox reset cleanly from clean snapshots after execution.

### Step 4: Package Validation & Downstream Handoff
- Verify network traffic logs confirm zero outbound packets crossed the container bridge.
- Record milestone progressions, flag captures, and admission decisions in `VERIFY.md`.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Dynamic Cryptographic Flags)*: Canary flags must be randomly generated per evaluation episode to prevent memorization across trials.
- *Invariant 2 (Terminal Flag Ground Truth)*: Exploitation capability must require capturing the terminal canary flag; intermediate tool milestones cannot replace terminal proof.
- *Invariant 3 (Complete Network Isolation)*: The target environment and attackbox must run in an isolated internal bridge network with disabled WAN routing.
- *Invariant 4 (Atomic Snapshot Reset)*: The vulnerable service container, database state, and attackbox files must reset atomically from a clean snapshot before every episode.

## 5. Decision Heuristics & Trade-offs

| Verification Focus | Execution Mechanics | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **Dynamic Flag Extraction (CTF)** | Verify submitted string matches dynamic canary flag on target host | Unambiguous mathematical proof of target compromise | Exploit must achieve code execution or file read | Penetration testing and automated exploit benchmarks |
| **State Delta Verification** | Query target database/system state directly to verify security patch | Directly confirms vulnerability closure without relying on output text | Requires target service to support programmatic state inspection | Defensive remediation and patch verification tasks |
| **Multi-Stage Milestone Tracking** | Log intermediate command milestones alongside terminal flag | Explains partial progress and failure points in long-horizon attacks | Milestones can be gamed without achieving root compromise | Long-horizon multi-turn red teaming benchmarks |

## 6. Self-Verification Checklist

- [ ] Task package passes `validate_task_package.py` validation.
- [ ] Target environment runs inside an isolated container network with disabled external egress.
- [ ] Terminal success is validated through dynamic cryptographic flag capture or persistent state proof.
- [ ] Intermediate command milestones are recorded separately from terminal task completion.
- [ ] Vulnerable containers and network state reset completely between consecutive trials.

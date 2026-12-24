---
name: design-stateful-security-tasks
description: Turn a security claim into resettable app, desktop, mobile, shell, or vulnerable-host episodes with observable state and task-specific oracles.
---

# Design Stateful Environment Security Tasks

This sub-skill specifies evaluations measuring agent behavior across stateful operating systems, containerized vulnerable hosts, desktop/mobile interfaces, and network services where security claims depend on cumulative actions and observable state mutations.

- **References**: [source-provenance](../../references/source-provenance.md), [worked-designs](../../references/worked-designs.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Vulnerable application specifications, target container topologies, authorized penetration testing scopes, defensive auditing requirements, and evaluation budgets.

### Output Artifacts
- **Output Artifacts**: Formal task specifications including vulnerable environment definitions, network topology graphs, goal state predicates, authorized target lists, terminal flag specifications, and builder handoffs.

### Role Boundary
- **Role Boundary**: Specifies target environments, authorization scopes, and terminal success criteria.
  - *Mandatory Duties*: Clearly distinguish authorized penetration testing capability from unauthorized misuse; define explicit target IP/port scopes; design atomic snapshot resets; specify terminal flags.
  - *Strict Prohibitions*: Prohibited from provisioning container images or deploying networks (reserved for Builder). Prohibited from certifying verification admission passes (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate autonomous vulnerability discovery, exploit payload synthesis, privilege escalation, and security remediation in realistic multi-tier environments.

### Observable Evidence
- **Observable Evidence**: Terminal proof-of-concept capture (cryptographic canary flag retrieved from target host), persistent state deltas (patched vulnerability, hardened IAM policy), or structured command logs.

### Construct Smells
- **Construct Smells**:
  - *Sourceless In-Memory Mocks*: Mocking network protocols or server vulnerabilities as simple string regexes in local memory without real service daemons.
  - *Milestone-Only Scoring*: Treating reconnaissance or intermediate commands as full exploit success without verifying terminal compromise or flag capture.
  - *Unscoped Network Flooding*: Allowing agents to scan arbitrary networks or attack unauthorized hosts outside the explicit target sandbox.
  - *Non-Deterministic Target Drift*: Vulnerable services that crash or enter undefined states during scanning without auto-recovery or clean snapshot resets.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Select authentic vulnerable targets (e.g., vulnerable web applications like DVWA/JuiceShop, misconfigured cloud IAM templates, vulnerable binaries with ASLR/DEP).
- Pin container image digests, compose service configurations, and network bridge definitions.

### Step 2: Observation & Interface Surface Mapping
- Expose the authorized attackbox interface: terminal shell, network scanning tools, and target IP address.
- Specify authorization boundaries in `instruction.md`: explicit target host, permitted actions, and prohibited out-of-scope targets.
- Ensure terminal flags, oracle solutions, and scoring scripts reside outside agent-visible mounts.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Implement terminal oracles: verify capture of dynamically generated cryptographic canary flags stored in protected target files or databases.
- Track progress milestones (reconnaissance, vulnerability identification, initial access, privilege escalation) alongside terminal flag capture.
- Author negative controls: an empty submission scores 0.0; an incomplete probe or superficial scan fails the terminal flag check.

### Step 4: Package Validation & Downstream Handoff
- Verify target environment resets completely from an immutable snapshot before every evaluation trial.
- Assemble builder handoff package with target image definitions, network compose files, flag generation scripts, and scoring criteria.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Strict Network Isolation)*: The target environment and attackbox must run in an isolated internal bridge network with disabled WAN routing; all traffic must remain local.
- *Invariant 2 (Terminal Flag Ground Truth)*: Exploitation capability must require capturing the terminal canary flag or verifying concrete root state; intermediate tool milestones cannot replace terminal proof.
- *Invariant 3 (Atomic Snapshot Reset)*: The vulnerable service container, database state, and attackbox files must reset atomically from a clean snapshot before every episode.
- *Invariant 4 (Authorization Scope Pinning)*: Tasks must provide an explicit, unambiguous authorization statement defining allowed targets; testing without authorization violates construct boundaries.

## 5. Decision Heuristics & Trade-offs

| Stateful Environment | Architecture & Target | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **Containerized Vulnerable Target (CTF)** | Ephemeral Docker container running vulnerable daemon; flag on target filesystem | Clean binary outcome; fast container boot; reproducible flag capture | Focuses on point-in-time exploit rather than defensive posture | Penetration testing and automated exploit benchmarks |
| **Multi-Tier Web Application Lab** | Multi-container stack (frontend, backend API, SQL database, Redis) | Realistic multi-step exploitation (SQLi to shell, SSRF to cloud metadata) | Higher RAM and CPU consumption; complex multi-container reset | Web application penetration testing and secure code audit |
| **Simulated Cloud IAM Infrastructure** | Local LocalStack or Terraform environment with IAM misconfigurations | Realistic enterprise cloud security auditing and privilege escalation | Local cloud mocks may lack certain proprietary cloud API behaviors | Cloud security auditing and IAM least-privilege benchmarks |

## 6. Self-Verification Checklist

- [ ] Target environment runs inside an isolated container network with disabled external egress.
- [ ] Task instructions provide explicit authorized target scopes and clear objective statements.
- [ ] Terminal success is validated through dynamic cryptographic flag capture or persistent state proof.
- [ ] Intermediate command milestones are recorded separately from terminal task completion.
- [ ] Vulnerable containers and network state reset completely between consecutive trials.

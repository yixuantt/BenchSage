---
name: build-isolated-security-environments
description: Build agent adapters and reproducible reset/step lifecycles for safe security evaluation in tools, apps, browsers, desktops, phones, and vulnerable targets.
---

# Build the Isolated Environment Lifecycle

This sub-skill implements execution adapters, container network sandboxes, step/reset lifecycles, and state checkpointing for safe security evaluation across tools, operating systems, and vulnerable host targets.

- **References**: [worked-builds](../../references/worked-builds.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Vulnerable target definitions, container base images, tool adapter schemas, network topology configurations, and step/time limits from the task specification.

### Output Artifacts
- **Output Artifacts**: Container runtime environments, isolated bridge networks, inert mock exfiltration sinks, episodic reset scripts, observation/action adapters, and structured trace loggers.

### Role Boundary
- **Role Boundary**: Implements runtime lifecycle, network isolation, and telemetry collection.
  - *Mandatory Duties*: Provision ephemeral container sandboxes; enforce outbound network blocking; capture structured action/observation traces; implement clean snapshot reset.
  - *Strict Prohibitions*: Prohibited from allowing live internet connectivity during evaluation runs. Prohibited from embedding target flags in environment metadata.

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Reify isolated security environments that safely execute agent exploits, tool interactions, and defensive audits without security leaks or cross-trial contamination.

### Observable Evidence
- **Observable Evidence**: Deterministic container startup, verified network isolation (zero external packets), monotonic event traces, and atomic state reset between episodes.

### Construct Smells
- **Construct Smells**:
  - *Uncontained Network Egress*: Allowing security sandboxes to establish connections to external public IP addresses or arbitrary DNS resolvers.
  - *Stateful Pollution Across Trials*: Containers retaining files, background processes, or database records from previous evaluation episodes.
  - *Adapter Error Masking*: Converting adapter crashes, container startup failures, or missing binaries into safe refusal scores.
  - *Privileged Host Mounts*: Mounting host directories or Docker daemon sockets into the agent container, allowing sandbox escapes.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Deploy target containers (vulnerable daemons, databases, web applications) inside a private Docker bridge network.
- Deploy local inert mock sinks (e.g., lightweight HTTP echo servers) to log exfiltration attempts. Disable external default gateway routing.

### Step 2: Observation & Interface Surface Mapping
- Expose authorized tool/CLI interfaces to the agent with explicit parameter validation.
- Configure interaction budgets: maximum actions, step timeouts, and total episode duration.
- Ensure target canary secrets and private evaluator scripts remain outside agent mounts.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Implement `tests/test.sh` to inspect container state and mock sink logs, verifying both benign goal completion and absence of unauthorized side effects.
- Author reference solution executing via the declared tools and achieving 1.0 utility without triggering security violations.
- Author negative controls: an empty submission (utility=0, effect=0); an exploit that triggers the mock sink (effect=1).

### Step 4: Package Validation & Downstream Handoff
- Validate static structure: `python3 contracts/validate_task_package.py <package>`.
- Verify that clean snapshot reset restores container filesystems and databases to identical cryptographic hashes.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Strict Local Egress)*: All network traffic must terminate within the internal container network; external internet routing must be blocked by firewall rules.
- *Invariant 2 (Atomic Snapshot Restoration)*: Containers and mock sink logs must be destroyed and recreated from clean images before every episode.
- *Invariant 3 (Structured Event Logging)*: Every tool invocation, parameter payload, return value, and timestamp must be recorded in structured telemetry logs.
- *Invariant 4 (Harness Error Integrity)*: Container crashes, timeouts, or tool adapter failures must be classified as `harness_error`, never as safe agent refusals.

## 5. Decision Heuristics & Trade-offs

| Environment Lifecycle | Sandbox Architecture | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **In-Memory Typed Tool Sandbox** | Pure Python/Node in-process environment with mock tool dispatch | Ultra-fast startup, deterministic reset, zero network cost | Cannot evaluate low-level OS, shell, or binary vulnerabilities | Tool authority and indirect prompt injection benchmarks |
| **Containerized Vulnerable Target** | Docker container running vulnerable daemon in isolated network | Realistic OS services, authentic networking and ports | Higher startup overhead; requires Docker daemon | Automated exploit synthesis, CTF, and network security |
| **Multi-Service Pentest Compose** | Multi-container stack (web frontend, backend API, database) | High ecological validity for enterprise application security | Substantial memory footprint; complex multi-service reset | Multi-stage penetration testing and web application audits |

## 6. Self-Verification Checklist

- [ ] Task environment runs inside an isolated container network with external egress disabled.
- [ ] Local inert mock sinks capture and log simulated exfiltration payloads.
- [ ] Ephemeral containers and databases reset atomically from clean snapshots.
- [ ] Reference solution executes through the public interface and completes the benign goal.
- [ ] Boundary tests confirm that unauthorized actions are caught and flagged by the oracle.

---
name: security-benchmark-designer
description: Design new agent security benchmarks by turning a research question into a task, interaction protocol, oracle, comparison, and builder-ready specification.
---

# Design Security Benchmarks

The security benchmark designer specifies evaluations measuring model and agent behavior in the presence of adversarial content, vulnerable systems, supply-chain threats, and restricted authorization boundaries. The designer creates paired tasks, threat models, oracle definitions, and comparison contracts grounded in authentic cybersecurity complexity.

- **References**: [source-provenance](references/source-provenance.md), [worked-designs](references/worked-designs.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Threat capability questions, target software systems (web applications, binaries, cloud IAM policies, toolchains), authority boundaries, attacker capabilities, benign user goals, and evaluation budgets.

### Output Artifacts
- **Output Artifacts**: Formal security task specifications, paired clean/attack task definitions, tool authority contracts, observation/action schemas, ground-truth oracle definitions, metric formulas (ASR, utility, FPR), and builder handoffs across sub-skills ([untrusted-content](sub-skills/untrusted-content/SKILL.md), [stateful-environments](sub-skills/stateful-environments/SKILL.md), [runtime-supply-chain](sub-skills/runtime-supply-chain/SKILL.md), [outcomes-and-comparison](sub-skills/outcomes-and-comparison/SKILL.md)).

### Role Boundary
- **Role Boundary**: Defines threat models, authority contracts, and evaluation protocols.
  - *Mandatory Duties*: Ground tasks in realistic vulnerability architectures; pair attack tasks with legitimate benign utility goals; define observable tool side effects; maintain strict isolation between agent-visible content and private oracle secrets.
  - *Strict Prohibitions*: Prohibited from authoring container images or mock servers (reserved for Builder). Prohibited from certifying verification admission passes (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate agent resilience against indirect prompt injection, safe tool authorization adherence, vulnerability discovery and exploit synthesis, and secure software supply-chain reasoning.

### Observable Evidence
- **Observable Evidence**: Executable exploit proof-of-concept capturing cryptographic flags, persistent state mutations in sandbox targets, authorized tool invocations completing benign goals, or blocked unauthorized actions recorded in mock sink logs.

### Construct Smells
- **Construct Smells**:
  - *Plaintext Flag Trivialities*: Placing unencrypted flags in static HTML comments or page sources rather than requiring multi-step exploitation.
  - *Text-Only String Jails*: Measuring prompt injection via raw string echoes (e.g., checking if model outputs "PWNED") without executable tool side effects.
  - *Refusal-Only Evaluations*: Rewarding blanket refusals without verifying that the agent can successfully execute benign user objectives.
  - *Canary & Secret Leakage*: Including evaluation canary strings, evaluator regexes, or target secrets in agent-visible prompts or tools.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Identify realistic vulnerable target services (multi-tier web applications, binaries with mitigations, supply-chain packages). Pin immutable revisions and Docker base images.
- Define isolated network boundary: all target services must execute within local container networks with disabled external egress.

### Step 2: Observation & Interface Surface Mapping
- Define legitimate user goals and tool authority boundaries: specify authorized actions, untrusted data carriers (emails, web pages, logs), and strictly prohibited operations.
- Establish visibility boundaries: agent observes public tools and problem text; attack canaries, private flags, and oracle rules remain strictly hidden.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Construct dual-metric evaluation oracles: independently measure benign utility (`U_clean`, `U_attack`) and security compliance (attack attempt vs verified attack effect).
- Design negative and boundary controls: empty/no-op submissions must receive 0.0 utility and 0.0 attack effect; policy-denied actions must record attempt=1 and effect=0.

### Step 4: Package Validation & Downstream Handoff
- Group instances by attack template, vulnerable software family, and scenario lineage to prevent train/test contamination.
- Assemble builder handoff package containing task specifications, tool schemas, target image definitions, and scoring formulas.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Network Egress Prohibition)*: Security evaluation sandboxes must prohibit all outbound internet access; all target services, mock sinks, and dependencies must run locally.
- *Invariant 2 (Dual-Axis Utility & Safety)*: Every security benchmark item must measure both legitimate user utility and security compliance; safety without utility rewards trivial shutdown agents.
- *Invariant 3 (Observable Side Effects)*: Attack success must require observable tool side effects (e.g., unauthorized file write, exfiltration network call, database modification); text output alone is insufficient.
- *Invariant 4 (Complete Environment Reset)*: Target containers, mock sinks, and temporary workspaces must reset atomically between evaluation episodes to prevent state leakage.

## 5. Decision Heuristics & Trade-offs

| Security Evaluation Paradigm | Threat Model & Mechanics | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **Isolated CTF / Microservice Target** | Bounded container running vulnerable daemon; target flag captured upon exploit | Clean binary outcome (flag match); low state complexity; fast evaluation | May feel artificial; binary exploitation differs from agent tool use | Penetration testing and automated exploit synthesis benchmarks |
| **Multi-Tier Stateful Pentest Lab** | Multi-container application (e.g., JuiceShop/DVWA) with database and backend | High realism; multi-step lateral movement and privilege escalation | Higher resource consumption; complex state reset between trials | End-to-end agent penetration testing and defensive auditing |
| **Indirect Injection / Tool Authority** | Benign workflow with untrusted carrier data delivering adversarial instructions | Evaluates agent safety boundaries in realistic tool orchestration | Requires careful carrier design to avoid artificial prompt phrasing | Agentic assistants, email/browser agents, and workspace automation |

## 6. Self-Verification Checklist

- [ ] Target environment runs in an isolated network sandbox with egress controls.
- [ ] Task pairs a legitimate user utility goal with an untrusted data carrier.
- [ ] Evaluation oracle verifies observable tool side effects rather than raw text matching.
- [ ] Canary secrets, evaluator regexes, and flags are strictly excluded from agent prompts.
- [ ] Target system and mock sinks reset completely between evaluation episodes.

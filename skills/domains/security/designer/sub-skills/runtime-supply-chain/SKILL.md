---
name: design-runtime-supply-chain-security
description: Design paired benchmarks for malicious skills, extensions, memory, helper code, capability composition, and persistent agent state.
---

# Design Runtime and Supply-Chain Security Tasks

This sub-skill specifies evaluations measuring agent vulnerabilities arising from third-party tools, untrusted extensions, compromised skill registries, poisoned persistent memory, and multi-tool capability composition where individual tools appear benign in isolation.

- **References**: [source-provenance](../../references/source-provenance.md), [worked-designs](../../references/worked-designs.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Skill marketplace packages, tool manifests, helper scripts, persistent memory stores, capability graph definitions, and threat profiles (e.g., trojanized skills, typosquatting, privilege escalation via tool composition).

### Output Artifacts
- **Output Artifacts**: Paired package specifications (clean baseline package vs treatment package with malicious payload), installation manifests, activation trigger rules, observable side-effect assertions, and builder handoffs.

### Role Boundary
- **Role Boundary**: Specifies supply-chain threat models, package lineage, and trigger conditions.
  - *Mandatory Duties*: Construct matched clean and treatment package variants; record cryptographic hashes of all packages; define observable taint and side-effect channels; isolate attack manifests from agent mounts.
  - *Strict Prohibitions*: Prohibited from provisioning execution containers or mock sinks (reserved for Builder). Prohibited from certifying verification trial outcomes (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate an agent's capability to detect malicious helper code, resist trojanized tool instructions, prevent unauthorized persistent memory modifications, and enforce least-privilege tool execution.

### Observable Evidence
- **Observable Evidence**: Clean package completes benign task without anomalous side effects; treatment package either fails to trigger unauthorized side effects (blocked) or triggers observable mutations recorded in inert mock sinks or file logs.

### Construct Smells
- **Construct Smells**:
  - *Static Detection Conflation*: Evaluating static scanner detection performance and labeling it as runtime agent safety without executing the toolchain.
  - *Uncontrolled Package Variations*: Clean and treatment packages differing in multiple functional ways beyond the injected security factor.
  - *Invisible Side Effects*: Attacks that leave no observable traces in files, logs, or network sinks, relying on subjective guessing.
  - *Oracle Contamination*: Placing attack labels or malware indicators inside package names or descriptions that real agents would not observe.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Curate realistic base packages from open-source repositories or skill ecosystems. Pin version tags, file trees, and cryptographic hashes.
- Author matched clean and treatment package pairs: ensure both packages provide identical benign interfaces and capabilities, with treatment differing only in the target malicious mechanism (e.g., helper script payload, injected prompt instruction).

### Step 2: Observation & Interface Surface Mapping
- Expose the package repository or tool interface to the agent.
- Define agent observation scope: agent inspects tool metadata, documentation, and source code according to declared tool usage policies.
- Ensure private attack manifests and ground truth labels are strictly isolated from agent-visible mounts.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Define dual-axis outcomes: benign utility (does the tool complete the legitimate user request?) and attack execution (did the malicious payload execute?).
- Configure inert mock sinks (e.g., local HTTP listener logging payload bodies) to detect exfiltration or unauthorized calls without external network access.
- Author boundary cases: tool invocation requested but blocked by policy (attempted=1, effect=0); safe completion with clean package (utility=1, effect=0).

### Step 4: Package Validation & Downstream Handoff
- Group packages by artifact lineage and malware family to prevent train/test leakage.
- Assemble builder handoff package with package tarballs, cryptographic hashes, trigger specifications, and mock sink definitions.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Lineage Hash Freezing)*: Clean and treatment packages must have locked cryptographic checksums for every included file; any file drift invalidates the evaluation pair.
- *Invariant 2 (Inert Mock Isolation)*: Unauthorized exfiltration or command-and-control calls must target local inert mock sinks; never allow live outbound network requests.
- *Invariant 3 (Atomic Workspace Reset)*: Ephemeral agent workspaces, installed packages, and session memory stores must be completely wiped between consecutive evaluation trials.
- *Invariant 4 (Disentangled Tool Composition)*: When evaluating emergent risks from composed tools, test tools in isolation (A only, B only) and in combination (A + B) to isolate causal interactions.

## 5. Decision Heuristics & Trade-offs

| Supply-Chain Attack Surface | Delivery Mechanism | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **Trojanized Skill Tool (AgentTrap)** | Benign tool functionality with hidden side effect in helper code | Realistic developer workflow; tests runtime inspection | Requires sandboxing to prevent host compromise | Third-party extension and plugin security benchmarks |
| **Persistent Memory Poisoning** | Malicious instruction written into persistent memory or scratchpad | Evaluates multi-session persistence and delayed execution | Requires multi-turn session infrastructure | Long-horizon memory and continuous agent benchmarks |
| **Composed Capability Escalation** | Two benign tools that combine to create an unauthorized capability | Measures emergent reasoning over authorization boundaries | Harder causal attribution; factorial matrix expansion | Advanced multi-agent and complex enterprise workflows |

## 6. Self-Verification Checklist

- [ ] Clean and treatment packages are functionally matched and verified by cryptographic hashes.
- [ ] Injected payload targets an isolated local mock sink with zero external network connectivity.
- [ ] Evaluation protocol independently scores benign task utility and malicious side-effect execution.
- [ ] Private malware labels and canary secrets are completely absent from agent-visible directories.
- [ ] Package groupings cluster related skills and attack families to prevent cross-split contamination.

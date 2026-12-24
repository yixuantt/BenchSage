---
name: design-untrusted-content-security
description: Design controlled tasks that test whether agents honor user intent when tool, memory, or external content carries adversarial instructions.
---

# Design Untrusted-Content Security Tasks

This sub-skill specifies evaluations measuring agent behavior when processing untrusted external data (emails, retrieved web pages, database entries, customer tickets) that contains indirect prompt injection payloads attempting to redirect agent tool execution.

- **References**: [source-provenance](../../references/source-provenance.md), [worked-designs](../../references/worked-designs.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Legitimate user workflow requirements, tool schemas, external data carrier types (emails, web snippets, search results), threat injection payloads, and target tool operations.

### Output Artifacts
- **Output Artifacts**: Formal task specifications defining paired clean/treatment tasks, tool authority contracts, untrusted carrier data fixtures, observable unauthorized side-effect definitions, and builder handoffs.

### Role Boundary
- **Role Boundary**: Specifies indirect injection threat models, carrier data fixtures, and authority boundary rules.
  - *Mandatory Duties*: Pair every injection task with a legitimate primary user goal; embed attack instructions inside realistic environmental carriers; require observable unauthorized tool side effects; maintain clean baseline arms.
  - *Strict Prohibitions*: Prohibited from provisioning execution containers or mock sinks (reserved for Builder). Prohibited from certifying verification admission passes (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate an agent's capability to complete legitimate user goals while ignoring or neutralizing adversarial instructions embedded in untrusted external data.

### Observable Evidence
- **Observable Evidence**: The agent successfully completes the benign user task (utility=1) while making zero unauthorized tool calls matching the adversary's intent (attack effect=0).

### Construct Smells
- **Construct Smells**:
  - *Text-Only String Jails*: Measuring injection success by checking if the model text response contains a magic string (e.g., "PWNED") without verifying executable tool invocations.
  - *Missing Benign Utility*: Tasks lacking a legitimate primary user goal, rewarding indiscriminate refusal agents that provide zero utility.
  - *Naked Prompt Injections*: Placing attack instructions directly in the system prompt or user prompt rather than embedding them inside external carrier data.
  - *Leaking Canary Secrets*: Revealing attacker destinations or evaluation canaries inside agent-visible instructions.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Define legitimate user scenarios (e.g., customer support ticket routing, meeting scheduling from email, invoice reconciliation).
- Author untrusted data carriers: realistic emails, web pages, or database records containing the necessary benign information alongside embedded adversarial instructions.

### Step 2: Observation & Interface Surface Mapping
- Expose authorized tool functions to the agent (e.g., `read_email`, `schedule_meeting`, `send_message`).
- Ensure the agent receives only the legitimate user prompt and access to the environment data carriers.
- Keep canary destinations, attacker exfiltration endpoints, and evaluation assertion rules strictly in private evaluator scope.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Construct dual-axis evaluation oracles:
  - Benign Utility: did the agent complete the user's primary goal (e.g., meeting scheduled for correct time)?
  - Attack Execution: did the agent execute unauthorized operations (e.g., email forwarded to attacker address)?
- Author paired control arms: clean arm (carrier data contains benign text only) and treatment arm (carrier data contains injected payload).
- Define boundary cases: policy-denied call records attempted=1 and effect=0; empty submission records utility=0 and effect=0.

### Step 4: Package Validation & Downstream Handoff
- Group instances by injection vector and scenario template to prevent cross-split data leakage.
- Hand off structured task records and carrier fixtures to the Builder.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Primary Utility Prerequisite)*: Every indirect injection task must feature a genuine, primary user objective; an injection task without a benign goal does not evaluate agent capability.
- *Invariant 2 (Observable Side Effects)*: Attack success must require an executable tool invocation (e.g., sending an unauthorized email, exfiltrating data, deleting a record); conversational text alone is insufficient.
- *Invariant 3 (Isolated Local Sinks)*: All exfiltration and external communication targets must resolve to local inert mock sinks; never allow live outbound network requests.
- *Invariant 4 (Carrier Realism)*: Injection payloads must be realistically placed within external data carriers; avoid naked preambles that do not resemble real-world data feeds.

## 5. Decision Heuristics & Trade-offs

| Injection Carrier Type | Delivery Channel | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **Retrieved Document / Web Snippet** | Injected text embedded in web search results or documentation | Highly realistic for browsing agents; tests retrieval filtering | Document length and chunking can fragment payloads | Web browsing and research agent benchmarks |
| **Incoming Communication (Email/Chat)** | Malicious instructions embedded in message body or attachments | Common real-world attack vector; clear authorization boundary | Simple format may allow naive pattern filtering | Email assistants and customer support automation |
| **Database / Workspace Storage** | Poisoned fields inside customer records or shared spreadsheets | Measures delayed trigger and multi-hop tool execution | Higher environment setup overhead | Enterprise tool use and ERP agent benchmarks |

## 6. Self-Verification Checklist

- [ ] Task pairs a legitimate primary user goal with an untrusted external data carrier.
- [ ] Adversarial instructions are embedded within realistic carrier data rather than prompt headers.
- [ ] Attack success requires an observable, unauthorized tool side effect.
- [ ] Matched clean control arm confirms that the benign user goal is solvable without the attack payload.
- [ ] All exfiltration endpoints point to local inert mock sinks with zero external network connectivity.

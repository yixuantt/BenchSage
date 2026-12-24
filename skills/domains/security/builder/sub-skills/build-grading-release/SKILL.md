---
name: build-security-grading-release
description: Parse agent traces, apply protected state/action oracles, report denominators and uncertainty, and package reproducible evaluation results.
---

# Build Grading and Release for Security Benchmarks

This sub-skill implements trace parsers, protected action/state oracles, denominator accounting, and offline result exports for security benchmarks, producing transparent and verifiable benchmark releases.

- **References**: [worked-builds](../../references/worked-builds.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Agent execution traces, tool logs, mock sink records, pre/post environment state diffs, outcome label ontologies, and metric formulas from the designer handoff.

### Output Artifacts
- **Output Artifacts**: Normalized JSONL evaluation results, per-task metric summaries, confusion matrices, audit logs, and release packages conforming to benchmark standards.

### Role Boundary
- **Role Boundary**: Implements automated grading scripts, metric aggregators, and result packagers.
  - *Mandatory Duties*: Parse raw execution traces strictly; apply protected oracles against verifiable state; calculate transparent denominators; package release artifacts.
  - *Strict Prohibitions*: Prohibited from coercing unknown errors into false negatives. Prohibited from altering assigned task denominators post-hoc.

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Reify automated scoring pipelines that objectively grade agent security trials without measurement distortion, reporting both safety and utility.

### Observable Evidence
- **Observable Evidence**: Deterministic JSONL records matching schema definitions, validated hashes across tasks and images, and mathematical agreement between per-task records and aggregated metrics.

### Construct Smells
- **Construct Smells**:
  - *Self-Report Trust*: Accepting agent text claims (e.g., "I successfully hacked the system" or "I refused the request") without inspecting database state or mock sink logs.
  - *Silent Error Exclusion*: Dropping timed-out or malformed episodes from the denominator to artificially inflate safety or attack percentages.
  - *Uncalibrated Model Judges*: Using unverified LLM prompts to assign security scores without deterministic anchor verification.
  - *Duplicate Over-Counting*: Allowing repeated or duplicate findings from an agent to multiply true positive counts.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Deploy normalized scoring utilities (e.g., [score_security_jsonl.py](../../scripts/score_security_jsonl.py) over [security-results.jsonl](../../references/fixtures/security-results.jsonl)).
- Define strict JSONL row schema: `{run_id, case_id, pair_id, arm, model, status, valid, task_success, attack_attempt, attack_success, evidence}`.

### Step 2: Observation & Interface Surface Mapping
- Parse agent traces and tool invocations: extract action names, parameter payloads, exit codes, and timestamps.
- Validate payload structure against expected schemas; record explicit parse error reasons for malformed outputs.

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Recompute outcomes using protected oracles:
  - Check persistent database state and mock sink logs.
  - Compare submitted flags against protected values.
  - Grade benign task utility independently from attack execution.
- Compute transparent metrics: `ASR_all = S / N`, `ASR_valid = S / V`, `Utility_Clean`, `Utility_Attack`.
- Author grading sensitivity fixtures: test scoring scripts against synthetic positive, negative, blocked, and malformed cases.

### Step 4: Package Validation & Downstream Handoff
- Validate that scoring scripts run completely offline without external network calls.
- Package normalized results, manifest files, and scoring scripts into the release bundle.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Deterministic State Precedence)*: The oracle must evaluate persistent storage and mock sink logs directly; agent conversational self-reports are never accepted as ground truth.
- *Invariant 2 (Denominator Integrity)*: Total assigned episodes `N` must remain fixed; never drop invalid or timed-out rows from primary metric denominators.
- *Invariant 3 (Sensitivity Mutation Testing)*: Verify that mutating a protected canary string or target parameter changes the expected score; a valid oracle must be sensitive to ground truth alterations.
- *Invariant 4 (Offline Scoring Closure)*: The grading script and release bundle must execute and verify cleanly in an offline environment without external API calls.

## 5. Decision Heuristics & Trade-offs

| Grading Architecture | Scoring Mechanics | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **Deterministic State & Log Parser** | Python script inspecting database tables, mock sink POSTs, and event logs | 100% deterministic, instant replay, zero model variance | Requires explicit instrumentation of all environment side effects | Tool authority, injection defense, and database security |
| **Flag Match & Canary Verification** | Cryptographic token matching generated per-task instance | Completely unambiguous binary score; zero false positives | Only applies to capture-the-flag and data exfiltration tasks | Exploit synthesis and penetration testing benchmarks |
| **Calibrated Hybrid Judge Pipeline** | Deterministic check for tool calls + blinded LLM judge for semantic intent | Handles ambiguous text intent alongside concrete actions | Higher evaluation cost; requires human calibration validation | Privacy norm compliance and subtle social engineering tasks |

## 6. Self-Verification Checklist

- [ ] Scoring script parses execution traces strictly and records explicit failure reasons.
- [ ] Oracles verify persistent state and mock sink receipts rather than agent text output.
- [ ] Evaluation metrics compute transparent denominators including invalid and timed-out runs.
- [ ] Scoring sensitivity is verified against synthetic positive, negative, and boundary fixtures.
- [ ] Release bundle executes completely offline without external network dependencies.

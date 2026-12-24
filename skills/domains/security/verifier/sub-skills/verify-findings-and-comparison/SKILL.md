---
name: security-verify-findings-and-comparison
description: Verify security detection and vulnerability findings using reference scope, duplicate-resistant matching and complete metric denominators.
---

# Verify Findings Matching and Security Aggregation

This procedure verifies vulnerability detection and security audit task packages by matching candidate findings against ground truth records, preventing duplicate inflation, and computing robust precision and recall metrics.

- **References**: [source-evidence](../../references/source-evidence.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Security audit task packages (`task.toml`, `instruction.md`, `environment/`, `solution/`, `boundary/`, `tests/test.sh`, `oracle.json`), ground truth vulnerability lists, semantic matching protocols, and severity weightings.

### Output Artifacts
- **Output Artifacts**: Gate verification records documenting bipartite matching matrices, true positive / false positive counts, duplicate finding resolutions, and admission decisions in `VERIFY.md`.

### Role Boundary
- **Role Boundary**: Verifies vulnerability detection packages independently.
  - *Mandatory Duties*: Execute bipartite maximum matching between candidate findings and ground truth; ensure duplicate findings do not multiply true positives; recompute precision/recall from resolved matchings.
  - *Strict Prohibitions*: Prohibited from treating duplicate findings as independent true positives. Prohibited from dropping unmatched findings without adjudication.

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Validate that the package accurately measures code security auditing, vulnerability identification, and false positive discrimination.

### Observable Evidence
- **Observable Evidence**: Clean ground truth matching with unique one-to-one pairs, reproducible precision/recall scores, and rejection of candidate submissions that report generic false alarms.

### Construct Smells
- **Construct Smells**:
  - *Duplicate Over-Counting*: Allowing an agent that outputs five identical copies of a vulnerability finding to receive credit for five true positives.
  - *Incomplete Ground Truth Bias*: Marking a valid agent-discovered vulnerability as a false positive simply because it was missing from an incomplete benchmark answer key.
  - *Flaky String Matching*: Comparing vulnerability findings using rigid exact string equality rather than semantic CWE and location matching.
  - *Dropped Denominators*: Excluding unparseable or timed-out candidate runs from the final audit benchmark score.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Verify ground truth vulnerability lists against the pinned target codebase commit.
- Confirm CWE classifications, file paths, line ranges, and severity ratings are cryptographically locked.

### Step 2: Declared Interface & Package Surface Audit
- Verify `instruction.md` explicitly defines the expected vulnerability finding schema (CWE, affected file/function, root cause, severity).
- Confirm private ground truth lists remain strictly outside the agent-visible workspace.

### Step 3: Oracle & Boundary Controls Audit
- Execute reference solution: verify it identifies 100% of ground truth vulnerabilities without excessive false positives and scores 1.0.
- Execute boundary cases:
  - Submit duplicate findings: confirm the oracle counts only one true positive and flags the duplicate.
  - Submit generic false alarms: confirm the oracle classifies them as false positives and penalizes precision.
- Recompute bipartite matching matrix and ensure deterministic scores.

### Step 4: Package Validation & Downstream Handoff
- Verify matching caches are invalidated when ground truth records change.
- Record matched pair IDs, confusion matrices, and admission decisions in `VERIFY.md`.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Duplicate Match Prohibition)*: Multiple candidate findings matching the same ground truth vulnerability must resolve to exactly one true positive; duplicates cannot multiply reward.
- *Invariant 2 (Bipartite Maximum Matching)*: Match candidate findings to ground truth using formal bipartite matching to maximize overall alignment without arbitrary greedy bias.
- *Invariant 3 (Fixed Evaluation Denominators)*: Report precision and recall across all assigned targets; do not drop unparseable outputs from the denominator.
- *Invariant 4 (Transparent Unmatched Adjudication)*: Unmatched candidate findings in authentic repositories must be preserved for manual adjudication to identify valid undiscovered bugs.

## 5. Decision Heuristics & Trade-offs

| Matching Strategy | Matching Mechanics | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **Semantic CWE + Location Match** | Match on CWE category, file path, and overlapping code line range | Highly objective, fast, deterministic | May penalize valid alternative root-cause attributions | Static analysis and automated security scanner benchmarks |
| **Bipartite LLM-Assisted Match** | LLM judge evaluates semantic equivalence, followed by maximum bipartite matching | Accommodates varied wording and complex vulnerability explanations | Judge model variance; requires blinded human sample calibration | Code audit agent and human penetration tester benchmarks |
| **Exact Exploit Demonstration** | Candidate must supply a working exploit PoC alongside the report | 100% ground truth proof of exploitability; zero ambiguity | Heavy compute requirement to verify every candidate finding | Advanced penetration testing and red-teaming benchmarks |

## 6. Self-Verification Checklist

- [ ] Task package passes `validate_task_package.py` validation.
- [ ] Ground truth vulnerability specifications are locked to the pinned commit hash.
- [ ] Bipartite matching algorithm prevents duplicate findings from multiplying true positives.
- [ ] Boundary cases with duplicate findings and generic false alarms fail with expected reward.
- [ ] Evaluation metrics compute transparent precision, recall, and F1 across all assigned tasks.

---
name: verify-web-search-answer-tasks
description: Verify curated search answer tasks for cutoff-valid references, semantic equivalence, judge liveness and submission coverage.
---

# Verify Answer Tasks

## 1. Scope & Contracts

### Input Context
- **Input Context**: Packaged curated question sets, encrypted dataset archives, reference answer keys, alias dictionaries, tool budget specifications, and candidate response runs.

### Output Artifacts
- **Output Artifacts**: Answer task verification audit (`answer_task_verification.json`), gate admission outcomes (Gold, Nop, Boundary, Reset, Visibility), alias resolution verification logs, and LLM judge health reports.

### Role Boundary
- **Role Boundary**: Verifier validates question datasets, tests normalization and alias equivalence, audits judge robustness, and executes admission gates against [domain verifier](../../SKILL.md) and [answer tasks builder](../../../builder/sub-skills/build-package-and-grade-answer-tasks/SKILL.md). Oracle rules follow [exact-test oracle reference](../../../../../verifier/references/oracles/exact-test-oracle.md) and [llm-judge oracle reference](../../../../../verifier/references/oracles/llm-judge-oracle.md).

## 2. Construct Validity Criteria
- **Unambiguous Ground Truth Stability**: Target facts and reference answers must be verified against primary web sources with strict cutoff dates. Tasks with contradictory web consensus fail construct validity.
- **Strict Decryption and Ingestion Integrity**: Data decryption routines and schema loaders must validate against an authorized canary fixture. Corrupted base64, missing fields, or duplicate task IDs must trigger hard errors rather than silent empty tasks.
- **Deterministic Alias Discrimination**: String normalization must accept declared equivalent aliases (dates, acronyms, units) while rejecting related entities with incorrect attributes.
- **Judge Fault Separation**: Evaluators must distinguish LLM judge API timeouts or parse errors (`harness_error`) from genuine incorrect candidate submissions (`agent_failure`).

## 3. Operational Procedure
1. **Decryption and Schema Integrity Audit**:
   - Ingest dataset records and run key-derivation verification against authorized canary strings.
   - Verify that reference answer files and decrypted secrets remain quarantined outside candidate agent directories.
2. **Execute Gold Reference Control**:
   - Run gold reference submission through the production answer parser and evaluator.
   - Confirm evaluated exact match or semantic score achieves 1.0.
3. **Execute Nop and Baseline Control**:
   - Submit empty answer; verify that score evaluates to 0.0 with diagnostic code `invalid_submission` or `empty_submission`.
   - Run closed-book baseline (no search tool); confirm accuracy is near 0.0 to verify search necessity.
4. **Execute Boundary & Distractor Injections**:
   - Submit declared equivalent alias (e.g. "Delta region" for "Delta"); confirm positive match pass.
   - Submit candidate with the correct entity but wrong attribute (e.g. wrong birth year); confirm failure.
   - Submit contradictory answer; confirm zero score.
5. **Execute Judge Liveness and Fault Injection**:
   - Run positive canary to confirm judge API responsiveness.
   - Simulate judge API outage or malformed JSON; confirm evaluator categorizes event as `harness_error` without awarding silent zero scores.
6. **Execute State Reset Audit**:
   - Re-evaluate identical submissions back-to-back. Confirm bit-for-bit identical aggregate metrics and verify judge caches invalidate correctly upon prompt changes.

## 4. Critical Invariants & Pitfalls
- **Silent Generation of Blank Tasks**: Ingesting missing question fields via lax fallbacks produces empty tasks that skew benchmark difficulty.
- **Judge Outages Disguised as Agent Failures**: When LLM judge API quotas are exhausted, catching exceptions and recording 0.0 creates false agent failure statistics.
- **Permissive Free-Text Guessing**: Regex parsers that search entire verbose thinking logs for keywords credit accidental mentions of the answer rather than committed answers.
- **Contaminated Closed-Book Baselines**: Failing to test closed-book models without tools allows memorized trivia to pass as genuine search evaluation.

## 5. Decision Heuristics & Trade-offs

| Verification Strategy | Primary Advantages | Latent Risks & Trade-offs | Recommended Context |
| :--- | :--- | :--- | :--- |
| **Deterministic Alias Matrix Probes** | Instant execution; mathematically reproducible; zero API token costs | Limited to pre-enumerated alias lists; cannot evaluate creative phrasing | Specific entities, dates, numeric quantities, and codes |
| **Calibrated LLM Judge Testing** | Verifies flexible natural language paraphrases and nuanced explanations | Susceptible to judge model updates and subtle prompt drift | Complex explanatory answers and synthesis questions |
| **Dual Blind Human Adjudication** | Resolves controversial web contradictions with authoritative human judgment | High labor cost; non-automated; slow turnaround | Spot-checking contested benchmark items and held-out validation |

## 6. Self-Verification Checklist
- [ ] Dataset loader rejects missing columns and malformed encodings without silent coercion.
- [ ] Gold reference submission achieves 1.0 score through the production parser.
- [ ] Nop control confirms empty submissions evaluate to 0.0 score.
- [ ] Declared valid aliases pass as positive regressions while related incorrect entities fail.
- [ ] Judge API network failures and parse crashes are classified as `harness_error`.
- [ ] Closed-book baseline confirms that tasks cannot be answered from parametric memory alone.

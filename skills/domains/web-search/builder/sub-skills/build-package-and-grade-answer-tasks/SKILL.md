---
name: build-package-and-grade-answer-tasks
description: Package curated or encrypted web-search question sets with protected references, parse model submissions and combine deterministic normalization with audited semantic judging.
---

# Package and Grade Answer Tasks

- **References**: [implementation-patterns](../../references/implementation-patterns.md).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Designer specifications for curated factual questions, question dataset files (CSV, JSONL, or encrypted archives), reference answers, accepted alias lists, normalization rules, and semantic judge prompts.

### Output Artifacts
- **Output Artifacts**: Sanitized public task datasets (`tasks.jsonl`), protected reference stores (`references.jsonl`), submission parsing routines, deterministic text normalizers, and automated evaluation scripts emitting exact match, token F1, and error diagnostic ledgers.

### Role Boundary
- **Role Boundary**: Builder implements dataset decoders, schema loaders, answer parsers, string normalizers, and LLM-judge grading bridges. Designer specifies question intent; verifier audits gate criteria.

## 2. Construct Validity Criteria
- **Strict Separation of Public Tasks and Protected References**: Reference answers, accepted alias rosters, and encryption canaries must remain strictly quarantined from candidate-facing observations and search engine indices.
- **Defensive Ingestion and Non-Degenerate Task Validation**: Data loaders must reject rows with missing questions, empty references, malformed base64, or failed UTF-8 decodes. Silently coercing missing fields to blank tasks is prohibited.
- **Hierarchical Normalization and Semantic Fallback**: Evaluators must apply deterministic canonicalization (lowercasing, punctuation stripping, whitespace normalization) for exact-match entity tasks, reserving semantic LLM judges strictly for declared paraphrastic responses.
- **Deterministic Denominator and Error Stratification**: Accuracy metrics must maintain a frozen eligible-task denominator. Missing or invalid candidate outputs must count as failures rather than being omitted from the sample size.

## 3. Operational Procedure
1. **Defensive Ingestion & Resource Verification**:
   - Ingest source dataset records (validating checksums, encoding, and schema columns).
   - For encrypted distributions (e.g. BrowseComp-style XOR/base64), verify key derivation against an authorized canary row before processing.
2. **Quarantine Reference Answers**:
   - Split public candidate fields (`task_id`, `question`, `cutoff`, `allowed_tools`) into candidate-visible task packages.
   - Store ground-truth answers, accepted aliases, and proof notes in protected reference files accessible only to grading routines.
3. **Submission Parsing and Format Validation**:
   - Parse submitted candidate JSON responses for the designated `answer` field.
   - Categorize parse failures explicitly as `invalid_format` or `empty_submission` while retaining them in the evaluation denominator.
4. **Deterministic Normalization and Matching**:
   - Implement rule-based normalizer: strip leading/trailing whitespace, punctuation, and articles (`a`, `an`, `the`), and normalize Unicode representations.
   - Compare normalized candidate answer against the accepted alias roster. If matched, award exact match score 1.0.
5. **Audited Semantic Judge Invocation**:
   - If candidate answer does not match aliases deterministically and task allows paraphrasing, invoke calibrated LLM judge.
   - Provide judge with question, gold reference, candidate prediction, and evaluation rubric; record raw verdict, reasoning, and judge model version.
   - Classify judge API failures as `judge_error` rather than candidate failures.
6. **Boundary Fixture Verification**:
   - Test against synthetic fixture: verify correct answer scores 1.0; valid alias scores 1.0; empty answer produces `invalid_format`; incorrect answer scores 0.0; and judge timeouts produce `judge_error`.

## 4. Critical Invariants & Pitfalls
- **Accidental Ground-Truth Exposure in Reports**: Exposing unencrypted gold answers in test error logs, exception tracebacks, or public HTML leaderboards leaks benchmark keys.
- **Silent Blank Task Creation**: Using lax dictionary accessors like `row.get("question", "")` that quietly ingest missing fields creates degenerate empty tasks that distort metrics.
- **Conflating Grader API Failures with Model Incompetence**: When an LLM judge experiences an API timeout or returns malformed JSON, marking the candidate answer as incorrect corrupts benchmark integrity.
- **Dynamic Denominator Creep**: Excluding invalid or unparseable submissions from the evaluation denominator artificially inflates reported candidate accuracy.

## 5. Decision Heuristics & Trade-offs

| Grading Methodology | Primary Advantages | Latent Risks & Trade-offs | Recommended Context |
| :--- | :--- | :--- | :--- |
| **Deterministic String Normalization** | 100% reproducible; instant execution; zero API cost; zero judge variance | Rejects semantically equivalent synonyms or valid unlisted phrasing | Specific named entities, numbers, dates, and code identifiers |
| **Prompted LLM Semantic Judge** | Evaluates nuanced conceptual paraphrases and flexible natural language | Potential judge hallucination, prompt sensitivity, and API cost | Free-form explanatory answers, scientific summaries, and complex facts |
| **Dual Blind Human Adjudication** | Definitive gold standard for precision and dispute resolution | Extremely slow, expensive, and unscalable for large test suites | Spot-checking contested model outputs and validating held-out splits |

## 6. Self-Verification Checklist
- [ ] Ingestion loader explicitly validates required columns and rejects empty or malformed rows.
- [ ] Protected reference answers and accepted aliases are strictly quarantined from public task files.
- [ ] String normalizer strips articles, punctuation, and whitespace deterministically.
- [ ] Evaluator handles malformed JSON outputs as explicit `invalid_format` while preserving denominator.
- [ ] LLM judge errors (timeouts, parse failures) are logged as `judge_error` rather than incorrect submissions.
- [ ] Synthetic fixture validates deterministic matching, alias acceptance, and boundary error handling.

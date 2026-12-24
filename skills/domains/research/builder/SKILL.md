---
name: research-benchmark-builder
description: Materialize a research benchmark design as auditable data, controlled tools, strict grading, and reproducible run artifacts.
---

# Build Research Benchmarks

The research benchmark builder materializes design specifications into reproducible scientific benchmark task packages conforming to `contracts/task_package.md`. Builders index frozen document collections, implement literature search tool endpoints, construct multi-dimensional report and database grading harnesses, and configure citation verification oracles with strict evidence boundaries.

- **Sub-skills**: [build-bounded-workspace-runtime](sub-skills/build-bounded-workspace-runtime/SKILL.md), [build-frozen-corpus-retrieval](sub-skills/build-frozen-corpus-retrieval/SKILL.md), [build-open-question-evaluation](sub-skills/build-open-question-evaluation/SKILL.md), [build-report-and-citation-scoring](sub-skills/build-report-and-citation-scoring/SKILL.md), [build-structured-artifact-grading](sub-skills/build-structured-artifact-grading/SKILL.md).
- **References**: [source-workflows](references/source-workflows.md), [worked-implementations](references/worked-implementations.md).
- **Scripts**: [score_core.py](scripts/score_core.py) (deterministic retrieval, aspect-recall, nDCG, weighted-checklist, and SQLite delta-F1 scoring primitives).

## 1. Scope & Contracts

### Input Context
- **Input Context**: Designer handoff specifications, scholarly paper corpora (PDFs, parsed text, LaTeX), database schemas, citation verification rules, reference reports/deltas, and environment resource limits from `contracts/plan.schema.json`.

### Output Artifacts
- **Output Artifacts**: Self-contained task packages containing `task.toml`, `instruction.md`, `environment/` (Dockerfile, document corpus, local search daemons), `tests/test.sh` (research grader invoker), `solution/` (reference report or state delta), `boundary/` (faulty or ungrounded submissions), `oracle.json` (admission gates), and provenance metadata.

### Role Boundary
- **Role Boundary**: Builds container environments, local search services, and automated evaluation harnesses.
  - *Mandatory Duties*: Construct reproducible container images with pre-indexed search tools; enforce strict publication cutoffs hiding post-discovery literature; implement claim-level citation verification; author verified boundary controls.
  - *Strict Prohibitions*: Prohibited from altering designer research hypotheses or modifying scenario scoring formulas. Prohibited from certifying verification admission decisions (reserved for Verifier).

## 2. Construct Validity Criteria

### Target Capability
- **Target Capability**: Evaluate scientific literature exploration, cross-document evidence synthesis, hypothesis generation, methodological critique, citation attribution, and structured research artifact extraction.

### Observable Evidence
- **Observable Evidence**: Deterministic citation span verification against primary literature, aspect-level retrieval coverage (Recall@k, nDCG), structured schema and database delta accuracy in agent deliverables, and calibrated uncertainty scoring on evolving questions.

### Construct Smells
- **Construct Smells**:
  - *Brief Synthetic Text Summaries*: Authoring tasks around miniature single-paragraph synthetic memos lacking authentic scientific terminology, conflicting findings, and primary citations.
  - *Piped Exit Code Masking*: Running test runners through pipes (e.g., `pytest | tee log.txt`) without `pipefail`, causing grader crashes to report success.
  - *Ungrounded Citation Acceptance*: Accepting reports that cite papers without checking whether the cited texts actually support the asserted claims.
  - *Leakage of Answer Documents*: Leaving review papers or evaluation qrels inside directories accessible to the agent.

## 3. Operational Procedure

### Step 1: Asset Acquisition & Environment Setup
- Materialize scientific paper collections into `environment/corpus/`. Pre-compute local BM25/dense search indexes.
- Verify document publication dates and confirm all corpus items predate the evaluation cutoff.

### Step 2: Observation & Interface Surface Mapping
- Author `instruction.md` presenting the scientific research question, required output schema, and allowed search tools.
- Ensure reference reports, gold qrels, and private evaluation scripts reside strictly in protected directories (`/solution/`, `/tests/`).

### Step 3: Deterministic Oracle & Boundary Controls Construction
- Implement `tests/test.sh`:
  - Enforce `set -eo pipefail`.
  - Evaluate document retrieval coverage and aspect recall against reference qrels.
  - Execute citation audit: verify that cited paper IDs exist and extracted spans entail the claimed facts.
  - Write the oracle-defined outcome reward to `/logs/verifier/reward.txt`: gold `1.0`, nop `0.0`, boundary rewards as the numeric values declared in `oracle.json` (partial credit allowed) for this benchmark.
- Author reference solution under `solution/` achieving 1.0 reward.
- Author negative boundary controls under `boundary/` (e.g., unsupported claims, ungrounded citations) and record expected failure rewards in `oracle.json`.

### Step 4: Package Validation & Downstream Handoff
- Validate package structure with `python3 contracts/validate_task_package.py <package>`.
- Perform trial run verifying base falsification, reference passage, and boundary rejection.

## 4. Critical Invariants & Pitfalls

- *Invariant 1 (Pipefail Exit Enforcement)*: In all shell grading scripts (`tests/test.sh`), ensure `set -eo pipefail` is enabled so that pipeline failures are never masked by downstream logging commands.
- *Invariant 2 (Claim-Level Citation Verification)*: Evaluators must verify that cited paper spans genuinely entail the associated claims; counting raw citations without semantic verification invalidates benchmark results.
- *Invariant 3 (Frozen Corpus Snapshot Immutability)*: Corpus contents, search indexes, and document IDs must remain frozen with published cryptographic checksums; live external network search is prohibited during evaluation.
- *Invariant 4 (Evaluator Isolation)*: Keep all answer keys, reference reports, and private test scripts in paths separate from the agent's work directory; never place answer keys under `/workspace`.

## 5. Decision Heuristics & Trade-offs

| Implementation Strategy | How It Materializes the Task | Key Strengths | Limitations & Risks | Recommended Context |
|---|---|---|---|---|
| **Pinned Corpus Snapshot + Local Index Daemon** | Freeze paper collection with checksums and pre-build BM25/dense indexes inside the container | 100% reproducible, zero web drift, fully offline execution | Fixed snapshot cannot model evolving literature; index build cost up front | Frozen-corpus retrieval and RAG tasks |
| **Procedural Corpus Assembly (seeded)** | Compose or filter corpora deterministically from pinned upstream sources at build time | Exact control of cutoff, aspect coverage, and distractor density | Assembly pipeline itself needs version pins or drift re-enters | Open-question and evolving-evidence tasks |
| **Containerized Search-Service Stack** | Package local search daemons and API shims behind declared tool endpoints | Authentic tool-mediated search behavior; controllable latency | More moving parts to reset and monitor per trial | Bounded multi-source workspace tasks |
| **Deterministic Delta-Grading Harness** | Grade structured artifacts via schema validators and reference database deltas | Field-level exact scoring, cheap reset, no judge variance | Weak at narrative quality; requires fully specified schemas | Structured comparison and meta-analysis tasks |

## 6. Self-Verification Checklist

- [ ] Task package complies with `contracts/task_package.md`.
- [ ] Document corpus is pre-indexed and functions completely offline without internet access.
- [ ] Grader scripts verify claim-level citation entailment against corpus text spans.
- [ ] Shell scripts enforce `set -eo pipefail` to prevent exit code masking.
- [ ] Reference solution scores 1.0, empty submission scores 0.0, and boundary cases fail cleanly.

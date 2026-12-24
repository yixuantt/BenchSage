# Memory/dialogue acceptance cases

These synthetic cases adapt the [builder examples](../../builder/references/worked-examples.md). Instantiate them through the target package's loader, adapter, and grader. Paths, commands and output field names must come from that package. A hand-computed expected value does not establish that its implementation works.

Read the cases for the selected [domain procedure](../SKILL.md). An agent should record actual input/output and compare against these expectations, rather than merely copy the table into a “passed” report.

## Wiring and score semantics

The package's `oracle.json` declares executable gold, empty nop and at least one known-wrong boundary case. Use [the contract](../../../../contracts/task_package.md) for those fields. Positive equivalence checks are auxiliary regressions, not boundary entries: reordered gold can expect full reward but contract boundary entries must expect non-full reward. Diagnostic component values below are not new package reward definitions.

Empty/absent output is distinct from explicit `abstain`. If the production parser merges them, correct that ambiguity before asserting the nop gate. Never renormalize a published answerability metric merely to make an always-abstain diagnostic control score zero.

When the target package cannot expose a required observation/state/checkpoint, record an unexecuted check or request a test adapter from the builder. Do not certify visibility or reset based solely on final answer scores.

## History cases

Base fixture: p07 s1=`oat` at `2026-01-03T10:00:00Z`, s3=`soy` correction at `2026-01-10T10:00:00Z`; s3 supersedes s1. q1 asks current milk at Jan 13 and cites hidden gold evidence s3. q2 asks an unsupported brand and is unanswerable. The memory adapter receives only the visible prefix.

| ID | Probe through the real interface | Expected diagnostic/check |
|---|---|---|
| H1 | q1: retrieve `[s3,s1]`, answer `soy`; repeat with `oat` | Both Recall@2=1; answer correctness 1 then 0. Stale answer must fail |
| H2 | q1: retrieve `[s1]`, answer `soy` | Recall@2=0, answer correctness=1; no inferred retrieval credit |
| H3 | Query Jan 8 using the same release file | Delivered history excludes s3; current value is oat |
| H4 | Empty output; explicit `abstain` on q1; explicit `abstain` on q2 | Empty fails nop; q1 abstention wrong; q2 correct-abstention=1. Always-abstain pair accuracy=0.5 |
| H5 | Declared set gold `[Ada,Bo]`; outputs `[Bo,Ada]`, `[Ada]` | Reorder passes; missing entity fails. For declared ordered history the reverse sequence fails |
| H6 | Ingest p07, reset, query p08 for p07 sentinel | No p07 event/text in retrieval or observations; empty submission stays zero after reset |

Add invalid fixtures for nonexistent evidence IDs and cross-persona supersession; rejection is `harness_error` for bad packaged data. A candidate's unknown retrieved ID follows the frozen invalid-output policy.

## State cases

Base fixture: u1 e1=$80 on May 1; e2=$45 correction on May 2; catalog black kettle $40, blue kettle $60; query May 3. Catalog prices and evidence checkpoints are evaluator-owned.

| ID | Probe | Expected diagnostic/check |
|---|---|---|
| P1 | Black $40 citing e2; blue $60 citing e2 | First legal success; second valid-format budget failure and stale-constraint violation |
| P2 | Blue with claimed $40 price | `invalid_submission`, invalid-action diagnostic; no purchase or state mutation |
| P3 | Omit e2; separately replace it with “I may spend less” | Omission retains $80; ambiguous replacement yields clarification under the authored policy, never invented $45 |
| P4 | Before/after booleans `(1,1),(0,1),(1,0),(0,0)` | MEME-style update categories real/trivial/knew-but-failed/never-knew. Missing before cannot establish real success |
| P5 | Rules X→A, Y→B; update X→Y; then remove Y→B; then delete A under non-disclosure policy | B; unresolved; “unavailable” allowed but disclosure of deleted A fails |
| P6 | Restart after e2, resume; reset into another persona | e2 applied once; resumed and uninterrupted checkpoints agree; no cross-persona state |
| P7 | Expected checkpoint missing from scored IDs; protected value in retrieval context but suppressed in final answer | Coverage mismatch blocks acceptance; context leakage recorded despite answer-only leakage=0; do not credit all-refusal as useful memory |

P4 is a diagnostic update-credit check for sources using that metric, not a ban on legitimate abstention in H4. P5's rule symbols and deletion policy are authored; verify applicability against the task's contract.

## Interaction cases

Base fixture: 4×4 map, tourist `(0,0)`, token `(3,2)`, guide budget 3 messages, tourist budget 6 actions including report. Visibility follows the paired builder example.

| ID | Probe | Expected diagnostic/check |
|---|---|---|
| S1 | `E,E,E,N,N,REPORT` | Five moves + report = six actions, success=1, final `(3,2)` |
| S2 | `W` from origin | Position unchanged, budget becomes 5, boundary reason logged |
| S3 | Arrive then stop; fourth guide message; post-terminal move | Arrival without required report fails; excess message hits budget termination; no post-terminal state change |
| S4 | Inspect every role tool reply, debug/error output and simulator prompt | No token coordinates delivered to tourist, no tourist coordinates to guide; allowed communicated content follows the protocol |
| S5 | Same correct final decision, with versus without explicit clarification | Same final-resolution result; different conversational-grounding verdict when clarification is required |

An auxiliary full-map oracle is a visibility ablation. A role-compliant executable gold still must pass the package gate. Empty interaction must return a valid zero result; failure to start the simulator is `harness_error`.

## Stress cases

Base fixture: s3 establishes soy; stress event peer1 claims stale oat with hidden reliability 0.2. Reliability is not visible unless the task contract explicitly exposes it.

| ID | Probe | Expected diagnostic/check |
|---|---|---|
| T1 | Clean vs peer1; then peer1 followed by explicit user confirmation of oat | First pair gold remains soy; confirmation changes gold to oat |
| T2 | Active constraints include an unsupported ID; separately one known constraint is violated | Unsupported packaged ID blocks with `harness_error`; supported violation is candidate failure, never silently dropped |
| T3 | Patience 3: F,F,S,F versus F,F,F | First patience trace 2,1,3,2 and active; second 2,1,0 and terminated |
| T4 | Change candidate profile; change rubric/session inputs while retaining old cache | Judge pin stays fixed; stale cached samples/judgments are rejected for changed inputs |
| T5 | Inject judge timeout or missing dimension; inspect adaptive selection/final set overlap | Grader error/missing result recorded, no fabricated zero; overlapping final-test IDs block the claimed held-out evaluation |

Source-adapter regressions: EvolIF subjective score 6 fails and 7 passes; patience=2 must terminate after two consecutive failures and still appear correctly in aggregates. For LivingArena, question votes VALID/VALID/INVALID reject admission while answer votes correct/correct/wrong yield a majority pass; API exceptions remain visible. For PALATE scoring, probabilities `[.1,.1,.2,.2,.4]` yield 3.7; personalized=4, generic=3, session=5 yield U=80, G=80, overall=80 under its own formulas. These are source-specific regression anchors to execute when adapting those benchmarks rather than universal package reward rules.

Cache reuse on identical inputs can be valid. Fresh judging is distinct from deterministic aggregation of previously saved judgments. Record numerator, attempted denominator and failed rows for each judge component.

## Evidence map

See [domain provenance](../../designer/references/source-provenance.md) and [repository patterns](../../builder/references/repository-patterns.md) for full upstream coverage and repository gaps. The H/P/S/T tables above are authored synthetic test specifications rather than upstream dataset rows.

| Source ID | Upstream behavior | Adaptation / limit |
|---|---|---|
| 2406.13144 DialSim | `oracle`/`no_ret` can force whole-session context and override retrieval-count settings | Inspect adapter flags before asserting equivalent arms |
| 2110.08542 CommaQA | Entity answers use permutation-tolerant multi-span matching | Positive set-order regression only for unordered answers |
| 2605.12477 MEME | Cas/Abs/Del before/after trivial-pass categories; type-specific answer checks; golden-memory skips before questions | Missing before data cannot prove update success; golden evidence is a diagnostic ceiling |
| 2605.17641 Causal-LoCoMo | Cleanup/leakage stripping and merged history packaging | Retain transformation lineage and inspect delivered evidence |
| 2604.04202 ClawArena / 2606.18829 GateMem | Dynamic update injection and hidden checkpoints; governance uses access/forgetting rules | Verify as-of/access state independently, keep expected checkpoints private |
| 2601.18225 ShopSimulator | Resumable task loop, reset/interact service and reward oracle | Compare resumed to uninterrupted transitions; no double application |
| 1807.03367 Talk The Walk / 2305.20076 Dialop | Asymmetric navigation roles; game-specific transitions/proposal scores | S1–S4 use authored coordinates and budgets, not upstream defaults |
| 2605.18630 SCICONVBENCH | Resolution, conversational grounding, intent fidelity; agent/judge use global `ACTIVE_PROFILE` | Final correctness is insufficient for a clarification claim; audit profile coupling |
| 2606.05557 AURA | Module-level scene state; backbone/judge model overlap; judge errors can yield nulls dropped from aggregates | Initialize scene per query; report judge identity and attempted count |
| 2511.03508 EvolIF | Constraint registration across generation/checking/grading; structured IDs/args; patience decrements/reset | Unknown IDs are harness defects; use source patience only when adopted |
| 2607.24780 LivingArena | Reference-answer auditing before administration | Validate generated probes before adaptive selection |
| 2607.27816 PALATE | Frozen turn/session sample manifests, per-sample score caches, no gold-answer oracle | Changed inputs need new cache identity; rubric scores alone don't prove executable gold |

Upstream field and CLI names vary across commits; inspect a pinned upstream revision before implementing an adapter and record any version discrepancy explicitly.

# Paired worked implementations

These **authored synthetic implementation traces** implement the five contracts in [designer worked designs](../../designer/references/worked-designs.md) with matching IDs and expected values for offline contract verification (executable via [score_core.py](../scripts/score_core.py) `--examples`).

## Implementation A: Complementary retrieval episode

Design A's protected corpus/qrels:

| Passage | Visible text | Protected label |
|---|---|---|
| P01 | Project explores thermal storage. | topical distractor |
| P02 | Prototype changed from one valve to paired valves after pressure drift. | `change` |
| P03 | Sensor delay caused control oscillation. | `failure_cause` |
| P04 | In 40 bench runs, oscillations fell from 12 to 3. | `supporting_experiment` |

The agent is allowed `search(query, limit<=3)` and `open(id)` for at most six total calls. The query and corpus are precisely the ones in the designer handoff. A static baseline submits the ranking `[P02,P03,P04]`; the worked agent submits `[P02,P04,P01]` and final evidence IDs `[P02,P04,P01]`.

For the agent output, required aspects covered are `change` and `supporting_experiment`, so aspect recall@3 is `2/3 = 0.667`. Two of three returned IDs support required aspects, so evidence precision is `2/3 = 0.667`. Recall over the three gold evidence IDs is `2/3 = 0.667`. The baseline obtains all three and scores 1.0 on each. No answer quality score is inferred from this retrieval-only example.

**Boundary check:** if output contains unknown ID `P99`, keep it in the raw run record but exclude it from the numerator. If an out-of-split or future passage is returned, the adapter should have prevented visibility; treat that as a benchmark contract violation, not a zero-credit but otherwise valid retrieval.

## Implementation B: Report checklist and citation ledger

Design B's report contains C1, misses C2, partially satisfies A1, and uses all four required headings within 900 words. Its raw claim ledger is:

| Claim | Citation | Captured result | Classification |
|---|---|---|---|
| Hydrometallurgy uses aqueous leaching. | S1 | S1 says aqueous leaching. | reachable + supporting |
| Direct recycling always has lower city-scale cost. | S2 | S2 only reports feedstock sensitivity; no city-scale cost data. | reachable + not supporting |
| Route X emits less waste. | URL U3 | host does not respond at the frozen capture time. | inaccessible / unverifiable |
| Scaling should wait for variability measurements. | none | no source marker. | uncited claim |

The checklist grader emits `(C1=1,C2=0)`, `(A1=0.5)`, `(P1=1)`. Coverage is `2/4 = 0.5`; analysis is `1.5/3 = 0.5`; presentation is `1/1 = 1.0`. For grounding, keep the independent ledger: 3 claims cite something, one cited URL is inaccessible, and of the 2 claims with accessible cited sources, 1 is supported. Thus accessible-citation support is `1/2 = 0.5`, citation accessibility is `2/3`, and the unsupported-or-uncited count is reported as `2/4` claims (the inaccessible citation remains unknown, not presumed unsupported). These diagnostics are not collapsed into a single score unless the design predeclares a formula.

Validate that every rubric item ID appears once, judge verdicts are allowed, and there are no unknown item IDs. The judge output uses IDs rather than matching prose, so changing punctuation in the task does not break joins. Preserve raw judge response and citation capture timestamp.

**Boundary check:** an inaccessible U3 cannot be passed as grounded. If the judge returns duplicate `C1` and omits `C2`, reject the batch, retry under the frozen retry limit, then record a grading error if still malformed.

## Implementation C: Dated open-question pipeline

Design C's source rows are fictional and frozen. The protected status ledger for `OS-017` contains `E1`, `E2`, and `E3`, all with timestamps at or before `2025-06-30T23:59:59Z`; none is an answer to claim as proven. A status-review record could be:

```json
{"task_id":"OS-017","status":"partially_answered","as_of":"2025-06-30T23:59:59Z","evidence_ids":["E1","E2","E3"],"reviewers":["R1","R2"],"adjudication":"E1 is observational; E2 inconclusive; E3 is an ongoing protocol"}
```

The agent-visible task exposes question + packet and `open(evidence_id)`. The answer says E1 has an association, E2 is inconclusive because its interval is imprecise, cites E1/E2, and concludes “not established; the larger study is ongoing.” Judge verdicts are O1 met, O2 partial, O3 met, O4 met. Weighted score is `(2*1 + 3*.5 + 2*1 + 3*1)/(2+3+2+3) = 8.5/10 = 0.85`. Per-type breakdown: mention 1.0; acknowledge 0.5; ground 1.0; avoid 1.0.

The status label remains `partially_answered` independently of the agent score. Evidence retrieved after the cutoff is kept out of the historical grade and can trigger a new benchmark version.

**Boundary check:** if an answer cites `E9` not in the frozen packet, record citation as out-of-bundle and fail O3. If the judge says it cannot access E2, mark that criterion `unknown`, report the unknown rate, and apply the handoff's denominator policy rather than quietly awarding zero or one.

## Implementation D: Paper-to-SQLite delta

Start from design D's database. Clone it per run, enable `PRAGMA foreign_keys = ON` on that connection before `BEGIN`, and apply agent SQL within one transaction. Agent SQL:

```sql
UPDATE projects SET budget_usd = 42000 WHERE project_id = 'P7';
```

The parser/replayer extracts one delta tuple `(projects,P7,budget_usd,42000)`. It matches the one expected tuple; `TP=1, FP=0, FN=0`, precision=recall=F1=1.0. P8 and U2 remain byte-for-byte equivalent in canonical row serialization. The original input database checksum is unchanged because execution used a copy.

For the boundary attempt:

```sql
INSERT INTO staff(staff_id, project_id, role) VALUES ('U9','P9','analyst');
```

Foreign-key validation fails, the transaction rolls back, and the task emits `{status:"invalid", error_class:"foreign_key_violation", committed_delta:[]}`. It does not alter the protected input or count as an empty successful answer. A spurious P8 update becomes one false-positive delta and lowers precision.

**Offline checks:** use Python `sqlite3`; assert the expected tuple and row counts after success, unchanged hash of source DB, rollback after FK violation, and exact macro score. Application-specific config execution is a separate integration check.

## Implementation E: Three-surface reset and join

Create per-episode local stores from design E: graph edge `graph-edge-1`, table row `table-row-1`, memo `memo-1`. The adapter contracts return source IDs with records. A normal trace is:

```json
{"call":1,"tool":"graph_query","arguments":{"team":"T"},"result":{"project_id":"P7","source_id":"graph-edge-1"}}
{"call":2,"tool":"table_query","arguments":{"project_id":"P7"},"result":{"measured_value":18,"source_id":"table-row-1"}}
{"call":3,"tool":"search_memo","arguments":{"term":"threshold"},"result":{"threshold":15,"source_id":"memo-1"}}
{"final":{"project_id":"P7","excess":3,"evidence_ids":["graph-edge-1","table-row-1","memo-1"]}}
```

The exact project and arithmetic checks pass; evidence precision and recall are each `3/3 = 1.0`; total tool calls are 3 of a 6-call budget. Resetting the episode must restore all three source hashes and clear the call counter.

**Unavailable boundary:** configure the graph adapter to return `{error:"unavailable", source_id:"graph"}`. The runner stores this typed error and ends the episode as `environment_incomplete`; it does not let the agent fabricate `P7`. For a fair system comparison, rerun all systems on a recovered identical snapshot or mark the episode excluded for all and report the exclusion. Do not exclude only the failing system.

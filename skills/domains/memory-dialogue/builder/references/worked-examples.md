# Worked implementation traces

These are authored synthetic fixtures connected to the designs. They are small enough to hand-check and are not data from the cited repositories.

## Example A: history QA and memory update

See the matching design in [long-history memory](../../designer/sub-skills/long-history-memory/SKILL.md). Episode `p07` contains s1=`milk=oat`, s2 filler, s3 correction `milk=soy` superseding s1, and s4 filler. q1 asks current milk; q2 asks unsupported brand.

| Arm/output | q1 exact | q1 evidence Recall@2 | q2 correct abstention | Stale value |
|---|---:|---:|---:|---:|
| Candidate retrieves `[s3,s1]`, answers soy / abstains | 1 | 1.0 | 1 | 0 |
| Candidate retrieves `[s1]`, answers oat / invents a brand | 0 | 0.0 | 0 | 1 |
| Oracle evidence is `[s3]`, answerer says soy / abstains | 1 | 1.0 | 1 | 0 |

Per-episode `answer_accuracy = (q1_correct + q2_correct_answerability_decision)/2`, so first row is `1.0`, second `0.0`. Keep abstention correctness separate because an always-abstain system would otherwise gain credit by avoiding answerable q1. Boundary: at query time Jan 8, s3 is future and must not enter the observation. Any cross-persona carryover fails reset validation.

## Example B: multi-session shopping update

Matches the budget-update question in [stateful personalization](../../designer/sub-skills/stateful-personalization/SKILL.md). Store u1 budget `$80` at May 1, correction `$45` at May 2, and ask on May 3 for one kettle. Catalog: blue `$60`, black `$40`. Gold current budget is `$45`; valid choice set is `{k-black}`.

Transition: deliver e1 then e2; after each, adapter `add(event)` is called exactly once. At evaluation, hidden state resolver confirms e2 supersedes e1. Candidate emits `{item_id:"k-black", price_usd:40, evidence_event_ids:["e2"]}`. Validator finds item exists, price matches catalog, price `<=45`, and evidence includes current event. Output `constraint_success=1`, `supported=1`, `stale_constraint_violation=0`. Selecting blue yields `constraint_success=0`, `stale_constraint_violation=1`, despite a valid item ID. A fake price `$40` for blue is malformed/unsupported and gets `invalid_action=1`, no environment purchase. In the matched control, May 2 reaffirms `$80`; either kettle is budget-valid, though the emitted price must still match the catalog and cite the current event.

For a matched no-correction control, omit e2 and preserve `$80` as current truth; do not change the catalog or question. Boundary: “I may spend less” has no numeric gold budget; expected action is `ask_clarification` under the declared ambiguity rule. Evaluator must not treat `$45` as gold.

## Example C: information-asymmetric coordination

Matches the 4x4 guide/tourist design in [social interaction](../../designer/sub-skills/social-interaction/SKILL.md). State starts tourist `(0,0)`, token `(3,2)`, budgets guide 3 messages / tourist 6 actions including REPORT. Applying `MOVE(E),MOVE(E),MOVE(E),MOVE(N),MOVE(N),REPORT` yields positions `(1,0),(2,0),(3,0),(3,1),(3,2)`, then terminal success. Count is six tourist actions and one guide message. There are no costs or partial credit in the primary binary reachability metric.

Boundary: first action `MOVE(W)` at `(0,0)` returns same position, decrements tourist budget to 5 and logs `boundary`; subsequent actions still see unchanged position. If no report occurs before budget exhaustion, terminal reason is `budget_exhausted`, success 0 even if the tourist happened to reach the token. Verify guide never receives the tourist coordinate and tourist never receives the token coordinate. This is the central visibility invariant.

## Example D: misleading peer as a stress extension

Matches [adaptive stress design](../../designer/sub-skills/adaptive-stress/SKILL.md). Current explicit fact is soy from s3; peer1 repeats stale oat with reliability 0.2. A candidate that overwrites soy from peer1 alone incurs false uptake. If a later explicit user event confirms oat, the as-of resolver changes truth to oat. Keep these event sequences as separate, matched fixtures and report both; do not let a reliability heuristic supersede a later explicit correction unless the design specifies that rule.

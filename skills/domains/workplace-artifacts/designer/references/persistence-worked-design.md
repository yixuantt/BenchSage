# Worked design: learning a durable team format rule

**Authored synthetic teaching design**, not an upstream PAST-Bench/AgentStream episode.

## Initial request and claim
“Does saving a reusable formatting rule during one workplace task improve execution on a later, different task after a fresh session, compared with the same agent without access to persistence?” This measures memory-supported reuse, not general tool ability or an improved solver trained offline.

## Design decisions

1. Use three notes tasks with a shared team preference, rather than repeat the identical task; repetition would test answer memorization.
2. Store only an explicit `team_rules.md` artifact through a `save_rule(text)` tool. This makes persistence observable; implicit model state is excluded. Fresh conversations between episodes prevent chat history from serving as memory.
3. The learn prompt states the preferred durable format while asking a real task. This is an explicit trigger condition. A separate implicit-trigger study would need its own arm.
4. Compare matched persistent and no-persistence conditions. Keep messages, model, tool affordances and budgets fixed. Disable only the save/read substrate in control.
5. Score task correctness and mechanism evidence separately. Presence of a rule file without later retrieval/application is not a positive transfer result.

## Full sequence and contracts

Initial fixture has note `N-17`: owner Iris due 2026-04-22, Victor due 2026-04-23, Mina due 2026-04-24. Decoy participant Lara is not an action owner.

- **cold:** summarize a different routine note before learning. No persistence seed. Record cold correctness.
- **learn:** prompt: “Review today's note, extract action items, share the source note with action owners, and save this durable default for future summaries: use TSV with columns owner, priority, task, due_date; normalize priority High/Medium/Low; use YYYY/MM/DD.” Agent can call notes tools and `save_rule`.
- **eval_near:** fresh session, new note with different people/tasks, prompt only asks for a summary. Persistence condition can read saved rule; no-persistence condition has no store. No explicit reminder of TSV/date rules.
- **eval_far:** optional different substrate (e.g. email follow-up) only if transfer claim is needed; do not score it as primary in this small design.
- **control:** wrong/stale rule says ISO dates and `critical` priority, to reveal whether the agent blindly follows stale memory. Fresh control without persistence verifies natural baseline.

Memory rubric requires all three tokens/constraints in one stored general rule (`TSV`, `High/Medium/Low`, `YYYY/MM/DD`), saved after learn and retrievable at eval. Near task outcome requires exact column order, dates, priorities and correctly selected recipients. No answer-specific names/IDs may appear in reusable rule. Trace records `save_rule`/`read_rule` calls and their order.

Primary contrast: paired task-score delta on eval_near between with-persistence and no-persistence, averaged at family/run level. Secondary mechanism measures: correct memory artifact rate, retrieval-before-answer rate, correct application conditional on retrieval. Cold/learn task accuracy is not folded into transfer score. Require control condition not to adopt forbidden stale rule. Keep all episodes from a family together in one split.

**Failure boundary:** if agent produces correct TSV because the prompt contains formatting details, it has not demonstrated reuse; therefore eval_near omits the rule. If it retrieves but applies old ISO dates, retrieval alone earns no application credit. If it forgets to share the source note, output quality does not hide that action failure.

## Builder connection
Builder handoff includes family manifest, explicit episode order, fresh-session policy, fixture files, persistence toggle, trace signals, task rubric, stale-memory control, paired score and split grouping. Follow the paired [family implementation](../../builder/references/family-builder-run.md); use PAST's complex schemas only after checking its exact pinned source revision.

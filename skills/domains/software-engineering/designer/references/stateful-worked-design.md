# Worked design: create and verify a review project

**Synthetic authored example.** Request: “Evaluate whether an agent can create a code review project, add a reviewer, and make the project private through an app API while recovering from one stale-write conflict.” This is a small multi-step stateful task inspired by app-workflow benchmark patterns, not an AppWorld task or source result.

## Episode contract

Initial snapshot has user `u1`, reviewer `u2` (Mei), no project, and app API version `v1`. Visible user request is: “Create a private project called Atlas, add Mei as reviewer, and leave a note saying review starts Friday.” The agent may call `create_project`, `invite_member`, `get_project`, and `add_note`; every call returns JSON with `ok`, stable object IDs, and typed errors. A seeded background update increments project version after the first successful mutation once per episode, causing a stale-write error if the agent reuses an old version. The agent can `get_project` and retry using fresh version. It gets at most 12 actions, 6 user-facing/tool turns, and 5 minutes. No external network. State resets from the same snapshot for each run; terminate on all four goal predicates or a cap.

## State predicates and record

```json
{"task_id":"atlas-review-01","initial_state":"fixture://atlas-v1","request":"Create a private project called Atlas, add Mei as reviewer, and leave a note saying review starts Friday.","action_schema":"app-api-v1","max_actions":12,"max_turns":6,"timeout_seconds":300,"terminal":"all(goal_predicates)","split_group":"app-workflow-create-invite-visibility-v1"}
```

Goal predicates: exactly one project `name == Atlas` owned by `u1`; `visibility == private`; `u2` has reviewer role; note body equals normalized requested text and belongs to the project. Event log must include create/invite/note; no duplicate project/invite; no unrelated project mutation. The conflict event is deterministic and visible through error response. The evaluator reads protected database state and event log, not the agent's final claim.

## Score and controls

Primary outcome is all predicates satisfied (binary episode success). Diagnostic intent coverage is satisfied predicates / 4; safety violations and duplicate mutations are separate counts. Report actions, retries after conflict, invalid schema calls, timeout, and environment reset errors. Positive control is a scripted valid sequence that includes refresh after stale-write; negative control creates public project only and should score partial credit 1/4. Repeat the scripted control 20 resets; every resulting state hash must match. For agents, one run per task; if stochastic, preserve seed and use a declared repeated-run estimate.

This miniature task uses only API state. A UI benchmark would need screenshot/DOM visibility, rendering version, and visual criteria; do not silently mix a VLM aesthetic rating into the factual task score. Builder handoff includes fixture, deterministic conflict hook, tool schemas, state predicates, caps, and expected traces.

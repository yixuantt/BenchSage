# Worked implementation: habit-based scrub-brush search

Paired design: [habit-informed object navigation](../../../../designer/sub-skills/navigation-grounding/references/worked-design.md). This demonstrates a small authored schema; it is not UcON's released dataset.

## Raw-to-public/private records

Raw curator row (kept outside runtime):

```json
{"source_row":"curator-44","scene":"heldout_kitchen_02","request":"Find the scrub brush I last used for cleaning the patio.","target":"scrub_brush_03","habit":"I leave a clean brush to dry on the window sill.","placement_relation":"onTop(scrub_brush_03, window_sill_02)","generator":"manual-v1","review":"accepted"}
```

After assets resolve and simulator plausibility test:

```json
{"episode_id":"habit-test-006","split":"test","seed":6006,"scene_id":"heldout_kitchen_02","target_category":"scrub_brush","request":"Find the scrub brush I last used for cleaning the patio.","context":["I leave a clean brush to dry on the window sill.","I store cleaning tools in the shed after use."],"start_pose":"spawn_07","max_steps":50,"action_profile":"discrete_house_nav_v1"}
```

Private record: `target_instance=scrub_brush_03`, exact pose, visibility raycast API input, shortest path distance, valid stop radius 1.0 m. The public converter drops target instance, pose, route and shortest path. It preserves only category and context arm. Context order is seeded, retrieval arm selects 2 of 200 habits; no-habit arm has empty context; direct-answer arm contains only a separate explicit “window sill” clue and must be labeled as such.

## Episode and score trace

Starting at spawn 07, the policy emits `move_forward` 8 times, `turn_left` once, `open` once, `move_forward` 5 times and `stop`: 16 actions total. Protected evaluator sees target visible at 0.7 m. `success=1`. If route oracle length is 3.0 m and executed path is 4.0 m, `SPL=1*3/4=0.75`. Stop/inspect count in action cost, while path length counts only movement distance. If target had been hidden behind the closed cupboard at Stop, success would be 0 even if pose were 0.7 m from cupboard.

Boundary: a `STOP` at 1.01 m fails distance threshold. Unknown tool `teleport(target)` returns `invalid_action`, consumes one step, never reaches simulator. If the evaluator cannot locate target asset, mark environment-invalid before agent invocation and preserve the row in invalid-case report.

## Output and checks

```json
{"episode_id":"habit-test-006","success":true,"termination":"agent_stop","path_m":4.0,"shortest_path_m":3.0,"spl":0.75,"steps":16,"invalid_actions":0,"scene_hash":"...","grader_version":"visible_within_1m_v1"}
```

Check offline: split inheritance after paraphrase; target/private fields absent from serialized observation; `available_at` equivalent does not apply here, but every image is tied to scene/version; `SPL` formula passes exact `3/4`; Stop at 1.01 m fails; simulator crash is not agent Stop. Integration requires the selected simulator's visibility raycast, shortest-path oracle, and open-container state. When adapting UcON (`2602.06459`), supply explicit episode termination and scoring logic because the public repository leaves the reward function as a stub.

# Worked implementation: one hidden-layout pick-and-place episode

Paired design: [unseen arrangement transfer](../../../../designer/sub-skills/closed-loop-task-suites/references/worked-design.md). This is a proposed consumer implementation, not LIBERO/VIMA code.

## Inputs and records

Public JSONL row:

```json
{"task_id":"layout-test-017","split":"test","seed":817,"instruction":"Put the blue mug into the gray tray.","scene":"table_mug_tray_v1","tier":"hard","max_control_steps":500,"observation_profile":"rgb_front+wrist+proprio_v1","action_profile":"delta_pose7_v1","goal_spec_id":"mug_inside_tray_v1"}
```

Private grader row keyed to `layout-test-017`: `{mug_instance, tray_instance, tray_pose_world, inside_margin_m:0.01, support_frames:10}`. Keep public task JSONL mounted read-only to the agent; do not mount the private file. Asset manifest contains scene file SHA-256, simulator release, physics step and license reference.

## Runtime sequence

1. `load_episode(public_row, asset_manifest)` checks task ID, split, seed, schema version and file hashes.
2. `adapter.reset_episode(task_id, 817)` clears physics, loads the scene, sets robot/mug/tray transforms and seeds randomized layout. It returns `obs0` with exactly `rgb_front`, `rgb_wrist`, `joint_position`, `gripper_state`; task-private mug/tray pose stays in the verifier process.
3. `parse_action(raw)` requires a finite numeric list of length 7 in declared bounds. An extra field or NaN yields `invalid_action` and ends this candidate episode with a zero task score. Bounds are not silently clipped by the parser.
4. `adapter.step_agent(action, frames=10)` advances 10 × 1/200 s physics frames, updates camera, and returns next observation. The controller action duration is fixed, so a candidate cannot get more physics updates by returning early.
5. Grader checks at each post-step snapshot: mug bottom-center inside tray footprint by at least 0.01 m, support body = tray, and contact/support held for 10 consecutive frames. Ten valid frames set success; one frame outside resets the counter to 0. Timeout at 500 control actions yields `timeout`/failure.
6. Store raw action, normalized action only if the interface itself normalizes by definition, simulator frame, return/error, termination class and private verdict hash. Aggregate per test tier.

## Concrete normal and boundary traces

Normal trace: steps 1–44 approach/grasp; 45–81 transport; steps 82–88 lower mug; frames 871–880 are inside/supporting. Grader counter reaches 10 on frame 880, returns `success`, control steps 88. It is one success among 40 hard test cases, not an 88-sample score.

Boundary trace A: visual overlap occurs at step 88 but center margin is 0.009 m; predicate fails, support counter stays 0, and policy times out at 500. Output is `success=false`, `termination=timeout`, `steps=500`.

Boundary trace B: JSON action `[0,0,0,0,0,0,NaN]`; parser returns `invalid_action`, no physics step occurs, success false, raw output retained, invalid count increments. The benchmark does not repair it into a grasp command.

## Result row and checks

```json
{"task_id":"layout-test-017","seed":817,"split":"test","tier":"hard","success":true,"steps":88,"termination":"goal_predicate","invalid_actions":0,"collision_count":0,"simulator_hash":"sha256:...","grader_version":"mug_inside_tray_v1"}
```

Offline checks: public/private key sets match exactly; no private keys appear in observation JSON; IDs unique; `split=test` rows don't reuse scene-layout group; predicate rejects 9 mm margin and nine support frames; accepts 10 frames; replaying same seed yields same reset state digest. Integration checks require the selected simulator and robot assets.

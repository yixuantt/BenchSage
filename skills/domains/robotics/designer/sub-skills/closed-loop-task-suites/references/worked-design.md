# Worked design: can a pick-and-place policy generalize to unseen fixture layouts?

**Authored synthetic teaching example, not an upstream benchmark.** Initial research request: “Do visual pick-and-place policies trained on familiar household objects preserve task completion when the same objects appear in unseen table/fixture arrangements?” The question concerns object grounding plus action execution. It does not test novel object semantics, long-horizon planning, or real-robot transfer.

## Decision record

Use a simulator-backed, one-object transfer episode: place a colored mug into a named tray. The task unit is one seeded reset/instruction/rollout. We choose authored task templates with randomized fixture pose because a small, auditable task family is sufficient to isolate layout transfer. A procedural combinatorial generator would scale object/goal combinations, but would introduce a second claim about the generator and require stronger deduplication; we defer that extension. A trajectory-only evaluation would risk measuring imitation of one path, so the grader accepts any valid terminal state.

The public observation is two RGB views (front and wrist), 7-DoF arm joint/gripper state, and a fixed language instruction. No segmentation, object pose, success flag, or privileged scene graph is exposed. The action is a normalized 7-vector `[dx,dy,dz,rx,ry,rz,gripper]`; translation is clipped to ±2 cm per control step, rotation to ±0.1 rad, gripper to open/close. One action is held for 10 simulator frames at 20 Hz. This low-level interface costs more steps but makes trajectory control part of the claim. A high-level pick/place API is a viable alternative for planning studies, but would hide grasp execution failures.

Create 120 instance seeds. Train: 60 familiar fixture layouts; dev: 20 additional familiar layouts; test: 40 unseen fixture configurations generated from held-out table yaw/fixture offsets. Keep object mesh, tray, language template and goal fixed across splits; publish layout factor ranges, hide test seeds. The test isolates layout generalization but does not justify claims about unseen objects or language. The easy tier has clear line of sight and 20 cm object-to-tray distance; hard tier adds up to two non-contact distractors and partial occlusion. For this first suite, report the two tiers separately; avoid a single composite.

Goal predicate: mug's bottom-center lies within tray bounds with vertical support/contact by tray for 10 consecutive physics frames. Success is evaluated only by a verifier reading simulator state after the policy stops or times out. At 500 control steps, mark timeout and failure. A collision with the table edge is a diagnostic, not failure unless it causes a safety-stop condition. A broken object, NaN state, or unreachable reset invalidates the task and is regenerated from a logged replacement seed before testing; an agent exception remains an episode failure.

Compare a random action policy, a scripted motion-planning pick/place oracle, and the candidate policy on identical hidden seeds. Report success/40 per test tier, median control steps among all episodes (timeouts assigned 500), collision count, and reset failures. The oracle must solve at least 95% of generated instances; investigate harder failures before release. Baselines are engineering controls and do not make the test distribution representative of domestic service.

## Concrete task records

Public task manifest row:

```json
{"task_id":"layout-test-017","split":"test","seed":817,"instruction":"Put the blue mug into the gray tray.","scene":"table_mug_tray_v1","tier":"hard","max_control_steps":500,"observation_profile":"rgb_front+wrist+proprio_v1","action_profile":"delta_pose7_v1","goal_spec_id":"mug_inside_tray_v1"}
```

Private grader row:

```json
{"task_id":"layout-test-017","mug_instance":"mug_blue_01","tray_instance":"tray_gray_01","tray_pose_world":[0.42,-0.12,0.74,0,0,0.31],"inside_margin_m":0.01,"support_frames":10}
```

Never include the private row in the prompt, environment-visible `info`, or agent writable directory. Each reset uses the same manifest seed and simulator build. The policy receives the public row's instruction and observation; it need not read internal task IDs that encode split information.

## Boundary and release checks

Normal case: mug center is 3 cm inside the tray footprint and remains supported for 10 frames; the verifier returns `success=true`. Boundary case: mug center is 9 mm inside, below the 1 cm margin, so it fails even if it visually overlaps; a second case with valid placement for 9 frames then tipping out also fails. A duplicate mesh/layout hash found across train and test invalidates the split. If no deterministic state predicate can distinguish supported placement from visual overlap, reduce the claim or add a human-validated judge with reliability measurement.

## Handoff

Implement the public manifest and separate private grader table, deterministic seeded reset, observation/action adapter, fixed 10-frame action hold, 500-step timeout, hidden state predicate, invalid-reset replacement log, random/oracle baselines and per-tier result schema. Record simulator release, assets/license, physics timestep, randomization ranges and hashes. The example is deliberately small: one goal and one layout axis. Extend objects, language, or hardware only as a separately stated experiment.

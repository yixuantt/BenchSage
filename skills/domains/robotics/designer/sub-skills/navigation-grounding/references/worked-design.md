# Worked design: does a user-habit memory help household object search?

**Authored synthetic design, based on the habit-conditioned search mechanism in UcON (2602.06459); not an upstream task or claimed measurement.** Initial request: “Does access to a user's stored placement habits improve an embodied agent's ability to find a requested object in a household scene, compared with ordinary category/scene priors?”

## Why this task route

The tested capability is using contextual habit information at search time, not learning habits from interaction. Choose an Omnigibson-style object-navigation episode with a fixed target class and a randomized target placement. Use a controlled three-arm comparison: (A) no user-habit context, (B) a large mixed habit base requiring retrieval, and (C) a concise target-location answer. Arm B tests retrieval plus reasoning; arm C is a diagnostic upper bound, not a fair same-information ablation because it removes retrieval. A path-grounded natural-language dialogue task would be an alternative if the question concerned clarification behavior; it would add annotator/dialogue confounds. This authored handoff uses 50 steps to keep the example compact; the UcON README documents a 300-step episode, while the repository includes a separate 50-step smoke configuration.

The unit is one scene, target request, initial pose and 50-step rollout. Use 8 train scenes and 4 held-out scenes; objects and language templates also have disjoint train/test instances. A separate in-category test can share categories but use new asset instances. The scene must include at least two plausible distractor placements and a traversable route to target. Sample placements by a deterministic seed; discard and log any physically invalid arrangement before splitting. Do not report test generalization if held-out scenes were used to tune prompt/retrieval.

## Public task and interaction

Agent receives a natural-language request, user context according to arm, RGB observations, egocentric heading, and last action. Context is shuffled deterministically and may include irrelevant habits; target location is not directly identified in arm B. Agent can move forward 0.25 m, turn ±90°, look up/down, open a supported articulated container, inspect, or `STOP`. Every command consumes one step except a returned invalid action, which consumes one step and is counted. The simulator provides no coordinates, semantic map or `find_success` field in public observations. Budget is 50 steps.

Example public record (habits shown for arm B):

```json
{"episode_id":"habit-test-006","scene_id":"heldout_kitchen_02","target_category":"scrub_brush","request":"Find the scrub brush I last used for cleaning the patio.","context":["I store cleaning tools in the shed after use.","I often leave a clean brush on the window sill to dry.","I put the watering can by the back door."],"start_pose":"spawn_07","actions":["move_forward","turn_left","turn_right","look_up","look_down","open","stop"],"max_steps":50}
```

The matched private grader row stores object instance, world pose, scene visibility raycast, and valid stop threshold. Success at STOP requires the target object to be visible and within 1.0 m. Episode timeout or invalid Stop is failure. This threshold follows the UcON paper's visibility-and-distance predicate, while caller-side episode termination and scoring must be supplied by the benchmark wrapper. Use shortest path only for SPL, not as a visible clue.

## Generation, scoring and revealing boundary

Synthetic habit generation can use a language model to propose natural-language/spatial pairs, then validate (1) placement relation is physically supported, (2) habit text entails that relation, and (3) target class and referenced object resolve to scene assets. Store generator model/prompt, raw candidate, validator result, resolved asset, scene, and final habit. Human-audit a stratified sample and every ambiguous relation. If the habit says “on the window sill” but the object is inside a cabinet, reject the pair rather than trusting fluency. Keep the full context and retrieval result in internal logs; only the arm's allowed text is public.

Primary measures are SR `successes / all episodes` and SPL `success * shortest navigable distance / max(shortest distance, traveled distance)`. Invalid action rate, step count (timeout counts 50), and retrieval precision are secondary; define retrieval precision only if retrieved habit IDs can be observed reliably. Report paired per-episode difference across arms and per held-out scene; do not treat 50 steps as independent samples. Baselines: random valid movement, a semantic object-search baseline without habits, and direct-answer arm C.

Boundary case: an object is in a cupboard that is closed; the habit correctly states the cupboard, but an invalid `STOP` before opening it fails. Normal case: visible brush at 0.7 m and a Stop gives success; navigating next to the right cupboard with no visible target is not success. The score therefore measures search and stopping, not merely habit-text classification.

## Builder handoff and limitation

Implement generator/validator tables, scene-reset record, three prompt arms, fixed action adapter, private stop grader, shortest path calculation, paired score aggregation, and seed/split manifests. UcON (`2602.06459`) defines 22 initial scenes and roughly 22,600 habits across 489 categories with sequential placement, random valid placement choice, and a 10-task `Merom_0_int` test example on GPU / OmniGibson 1.0.0; this 12-scene synthetic contract illustrates the data and oracle mechanics without requiring OmniGibson at design time.

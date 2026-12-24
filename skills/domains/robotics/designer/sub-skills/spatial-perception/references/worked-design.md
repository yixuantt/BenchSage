# Worked design: can an agent answer geometric relation questions under occlusion?

**Authored synthetic teaching design, using the scene-grounded question pattern in SpatialAct (2605.31148); not an upstream task.** Initial request: “Can a vision-language agent identify object-to-object spatial relations when distractors and partial occlusion make language priors unreliable?”

## Design choice

This is a static single-frame prediction task. The evaluation unit is `(scene, camera pose, target pair, question)`. The agent sees one 640×480 RGB image and a question such as “Is the mug left of the tray from the camera's view?” It returns exactly one label: `left`, `right`, `overlapping`, `not_visible`, or `uncertain`. We choose camera-relative relation because that is visibly answerable and can be grounded in projected geometry; world-frame “left” would require an explicit frame cue. A point-cloud input could reduce occlusion ambiguity, but would test 3D perception instead of RGB interpretation, so it is a separate track.

Construct 1,200 small scenes from 4 object families × 10 layouts × 30 deterministic seeds. Train/dev/test split by layout template (6/2/2 layouts), not rendered images. Place target/distractor objects within calibrated camera frustum; randomize yaw, lighting and occluder placement independently. Generate 3 questions per scene only after split assignment; all questions/renders inherit the scene split. Exclude a case if either object is outside the camera frustum. Keep partial occlusion as a labeled attribute; for fully invisible target, gold is `not_visible`, not a guessed relation.

## Ground truth and score

From simulator transforms, project each target's oriented 3D bounding box into the camera. Compute visible projected polygon centroids `c_mug`, `c_tray`; gold is `left` iff `x_mug < x_tray - epsilon`, `right` iff `x_mug > x_tray + epsilon`, otherwise `overlapping`; set `epsilon=3 pixels`. If target visible fraction <0.05, label `not_visible`. For ambiguous/near-boundary cases with `|x_mug-x_tray| <= 3`, label `overlapping`. Human review checks a stratified sample of projected overlays, not the coordinate labels.

Public record:

```json
{"sample_id":"rel-test-019-q1","split":"test","image":"images/scene-019-cam-0.png","question":"Is the blue mug left of the gray tray from this camera view?","label_set":["left","right","overlapping","not_visible","uncertain"],"frame":"camera_pixel_xy_v1"}
```

Hidden annotation:

```json
{"sample_id":"rel-test-019-q1","target_ids":["mug_02","tray_01"],"centroids_px":{"mug_02":[211.4,302.0],"tray_01":[352.1,306.3]},"visible_fraction":{"mug_02":0.72,"tray_01":0.93},"gold":"left","epsilon_px":3}
```

Primary score is macro-F1 over four geometry labels excluding `uncertain` as a prediction error; also report `uncertain` rate and coverage (`non-uncertain predictions / samples`). `not_visible` remains a scored class. Malformed JSON, unknown labels, or extra text score incorrect and count invalid separately. Baselines: always-majority class, color/centroid heuristic, and hidden geometric oracle for label validation.

## Revealing cases

Normal: mug centroid x=211 px, tray x=352 px, both visible; gold `left`, prediction `left` correct. Boundary: x difference=2.5 px, inside epsilon; gold `overlapping`; prediction `left` is wrong even though the general direction appears plausible. Failure: target visible fraction 0.03; gold `not_visible`; guessing `left` is wrong. Split check: another camera render of the same scene cannot cross into train.

## Handoff

Builder receives the scene generator/version, camera calibration, projection function, exact label thresholds, image/public schema, hidden geometry table, split by layout template, class metric and invalid policy. If replacing RGB with LiDAR, replace the task schema and metric rather than reusing this result. The example makes no claim about SpatialAct's actual corpus size, Blender scripts or measured model performance.

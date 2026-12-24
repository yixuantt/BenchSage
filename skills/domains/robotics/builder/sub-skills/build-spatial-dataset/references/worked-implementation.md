# Worked implementation: camera-relative object relation set

Paired design: [geometric relation QA](../../../../designer/sub-skills/spatial-perception/references/worked-design.md). This small schema and arithmetic are authored; it is not SpatialAct's released dataset.

## Intermediate records

Source scene row:

```json
{"scene_id":"scene-019","layout_template":"layout-b","seed":19019,"asset_ids":["mug_blue_v2","tray_gray_v1"],"camera":{"fx":520,"fy":520,"cx":320,"cy":240,"width":640,"height":480,"frame":"camera_optical_v1"}}
```

After render, public JSONL row:

```json
{"sample_id":"rel-test-019-q1","scene_id":"scene-019","split":"test","image":"images/scene-019-cam-0.png","image_sha256":"...","question":"Is the blue mug left of the gray tray from this camera view?","label_set":["left","right","overlapping","not_visible","uncertain"],"frame":"camera_pixel_xy_v1"}
```

Hidden label row stores target IDs, projected centroids, visible fractions, gold label and `epsilon_px=3`. Conversion process is: load scene transforms → render calibrated camera → project oriented boxes → clip polygons to image → compute visible fractions → apply threshold rule → write public image/prompt separately from private label. All question variants inherit `scene-019`'s assigned split.

## One score calculation

Prediction is `{"sample_id":"rel-test-019-q1","label":"left"}`. Hidden centroids are mug `(211.4,302.0)`, tray `(352.1,306.3)`, both visible above 0.05; `211.4 < 352.1 - 3`, so gold is left. Prediction matches. For a two-class reference tally, class `left` has TP=1, FP=0, FN=0 → F1=1; if this were the only gold class, macro-F1=1. The full benchmark averages all declared classes and scene groups, not one sample.

Boundary: mug x=349.5, tray x=352.0; difference=2.5 px, within epsilon, so gold `overlapping`; a `left` prediction increments FP(left) and FN(overlapping). Visibility 0.03 makes gold `not_visible` even if its projected center lies left. If the output says `{"label":"Left-ish"}` or repeats the same sample ID twice, parser marks it invalid and scores incorrect; it does not normalize strings.

## Output and validation

```json
{"sample_id":"rel-test-019-q1","gold":"left","prediction":"left","correct":true,"invalid":false,"scene_id":"scene-019","split":"test","evaluator":"relation-macro-f1-v1"}
```

Offline checks: `|dx|=3` follows the designer's inclusive overlapping zone (`abs(dx) <= epsilon`); visibility threshold is `<0.05`; exactly 0.05 remains visible; each sample ID resolves once; all renders from one layout stay in one split; private centroids do not serialize into agent input. Integration requires actual asset transforms, camera calibration, and a deterministic renderer.

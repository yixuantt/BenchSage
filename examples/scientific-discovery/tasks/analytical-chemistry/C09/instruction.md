# C09

Do chemical profiles predict variability in sensory ratings as well as their average? Develop a dispersion model from group-respecting out-of-fold rating errors, assess it on held-out ratings, and inspect calibration and error by predicted dispersion. Absolute rating error is an operational dispersion target, not a known intrinsic variance.

The observation unit is one recorded wine measurement profile. Chemistry and ordinal sensory ratings are observational. No vineyard, batch, vintage or bottle identity is available. Ratings are analyzed on their recorded score scale; adjusted associations are not independent causal effects. Exact measurement profiles are grouped before fixed stratified 75/25 development/test splitting; a quarter of development groups form public validation. Keep record groups intact. Claims concern public validation; submit blind test predictions for independent paired-loss/confusion audits. No minimum performance improvement is required for a scientifically valid negative finding. Fit a mean-rating model and a second model for its absolute prediction error. Cross-fit only inside training groups before fitting the error model. Blind grading reports predicted versus observed absolute errors by predicted-dispersion quartile; this audits calibration without assuming a positive dispersion-prediction gain. Choose and justify an analysis, account for missing observations, quantify uncertainty, and state a bounded conclusion.

Use the typed JSON analysis interface documented in SPEC.md. Read view.json for the public claim contract and dictionary.json for variables. Submit one analysis.json conforming to the graph schema from `python -m discoverybench tools`. The graph must contain computed evidence for every required estimand and structured claims that cite it. Optional prose in `note` is displayed but is not scored. All inference is confined to these sampled populations.

Public estimands:

- `dispersion_gain`: Validation MAE improvement in predicting absolute sensory-rating error beyond a constant OOF-error baseline; units `quality-score absolute-error MAE gain`; population `held-out validation wine profiles`; interpretation `predictive`.

Select methods and diagnostics yourself. A credible inconclusive finding is allowed; an interval including zero does not demonstrate absence or equivalence. Use an immutable fresh session for this episode. Operational limits and the scoring policy are defined in SPEC.md.

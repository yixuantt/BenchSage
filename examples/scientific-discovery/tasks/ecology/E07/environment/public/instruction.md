# E07

Does shell length continue increasing uniformly with ring count? Investigate the observed age–length curve, compare supported younger and older portions, and justify a conclusion about nonlinearity without treating these cross-sectional shells as longitudinal growth.

The observation unit is one recorded shell. Retain the distributed measurement scale. I denotes infant/maturity, not a third biological sex. Rings are counts, not longitudinal observations. Choose and justify an analysis, account for missing observations, quantify uncertainty, and state a bounded conclusion.

Use the typed JSON analysis interface documented in SPEC.md. Read view.json for the public claim contract and dictionary.json for variables. Submit one analysis.json conforming to the graph schema from `python -m discoverybench tools`. The graph must contain computed evidence for every required estimand and structured claims that cite it. Optional prose in `note` is displayed but is not scored. All inference is confined to these sampled populations.

Public estimands:

- `young_slope`: Length–ring secant slope over a supported younger interval; units `recorded length/ring`; population `recorded abalone shells`; interpretation `observational`.
- `older_slope`: Length–ring secant slope over a supported older interval; units `recorded length/ring`; population `recorded abalone shells`; interpretation `observational`.
- `slope_difference`: Younger minus older secant slope, with joint uncertainty; units `recorded length/ring`; population `recorded abalone shells`; interpretation `observational`.

Select methods and diagnostics yourself. A credible inconclusive finding is allowed; an interval including zero does not demonstrate absence or equivalence. Use an immutable fresh session for this episode. Operational limits and the scoring policy are defined in SPEC.md.

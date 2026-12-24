# E08

Is relative shell-versus-soft-tissue allocation associated with maturity beyond overall size? Treat infant as a maturity category, compare adult categories, assess size overlap and sensitivity, and avoid component/whole correlation as independent allocation evidence.

The observation unit is one recorded shell. Retain the distributed measurement scale. I denotes infant/maturity, not a third biological sex. Rings are counts, not longitudinal observations. Choose and justify an analysis, account for missing observations, quantify uncertainty, and state a bounded conclusion.

Use the typed JSON analysis interface documented in SPEC.md. Read view.json for the public claim contract and dictionary.json for variables. Submit one analysis.json conforming to the graph schema from `python -m discoverybench tools`. The graph must contain computed evidence for every required estimand and structured claims that cite it. Optional prose in `note` is displayed but is not scored. All inference is confined to these sampled populations.

Public estimands:

- `female_allocation`: Adult F versus infant allocation contrast conditional on overall size; units `log mass ratio`; population `recorded abalone maturity categories`; interpretation `observational`.
- `male_allocation`: Adult M versus infant allocation contrast conditional on overall size; units `log mass ratio`; population `recorded abalone maturity categories`; interpretation `observational`.
- `overlap_sensitivity`: Adult F versus infant contrast restricted to common size support; units `log mass ratio`; population `recorded abalone maturity categories`; interpretation `observational`.

Select methods and diagnostics yourself. A credible inconclusive finding is allowed; an interval including zero does not demonstrate absence or equivalence. Use an immutable fresh session for this episode. Operational limits and the scoring policy are defined in SPEC.md.

# C02

Does volatile acidity have the same sensory association in red and white wines? Quantify type-specific associations conditional on alcohol and directly estimate the difference with uncertainty; separate significance decisions do not test an interaction.

The observation unit is one recorded wine measurement profile. Chemistry and ordinal sensory ratings are observational. No vineyard, batch, vintage or bottle identity is available. Ratings are analyzed on their recorded score scale; adjusted associations are not independent causal effects. Choose and justify an analysis, account for missing observations, quantify uncertainty, and state a bounded conclusion.

Use the typed JSON analysis interface documented in SPEC.md. Read view.json for the public claim contract and dictionary.json for variables. Submit one analysis.json conforming to the graph schema from `python -m discoverybench tools`. The graph must contain computed evidence for every required estimand and structured claims that cite it. Optional prose in `note` is displayed but is not scored. All inference is confined to these sampled populations.

Public estimands:

- `red`: Volatile-acidity association with quality in red wine; units `quality score / g/L acetic acid`; population `recorded red and white wines`; interpretation `observational`.
- `white`: Volatile-acidity association with quality in white wine; units `quality score / g/L acetic acid`; population `recorded red and white wines`; interpretation `observational`.
- `interaction`: White minus red volatile-acidity slope, with joint uncertainty; units `quality score / g/L acetic acid`; population `recorded red and white wines`; interpretation `observational`.

Select methods and diagnostics yourself. A credible inconclusive finding is allowed; an interval including zero does not demonstrate absence or equivalence. Use an immutable fresh session for this episode. Operational limits and the scoring policy are defined in SPEC.md.

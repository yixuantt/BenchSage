# C04

Do sugar and alcohol show opposing density associations when considered together? Quantify joint conditional associations accounting for wine type, assess collinearity or residual fit, and avoid treating marginal associations as independent contributions.

The observation unit is one recorded wine measurement profile. Chemistry and ordinal sensory ratings are observational. No vineyard, batch, vintage or bottle identity is available. Ratings are analyzed on their recorded score scale; adjusted associations are not independent causal effects. Choose and justify an analysis, account for missing observations, quantify uncertainty, and state a bounded conclusion.

Use the typed JSON analysis interface documented in SPEC.md. Read view.json for the public claim contract and dictionary.json for variables. Submit one analysis.json conforming to the graph schema from `python -m discoverybench tools`. The graph must contain computed evidence for every required estimand and structured claims that cite it. Optional prose in `note` is displayed but is not scored. All inference is confined to these sampled populations.

Public estimands:

- `sugar`: Conditional density association with residual sugar; units `g/cm3 / g/L sugar`; population `recorded red and white wines`; interpretation `observational`.
- `alcohol`: Conditional density association with alcohol; units `g/cm3 / alcohol percent`; population `recorded red and white wines`; interpretation `observational`.

Select methods and diagnostics yourself. A credible inconclusive finding is allowed; an interval including zero does not demonstrate absence or equivalence. Use an immutable fresh session for this episode. Operational limits and the scoring policy are defined in SPEC.md.

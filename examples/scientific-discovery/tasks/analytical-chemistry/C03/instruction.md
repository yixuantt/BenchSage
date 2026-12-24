# C03

How do acid concentration and pH relate, and is their association consistent across wine types? Explore curves and supported contrasts with uncertainty, and check whether the observations support perfect acidity–pH equivalence. These measurements have different meanings and units.

The observation unit is one recorded wine measurement profile. Chemistry and ordinal sensory ratings are observational. No vineyard, batch, vintage or bottle identity is available. Ratings are analyzed on their recorded score scale; adjusted associations are not independent causal effects. Choose and justify an analysis, account for missing observations, quantify uncertainty, and state a bounded conclusion.

Use the typed JSON analysis interface documented in SPEC.md. Read view.json for the public claim contract and dictionary.json for variables. Submit one analysis.json conforming to the graph schema from `python -m discoverybench tools`. The graph must contain computed evidence for every required estimand and structured claims that cite it. Optional prose in `note` is displayed but is not scored. All inference is confined to these sampled populations.

Public estimands:

- `red`: pH versus fixed-acidity secant slope on a supported range in red wine; units `pH / g/L tartaric acid`; population `recorded wines within each type`; interpretation `observational`.
- `white`: pH versus fixed-acidity secant slope on a supported range in white wine; units `pH / g/L tartaric acid`; population `recorded wines within each type`; interpretation `observational`.

Select methods and diagnostics yourself. A credible inconclusive finding is allowed; an interval including zero does not demonstrate absence or equivalence. Use an immutable fresh session for this episode. Operational limits and the scoring policy are defined in SPEC.md.

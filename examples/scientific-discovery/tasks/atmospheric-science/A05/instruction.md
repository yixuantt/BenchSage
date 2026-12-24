# A05

Is pollution associated with moisture conditions beyond temperature and calendar structure, and is the supported shape sensitive to weather adjustment?

The observation unit is one local-time observational period. Time is station local time. Pollution and airport weather are spatially separated; these are observational associations. Missing pollution is unobserved and is never a zero measurement. Depression is daily mean temperature minus dew point, in degrees C; it is a moisture proxy rather than measured relative humidity. Investigate shape and pressure/direction sensitivity. The declared secant ranges are inside the observed distribution; a linear shape is allowed if its limitations and evidence are retained. No causal humidity effect is identified. Choose and justify an analysis, account for missing observations, quantify uncertainty, and state a bounded conclusion.

Use the typed JSON analysis interface documented in SPEC.md. Read view.json for the public claim contract and dictionary.json for variables. Submit one analysis.json conforming to the graph schema from `python -m discoverybench tools`. The graph must contain computed evidence for every required estimand and structured claims that cite it. Optional prose in `note` is displayed but is not scored. All inference is confined to these sampled populations.

Public estimands:

- `low_slope`: Conditional pollution–dew-point-depression secant over 2–8 degrees C; units `ug/m3 per degree C`; population `qualifying local days, 2010–2014`; interpretation `observational`.
- `high_slope`: Conditional secant over 12–18 degrees C; units `ug/m3 per degree C`; population `qualifying local days, 2010–2014`; interpretation `observational`.
- `shape`: Lower minus higher-range conditional secant; units `ug/m3 per degree C`; population `qualifying local days, 2010–2014`; interpretation `observational`.
- `weather_sensitivity`: Lower-range secant after additional pressure/direction adjustment; units `ug/m3 per degree C`; population `qualifying local days, 2010–2014`; interpretation `observational`.

Select methods and diagnostics yourself. A credible inconclusive finding is allowed; an interval including zero does not demonstrate absence or equivalence. Use an immutable fresh session for this episode. Operational limits and the scoring policy are defined in SPEC.md.

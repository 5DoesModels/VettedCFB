# Frozen specification (written before any confirmation data was scored)
FROZEN AT: 2026-12-23T06:55:46Z

Recommended expectation model "K1" (code: proj.py, class Proj(GLM('cr(pctf, df=6) + unr + ph + nonhs', yearfe=False))):
- pct = percentile of the 247 Composite rating within the signing class, among all rated pool recruits (HS, JUCO, prep pooled), 0.70-placeholder 2-stars excluded from the ranking.
- Poisson (quasi-likelihood) GLM: log E[draft points] = natural cubic spline of pct (6 df) + unrated flag + 0.70-placeholder flag + non-high-school flag (JUCO and prep together, as today). No class-year terms, no position terms, no conference/level terms.
- The fitted curve is made monotone in pct by isotonic projection, separately for high school and non-high school.
- Fitted on every player of the fit classes (same population as today). Class factor and timing curve unchanged from production.
Not adopted: 5-star bands (tiny gain), raw-rating splines (rating scale drifts), position-specific curves (no gain), separate JUCO/prep curves (no gain), level in expectation (see question 2), excluding draft-selected hand-added records from fitting (flagged separately).

Confirmation protocol (scored once each, no re-tuning):
- Both the current model and K1 are fitted on classes 2002-2012 only.
- Confirmation A: classes 2013-2016. Confirmation B: classes 2017-2020, 2017-2018 reported separately; 2019-2020 use the timing curve fitted on 2002-2012 (single curve; it cancels under class normalization).
- Measures: fold-style deviance and MSE (class-normalized), differences vs current with 2,000-sample paired bootstrap, calibration slope, calibration table, worsened-group rule.
- Also scored once on confirmation data: (i) prep-school recruits, actual / expected under the high-school curve vs. the non-high-school curve; (ii) transfer calibration table (non-transfer, up, down, lateral, to non-FBS / no destination) under K1.

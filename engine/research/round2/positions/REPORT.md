# Position evaluations: can any be made reliable? (prereg question 3, Dec. 23, 2026)

**Answer: no, not as grades.** A coach's own results at one position barely predict his future results there. Once his overall development is known, his position history adds nothing. Position statistics can still be shown with intervals and a clear warning, but they shouldn't carry letters or rankings.

Measure: actual ÷ expected per coach and position (credited players), with expectations fitted on training classes only (v1.6 structure). Model: normal-normal on the ratio scale with quasi-Poisson sampling variance (variance ≈ 42 × expected for points, checked).

## 1. True between-coach variance and reliability (development classes 2002–2012)

Headline outcome: **drafted vs expected drafted**. SD = spread of true coach ratios (REML). The 95% profile interval is on the variance. Reliability (rel) is τ²/(τ² + sampling variance) at n credited players.

| Pos | SD | τ² 95% | rel n=10 | rel n=20 | rel n=40 | n for 0.5 | site median n |
|---|---|---|---|---|---|---|---|
| QB | .22 | 0–.31 | .06 | .12 | .22 | 145 | 9 |
| RB | .21 | 0–.21 | .07 | .14 | .24 | 125 | 10 |
| WR | 0 | 0–.08 | 0 | 0 | 0 | ∞ | 14 |
| TE | .18 | 0–.19 | .06 | .12 | .21 | 147 | 8 |
| OL | .19 | 0–.11 | .05 | .09 | .17 | 198 | 20 |
| DL | 0 | 0–.05 | 0 | 0 | 0 | ∞ | 11 |
| EDGE | .19 | 0–.18 | .06 | .11 | .20 | 159 | 13 |
| LB | .35 | .03–.26 | .15 | .26 | .42 | 56 | 14 |
| DB | .19 | 0–.12 | .06 | .11 | .19 | 167 | 20 |
| Overall (all players) | .27 | .05–.10 | .10 | .19 | .32 | 86 (60–127) | 108 |

Points give the same picture (mean rel at n=20: .106 both). Seven of nine τ² intervals include zero. Method of moments and an odd/even-class covariance estimator agree (overall .074 vs .072). At n=5, today's minimum, reliability is ≤ .08 everywhere.

## 2. Hierarchical model (position = coach overall + position deviation)

- 9 positions: deviation variance 0 (95% upper .026 points, .018 drafted: SD ≤ .16) vs coach overall SD .26. Units and rooms: also 0. Offense/defense: .037 (.005–.084), but it fails out of sample.
- MixedLM cross-check (Pearson residuals) gives coach×position .040, but a simulation with no position signal gives .021–.034: mostly roster mix.

**Chronological test** (% reduction in validation Poisson deviance vs average; bootstrap 95% over coaches):

| Predictor | Dev folds (pts / drafted) | Conf. A 2013–16 (pts / drafted) | Conf. B 2017–20 (pts / drafted) |
|---|---|---|---|
| Coach overall | 2.4 / 2.8 | 8.2 (3.3–13.8) / 5.2 | 9.8 (2.4–17.3) / 5.3 |
| Position only, shrunk | −0.1 / 0.2 | 1.8 / 1.7 | 2.0 / 0.7 |
| Hierarchical | = overall | = overall | = overall |
| Today's raw position measure | −69 / −63 | −101 / −104 | −71 / −83 |

At side level the hierarchical model never beats overall. **No detectable position-specific signal beyond the coach's overall effect.** Today's raw measure forecasts worse than calling everyone average.

## 3. Position-specific expectations

Per-position rating curves worsened validation deviance (+1.0% points, +1.1% drafted); reliability barely moved. Rejected.

## 4. Pooling and more history

Units/rooms need 61–404 players for 0.5. Defense side (drafted) reaches 0.5 at ~65 players (41–111; 138 of 349 coaches), but adds nothing beyond overall out of sample. No single position reaches 0.5 at real sample sizes (largest: 25 QB, 75 OL). Pre-2002 classes and position-coach staff data are unavailable.

## 5. Outcome alternatives

Drafted vs expected ties points at position level and beats it overall (n for 0.5: 86 vs 142); rounds is worst (rel20 .063). Headline: drafted; secondary: points.

## 6. Recommended display (`positions_spec.json`)

Per coach-position (≥5 credited players): players, drafted, expected drafted, first-rounders, points vs expected, **ratio with 95% interval**, reliability label, full player history (class, stars, rating, recruit type, share, expected draft probability, outcome).

**Formulas.**
- A = Σw·y and E = Σw·e.
- k = Σw²·v / E, with v = e(1−e) for drafted and v = φ_g·e for points.
- 95% interval = [k/E · χ²₀.₀₂₅(2A/k)/2, k/E · χ²₀.₉₇₅(2A/k+2)/2].
- Reliability = τ²_g / (τ²_g + k/E).
- Labels: under .3 "Low", .3–.5 "Limited", .5 and up "Moderate".

**Interval check** (shuffled coach labels): coverage 98% dev; A 98%/96%; B 98%/89% (drafted fails with old expectations). Real units excluding 1: 1.2–3.1% in dev, the same as the shuffled false-flag rate, so almost none differ from average.

**Labels.**
- Interval includes 1: "Within the normal range: too few players to tell this coach apart from an average coach at QB."
- Interval clear of 1: "Clearly above expected. Position results rarely repeat, so this is a record, not proof of a QB skill."
- Every card: "Best guess for his future QB results: his overall development (1.12× expected). His QB history adds little beyond that."
- Under 5 players: list only.

**Rankings.** No letters, no #1. Optional: "Most drafted above expected at QB (historical record, not a skill ranking)", sorted by drafted minus expected, ≥10 players and ≥2 expected, intervals shown, with a banner that position results barely predict future results.

## Deviations from the pre-registered plan

1. Coach-level persistence scored by validation deviance (correlations also computed). Rank split-half dropped: zero-heavy small units make ranks correlate through roster size.
2. Validation targets centered on each window's position mean: older expectations overpredict later classes (actual ÷ expected .49–.74) as the recruit pool grows.
3. Credited expectation = w·e (see below). Hierarchical fit by ML; MixedLM used share ≥ .5, unweighted.
4. **Claim 3 failed in B for drafted (not re-tuned):** within-window rel at n=20 ≥ .5 at DB, DL, EDGE, QB, RB, WR (WR also for points); A all < .5. B's 89% coverage shows understated sampling variance, which inflates τ². Unresolved; needs a new pre-registered test with era-calibrated expectations.

## Credit-weighting issue in strict_oos.py

`pae()` subtracts full expectation from share-weighted points (a 0.3-share player keeps 30% of points, 100% of expectation). Rerun on copies in `weightcheck/` (2013–2018):

| Version | v1.5 | v1.6 | v1.6 − v1.5 (95%) | Shrinkage K (level-adjusted) |
|---|---|---|---|---|
| As written | .14 | .30 | −.03 to .27 | 62 |
| Fixed | .34 | .55 | .02 to .31 | 405 |

The v1.6 gain holds and is clearer, but K changes a lot. Check the site build for the same mismatch before v1.6 is final. Originals untouched.

## Limitations

Draft-only outcome (misses starters, free agents); normal model on lumpy data (intervals slightly conservative); recruiting positions misfile switchers; assistants not modelled; nothing here isolates the head coach from staff, scheme, resources or selection.

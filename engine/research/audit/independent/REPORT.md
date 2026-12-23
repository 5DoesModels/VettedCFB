# Independent strict out-of-sample test: v1.6 vs v1.5 coach development (Dec. 23, 2026)

Code: `oos_test.py`, `robustness.py` (written from scratch); outputs `results.json`, `robustness.json`. Training = classes 2002–12; test = 2013–18 (main), 2013–20 (sensitivity). Paired bootstrap, 2,000 coach resamples. At least 15 credited players per period: n = 130. My code reproduces the original leaky v1.5 figure (0.362, 126 coaches).

## Verdict: holds, with qualifications
v1.6 forecasts later development better than v1.5 in every variant. Strictly refitted, the forecast goes from **0.42 to 0.57** (not 0.36 → 0.48). The gain comes from **per-player scaling plus shrinkage, not the level adjustment**, and both measures lean heavily on a few elite coaches.

## Strict numbers (main: test 2013–18; test class factor = mean of training 2010–12 factors, 0.785)
| Measure | Pearson [95% CI] | Spearman | Standardized LOO MSE |
|---|---|---|---|
| v1.5 (per career season) | 0.418 [0.16, 0.62] | 0.229 | 0.888 |
| v1.5, period seasons | 0.434 | 0.239 | 0.874 |
| v1.5, per player (no K) | 0.470 [0.25, 0.66] | 0.236 | 0.838 |
| level adjustment only (per season) | 0.438 | 0.277 | 0.872 |
| level adjustment only (per player) | 0.485 | 0.343 | 0.822 |
| shrinkage only (per player + K) | 0.545 [0.26, 0.74] | 0.250 | 0.778 |
| **v1.6** | **0.567 [0.26, 0.75]** | **0.322** | **0.755** |

Paired differences in Pearson r (bootstrap 95% CI):
- v1.6 − v1.5: **+0.149 [+0.059, +0.214]**
- v1.6 − v1.5 with period seasons: +0.133 [+0.021, +0.203]
- v1.6 − v1.5 per player: +0.097 [−0.018, +0.169]
- shrinkage only − per player: +0.075 [−0.016, +0.128]
- level adjustment (per player) − per player: +0.015 [−0.027, +0.063]
- v1.6 − shrinkage only: +0.022 [−0.020, +0.064]
- Spearman, v1.6 − v1.5: +0.093 [−0.014, +0.206]

Sensitivity (v1.5 → v1.6, difference CI): no test class factor 0.350 → 0.509 [+0.05, +0.25]; own-class factors (leaky) 0.454 → 0.586 [+0.05, +0.18]; test 2013–20 0.424 → 0.570 [+0.07, +0.21]; 2013–20 with own-class factors 0.459 → 0.583 [+0.05, +0.17].

K does not matter: training fit gives 71 (raw) / 86 (adjusted), production uses 50; K = 25, 50, 150 give v1.6 0.535, 0.554, 0.580.

**Shrinkage caveat.** Shrunk correlations can rise because noisy coaches are down-weighted, so I also scored every measure against two unshrunk common targets (test-period per-player points above expectation, raw and level-adjusted), with leave-one-out linear maps weighted by player count.
- Raw target: r goes 0.454 → 0.531, and weighted MSE 6.63 → 6.10. The bootstrap MSE difference is [−1.01, +0.08], so borderline.
- Level-adjusted target: r goes 0.435 → 0.542, and MSE 6.16 → 5.46, difference [−1.14, −0.08].

v1.6 still wins when not graded against its own construction.

**Movers** (57 coaches mostly at a different school in the test period): v1.5 0.28, per player 0.35, level-adjusted per player 0.40, v1.6 0.40. Stayers (73): 0.56 → 0.73. The level adjustment helps a little among movers (+0.04) only.

## What drives it
Per season → per player about +0.05; shrinkage about +0.075 (nearly all the Pearson gain); level adjustment about +0.02, not significant. The level adjustment does add about +0.1 to Spearman (0.236 → 0.343) and cuts talent dependence (0.44 → 0.27): its case is rank consistency and fairness, not the Pearson forecast.

## Leakage audit
| # | Where future outcomes could enter | Leaks? | How I handled it |
|---|---|---|---|
| 1 | Expected-points buckets, star means, position factors (production fits on 2002–18) | Yes | Refit on 2002–12 |
| 2 | Class factor (each class scaled to its own total) | Yes, class totals only | Forecastable factor in main run; "none"/"own total" as bounds. Leak inflates both by ~0.04, gap barely moves |
| 3 | Timing curves | Yes in production | Refit on training; only used in the 2013–20 run |
| 4 | Level factors (production fits on 2002–18) | Yes | Refit on training: Power 1.49/1.26/1.01, Group of Five 0.70/0.58/0.61 for 2/3/4+ stars |
| 5 | Shrinkage K = 50 (production fits on all data) | Yes | Method of moments on training only; results insensitive to K |
| 6 | Credit shares (capped at draft year − 1) | Not across the split; same for both measures | Used as given |
| 7 | Coach sample (at least 15 test-period players) | Uses rosters, not outcomes | Accepted |
| 8 | 783 hand-checked picks; "undrafted twin" dedupe | Outcome-dependent linkage | Not removable; affects both measures alike |
| 9 | Original v1.5 divides both periods by career seasons | Mismatch, not leakage | Period-seasons variant reported |

## Methodological concerns with v1.6
- **Concentration.** Dropping 6 influential coaches (Saban, Meyer, Swinney, Petersen, Gill, Harbaugh) leaves v1.5 0.09, v1.6 0.19; Spearman is only 0.23–0.32. Mid-table letters are noisy under either version.
- **The level adjustment can remove real coaching signal.** If better coaches get Power jobs, part of the gap is coaching, but the factor treats all of it as context. It is also fitted on the signing school and applied to the credited school. The movers test shows no harm (0.35 → 0.40), on a small sample.
- **Target favors v1.6 by construction** in the original test (each measure scored against its own definition). On the common raw target the advantage survives but is smaller and borderline on MSE.
- **Fair comparison is per-player v1.5:** +0.10, interval touching zero. Much of the gain is just dropping the per-season denominator.
- **Era drift.** Training class factors fall from 1.38 (2002) to 0.74 (2012) as database coverage grows, so expectations carried across eras are imperfect (same for both measures).

# Position grades and program grading assumptions (Dec. 23, 2026)

**Status:** findings and proposals for JC. Nothing here is live. Scripts: `engine/research/audit/positions.py`, `positions2.py`.

## 1. Position grades are mostly noise at current sample sizes
Strict test: everything fitted on 2002–2012 classes; a coach's per-player result at a position (5+ graded players) compared with the same coach's 2013–2018 result at that position.

| Position | Coaches | Current position measure, forward r | With small-sample shrinkage |
|---|---|---|---|
| QB | 32 | −0.22 | −0.22 |
| RB | 53 | 0.07 | 0.21 |
| WR | 80 | −0.01 | −0.06 |
| TE | 23 | 0.22 | 0.28 |
| OL | 99 | 0.19 | 0.34 |
| DL | 42 | 0.31 | 0.33 |
| EDGE | 61 | −0.12 | −0.04 |
| LB | 75 | 0.37 | 0.40 |
| DB | 86 | 0.09 | 0.23 |
| **All, pooled** | | **0.11** | 0.19 |

- For 8 of 9 positions the data cannot detect any real coach-to-coach difference beyond noise (empirical-Bayes variance ≤ 0).
- **A coach's overall development predicts his future results at a position better (0.20) than his own record at that position (0.11).** Blending the two never beats overall development alone. The level adjustment adds about +0.01.
- Conclusion: letters like "A+ with defensive tackles" mostly reflect which few players a coach happened to get. The A-range cap (2+ drafted players) limits the worst cases but doesn't fix the noise.

**Proposal (needs approval), pick one:**
- **A (recommended): stop grading positions with letters.** Keep each position's facts (players, drafted, first-rounders, actual ÷ expected, the player list) as description, labeled "small samples; not a reliable coach-specific grade". Keep "Best with QBs" lists sorted by draft points with a sample-size note, no letters.
- **B: keep letters, but pulled heavily toward the coach's overall development** (K = 50 players). Honest, but the letters would mostly repeat his development grade.

## 2. Program grading assumptions
| Assumption | Test (finished classes) | Result | Proposal |
|---|---|---|---|
| All 5-stars share one expectation group | actual ÷ expected by rating third | top third 1.16, middle 0.84, bottom 0.63 | **Split 5-stars into rating bands** (open item B3). Programs that land the very top 5-stars currently get credit that belongs to the rating. |
| Prep-school recruits grouped with JUCO | actual ÷ expected | prep 4.03 (180 players); JUCO 0.87 | **Group prep-school recruits with high school** (small group, but clearly misgrouped). |
| Program grades use raw expectations (no level adjustment) | — | by design: a program's level is part of the program | Keep. |
| Per-player program grade (since v1.49) | reliability .84 (Dec. 16 tests) | holds | Keep. |
| Class factor (each class scaled to its own total) | eras compared fairly | holds | Keep. |

Both calibration fixes change program and coach grades. Next step if approved: build them behind switches, run the same strict out-of-sample test and code review, and show the before/after lists before publishing.

# Round 2, Q1–2: expected-points model (Dec. 23, 2026)

## Recommendation
Adopt **K1**: a Poisson curve in the recruit's **percentile within his signing class** (6-df spline, made monotone), plus flags for unrated, the 0.70 placeholder and non-high-school. No position, type, year or conference terms; class factor and timing unchanged.

The rating scale drifts:
- The median high-school rating rose from 0.767 (2002–05) to 0.847 (2010).
- The rating slope changes by year (0.28 [0.10, 0.45]).
- The percentile slope does not clearly drift (−0.04 [−0.09, 0.00]).

K1 beat the current model in 3/3 development folds and in both confirmation sets, and worsened no calibration group in development or Confirmation A.

Q2: keep expectations raw. Q3: no transfer expectation.

**Frozen-spec timestamp: `FROZEN AT: 2026-12-23T06:55:46Z`** (FROZEN.md).

## Development folds (all players, class-normalized)
| fold | current dev / MSE | K1 dev / MSE | K1 slope |
|---|---|---|---|
| 02–06 → 07–08 | 14.196 / 152.3 | 13.232 / 145.0 | 0.98 [0.89, 1.08] |
| 02–08 → 09–10 | 14.329 / 138.8 | 13.874 / 135.5 | 0.83 [0.73, 0.92] |
| 02–10 → 11–12 | 12.051 / 119.6 | 11.809 / 117.2 | 1.06 [0.96, 1.17] |

Mean Δ vs. current (95% paired bootstrap): deviance **−0.554 [−0.763, −0.332]**, MSE **−4.35 [−6.03, −2.67]**. Current slope 1.09, K1 0.96.

Other candidates, Δdeviance:
- (b) 5-star bands: −0.011 [−0.022, 0.000]
- (c) rating spline: −0.268 [−0.388, −0.144]; isotonic −0.181; spline with year effects −0.123 [−0.247, 0.008]
- (d) percentile with year effects: −0.521; national rank −0.450 [−0.690, −0.206]
- (e) position curves: −0.065 [−0.179, 0.049]
- (f) three types: −0.081 [−0.212, 0.058]; prep as high school −0.073; prep as JUCO −0.099
- log(rank/class size): −0.59, rejected because it broke the lowest rating fifth (rule 2)

41 specifications searched: the development gain is optimistic.

## Confirmation (scored once; both models fit on 2002–2012)
| set | current | K1 | Δdev [95%] | ΔMSE [95%] | slope cur/K1 |
|---|---|---|---|---|---|
| A 2013–16 | 11.128 | 10.942 | **−0.186 [−0.294, −0.073]** | −1.14 [−1.83, −0.46] | 1.00/0.94 |
| B 2017–20 | 12.634 | 12.291 | **−0.343 [−0.466, −0.225]** | −2.51 [−3.06, −1.99] | 0.60/0.62 |
| B 2017–18 | 13.074 | 12.599 | −0.475 [−0.640, −0.316] | −3.40 [−4.15, −2.70] | |
| B 2019–20 | 12.170 | 11.966 | −0.204 [−0.368, −0.028] | −1.58 [−2.30, −0.91] | |

**Unfavorable result:** in Confirmation B, K1 failed the worsened-group rule for 3 groups:
- rating fifth 2: 1.50 (current 0.97)
- rating fifth 3: 2.07 (current 1.25)
- EDGE: 1.39 (current 1.10)

A post-hoc check (changed nothing) finds why both models are poorly calibrated in B:
- Every unrated signee in 2002–12 is a hand-added draft pick (278 of 278).
- Both models learned "unrated = 27 points."
- Later unrated signees are mostly non-FBS recruits, at actual ÷ expected 0.12–0.22.

Among rated players only, no group is worsened and K1 still wins (A −0.126 [−0.231, −0.020], B −0.338 [−0.461, −0.209]).

## Calibration, actual ÷ expected (intervals in calibration_*.csv)
| group | Dev cur→K1 | Conf A | Conf B |
|---|---|---|---|
| 3★ | **0.72→0.99** | 1.03→1.04 | 1.54→1.68 |
| 4★ | **1.29→0.93** | 1.36→1.21 | 2.76→2.25 |
| 5★ | **1.63→1.14** | 1.87→1.83 | 3.65→3.30 |
| JUCO | 1.70→1.91 | 0.72→0.86 | 0.58→0.79 |
| G5 | 0.65→0.84 | 0.65→0.80 | 0.58→0.69 |
| Power | 1.10→1.03 | 1.35→1.24 | 2.25→1.98 |
| RB | 1.09→0.78 | 1.16→0.93 | 1.06→0.89 |
| EDGE | 0.93→1.20 | 1.19→1.42 | 1.10→1.39 |

- **Talent:** the current model under-expects 4- and 5-stars, which over-credits talent. K1 reduces this but does not remove it.
- **Position:** position main effects fix RB and EDGE in development at no cost (−0.513). Published position measures need them.
- **JUCO:** calibration is unstable across eras, and its own curve did not help.
- **Prep:** pre-specified test, Confirmation A, n=116. Ratio under the high-school curve 1.47 [0.51, 2.64]; under the non-high-school curve 2.29 [0.85, 4.30]. Prep leans toward high school, but the result is inconclusive.

## Question 2: Power vs. G5
At an equal percentile, a Power signee earns **1.73× [1.50, 2.00]** a G5 signee's draft points. Adding level improves deviance slightly (−0.068 [−0.129, −0.007]).

Keep it out of program expectations anyway. The gap mixes things a program does after signing (coaching, staff, competition, NFL exposure) with selection on talent that ratings miss. The data cannot separate them, and an expectation with level in it would make program grades conference-relative by construction. Circumstances outside a coach's control belong in the coach-only adjustment.

**However:** under K1 the gap shrinks (G5 0.80–0.84, not 0.62–0.65). If K1 is adopted, that adjustment must be re-estimated, or it will over-correct.

## Question 3: Transfers (actual ÷ K1; moves recorded for only 2–4% of development classes)
| group | Dev 07–12 (n) | Conf A | Conf B |
|---|---|---|---|
| non-transfer | 1.02 (14,705) | 1.06 [0.98, 1.13] | 1.24 [1.15, 1.34] |
| lateral | 0.78 [0.52, 1.07] | 0.88 [0.58, 1.22] | 0.92 [0.75, 1.12] |
| up a level | 5.1 [1.9, 12.8] (32) | 1.44 [0.86, 2.16] | 0.60 [0.45, 0.76] (918) |
| down a level | 0.39 [0.23, 0.57] | 0.13 [0.06, 0.22] | 0.16 [0.10, 0.24] |
| no FBS destination | — | 0 (57) | 0 (959) |

The signing school's mean credit share for transfers is 0.46–0.58. Transfers are not calibrated, but transfer status is partly an outcome of development at the first school. Players who are struggling move down or leave. An expectation set by transfer status would condition on a post-treatment variable and excuse busts.

- **What the data shows:** players who leave carry much of the shortfall. Up-transfers are not consistent over-achievers (5.1 → 1.44 → 0.60 as the portal grew).
- **What it cannot show:** what the destination school added.
- **Defensible next step:** a destination-side expectation that uses only what was known when he transferred (his production before the move). That needs data pool2 lacks.

## Question 5: Program impact
Setup: K1 fit on mature classes as in production, production timing, FBS signees 2002–23, academies excluded, 127 programs with ≥150 signees.
- Spearman vs. current: **0.965 [0.938, 0.979]**. Median move 4 places; 30 programs move 10 or more; 8 move 20 or more.
- Rank change correlates −0.76 with roster talent.
- Top 3 unchanged: Alabama (6.98→6.01), Ohio State, Clemson. Iowa moves 7→4.
- Fallers: Auburn 55→93, Nebraska 70→102, Texas A&M 43→73, USC 39→64, UCLA 58→83.
- Risers: App State 71→49, Coastal Carolina 99→80, Miami (OH) 114→95, FIU 109→91.


## Deviations and limitations
1. Choices added beyond the plan: class-normalized primary scoring, an operational "worsened" rule, and the monotone projection, added after the best spline proved non-monotone (Δ −0.554 vs. −0.546).
2. Bootstrap intervals are by player, not clustered by school.
3. **Data flaw:** 765 hand-added picks exist only because they were drafted. They inflate the unrated expectation and early-class 3-stars (30% of development-class 3-star points). This needs its own decision.
4. Non-FBS signees in 2016+ classes are over-expected (0.11–0.16). Because the class factor spans all players, recent credit for programs with more talent is inflated.
5. Observed outcomes against expectation; not proof that coaching caused them.

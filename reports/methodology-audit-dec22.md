# Vetted CFB methodology audit (Dec. 22–23, 2026)

**Status:** proposal for JC's approval. Nothing below is live. Branch `method-v1.6`. Scripts: `engine/research/audit/`.

## Verdict in one paragraph
Most of the method holds up under testing: expected draft points are well calibrated by star level and position, each class is
compared only with itself (so eras are fair), the rankings barely move when the weights change, and Winning is right to use raw
schedule-adjusted margin. Two genuine flaws in how **coach development** is measured make the grades lean toward Power-conference
coaches and toward elite recruiters in the newest classes, and the current per-season measure is noisier than it needs to be.
The proposed fixes (methodology v1.6) forecast a coach's later development better (0.36 → 0.48) and cut the Power vs Group of Five
gap in development grades from 24 to 5 percentile points. No overall program letter changes by more than one step.

## What was tested and what held up
| Question | Test | Result | Action |
|---|---|---|---|
| Are expectations calibrated? | actual ÷ expected by star and position, finished classes | 1.00–1.03 everywhere | Keep |
| Are eras compared fairly? | each class is scaled to its own total | by design, every class averages zero | Keep |
| Are the weights fragile? | 500 random weight sets, each ±30% | ranking order 99.8% the same; ~13% of letters flip, all near cutoffs | Keep |
| Does Winning double-count talent? | Winning vs Recruiting overlap 0.85; which follows the coach to his next job? | raw margin 0.32, margin above talent 0.18 | **Keep raw** (recruiting is a coaching skill) |
| Is development a coach skill at all? | same coach, next school | correlation 0.27 (real but modest); the school itself explains 0.34 | Keep, with the fixes below |
| Do small samples distort position grades? | share of extreme position letters by sample size | 23% (5–9 players) vs 19% (20+) | Minor; the A-range cap already limits it |
| Honors bonus (±6) | letters that depend on it | 55 of 299 | Judgment call; no evidence for or against, unchanged |

## Flaw 1: Development credits the conference, not the coach
- At the same star rating, Power-school recruits produce far more draft value than Group of Five recruits, whoever coaches them:

| Signed with | 2-star | 3-star | 4-star |
|---|---|---|---|
| Power school | 1.56× expected | 1.25× | 0.96× |
| Group of Five school | 0.77× | 0.62× | 0.51× |

- Part of that is resources and exposure, part is that a Power offer reveals talent the star rating misses. Neither is the head coach's doing.
- **Proof it distorts coaches:** the same coach's development percentile rises about 6 points when he moves up to a Power job and falls about 11 when he moves down. Under the fix, the pattern matches ordinary regression after hirings and firings (movers up −12, down 0).
- Group of Five-only coaches averaged the 38th percentile in development vs 59th for Power-only coaches; after the fix, 47th vs 49th.
- **Fix:** each player's expectation is adjusted for the level of the school (factors above), for coach development only. Program grades keep raw expectations, because a program's level is part of the program.

## Flaw 2: Young classes are judged on the wrong clock
- The model assumes every recruit in a class earns his draft value on one schedule. Finished classes show otherwise:

| Draft years observed | Model assumed | 5-star | 4-star | 3-star | 2-star |
|---|---|---|---|---|---|
| 3 | 27% of value in | 58% | 37% | 21% | 5% |
| 4 | 68% | 95% | 79% | 63% | 42% |

- So the 2022–2023 classes gave schools with top recruits too much credit and treated low-rated recruits as busts before they could be drafted.
- **Fix:** each recruit group (high school or other × stars) gets its own timing curve. Affects 2021–2023 classes only.

## Flaw 3: Development per season is noisier than it needs to be
- Per-season totals divide by seasons whose players aren't graded yet (coaches with mostly 2022+ tenure have 16% fewer graded players per season, squeezing them toward average), and small samples swing to extremes.
- **Fix:** points above expectation **per graded player**, pulled toward average by 50 average players (the empirical-Bayes value from the data: player variance 142.5 ÷ true coach variance 2.9; Efron & Morris, 1975).

## Evidence the proposal is better
| Measure | Current | v1.6 |
|---|---|---|
| Forecast: 2002–12 classes → same coach's 2013–20 classes | 0.36 | **0.48** |
| Consistency: odd-year vs even-year classes | 0.73 | **0.77** |
| Dependence on roster talent (development) | 0.38 | **0.13** |
| Development percentile, Power vs Group of Five coaches | 61 vs 37 | **52 vs 47** |

## What would change (full lists in `method-v1.6-coaches.md/.csv`, `method-v1.6-position-letters.txt`)
- **Coach overall letters:** 148 of 346 change, nearly all by one step (76 up 1, 7 up 2; 50 down 1, 13 down 2, 2 down 3). Group of Five coaches mostly rise; average Power coaches slip.
- **Top tier:** Saban, Smart, Swinney, Lanning stay S; Ryan Day A+ → S; Chris Petersen A → A+; Meyer, Franklin, Carroll stay A+.
- **Current head coaches:** 31 of 79 change, e.g. Mario Cristobal and Billy Napier B+ → A-, Kalani Sitake C+ → B-, Mike Elko A → A-, Greg Schiano C+ → C-, Lance Leipold and Neal Brown C- → D+.
- **Program letters (timing fix only):** 10 change by one step: Illinois B → B+, Purdue B- → B, Arkansas C+ → B-, Louisiana C- → C, SMU D- → D; Texas A&M B+ → B, South Carolina B → B-, Auburn B- → C+, Colorado C → C-, Texas D → D-.
- **Position letters:** 122 change (timing fix).
- Site text updated for the new development number; Methods says v1.6.

## Not changed, and why
- Winning above talent: weaker coach signal than raw winning (above).
- Weights: robust; no evidence for different weights.
- Position grades and era boxes keep raw expectations (follow-up option: apply the level adjustment there too).
- Program denominator and the 5-star rating-band split (earlier open items B3): still open, separate decisions.

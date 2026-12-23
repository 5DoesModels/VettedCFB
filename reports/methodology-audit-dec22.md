# Vetted CFB methodology audit (Dec. 22–23, 2026)

**Status:** approved by JC Dec. 23, 2026 after a strict validation (below); published as methodology v1.6. Scripts: `engine/research/audit/`. Previous grades: branch `archive/methodology-v1.5` and `engine/research/archive/v15_grades.json`.

## Verdict in one paragraph
Most of the method holds up under testing: expected draft points are well calibrated by star level and position, each class is
compared only with itself (so eras are fair), the rankings barely move when the weights change, and Winning is right to use raw
schedule-adjusted margin. Two genuine flaws in how **coach development** is measured make the grades lean toward Power-conference
coaches and toward elite recruiters in the newest classes, and the current per-season measure is noisier than it needs to be.
The fixes (methodology v1.6) forecast a coach's later development better in a strict out-of-sample test (see "Strict validation")
and cut the Power vs Group of Five gap in development grades from 24 to 8 percentile points. No overall program letter changes by more than one step.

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
| Forecast (first test, not fully out of sample; see Strict validation) | 0.36 | 0.48 |
| Consistency: odd-year vs even-year classes | 0.73 | **0.77** |
| Dependence on roster talent (development) | 0.38 | **0.13** |
| Development percentile, Power vs Group of Five coaches | 61 vs 37 | **54 vs 46** |

## What would change (full lists in `method-v1.6-coaches.md/.csv`, `method-v1.6-position-letters.txt`)
- **Coach overall letters:** 143 of 346 change (final, after code-review fixes; first estimate was 148), nearly all by one step (76 up 1, 7 up 2; 50 down 1, 13 down 2, 2 down 3). Group of Five coaches mostly rise; average Power coaches slip.
- **Top tier:** Saban, Smart, Swinney, Lanning stay S; Ryan Day A+ → S; Chris Petersen A → A+; Meyer, Franklin, Carroll stay A+.
- **Current head coaches:** 28 of 79 change, e.g. Mario Cristobal and Billy Napier B+ → A-, Kalani Sitake C+ → B-, Mike Elko A → A-, Greg Schiano C+ → C-, Lance Leipold and Neal Brown C- → D+.
- **Program letters (timing fix only):** 10 change by one step: Illinois B → B+, Purdue B- → B, Arkansas C+ → B-, Louisiana C- → C, SMU D- → D; Texas A&M B+ → B, South Carolina B → B-, Auburn B- → C+, Colorado C → C-, Texas D → D-.
- **Position letters:** 122 change (timing fix).
- Site text updated for the new development number; Methods says v1.6.

## Not changed, and why
- Winning above talent: weaker coach signal than raw winning (above).
- Weights: robust; no evidence for different weights.
- Position grades and era boxes keep raw expectations (follow-up option: apply the level adjustment there too).
- Program denominator and the 5-star rating-band split (earlier open items B3): still open, separate decisions.

## Strict validation (Dec. 23, at JC's request)
**Correction:** the first test (0.36 → 0.48) was not fully out of sample. The expected-points model, the conference factors and the
shrinkage constant had been fitted on data that included the 2013–2020 test classes. The draft-timing curves were not part of that test.

Re-run with everything fitted on 2002–2012 classes only, scored on 2013–2018 classes (130 coaches):

| Test | v1.5 | v1.6 | Difference (95% bootstrap) |
|---|---|---|---|
| Claude's strict test (period seasons) | 0.14 | 0.30 | +0.15 (−0.03 to +0.27); v1.6 better in 94% of resamples |
| Independent agent, own code from scratch | 0.42 | 0.57 | +0.15 (+0.06 to +0.21) |
| Standardized forecast error (lower is better), Claude | 1.11 | 0.98 | |
| Standardized forecast error, agent | 0.89 | 0.76 | |

- The two tests count a coach's seasons differently, so the levels differ; both find v1.6 better. Training-only shrinkage constants were 62–86 (50 used); results barely change from 25 to 150.
- **What drives the forecast gain:** measuring per player (about +0.05) and shrinkage (about +0.075). The conference adjustment adds little to forecasting (+0.02, not significant). Its case is fairness: talent dependence 0.44 → 0.27 (agent) / 0.38 → 0.13, the same coach no longer jumps when he changes level, and peer-reviewed work finds program quality itself raises draft chances for recruits with the same offers (Holbrook 2026; Brookman 2020).
- **Draft-timing curves:** fitted on training classes, they only affect classes with fewer than 5 draft years; the agent refitted them on training only for its 2013–2020 sensitivity run (gain +0.12 to +0.16 in every sensitivity run).
- **Caveats:** persistence is concentrated in elite coaches (dropping 6 leaves v1.5 0.09, v1.6 0.19); middle-of-the-table letters are noisy under either version. Shrinkage alone helps less when coaches aren't randomly assigned to jobs (Guarino et al. 2015), which is why the level control matters.
- **Code review (independent agent):** no calculation bugs. Fixed before publishing: the conference factors are now fitted on FBS signees only (no service academies, which are never graded); the "development per season" view now uses the graded per-player number; popup wording says the number is shrunk; version text, What's new and Methods updated; earlier letters shown on cards.
- Final effect after these fixes: 143 coach overall letters (75 up 1, 6 up 2; 50 down 1, 10 down 2, 2 down 3), 10 program letters, 122 position letters.
- Full independent report: `engine/research/audit/independent/REPORT.md`.

References: Efron & Morris (1975, JASA); Chetty, Friedman & Rockoff (2014, AER); Guarino et al. (2015, JEBS); Holbrook (2026, SSRN, "Scholarship Offers and the Returns to Elite College Football Programs"); Brookman (2020, Boise State).

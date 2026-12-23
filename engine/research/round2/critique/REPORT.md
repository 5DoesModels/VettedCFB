# Independent critique of the program and coach formula (pre-registered question 4), Dec. 23, 2026

Nothing published; no grades changed. Scripts and outputs: `engine/research/round2/critique/` (`a*.py`, `out/*.json`).
**Reproduction:** `dump_v16.py` reruns prep3 with v1.6 settings. It matches all 349 published coach letters, and every coach's development value to 0.002.
**Data window:** model and component tests use 2002–2012 classes (seasons through 2018 for winning). Pure counts use everything.
**Deviation:** the uncertainty bootstrap (#1) covers all graded classes, because it describes the published letters.

## Confirmed problems, ranked by severity

**1. Letters claim far more precision than the data has (d). Severity: high.**
- Bootstrap (400 resamples) over each coach's players, seasons and classes. Transfers, honors and the expectation model are held fixed, so these are *lower bounds*.
- For a typical coach, the chance his true letter differs from the published one by one or more steps is **0.55** (median; mean 0.53). The chance it differs by two or more steps is 0.13.
- The median 95% interval is **26 score points wide and spans 4 letters**.
- Only **4 of 346** letters have an interval that stays inside one letter. Almost no published letter is distinguishable from its neighbors.
- Examples (95% score range): Smart and Day 97–100 (the top is genuinely separated); Schiano (C-) 34–69; Sitake (B-) 53–79; Dillingham (C+) 47–71.
- Program letters: 0.66 chance of a different letter (bootstrap over players).
- **Fix:** show a score range on every card; consider fewer middle tiers (coarsening letters needs JC's OK).

**2. "The Diamond Finder" label says the opposite of what it measures (a, e). Severity: high (factual error), easy fix.**
- The label requires lift ≥ 85th percentile and recruiting below the 60th. Lift means his classes ranked *above* his school's usual level.
- The text says he "signs lower-rated players than his school usually gets and turns them into draft picks".
- 29 coaches carry it; four have no development grade at all.
- **Fix:** reword to "Recruits above his school's usual level", or require development ≥ 70 before saying "turns them into draft picks". No grade change.

**3. The overall grade still mostly tracks roster talent (a). Severity: high.**
- 55% of the weight sits on components tied to recruiting:

| Component (weight) | Correlation with recruiting rank |
|---|---|
| Winning (25%) | 0.83 |
| Developing transfers (7.5%) | 0.71 |
| Lift (15%) | 0.42 |
| Development (45%) | 0.24 |

- The overall score's correlation with recruiting is **0.70** (0.64–0.75).
- *Developing transfers* gets no level adjustment, so the Power-school effect that v1.6 removed from development comes back here.
- **47 coaches have an overall letter with no development grade** (fewer than 4 seasons). Their score correlates 0.83 with recruiting. 9 are current head coaches, including Dillingham, Golesh, Braun, Kinne and Keeler.
- **Fixes (change grades):**
  - Apply the level factors to transfers.
  - Require a development grade for an overall letter, or label such grades "record-based, development not yet graded".

**4. The "worse than predecessor" honors penalty punishes inheriting a good program (c). Severity: medium.**
- The penalty applies when a coach's first 2–3 seasons fall 10+ win% points below the 3 seasons before him. The rate rises with the predecessor's success, which is classic regression to the mean:

| Predecessor's win % | Coaches penalized |
|---|---|
| Below 25% | 0 of 18 |
| 25–50% | 17 of 90 (19%) |
| 50–75% | 40 of 86 (47%) |

- The rule contradicts the honors file's own losing-season rule, which exempts years 1–2 as "mostly the roster he inherited".
- Honors also add up over a career (r = 0.42 with seasons), largely repeat winning (r = 0.68), and count raw ten-win seasons, not schedule-adjusted ones.
- **62 of 346 overall letters depend on honors.** Whether honors predict a coach's next job is unclear: +2.8 SRS per honors point per season, 95% interval −0.5 to +6.1, n = 57.
- **Fix (changes grades):** drop the "worse" penalty, or compare against the drop expected after a hire. Normalize honors per season.

**5. School-level grades use raw win %; the overall grade uses SRS (b). Severity: medium.**
- Coach grades at each school (the program cards) still grade winning on raw win percentage. The v1.39 decision moved the overall grade to schedule-adjusted SRS.
- Switching to SRS would move about **160 of 432 school letters**. (The rebuild without the switch differs on 7, from rounding.)
- **Fix:** use SRS at both levels (changes school letters).

**6. Program card "Seasons" column is wrong on every row (data integrity). Severity: medium, display only.**
- The "by head coach" column labeled "Seasons" shows first and last credited *class + 2*, wrong on 534 of 534 rows: Saban at Alabama 2005–2025 (actual 2007–2023), DeBoer 2022–2025 (actual 2024–), Fickell at Ohio State 2009–2013 (actual 2011). `coachTimeline` reuses these numbers for ungraded coaches.
- Also, 17 non-contiguous stints are merged into one span: Petrino, Arkansas "2008–2025" (5 seasons); Schiano, Rutgers "2001–2026"; Bill Snyder, Kansas State "2000–2018" (16 seasons).
- **Fix:** show the actual seasons from `st`, and split stints. No grade change.

**7. Program letters are mostly earlier staffs' work (e). Severity: medium, wording.**
- The current head coach owns **0%** of the graded credit at the median program (72 of 126 at zero; 114 under 25%), yet the grade sits next to his name.
- Power programs average the 67th percentile and Group of Five programs the 29th. 27 of the bottom 32 are Group of Five.
- That gap is by design, but the card should say so.
- **Fix:** label "classes 2002–2023; mostly before [current coach]". No grade change.

**8. Portal-era projections dominate current coaches (d). Severity: medium.**
- For 40 of 79 current head coaches, more than half of the graded credit comes from 2019+ classes. For 30 of them it is more than 75% (e.g. Braun 98%, Keeler 98%, Lanning 93%).
- **Fix:** show the share of the grade from unfinished classes. No grade change.

## Components that hold up (no change recommended)
- **Inherited players and first-season credit.** Credit for inherited players tracks the coach's own recruits' development (r = 0.41, 0.24–0.58, n = 97), not the predecessor's (r = 0.09, −0.08–0.28). It carries the new coach's signal.
- **Winning on raw SRS.**
  - Year-one SRS is heavily inherited (r = 0.66 with the predecessor's last season), and the median coach plays 41% of his graded games in years 1–2 at a school.
  - Yet raw SRS follows a coach to his next school (r = 0.40); halving years 1–2 gives 0.43, and "improvement over predecessor" does worse (0.13). Keep it; disclose the inherited share.
- **Lift does not punish inheriting a hot recruiting program:** r = −0.03 (−0.18 to 0.13).
- **Missing recruiting data (2002–2009 lists hold 14–17 signees per team, about 24 later).**
  - Each missing signee raises the listed players' draft rate 0.5 points (0.3–0.7), so the missing were mostly undrafted. Development per player does not move (−0.04 per signee, −0.11 to +0.03).
  - Drafted players with no recruiting record: 5.7% Power vs 7.2% Group of Five (2006–2016 drafts), unrelated to program grade (r = 0.00).
- **Spot-check, 30 random coaches and programs (116 checks):** W-L (20 of 20 match CFBD), tenures, player counts, school rows, recent form and star totals match. Only #6 failed.
- **Interim rule (22 seasons) and the draftYear − 1 cap:** work as described.

## Hypotheses that need a pre-registered test
- **Playing time vs time enrolled.** For drafted players split between two coaches at one school, the later coach gets 71% by playing time vs 49% by years enrolled; redshirt and injury seasons earn nothing. Test a blend in the rolling-origin folds.
- Untested: position changes, walk-ons; shrinking small programs' grades (Coastal Carolina, 140 players).

## Wording: causal claims where the data shows association (e)
| Where | Now | Suggested |
|---|---|---|
| Meta description | "Who actually develops talent?" | "Whose players beat their recruiting rankings in the NFL Draft?" |
| How Vetted grades | "Vetted tells you who actually develops them." | "Vetted shows whose signees beat those rankings." |
| About | "credit goes to the people who developed him" | "the result is recorded for the schools and head coaches he played for" |
| Diamond Finder | "Signs lower-rated players … turns them into draft picks. A scouting eye." | "Recruits above his school's usual level." |
| Complete Package | "develops it beyond its rankings" | "his players beat their rankings" |
| Program Builder | "Wins more than his recruiting rankings say he should" (uses raw win, not win above talent) | Use `wat`, or say "Wins at a high rate with mid-level recruiting" |
| Methods, portal | "the time a player actually spent developing there" | "the seasons he played there" |

Cards and Methods already say results "don't isolate what caused them"; also put that beside the overall letter.

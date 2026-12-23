# Vetted CFB: formula proposals, before and after (Dec. 23, 2026)

**Status: nothing here is live.** Published method stays v1.6. Each proposal is a switch in `engine/research/prep3.py`, off by default: `P_HONW`, `P_TRLF`, `P_STSRS`, `P_DEVREQ`, and `DEVK` for the sensitivity test. Previous versions are preserved:
- v1.5: branch `archive/methodology-v1.5` and `engine/research/archive/v15_grades.json`.
- v1.6: `main`. Coach cards show the v1.5 letter when it differs.

Full letter lists: `engine/research/round2/variants/*.json`. Build summaries: `compare_site_summaries.txt`.

## Already done (approved, display only; no grade or score changed)
- **Position letters retired.** Tested on later classes, a coach's record at a position never reached the 0.5 reliability needed for a letter. The best estimate of the true spread between coaches at a position was zero. Overall development predicts his later position results better.
  - Each position now shows drafted vs expected, a 95% range and a reliability label (Low / Limited / Moderate). Only 4% of positions reach even "Limited".
  - Expectations are calibrated within level and star group, and for playing time. Each position averages 1.00–1.02 across all coaches.
  - Group of Five-only coaches average 0.80 and coaches who moved up 1.06. That pattern fits promotion of good developers, not a measurement bias.
- **Display and wording fixes from the critique:**
  - "Diamond Finder" said the opposite of what it measured; renamed and rewritten.
  - The program card "Seasons" column was wrong on every row; now actual stints.
  - Causal wording toned down.
  - A "Still settling" pill appears when more than half of a coach's credit is from 2019+ classes.
  - Program cards show the current coach's share of the graded players.
  - Ask Vetted coach answers state what can and can't be attributed to the head coach.

## Proposals that change letters (need JC's OK)

| # | Change | Why | Overall letters | Other letters | Current head coaches |
|---|---|---|---|---|---|
| 1 | Drop the "started 10+ points below his predecessor" honors penalty | Punishes inheriting a good program: 0 of 18 coaches who followed a sub-25% predecessor were penalized, vs 47% after a 50–75% one. That is regression to the mean, and it contradicts our own rule that years 1–2 are mostly the inherited roster. | 10, all up one step | none | 1 |
| 2 | Judge developing transfers with the same Power / Group of Five factors as development | Consistency with v1.6. Today transfers to Power schools get the level boost that v1.6 removed from development. | 3, one step (Drinkwitz A-→A, Addazio C+→B-, Rahne C→C+) | 52 transfer letters | 2 |
| 3 | School-stint grades use schedule-adjusted winning (SRS), like the overall grade | The overall grade moved to SRS in v1.39. The school grades still use raw win % | 0 | 177 school letters (e.g. Saban at Alabama A+→S, Franklin at Vanderbilt C+→B-) | 0 overall |
| 4 | An overall letter needs a development grade | 82 coaches (19 current, incl. provisional) have an overall letter built only from winning and recruiting. Their scores track recruiting at 0.83. | 0 moved; **82 lose their letter** | none | 19 lose (Dillingham, Sanders, Kinne, Golesh, Braun, Keeler...) |
| 1–4 together | | | 9 moved (one step each), 82 removed | 52 transfer, 177 school | 2 moved, 19 removed |

**Recommendation:**
- Approve 1, 2 and 3. Each removes an inconsistency or a penalty for circumstances outside the coach's control, and each moves letters by one step at most.
- For 4, I recommend the gentler option instead: keep the letter but label it "Record-based: development not graded yet (fewer than 4 seasons of graded players)". No grade changes.

**Measured effect on "rewarding talent"** (correlation of each grade with recruiting rank, published → with 1–4):
- Overall: 0.67 → 0.65.
- Transfers: 0.72 → 0.68.
- Winning: 0.83, unchanged. Winning above talent was tested Dec. 9 and Dec. 22 and rejected, because raw winning follows a coach to his next job better (0.32 vs 0.18). It is not reopened here.

## Sensitivity: how much the letters depend on the shrinkage setting (DEVK, now 50)
| DEVK | Overall letters that move | Max move | Current coaches |
|---|---|---|---|
| 25 | 12 | 1 step | 3 |
| 100 | 14 | 1 step | 4 |
| 405 (training estimate from the corrected validation script) | 53 | 1 step | 14 (incl. Ryan Day and Dan Lanning S→A+, Cignetti A→A-) |

**Recommendation:** keep 50 for now. Letters are stable between 25 and 100. The 405 estimate came from a research script, not a pre-registered test. It goes into the next pre-registered round with fresh folds, and will not be tuned on the holdouts already used.

## Expected-points model: five-stars, prep schools, continuous ratings (not ready to publish)
**Tested (pre-registered; confirmation sets used once):**
- **Continuous ratings beat star bands.** The candidate (K1) is a curve on the recruit's percentile within his own signing class. It beat the current model in all 3 development folds and in both confirmation sets: 2013–16 and 2017–20.
  - It handles the rating drift across years: the median high-school rating rose from 0.767 to 0.847.
  - It cuts the current model's under-expectation of 4- and 5-stars, which over-credits talent: 5-stars 1.63× → 1.14×, 4-stars 1.29× → 0.93×.
- **Separate five-star bands:** negligible gain once the curve is continuous.
- **Prep schools:** inconclusive (116 players). They lean toward the high-school curve, so they stay with high school.
- **JUCO:** calibration is unstable across eras, and its own curve didn't help.
- **Transfers:** no separate expectation. Transfer status is partly an outcome of development, so conditioning on it would hide what we're trying to measure.
- **Recruiting services:** only the 247Sports Composite is in our licensed data. No cross-service test was possible without paid data.

**Why it isn't ready:**
- K1 failed one pre-registered rule in the 2017–20 set: 3 groups got worse.
- The cause is a data flaw. 765 draft picks were hand-added to the recruit list only because they were drafted (every "unrated" 2002–12 signee is one). Both models learned that "unrated" means about 27 points.
- Among rated players only, K1 passes everything. That check is post hoc, so by our own rules it can't be the basis for publishing.

**Decision needed (data, not a formula):** keep the 765 hand-added picks for player credit but leave them out when fitting expectations? Once you decide, K1 must be re-tested. Both holdout sets are already used, so the options are:
- (a) publish with the post-hoc result clearly disclosed; or
- (b) wait for the next finished draft classes to serve as a fresh test. (b) is the rigorous option.

**Expected program impact if K1 is adopted:** rank correlation with today is 0.965. Rank change runs against roster talent (−0.76). Auburn 55→93, Nebraska 70→102, Texas A&M 43→73, App State 71→49. Top 3 unchanged.

**Also found:** non-FBS signees in 2016+ classes are over-expected (they reach 0.11–0.16 of expectation). That inflates recent credit at talent-rich programs. The fix (fit the class factor on FBS signees only) belongs in the same re-test.

## What can and can't be attributed to the coach
- Measured: whether a head coach's players beat their recruiting expectations, credited by playing time.
- Not measured: how much is the head coach vs. his staff, scheme, resources and competition.
- The same coach's development grade follows him to his next school at about r = 0.27, and the school itself explains about 0.34. Treat grades as evidence of a track record, not proof of individual skill.
- Uncertainty: for a typical coach, the chance his true letter differs by a step or more is about 0.55, and the median 95% score range spans 4 letters. Only the very top (Smart, Day) is clearly separated.
- **Recommended next (display only):** show a "likely range" on every coach card from a reproducible bootstrap in the build.

## Your decisions
1. Approve proposals 1, 2, 3?
2. Proposal 4: drop the letter, or label it as record-based (my recommendation)?
3. The 765 hand-added picks: exclude from fitting expectations?
4. K1: publish with disclosure, or wait for a fresh test (my recommendation)?
5. Add the likely range to coach cards?

---
## Outcome (JC decisions, Dec. 23, evening) → PR #13
- **Approved and built (v1.7):** proposals 1, 2 and 3 on by default. Effect vs live: 11 coach overall letters (one step each), 52 transfer letters, 177 school letters, 0 program letters.
- **Proposal 4:** a "Record-based" label, no grade change (47 official and 35 provisional letters).
- **Shrinkage (DEVK=50), five-star and prep methods:** unchanged.
- **765 drafted-only lookup records**, documented. They are tagged `lk` in pool2. Every 2002–12 "unrated" signee is one, and they hold 19% of mature 3-star draft points.
  - First attempt: compare them only with each other. Rejected, because it zeroes their credit (154 coach and 64 program letters moved).
  - Chosen rule, decided before seeing results: they keep their own expectation and credit, but are left out of every expectation fit (`LKSEP=1`).
  - Effect vs v1.7: 150 coach letters (22 move 2+ steps) and 45 program letters (USC B+→C, Florida State C→F). It moves credit away from talent-heavy programs.
  - Not validated on fresh classes, so it ships **off**. Re-test with the next finished draft classes; don't re-tune on the 2013–20 holdouts.
- **Position ranges and labels, checked per unit (not just on average):**
  - Real results vary 1.76–2.04× more than independent players would. The ranges were too narrow, so they are now widened by that factor (quasi-Poisson).
  - Odd- vs even-class split-half: units labeled "Limited/Moderate" repeated at 0.19 against a stated 0.39. The label was dropped.
  - The build now checks the ranges every time. Null false-flag rate: 0.16%. Real flag rate: 1.35%, so almost no coach is distinguishable at a single position.
- **Public explanation:** Methods version history v1.7 and What's new. Cards show the v1.6 letter where it changed. Archives: v1.5 and v1.6.
- **Side finding:** with school grades on SRS, coaches who moved up from Group of Five grade higher at their new school in 10 of 19 cases (median +5). Under raw win %, 12 of 19 graded lower. The old drop was largely the harder schedule.

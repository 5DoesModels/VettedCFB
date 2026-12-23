# Pre-registered test on fresh data: drafted-only correction, continuous ratings, shrinkage (frozen Dec. 23, 2026)

**Production stays v1.7** (LKSEP off, star-band expectations, DEVK 50) until this test passes and JC approves the letter changes.
This protocol is written and its predictions frozen **before the 2027 NFL Draft**. Nothing below may be changed after that draft starts.

## Why fresh data
Classes 2002–2012 trained the earlier candidates. 2013–2016 and 2017–2020 have each been used once as confirmation sets, so they can no longer test anything honestly. The only genuinely unseen outcomes are draft picks that haven't happened yet. The **2027 draft is the primary test** and the **2028 draft the replication**, each scored once.

## Frozen inputs (committed)
- `engine/research/round3/frozen_2026-12-23.json.gz` (sha256 `b7ae1af434ad505a2454ecb9339d45a489ca8bdf0f19a1803a9f18ca2b825f1c`). It covers 31,644 recruits in classes 2017–2024.
  - Each row holds an anonymous key (hash of name, class and school), class, recruit type, stars, level, position, the drafted-only flag, draft points so far, and four career expectations:
    - `cur`: v1.7 production.
    - `lkf`: drafted-only records left out of every expectation fit (LKSEP).
    - `k1`: percentile-within-class curve, frozen spec from round 2.
    - `k1lk`: K1 fitted without drafted-only records.
  - It also holds both timing-curve sets and class factors. No names or ratings are stored.
- `engine/research/round3/frozen_devk_2026-12-23.json`: each coach's development value at DEVK 25 / 50 / 100 / 405 (exploratory).
- Code: `freeze.py` at the commit that added this file. Data snapshot: draft results through 2026.

## Outcome and population (maturity and selection)
- **Outcome:** draft points earned in the 2027 draft (v3 scale), from nflverse draft data, matched to frozen keys by the production matcher.
- **Scored players:** frozen rows from classes 2019–2023 that were undrafted as of the 2026 draft. Draft-year offsets in 2027 are 4–8, where most picks happen. The 2024 class (offset 3) is reported separately.
- **Maturity:** each candidate predicts the 2027 increment as career expectation × (timing share at k+1 − share at k), using its own frozen timing curve (`k1` and `k1lk` use the production curves).
- **Selection bias:**
  - Only rows frozen today are scored. Any recruit record added after the freeze, for instance because a hand lookup found a 2027 pick, is excluded. That prevents a new drafted-only bias.
  - Every drafted-only lookup record in these classes was already drafted, so none is scored.
  - Non-FBS signees are reported separately.

## Metrics
1. **Primary: class-normalized Poisson deviance.** Each class's predicted increments are scaled to its actual 2027 total, so this measures who is expected, not how many. Each candidate is compared with `cur`, with paired bootstrap 95% intervals (2,000 resamples, clustered by signing school).
2. **Secondary:** drafted yes/no log loss, raw (unscaled) deviance, and calibration slope.
3. **Calibration:** actual ÷ expected by stars, rating fifth, recruit type (HS / JUCO / prep), level, position group, unrated and non-FBS. Each has a 95% interval.

## Decision rules (fixed now)
A candidate is recommended only if **all** of these hold:
1. **2027:** its primary deviance improvement over `cur` has a 95% interval entirely below zero. A Holm correction applies across the three candidates.
2. **2028 replication:** the improvement's point estimate is still below zero.
3. **Calibration:** no group is worse beyond its 95% interval (the round-2 rule: |log r_new| − |log r_cur| greater than the half-width of r_cur's interval).
4. **Approval:** a before-and-after letter report (coaches, programs, schools, positions) goes to JC, who approves it before anything is published.

Ties or failures keep production as it is. No refitting, re-weighting or new candidates are allowed on the 2027 or 2028 outcomes; a new idea needs a new protocol and later drafts.

**DEVK (exploratory, not a decision rule):** for each coach, compare his frozen development value with his players' 2027–2028 draft results relative to `cur`, at each K. Reported only. A change in K would need its own protocol.

## Reporting
- `reports/fresh-2027-results.md` reports every metric above, including failures, and any deviation from this plan with a reason.
- Results are reported as observed outcomes against expectation, not proof of coaching effects.

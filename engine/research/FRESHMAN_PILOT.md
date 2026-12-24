# True freshman participation research — pilot, not published
The metric is **distinct completed games with a nonzero recorded individual stat**, not snaps, starts, redshirt status or games played. Offensive line, long snappers and unknown/ATH positions cannot be measured consistently. Do not interpret a zero as a player never stepped onto the field. Include defensive stats only for 2019–2025 (completed seasons); no current freshmen projections.

## Required authorized raw inputs
Reuse the exports already consumed by engine/research/playoff.py:
- engine/data/recruits.json (CFBD recruit ID, name, class, committedTo, recruitType, stars)
- ros_YYYY.json (at least 2018–2025; roster athlete ID, team, names, recruitIds and position). Use any earlier roster years available to detect players with previous roster records.
- gp_YYYY_*.json (2019–2025 player game box scores, including regular and postseason). Must contain actual game and athlete IDs.
- Independent completed-games schedule export from CFBD /games for 2019–2025, including regular and postseason (id, season, seasonType, completed, homeTeam, awayTeam). A single combined JSON list or directory with games_*.json. Verify season completeness from official schedules before accepting absence as zero.
These are deliberately ignored by GitHub; don't commit raw data or API credentials. In place of exposing credentials, run the script in the environment that already has authorized exports. Public SportsDataverse season loaders (ESPN box scores and player ID crosswalk) are an alternative for a future ingestion adapter, but are not interchangeable with this CFBD-format input and need their own validation.

## Run first
```sh
python engine/research/test_freshman_playing_time.py
python engine/research/freshman_playing_time.py \
  --recruits engine/data/recruits.json \
  --rosters /path/to/ros \
  --boxes /path/to/raw-box \
  --schedule /path/to/complete-games.json \
  --years 2019 2025 --teams LSU Louisiana \
  --output /tmp/freshmen-pilot.json
```
Check actual source filenames/paths. Do not guess IDs or generate numbers when exports are missing. Script is conservative, reports all unmatched recruits separately, dedupes athlete-team-game and intersecting schedule IDs, excludes prior roster history and JUCO, matches exact ID first, unique exact name+school+class only if roster has no recruit IDs. It rejects a team-season without independently covered completed games, and uses an initial 85% recorded-class match gate (not a claim of full coverage). Even a fully matched recorded class does not represent untracked walk-ons. Position groups separate OL and unknown. Confirm every counted game in an independent completed-season schedule, including bowls, and inspect at least 10 positive and 10 zero-stat/unmatched cases per team, including a defensive player and known OL, transfers, redshirts and early enrollee. Confirm no unmatched record or incomplete game becomes a zero. Reconcile totals (all = measured + unmeasured and matched <= recorded class). Compare rates only on measured, eligible matched records; flag small samples instead of ranking, use both count and denominator. Never claim games with a stat equals snaps. If the files don't cover all seasons, narrow the pilot with an explicit date span; don't mark incomplete years complete.

## Frontend after real coverage verification
Add "Freshman playing time" to Research/Recruiting, start with LSU vs Louisiana, national benchmarks after all-school coverage is verified. Team, signing class, recruited star rating and position filters; measured cohort count, any stat game, four-plus stat games, mean recorded-stat games. Separate no-stat vs unknown/unobserved groups and show box games/expected games, recorded-class matching rate, and data dates. Individual traceability and limitations. Never present a projected depth chart. No published site feature until real data is checked; do not run a model rebuild or modify existing grade weights.

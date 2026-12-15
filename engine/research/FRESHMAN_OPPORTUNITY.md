# Freshman Opportunity — research preview only (December 15, 2026)

**Do not merge into production yet.** Supersedes the box-score-event proxy in draft PR #5. The site can select any two FBS programs, signing position, recruiting tier, and 2019–2025 signing seasons. Only two initial 2025 signing cohorts have been reviewed so far; all other combinations are unavailable. Stars are unmeasured pending the authorized recruiting export. This is not a nationwide ranking.

## What the measurement means

The denominator is roster-confirmed first-time high-school signees who enrolled at the signing school in their first college season. Separate transfers, junior-college arrivals, redshirt freshmen and non-enrollees. Include confirmed zero appearances; never assume a missing record means zero. Use completed team games (including postseason) and actual reported games played (GP) and games started (GS). A game appearance is not snaps; four games is not evidence of redshirt status. Signing position differs from eventual college position.

The public NCAA-derived 2025 roster release contains 29,206 rows for 265 NCAA teams (FBS and FCS); 2024 has 29,950 rows for 263. It includes GP and GS for linemen and special teams as well as skill positions. The class field is not sufficient to identify true freshmen. NCAA team/player IDs must not be joined to CFBD IDs directly.

Reviewed 2025 initial signing cohort pilot:

| Team | Roster-confirmed | Verified appearances | Played >=1 | Played >=4 | Appeared in >=half team games | Started >=1 |
|---|---:|---:|---:|---:|---:|---:|
| LSU | 22 | 20 | 16 | 14 | 7 | 3 |
| Louisiana | 19 | 18 | 8 | 4 | 1 | 3 |

Among measured players, 80.0% and 44.4% appeared at least once. These are preliminary single-class data, not comparable long-run forecasts. Two LSU records and one Louisiana record have discordant school and NCAA-derived measurements, so both GP and GS are withheld. Rates are suppressed for <5 measured or <85% cohort coverage.

Sources:
- https://github.com/sportsdataverse/sportsdataverse-data/releases/tag/ncaa_mfb_rosters
- https://lsusports.net/footballsigningclasses
- https://storage.googleapis.com/lsusports-net-prod/2026/09/02/ddoDBPVBsqgiYFcoJBFqqoktwPalHxkQcYNnztc3.pdf
- https://ragincajuns.com/news/2024/12/4/louisiana-football-announces-2025-signing-class
- https://ragincajuns.com/sports/football/stats/2025
- https://ragincajuns.com/sports/football/roster/2025

## Next: data pipeline and release gate

Obtain Vetted's existing authorized CFBD recruiting export (engine/data/recruits.json, or equivalent), historical rosters (e.g. ros_YYYY.json, including prior-year records), and schedules. Use stable recruiting IDs where available and crosswalk to NCAA player IDs with school, season, name, HS, position, and prior rosters. Resolve ambiguities and audit enrolment, signed-but-never-enrolled cases, early exits, midyear transfers and walk-ons separately. Reject conflicting matches instead of counting them as zero. Keep unknown rating distinct from explicitly unrated. Use the same authorized Composite as Vetted's development model, not a substitute rating. Verify team schedules and spot-check official participation across positions and conferences. Track coverage by year/program, retention of zero-game players, and missing starters; inspect sample and seasonal differences before public rankings. Do not use the 2026 unfinished season or 2027 roster projections.

## Builder

`python engine/research/freshman_opportunity.py --ledger reviewed-ledger.json --output site/freshmen.opportunity.json --allow-pilot` (isolated research only).
For production remove --allow-pilot, use mode validated and only complete signing cohorts, after independent review. The builder validates shapes, identities, measurement bounds, coverage and scope; it cannot independently verify enrollment or national coverage.

Input: schema 1, mode pilot/validated, sources [{label,url}], notes[], cohorts[{team,year,team_games,cohort_scope,reviewed,players:[{key,position,rating,gp,gs,status}]}]. Each key must be stable and unique within a signing year. Review status confirmed requires GP, unresolved requires null GP/GS. GP/GS are integers or null, GS <= GP. Position values QB/RB/WR/TE/OL/DL/EDGE/LB/DB/ST/ATH/Unknown; ratings strings 2/3/4/5/unrated/unknown. No individual player identities or source files published. Output aggregates counts and sums, indexed by team, signing year, position and rating, and source links; zero is never substituted for missing measurements.

Tests: python -m unittest discover -s engine/research -p test_freshman_opportunity.py; node tests/launch-regression.cjs; node tests/browser-smoke.cjs.

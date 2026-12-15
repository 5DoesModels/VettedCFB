# Freshman Opportunity — research preview only (December 15, 2026)

**Do not merge into production yet.** Supersedes the box-score-event proxy in draft PR #5. The site can select any two FBS programs, signing position, recruiting tier, and 2019–2025 signing seasons. Only two initial 2025 signing cohorts have been reviewed so far; all other combinations are unavailable. The original two cohorts now have Vetted star-rating linkage (see follow-up below). This is not a nationwide ranking.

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

For deeper identity and completeness review, obtain Vetted's existing authorized CFBD recruiting export (engine/data/recruits.json, or equivalent), historical rosters (e.g. ros_YYYY.json, including prior-year records), and schedules. Use stable recruiting IDs where available and crosswalk to NCAA player IDs with school, season, name, HS, position, and prior rosters. Resolve ambiguities and audit enrolment, signed-but-never-enrolled cases, early exits, midyear transfers and walk-ons separately. Reject conflicting matches instead of counting them as zero. Keep unknown rating distinct from explicitly unrated. Use the same authorized Composite as Vetted's development model, not a substitute rating. Verify team schedules and spot-check official participation across positions and conferences. Track coverage by year/program, retention of zero-game players, and missing starters; inspect sample and seasonal differences before public rankings. Do not use the 2026 unfinished season or 2027 roster projections.

## Builder

`python engine/research/freshman_opportunity.py --ledger reviewed-ledger.json --output site/freshmen.opportunity.json --allow-pilot` (isolated research only).
For production remove --allow-pilot, use mode validated and only complete signing cohorts, after independent review. The builder validates shapes, identities, measurement bounds, coverage and scope; it cannot independently verify enrollment or national coverage.

Input: schema 1, mode pilot/validated, sources [{label,url}], notes[], cohorts[{team,year,team_games,cohort_scope,reviewed,players:[{key,position,rating,gp,gs,status}]}]. Each key must be stable and unique within a signing year. Review status confirmed requires GP, unresolved requires null GP/GS. GP/GS are integers or null, GS <= GP. Position values QB/RB/WR/TE/OL/DL/EDGE/LB/DB/ST/ATH/Unknown; ratings strings 2/3/4/5/unrated/unknown. No individual player identities or source files published. Output aggregates counts and sums, indexed by team, signing year, position and rating, and source links; zero is never substituted for missing measurements.

Tests: python -m unittest discover -s engine/research -p test_freshman_opportunity.py; node tests/launch-regression.cjs; node tests/browser-smoke.cjs.

## December 15 follow-up: original Vetted rating linkage and national candidate audit

The existing production build's `site/f/{QB,RB,WR,TE,OL,DL,EDGE,LB,DB,ATH}.json` exports only HS recruits (see `engine/prep3.py`, fin2 generation). They already contain recruit name, year, stars, rating, state, hometown, signing school, and transfer path. We can therefore test linkage without the ignored private raw exports. This is the exact base revision `2d6cf6510075fd252d97bb57dbac4a99801a986e`; retain original ratings and signing positions rather than mixing providers. Zero/absent rating remains unknown. Specialists are not exported as a separate HS position file in this version; leave them uncovered, do not impute. The raw CFBD records and full roster/schedule exports remain useful for identity disambiguation, better full-class scope and enrolment audit.

### 2025 national candidate audit, NOT national opportunity statistics

Freshman linkage script `engine/research/freshman_linkage.py` reads the generated site files or a locally extracted normalized recruit JSON, current/prior NCAA-derived roster CSVs. Reviewed season-specific team-name mapping for all 136 2025 FBS programs (exclude historical Idaho and then-FCS North Dakota State/Sacramento State). No overlap of NCAA player IDs between 2024 and 2025 releases; compare normalized names, current/prior schools and hometown state instead, withholding ambiguous records. Requires same signing school, normalized name, freshman label, matching state, compatible position, plausible GP/GS, no prior-roster evidence and unique identity; candidates still require official first-time enrollment and participation validation.

- 23,971 HS recruit rows in Vetted signing classes 2019–25 across all schools; 7,185 rows for 2024–25; 3,634 in 2025 incl. non-FBS; 2,762 rows at 136 mapped 2025 FBS programs.
- 2,096 candidate matches (75.9% of 2,762 listed recruits, **not** of all actual freshman signees), at 135 of 136 programs. Among candidates 1,588 three-stars, 371 four-stars, 29 five-stars, 25 two-stars, 83 unknown. No observed participation rates published from these candidates.
- 666 flagged for review: 291 no roster match; 248 hometown mismatch/missing; 71 position mismatch; 39 possible different-school match; 14 possible prior-roster identity; 3 not freshman roster labels. Prior-name flags may be namesakes; none are automatically excluded permanently. 64 programs have >=85% candidate linkage among listed recruits (not full enrollment coverage). Air Force has no strict matches; NCAA file has missing hometowns and 16 Fr. rows vs 49 listed recruits, requires service-academy-specific appointment/prep-school review.
- Examples (listed candidate matches / Vetted published HS recruit records): LSU 24/25, Louisiana 18/20, Ohio State 26/28, Florida 20/25, Florida State 18/21, Georgia 24/30, Tulane 15/17, Wyoming 20/23. These are **linkage**, not rates of enrollment or playing.
- Spot-checks: Ohio State Carter Lowe 2 GP (official https://ohiostatebuckeyes.com/sports/football/roster/carter-lowe/13315); Florida State Chavez Thompson 4 GP (https://seminoles.com/sports/football/roster/chavez-thompson/8382); Tulane Javin Gordon 14 GP/6 GS (https://tulanegreenwave.com/sports/football/roster/javin-gordon/16317); Wyoming Johnathan Bush 1 GP (https://gowyo.com/sports/football/roster/johnathan-bush/12269). These align with candidate roster measurements (GP only unless school confirms starts). Florida Jahari Medlock NCAA 1 GP versus UF bio says no game action (https://floridagators.com/sports/football/roster/jahari-medlock/18290); withhold in any future reviewed ledger. Ohio State Jaystin Gwinn was an invited walk-on, safety (https://ohiostatebuckeyes.com/sports/football/roster/jaystin-gwinn/12559), while recruiting data listed QB; must not assume scholarship signing. Florida State Tae'Shaun Gelsey moved from Vetted TE to roster WR (https://seminoles.com/sports/football/roster/taeshaun-gelsey/8349); official biography confirms four appearances and illustrates why signing and roster positions can differ. Keep the Vetted class/position in the comparison after identity verification; never swap rating providers.
- National candidate JSON contains player identifiers and raw observations; keep it local, do not commit or publish it. Source-level aggregate audit is recorded here, not in the public comparison.

### Rated pilot (41 linked original independently reviewed signers)

`enrich_freshman_pilot.py` attaches frozen Vetted high-school file data to the existing reviewed ledger, accepts only exact team/year/name or the manually documented Glosten/Gloston alias. It does not change enrollment cohort or GP/GS. All 41 ratings linked; use original Vetted position groups, four prior pilot position labels corrected to match Vetted. Broader roster still not independently validated.

LSU: 2 five-stars (2 measured, both played and started); 19 four-stars (18 measured, 14 any GP, 12 four+, 1 started); one three-star (unresolved GP/GS). Louisiana: 19 three-stars (18 measured, 8 any, 4 four+, 3 started). Small samples suppressed; LSU–UL three-star comparison cannot support a percentage for LSU. Overall rates remain unchanged. This is the early initial signing cohort only, not complete ESD+late signing/actual enrollment or long-run results.

Reproduction from repository checkout:
```sh
python engine/research/freshman_linkage.py --site-dir site --site-data site/data.json \
  --roster /private/ncaa_mfb_rosters_2025.csv.gz \
  --prior-roster /private/ncaa_mfb_rosters_2024.csv.gz \
  --output /private/linkage_2025.json
python engine/research/enrich_freshman_pilot.py --site-dir site --commit 2d6cf6510075fd252d97bb57dbac4a99801a986e \
  --ledger /private/reviewed_pilot.json --output site/freshmen.opportunity.json
python -m unittest discover -s engine/research -p 'test_freshman_*.py'
```

Remaining: audit official participation data systematically (including known disagreement and zero-GP retention, official class records, team game schedules), review ambiguous/different school/walk-on cases, reconcile missing recruit records, build year-specific FBS membership/aliases and fetch 2018–2023 prior-season data before rolling 2019–2025. Publish only verified full cohorts. No national participation rates yet. Draft only.

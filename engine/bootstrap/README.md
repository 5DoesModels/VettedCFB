# Rebuilding Vetted CFB from a fresh workspace

This folder is everything needed to go from an empty machine to the published site files. Nothing here contains raw data or keys.

## Steps
```bash
# 0. the CFBD API key (never commit it): ~/cfbd_key.txt or CFBD_KEY
bash engine/bootstrap/setup_workspace.sh                     # pulls data (~470 API calls fresh; cached after), applies fixes
cp -r site /tmp/site_rebuild && bash engine/bootstrap/build.sh /tmp/site_rebuild   # ~5 min
python3 engine/bootstrap/compare_site.py site /tmp/site_rebuild                    # what would change vs. published
python3 engine/bootstrap/manifest.py check                   # did the raw inputs change since the manifest?
```
To publish, build into `site/` (`bash engine/bootstrap/build.sh`), run the tests (see CLAUDE.md) and push.

## What each piece does
| File | Role |
|---|---|
| `pull_all.py` | Every raw CollegeFootballData.com input, in the order and years the original pulls used. Cached: re-runs skip existing files. Call log with remaining calls in `/root/cfbd_pull/pull_log.jsonl`. |
| `box_from_games.py` | Builds `box_YYYY.json` from the cached game files (same aggregation as `engine/pull_box.py`), which saves about 290 API calls. |
| `setup_workspace.sh` | Pulls, downloads the nflverse draft picks, lays out the working folders, copies the static inputs, applies `engine/fixes/`, and builds pick-to-recruit links. |
| `build.sh` | The full release build: model2, then move-up credit, prep3, transfer and coach-season shares, prep3, provisional coaches, predictions, badges, NFL careers, roster study, G5 watch list, site files, research pages, and finally current head coaches (`apply_hires.py`, which must run last). `PYTHONHASHSEED=0`, so runs are byte-identical. |
| `compare_site.py` | Release diff: every official letter grade and score, then every JSON file. Exits 1 if any letter changed. |
| `manifest.py` / `inputs_manifest.json` | SHA-256 fingerprint of every raw input, so a rebuild can tell whether the source data has changed. |
| `../fixes/` | Hand-verified corrections with sources: recruit positions, a coach's missing seasons. Applied after every pull. |

## Fixed working paths
The engine scripts still read these absolute paths, and the setup creates them:
- `/home/claude/vetted-cfb/engine` (a working copy of `engine/`; `data/` holds the pulled files)
- `/home/claude/concept` (prep3, tpp, pred, tags, nfl, roster and rising run here and write the site files)
- `/root/cfbd_pull` (rosters, stats, box scores, 2027 commits, records)
- `/home/claude/foundation/raw_box` (raw game stats)
- `/home/claude/nfl/draft_picks.csv`

Canonical script copies: `engine/model2.py`, `engine/research/{prep3,tpp,tags,pred}.py`, and `engine/{nfl,roster,rising,schoolstate,link}.py`. `engine/prep3.py`, `engine/pred.py` and `engine/model.py` are older copies kept for history; the build does not use them.

## Licensing (why raw data is not in GitHub)
- **CollegeFootballData.com** terms (Aug. 12, 2026), section 5: no publishing or providing API data "as a standalone dataset or bulk download". Section 4 allows publishing derived analyses and models (the site). Attribution is appreciated: "Data provided by CollegeFootballData.com." The raw pulls stay out of this public repo.
- **nflverse** draft picks: downloaded fresh from the public nflverse-data release. Not committed.
- Keep a private snapshot of the raw inputs for exact rebuilds (see below); never in a public place.

## Data exposure rules (Dec. 23, 2026)
Public site files carry aggregates only. Player-level rows (a player's name with his class, school, stars, rating, hometown,
position, route, roster or commit lists, NFL career figures) never sit in a public file.
- `privatize.py SITE` (last step of `build.sh`, after `seo_pages.py`) moves them into `SITE/_private/` as shards of at most
  150 KB, each encrypted with AES-256-GCM (key: `~/vetted_data_key.txt`, never committed). GitHub and the static file server hold
  only ciphertext. It also drops fields no page shows (transfer lists in `talent26.json`, drafted lists in `playoff.json`).
  Idempotent: a rerun with the same inputs writes byte-identical files; a site with no source files is left as is.
- `worker.js` answers 404 for `/_private/*` and serves `GET /api/...` (`lib/api.mjs`): one view at a time, at most 200 player
  rows and 60 player records per answer, 120 requests a minute per visitor (best effort, per isolate). `wrangler.jsonc` has
  `preview_urls: false`, so old version and preview URLs (which still hold the older public files) are off.
- The Worker needs the secret `DATA_KEY` (same value as the key file) in Cloudflare; CI needs `VETTED_DATA_KEY` in GitHub.
- `tests/exposure_check.py SITE [URL]` fails on any public file with more than 300 player names or bulk ratings/hometowns,
  a served `/_private` path, an oversized API answer, or a missing rate limit.
- Shard map: `t/search` and `t/search_ord` (signee index, binary columns), `t/f_<POS>` (Find a Program), `t/lb` (leaderboard
  cells), `pl/<id % 256>` (player records), `tg/<name hash>` (player tags), `pn/<name hash>` (name index), `cp/<coach>`,
  `r27/<team>`, `pred/<class>_<i>`, `juco/`, `tr/`, `nfl/`, `studies/sw`, `dp4`, `wall`, `cls_by`, `names/` (tests only).
- Tools that read player rows use `privatize.read_json()` / `read_table()` (Python) or `tests/private.cjs` (Node).
- Earlier commits on GitHub still contain the old public files; removing them needs a history rewrite (JC's decision).

## Exact reproduction and source drift
CFBD and nflverse update their data over time: name corrections, late portal entries, interim coaches, NFL career stats. A fresh pull therefore reproduces the pipeline exactly, but not always yesterday's inputs. The Dec. 22, 2026 rebuild check, against the site published Dec. 16–17:
- **Official letter grades:** 0 changes among 127 programs, 349 coaches and 56 provisional coaches.
- **Scores:** 38 coach scores moved by 0.1–1.3 points; program per-player values by 0.014 at most.
- **Causes, all source updates:** 8 recruit names corrected by CFBD (for example Chris Knighton → Christopher Knighton), about 100 portal-flag changes, 1 new school (California (PA)), a few dozen portal records, 2026 interim coaches, nflverse career stats.

`inputs_manifest.json` records the inputs of this build. Run `manifest.py check` before a release to see whether the inputs moved.
For exact rebuilds from now on, keep a private archive of `/root/cfbd_pull`, `/home/claude/foundation/raw_box` and `/home/claude/vetted-cfb/engine/data` (about 830 MB raw), for example in a private storage bucket or a private repository. JC to choose.

---
name: "vetted-release"
description: "Use when building, checking or shipping a change to the Vetted CFB site (vettedcfb.5models.workers.dev), including any data refresh or grade-affecting push."
---

# Vetted CFB release

Repo: 5DoesModels/VettedCFB (clone to /home/claude/vettedcfb). The repo's CLAUDE.md holds the standing rules; read it first.

## Steps
1. Fresh workspace only: `bash engine/bootstrap/setup_workspace.sh` (needs the CFBD key at ~/cfbd_key.txt; never print it). Then `python3 engine/bootstrap/manifest.py check`.
2. Build into scratch: `cp -r site /tmp/site_new && bash engine/bootstrap/build.sh /tmp/site_new`.
3. Diff: `python3 engine/bootstrap/compare_site.py site /tmp/site_new`. If it exits 1 (a letter moved), STOP: show JC the list of letter changes in plain words and wait for his explicit OK in chat.
   - Plain-language report (grades, scores, players whose credit moved): `python3 engine/bootstrap/attribution_report.py site /tmp/site_new --md report.md --csv report.csv`.
   - Position-grade letters are computed in the page: serve both folders, then `node engine/bootstrap/position_grades_diff.cjs OLD_PORT NEW_PORT`. Any change also needs JC's OK.
   - The 2026 season snapshot (coach rising list, hire-fit cards) stays as published unless `REFRESH_SEASON=1`; that also needs the "through Nov. 29" labels in index.html updated.
4. Build for real: `bash engine/bootstrap/build.sh`.
5. Tests (all must pass):
   - Start the real Worker locally: `.dev.vars` with `DATA_KEY=$(cat ~/vetted_data_key.txt)`, then `npx --yes wrangler@4 dev --port 8797 --local &`
   - `node tests/launch-regression.cjs && node tests/browser-smoke.cjs http://localhost:8797/`
   - `python3 tests/ask_bank.py http://localhost:8797/`, `python3 tests/live_check.py http://localhost:8797/`, `python3 tests/accuracy_audit.py`, `python3 tests/exposure_check.py site http://localhost:8797/`
6. Secret check: `git grep -l -F -f ~/cfbd_key.txt` and `git grep -l -F -f ~/vetted_data_key.txt` must print nothing. Never stage engine/data/, HANDOFF.md or raw CFBD files.
7. Small change: push to main. Big or risky change: branch, open a PR with `gh api repos/5DoesModels/VettedCFB/pulls -f title=... -f head=... -f base=main -F body=@file`, review, report to JC, merge only with his OK.
8. After the push: watch `gh api repos/5DoesModels/VettedCFB/commits/<sha>/check-runs`; if nothing in ~5 min, push an empty commit. Confirm a marker string on the live site, then `python3 tests/live_check.py https://vettedcfb.5models.workers.dev/`.
9. Rollback: `git revert <sha>` and push.

## Reporting
Tell JC results in plain words: what changed on the site, whether any grade moved, tests passed. No mechanics unless he asks.
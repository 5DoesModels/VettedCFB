# Vetted CFB: instructions for Claude

Owner: JC (@Prod5CFB). He isn't a programmer, so write to him in plain words: results, not mechanics.
Site: https://vettedcfb.5models.workers.dev. Cloudflare Worker `vettedcfb`, which builds automatically on every push to `main`.
Project memory: the claude.ai project "VETTED" (start with `claude/next-session.md`; the tooling plan is `claude/tooling-audit-dec22.md`).

## Standing rules (never break without JC saying so in chat)
- Never commit, print or publish the CFBD API key (`~/cfbd_key.txt`) or any secret. Never commit `HANDOFF.md`.
- Never commit raw CollegeFootballData.com data. Their terms (section 5) forbid bulk redistribution; derived site files are fine.
- No betting, picks, odds-as-betting or PALEO content on Vetted CFB.
- The site stays noindex (robots) until JC says go public.
- No real team logos, mascots or player photos. No paid data, and never invent NIL or financial figures.
- **Official grades change only with JC's explicit OK for that change.** Before any push that moves a letter, show him the diff (`compare_site.py`) and wait.
- No new GitHub Actions or recurring automation without JC's OK. Don't bulk-scrape 247Sports or On3.
- Accuracy first. Every data correction needs two agreeing sources, saved with their URLs (`engine/fixes/`). Label anything unverified as inconclusive and leave it as the source says. Never fill gaps from memory.

## Build, test, release
```bash
bash engine/bootstrap/setup_workspace.sh        # fresh workspace only: pulls data (needs the CFBD key), applies fixes
cp -r site /tmp/site_new && bash engine/bootstrap/build.sh /tmp/site_new
python3 engine/bootstrap/compare_site.py site /tmp/site_new   # letter changes need JC's OK; exits 1 if any
bash engine/bootstrap/build.sh                   # build into site/ once approved
node tests/launch-regression.cjs && node tests/browser-smoke.cjs
python3 -m http.server 8799 -d site &           # then:
python3 tests/ask_bank.py && python3 tests/live_check.py http://localhost:8799/ && python3 tests/accuracy_audit.py
(cd tests && npm install --no-save axe-core@4 && node a11y_check.cjs http://localhost:8799/)   # accessibility, day + night
```
- Skills: `.claude/skills/vetted-release` and `.claude/skills/vetted-data-verify` are the saved copies (Claude Code loads them from the repo). If the account copies are lost, re-propose them from these files.
- Release report: `engine/bootstrap/attribution_report.py OLD NEW --md --csv` (grades, scores, credit moves) and `position_grades_diff.cjs` (position letters).
- The 2026 season snapshot (rising list, hire-fit cards) is held as published unless `REFRESH_SEASON=1`; refreshing it needs the "through Nov. 29" labels updated.
- Data-only details and licensing: `engine/bootstrap/README.md`. Inputs fingerprint: `python3 engine/bootstrap/manifest.py check`.
- `tests/launch-regression.cjs` contains snapshot numbers (hire history counts, What's new text). When data changes them on purpose, update the expected values in the same commit.
- **Release:**
  1. Push to `main`.
  2. Watch the Cloudflare check-run: `gh api repos/5DoesModels/VettedCFB/commits/<sha>/check-runs`. If none appears within about 5 minutes, push an empty commit.
  3. Confirm a marker string on the live site, then run `tests/live_check.py` on the live URL.
- **Big or risky changes:** open a PR (the launch-checks workflow runs there), review it (`/code-review`), and report to JC before merging.
- **Rollback:** `git revert <sha>` and push. JC can also roll back in the Cloudflare dashboard (Deployments).

## Where things live
- `site/index.html` is the whole front end: plain JS, no framework. The JSON next to it is generated; don't hand-edit it except `hires.json` (the coaching carousel, researched by hand).
- `engine/model2.py` computes expected vs. actual draft points. `engine/research/prep3.py` produces grades and most site files. `engine/research/tpp.py` computes transfer and coach shares by playing time.
- `engine/fixes/` holds the hand-verified corrections with sources. `engine/research/lookup/` holds the 783 hand-checked draft picks.
- The method version lives in Methods on the site (now v1.7; Version history at #methods/history). What's new is features only, in plain words, max 140 characters per item.

## Using tools without waste
- Small fix: edit, test, push. No plugins, no agents.
- Bug: find the root cause and add a check that catches it (ideally in `tests/accuracy_audit.py` or `tests/ask_bank.json`), then fix.
- New feature or study: a short plan JC approves first (superpowers brainstorming or writing-plans). Use feature-dev agents only for structural work.
- UI work: `impeccable` (critique, audit, polish). Always screenshot at 1366 px and 390 px.
- Library or config questions (Playwright, Wrangler, Workers): Context7, one lookup.
- Web research: WebSearch or WebFetch, or Firecrawl once JC adds a key. Official school pages, Sports Reference, Wikipedia, major outlets.
- Agents: only for independent audits or verification batches, writing results to files. Never more than needed.
- End of a session that changed conventions: update this file and `claude/next-session.md`.

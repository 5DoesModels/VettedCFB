---
name: "vetted-data-verify"
description: "Use when a Vetted CFB fact looks wrong (a player, draft pick, position, coach tenure or record) or when adding any data correction to the site."
---

# Verify and correct Vetted CFB data

## Rules
- A correction needs two agreeing independent sources: official school pages, Sports Reference, Pro Football Reference, Wikipedia, major outlets. Never fill a gap from memory.
- If sources disagree or only one exists, label it inconclusive and leave the data as the source has it.
- Don't bulk-scrape 247Sports or On3. No paid data.

## Steps
1. Reproduce: find the record in site/data.json, site/cp/<coach-slug>.json or the workspace pool (/home/claude/vetted-cfb/engine/data/pool2.json). Note the exact values shown.
2. Root cause: is it the source (CFBD, nflverse), our linking (engine/link.py, lookup), or our credit logic (prep3.py, tpp.py)? Check `python3 tests/accuracy_audit.py` output.
3. Research with WebSearch/WebFetch; save both URLs.
4. Record the fix in engine/fixes/ (pos_overrides.json for positions, coach_seasons.json for missing seasons, or a new file plus a branch in fixes/apply_fixes.py), each entry with its source URLs. Hand-checked draft links live in engine/research/lookup/.
5. Add a check that would have caught it: a case in tests/accuracy_audit.py or tests/ask_bank.json.
6. Rebuild and diff with the vetted-release steps. Any letter change needs JC's explicit OK before pushing.
7. Report to JC: what was wrong, the two sources, which players or grades it touched.
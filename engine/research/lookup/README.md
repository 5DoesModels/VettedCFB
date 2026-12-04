# Recruit lookup: ready to run (prepped Dec. 4, 2026; JC: "first thing we run next visit")

## What it is
783 FBS draft picks (2005–2026 drafts) that aren't tied to any recruit in our data, split into 24 batches (`in_00.json` … `in_23.json`, 33 players each). Each helper agent looks up its players one at a time on 247Sports, On3/Rivals, ESPN (plus Wikipedia, school bios) and writes `out_NN.json`. Rules are in `INSTRUCTIONS.md`: a value counts only when 2+ independent sources agree; never guess; every value has a URL.

JC's source rule (Dec. 4): 247, On3/Rivals primary, ESPN secondary; one-player-at-a-time lookups allowed, bulk scraping not.

## How to run (next session)
1. Copy this folder to a work folder (e.g. /home/claude/work/lookup) and point INSTRUCTIONS paths there.
2. Launch 2 batches (00 and 12), spot-check 5 players' sources by hand, fix the instructions if needed.
3. Launch the other 22 in parallel (general-purpose agents, background). Each writes out_NN.json.
4. Merge, then build the second approval list (Confirmed / Single source / Conflict / notFound / Not sure it's him). Nothing changes on the site until JC approves.

## Related, already staged (engine/model2.py switches, both OFF by default; official output unchanged)
- `NV=X,A,C`: X = 383 recruits from 2005–2008 placed by 2009 rosters; A = 27 name variants (`engine/nv_links.json`, cat A); C = 174 no-school recruits placed by draft record. model2 reads `data/nv_links.json` in the engine folder.
- `WALKON=1`: true walk-ons as their own 0-star group (JC: only after missing recruits are fixed).
- Approval package script: `approval_package.py` (needs staged builds with NV=X,A and NV=X,A,C). Sent to JC: Missing_recruit_fix_approval.xlsx. JC hasn't decided X/A/C yet.

# Recruit lookup: instructions (Vetted CFB, Dec. 4, 2026)

You are verifying the high school or junior college recruiting record of NFL draft picks that our recruiting data is missing. Accuracy matters more than coverage. A blank is always better than a guess.

## Input
Your batch file, `in_NN.json`: a list of draft picks. Each one has: draftYear, overall (pick number), round, name, college (the school he was drafted from), draftPos, and sometimes ourCandidate (a recruit in our data we think might be him; it may be wrong).

## For each player, find
1. **signingSchool**: the college he first signed with or enrolled at (may differ from the draft college if he transferred).
2. **classYear**: his recruiting class year (the year he signed, usually the year he finished high school).
3. **route**: one of `HighSchool`, `JUCO`, `PrepSchool`, `WalkOn` (no scholarship when he arrived), `FCS/D2 transfer`, `International`, `Other`.
4. **highSchool** and **homeState** when available.
5. **stars** by service, each with its source URL: `247` (also the 247 Composite rating like 0.8512 and composite stars, if shown), `rivals`, `on3`, `espn` (stars and/or grade), `scout` (older classes). Unrated or "NR" counts as a finding: record `0` with the source.

## Sources
- Primary: 247Sports, On3 / Rivals (Rivals is now part of On3). Secondary: ESPN recruiting database.
- Also usable to corroborate: Wikipedia (its recruit-rating tables and "Early life" text, which usually cite Rivals/Scout/247/ESPN), official school athletics bios and signing-day releases, major newspapers.
- Not usable: fan forums, message boards, AI-written sites (grokipedia, "net worth" sites, alchetron), scraped aggregators.
- One player at a time: use WebSearch, and WebFetch only for a specific player's page. Do not crawl lists or whole class pages to harvest other players.

## Accuracy rules (strict)
- A field is **Confirmed** only when 2+ independent sources agree (e.g., the service's own profile page plus Wikipedia or a school bio). Write which sources.
- One source only: **Single source**. Sources disagree: **Conflict**, and list every value with its source.
- Make sure it's the same person: match the high school, hometown, position and years. Common names (Mike Williams, Chris Harris) are often different people. If you can't tell, say **Not sure it's him** and explain.
- If ourCandidate is given, say whether it matches the player you found: `yes`, `no`, or `unsure`, and why.
- Never fill a value from memory. Every value needs a source URL you actually saw in this session.
- If nothing is found after 3 different searches, record `notFound` with what you tried.

## Output
Write `out_NN.json` (same NN as your input) in this folder: a JSON list, one object per input player, in input order:

```json
{"draftYear":2007,"overall":11,"name":"Patrick Willis","college":"Ole Miss",
 "signingSchool":{"value":"Ole Miss","status":"Confirmed","sources":["url1","url2"]},
 "classYear":{"value":2003,"status":"Confirmed","sources":["..."]},
 "route":{"value":"HighSchool","status":"Confirmed","sources":["..."]},
 "highSchool":"Hollow Rock-Bruceton Central (TN)","homeState":"TN",
 "stars":{"247":null,"composite":null,"rivals":{"value":3,"sources":["..."]},"on3":null,"espn":null,"scout":{"value":2,"sources":["..."]}},
 "starsStatus":"Confirmed",
 "candidateMatch":"yes|no|unsure|n/a","candidateNote":"",
 "notes":"anything a reviewer should know"}
```

`starsStatus` describes the star rating you'd use: Confirmed when 2+ sources agree on the same service's rating (or on 0/unrated).

Write the output file as you go (rewrite it every ~5 players) so work isn't lost. At the end, reply with one short summary: players done, Confirmed / Single source / Conflict / notFound counts, and any player you think needs a human look.

## JC's decisions (Dec. 10, 2026) — apply to every player
1. **Class year:** always the player's high-school graduating class (the year he finished high school), even for prep-school, JUCO, gap-year or mission players. Put the year he enrolled at the 4-year school in notes. Consistency matters more than which year.
2. **Lower-division starts** (FCS, D2, D3, NAIA) then FBS: route = "FCS/D2 transfer" (they're transfers). Walk-on status goes in notes.
3. **Rating number but no star count:** convert to stars and mark it `"converted": true` with the source rating. Scale: 247/On3 0–100: 98+ = 5, 90–97 = 4, 80–89 = 3, 70–79 = 2. 247 Composite 0–1: .9834+ = 5, .8900+ = 4, .7970+ = 3, else 2. Rivals: 6.1+ = 5, 5.8–6.0 = 4, 5.5–5.7 = 3, 5.0–5.4 = 2. ESPN grade: 80+ = 4 or 5 per ESPN's own label; 70–79 = 3; below 70 = 2.
4. Use your own scratch folder /tmp/lkNN. Never /tmp/lk.
5. (Added Dec. 10, round 3) On3 "industry" or old-Rivals numbers on the 0–100 scale don't line up with the 247 cutoffs for pre-2015 players (On3 calls David Molk a "former 4-star" at 88.10). So: any star count a page states in words ("former 4-star") always wins. If you convert an On3 industry number, add "convertedFrom": "on3-industry" so it can be reviewed as weaker evidence.

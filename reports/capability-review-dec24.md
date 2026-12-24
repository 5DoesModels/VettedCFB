# Capability review and product opportunities (Dec. 24, 2026)

Nothing here changed a grade, deployed, or used held-out data. Prototypes are local only.

## 1. Tools: what to use, and when
**Inventory:** 32 plugins enabled on the account; connectors for Cloudflare, Consensus, Context7, Google Drive and Sheets. 17 plugins are synced into this workspace today. The newest additions load next session:
- design: taste-skill, diagram-design
- engineering: mattpocock-skills, workflow, task-agent, code-audit, ci-doctor
- testing and audits: site-audit
- project tooling: find-skills, brainstorm, docs, pr-description, cost-tracker, claude-hud, caveman
- two bundles: AAS Accessibility & Inclusive UX, AAS AI Product & Evaluation Ops

Their instructions must be read before any of their scripts run. That happens at first use next session; nothing third-party was executed today.

**Inspected and trusted:**
- `security-guidance`: Anthropic's official plugin. Hooks warn on risky edits and review diffs; it is already active.
- Playwright MCP: Microsoft's. Use it for browser checks.

**Selection rules (also in CLAUDE.md):**

| Job | Use | Avoid |
|---|---|---|
| Statistics / methodology | the data plugin's `statistical-analysis` and `validate-data`; Consensus for literature (cite papers); a pre-registered plan in `reports/` | refitting on 2013–2020 holdouts; new studies without JC's OK |
| Football data verification | `vetted-data-verify` (two sources, saved URLs), WebSearch/WebFetch | bulk scraping; Sports Reference data in any AI feature |
| Development | ponytail for size, superpowers (TDD, debugging, verification), code-review / ponytail-review for PRs, feature-dev agents only for structural work | new dependencies or Actions without OK |
| Security | security-guidance (automatic), `tests/exposure_check.py`, one independent attack-test agent for architecture changes | printing or committing keys |
| Accessibility | `tests/a11y_check.cjs` (axe); the AAS accessibility bundle for reviews once synced | |
| UI/UX | impeccable (critique, audit, polish); ui-ux-pro-max or taste-skill for options; screenshots at 1366 and 390 | redesigns without a brief |
| Diagrams / charts | diagram-design (once synced) for Sankey or flow visuals; the dataviz skill for chart color rules | |
| SEO | `engine/bootstrap/seo_pages.py`, `reports/launch-readiness.md` | going public before JC says so |
| CI failures | ci-doctor (once synced) | |
| Efficiency | ponytail (default); caveman only when JC asks for terse output | agents for small fixes |

## 2. Methodology: genuinely new opportunities (proposals only)
Ranked by value. None refits exhausted holdouts. Each would be pre-registered and scored on the 2027 and 2028 drafts.

1. **Separating coach from program (highest value).**
   - Today the method leans on "inherited credit" and within-level comparisons. A two-way model (coach effect + school effect, estimated from coaches who moved between schools) is the standard way to split them in value-added research.
   - It needs a correction for few movers (the leave-out variance estimator from labour economics), because a naive split overstates coach variance.
   - Output: how much of development variance belongs to coaches vs schools, and coach estimates net of school.
   - It can be fitted on careers that are already finished and tested forward on coaches who move in 2027–2028.
   - Approval needed to plan it.
2. **Transfers:** the pre-transfer workload model is frozen (addendum T). Add an era check (portal 2021+ vs before) when the 2027 results come in. No new work now.
3. **Selection bias in recruiting coverage:** early classes list fewer signees (14–17 vs 24 later). A coverage-weighted sensitivity check (inverse-probability weights by class and school) would show whether early-era grades lean on missing low-rated signees. It's a sensitivity report, not a formula change.
4. **Signing-class uncertainty:** class cards show bands. A draft-outcome probability per class ("this class beat its expectation by more than chance would") can be computed exactly from each player's expected draft chance. Display only.
5. **Position uncertainty:** done (ranges widened for over-dispersion; labels dropped). No further work unless the coach/program split (item 1) changes the picture.
6. **Coach comparison reliability:** prototyped (section 4). Display only.

## 3. Product opportunities for personnel departments, coaches, scouts and fans
| # | Feature | Who it serves | Evidence or feasibility | Effort |
|---|---|---|---|---|
| 1 | **"How sure" on rankings and comparisons** (likely rank range; chance A is truly ahead of B) | everyone; stops over-reading small gaps | prototyped from the existing bootstrap | small |
| 2 | **Freshman playing time and development:** share of true freshmen with real workload by program and star tier, and whether early workload predicts draft outcomes (descriptive) | recruits and families, personnel staff | box scores and stats 2009–2025; no OL (no individual stats). Descriptive only; early playing time is also an outcome of talent | medium |
| 3 | **Recruiting-to-NFL pathways:** for each star tier, position and program, where signees ended up (drafted by round, transferred, undrafted), as a flow chart | scouts, fans, coaches recruiting against a school | aggregates only (licensing-safe); diagram-design for Sankey | medium |
| 4 | **Ask Vetted for classes and comparisons:** answer "How did Alabama's 2017 class do?" and "Smart or Day?" with the class card or the comparison plus "how sure"; more bank tests | everyone | front-end routing to existing APIs; ask bank grows | small |
| 5 | **Program comparison page** (like coach compare): grades, class bands, pathways side by side | personnel, media | existing data | small–medium |
| 6 | **Coordinators and position rooms** | coaches, personnel | **not reliable now.** Our licensed data has head coaches only; staff histories would need hand research with two sources per fact, and position-level results barely repeat (reliability under 0.3). Recommend a factual staff timeline only after JC approves the research cost, and no grades | large |

## 4. Prototype (local only): comparison reliability
- **Build:** each of the 400 resamples also ranks the official coaches. Cards show "#3 of 349 · likely #2–5". The compare page adds "How sure is the order?": the share of replays in which A's grade came out ahead of B's, or "too close to call" when it's under 65%.
- **Grades:** none change (fields added only). Results are in the release notes for this prototype.

## 5. Needs JC's approval
1. Ship the comparison-reliability prototype (display only).
2. Plan the coach-vs-program separation study (pre-registered; scored on 2027–2028).
3. Build freshman playing time, recruiting-to-NFL pathways and Ask Vetted class/compare answers. All are display features from existing data.
4. Coordinator / position-room research: only with an explicit research budget, and no grades.

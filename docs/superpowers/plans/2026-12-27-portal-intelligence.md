# Portal Intelligence v2 Implementation Plan

> **For agentic workers:** Use superpowers:executing-plans and test-driven-development.

**Goal:** A current-season verified movement board, historical fit research and position-room impact view.

**Architecture:** Isolated static companion page linked from the existing historical portal report, generated verified movement records and existing derived Vetted snapshots. No new live service or cron. Future authorized feeds can write the same input contract; public external rankings remain linked rather than copied.

**Tech Stack:** Python standard library, vanilla browser JS/HTML, Node test runner, existing Vetted static assets.

**Spec:** Owner-approved Portal Intelligence v2 design, Dec. 27, 2026.

## Global Constraints
- No raw licensed CFBD data, external ranking copies, secrets, invented figures, grade changes or live release.
- Distinguish reported intent, entered, reported commitment, confirmed commitment, returned, enrolled. Missing or conflicting information does not become certainty.
- Historical data must expose samples and years. 2026 roster counts and November commits are not actual 2027 returns.
- No recurring automation without owner approval.

## Review Focus
- Duplicate IDs/conflicting statuses or source claims: fail validation, never silently merge.
- Unknown destination, invalid evidence or dates: fail validation.
- Small historical sample: no confident fit rating; distinguish missing from zero.
- Multiple incoming/outgoing players: count distinct confirmed commitments only, show reported moves separately.
- No current roster/production: label unknown; do not pretend baseline is a depth chart.

## Task 1: Verified movement and data contract
- [ ] Test validator: valid entries, duplicate IDs, two independent source URLs, destination-required commitments, verified dates.
- [ ] Implement validator and deterministic builder `engine/portal_intelligence/build.py`; curated source records in `engine/portal_intelligence/reports.json`.
- [ ] Generate `site/portal-intelligence.json` only from validated, independently reported facts; no Wilson ratings.

## Task 2: Player fit and impact
- [ ] Test JS analysis: historical finished 2021–2025 transfers by destination/position, coach history, missing/small samples, committed and reported counts, scenario substitution.
- [ ] Implement `site/portal-intelligence.js` with pure helpers; use derived tr.json and roster27.json, verified reports, optional sourced destination needs.
- [ ] Add standalone accessible responsive `site/portal-intelligence.html` and link from the existing Transfer Portal Report. Report board coverage and source timestamps; include historical context, verified movements, compare source link, optional hypothetical impact.

## Task 3: Verify
- [ ] Run new Python and Node tests, existing launch regression and browser smoke, isolated preview desktop/mobile.
- [ ] Ensure only intended files changed and generated grades unchanged. Save isolated branch for owner review; no live release.

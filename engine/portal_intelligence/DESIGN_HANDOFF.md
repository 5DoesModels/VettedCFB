# Portal Intelligence v2 — design handoff

**Status:** Branch-only prototype; not approved for production. The owner reviewed the preview and wants a visual redesign. Keep the existing research and data behavior, but do not carry the current standalone dashboard look forward.

## Design direction

Make this feel like Vetted CFB's recruiting/personnel office, not a generic admin panel. Use the actual main-branch site as the design reference: paper background (#F6F3EC), ink navy (#14213D), stamp red (#B23A2E), Oswald headings, Inter body, established logo, folder navigation, existing light/night theme behavior. Gold remains reserved for first-round outcomes. Match the site's existing typography, controls, spacing and grade styling before inventing new components.

Suggested information hierarchy:
- **Portal board:** the main event. A searchable, sortable scouting board with compact rows, position filters and clearly differentiated announced intent / reported / confirmed status; school identity, as-of date, and coverage at a glance. Do not let a wide filter grid, big metric tiles, or long caveats dominate the first screen.
- **Player card:** tap a name to see verified production when available, origin, eligibility/experience where sourced, and concise context. Lead with the answer; put source links and methodology in expandable detail, without hiding meaningful missing-data warnings.
- **Destination fit:** short, plainly worded landing-spot rationale; distinguish historical results from present roster opportunity. Show comparable transfers and draft expectation versus actual, with sample sizes and confidence. No fabricated probabilities or rankings.
- **Commitment impact:** show a school's position room before and after a confirmed commitment (or clearly labeled hypothetical). Example: Indiana QB vacancy, incoming freshman and returning depth; show what changes if Sagapolutele joins, but never imply he has committed. Distinguish incomplete data from an empty position room.
- **Mobile first:** on a phone the list and detailed player report should be separate, easy-to-navigate views rather than a stacked two-column desktop dashboard. Keep accessible labels, 44px touch targets, readable charts, no horizontal page overflow. Verify at 390px and desktop widths.

## Preserve existing work

Branch `codex/portal-intelligence-v2`; files `site/portal-intelligence*.{html,js,json}` and `engine/portal_intelligence/`. Read the engine README and tests before changing behavior. Five curated preview records are not a complete live feed. Standard FBS notification window Jan 4–13, 2027 (exceptions apply); don't convert intent into confirmed entry. Keep historical and current evidence separate. No official grade/formula changes, no unlicensed external ranking copy, no raw CFBD exports in public repo, no secrets. Existing main-branch research and release/security holds remain intact.

Review the existing Vetted branch/design, build a revised visual preview on the feature branch, and return mobile + desktop screenshots and tests for owner review. Do not merge or deploy to production until approved. No need to rewrite the analysis engine for a visual revision.

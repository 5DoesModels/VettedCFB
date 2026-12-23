# Vetted CFB UX/UI audit (Dec. 23, 2026)

Method: Impeccable critique and audit. Two independent reviewers: a design review against Nielsen's heuristics, and detector, accessibility and performance checks. Both ran at 1366 px and 390 px, across 10 routes, in day and night mode.

## Scores
- **Design heuristics (Nielsen, 0–4):**
  - Status 3, real-world match 2, control 3, **consistency 1**, error prevention 2
  - Recognition 3, flexibility 2, minimalism 2, error recovery 2, help 3
- **Technical (0–4):** accessibility 2, performance 2, theming 2, responsive 3, implementation 3.
- **Verified clean:**
  - no console errors and no horizontal overflow
  - every image has alt text and every control has a name
  - focus is visible
  - skip link present, reduced motion mostly respected

**Strengths:** the plain-English framing, the draft-board player card (an ownable signature component), and honest data labels (coverage, "too early").

## Fixed and live (Dec. 23, no grade change)
- Program coach timeline showed provisional coaches' class years as tenure (Alabama: Mike Shula 2004–2008 instead of 2003–2006).
- Night mode: muted text used an undefined color, giving 2.4:1 contrast.
- C and D grade badges failed white-text contrast. Now #676C78 and #A65523.
- Every page had the same browser title. Each page is now named after its heading.
- Search text and the Ask panel carried over to the next page.
- The ticker animation ignored the reduced-motion setting.

## Open findings, ranked
| # | Priority | Finding | Proposed fix |
|---|---|---|---|
| 1 | P0 | Two letters per card: the official grade (Kirby S) next to a peer-level letter (A+, #4 of 177 among Power 4) whose rank is worse than his national #3. | One official letter. Show the peer view as a rank only ("#38 of 68 in Power 4"), or label it and explain why the ranks differ. Investigate the rank mismatch. |
| 2 | P1 | Counts and rounding differ for the same fact (126 vs 127 programs; 7,721.5 vs 7722; 1.26× vs 1.3). | One formatter per metric; one program count with an inline note. |
| 3 | P1 | Rank-tile denominators vary (346/299/345/169/105/117/349) under "Among the 346". | Say what each denominator is. |
| 4 | P1 | Ask Vetted can't answer coach questions, the core use. | Detect coach names and return the grade with a link. Until then, say "Name a program". |
| 5 | P1 | "Saban scale (Saban = 100)" leads the overall grade and invites a bias reading. | Lead with the letter and percentile; move the scale to the details. |
| 6 | P1 | On a phone the official grade is a 30 px badge; the first big letter is the peer letter, about 620 px down. | Official letter, one sentence and percentile at the top; secondary buttons behind "More". |
| 7 | P1 | Red means brand, positive change, F grade, ranks and links. | Red only for brand and negatives; ink or green for positives and ranks. |
| 8 | P1 | Home: 18+ first-screen choices, with duplicates. | One search, "Find your team", three paths. |
| 9 | P1 | Methods is 7,900 px with one heading and no contents. | Section headings, a contents list and a version history (v1.5 vs v1.6). |
| 10 | P1 | Gold stars and tag cells are 4.1–4.4:1 contrast. | Darker gold. |
| 11 | P2 | First load is about 1.3 MB compressed (data.json + tags.json), revalidated on every visit; 4 MB more for search. | Split data by page and cache with hashed names. This is JC's "smaller first load" item. |
| 12 | P2 | Headings skip levels; route changes aren't announced to screen readers; the h1 reads "S Kirby Smart". | Fix the heading levels; focus the h1 after each route change. |
| 13 | P2 | Coach links on program pages aren't real URLs. | Use #c/Name links. |
| 14 | P2 | Mobile sub-nav pills hide options with no cue. | Edge fade or a "More" pill. |
| 15 | P2 | Program page ends in 8 collapsed sections. | Group them; open "by head coach" by default. |
| 16 | P2 | Three display typefaces (Oswald, serif, Inter). | One display face. |
| 17 | P2 | The home card wall can't be paused on touch (WCAG 2.2.2). | Add a pause button. |
| 18 | P2 | The Ask button covers table columns at 1366 px. | Reserve a gutter or shrink it on scroll. |
| 19 | P2 | Bad coach URL is a dead end. | Suggest the closest names. |
| 20 | P3 | 23 px chips, 10–11 px labels, long Methods lines, 165 hard-coded colors and 3 overlapping dark themes. | Tokens, minimum sizes, 70ch measure. |

Full reviewer reports are summarized here; the screenshots were in /tmp (not kept).

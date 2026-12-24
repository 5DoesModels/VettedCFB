# Vetted CFB: launch readiness (custom domain, analytics, SEO, licensing). Prepared Dec. 23, 2026

Nothing here is switched on. The site stays noindex until JC says go public.

## 1. Custom domain (JC's steps, about 15 minutes)
1. Buy the domain, ideally through Cloudflare Registrar, so its DNS is already on Cloudflare.
2. In Cloudflare, go to Workers & Pages → `vettedcfb` → Settings → Domains & Routes → Add → Custom domain. Enter the domain (and `www` if wanted). Cloudflare creates the DNS record and certificate.
3. Tell Claude the domain. Claude will then:
   - set `BASE` for `seo_pages.py`;
   - update `og:url` and `og:image` in `site/index.html`;
   - add a redirect from workers.dev to the new domain, so links don't split between two addresses.

## 2. Cloudflare Web Analytics (free, no cookies, no consent banner needed)
- **With a custom domain on Cloudflare:** Analytics & Logs → Web Analytics → Add a site → choose the domain → enable automatic setup. No code change.
- **Staying on workers.dev:** add the site in Web Analytics and copy its token. Claude then adds one script tag (Cloudflare's beacon) to `index.html` and to the generated summary pages.
- Because the site uses `#` addresses, page views count page loads, not every in-app page. If per-page counts matter, a few lines can report route changes. That's optional.

## 3. SEO
**Prepared (hidden):**
- `engine/bootstrap/seo_pages.py` runs in every build. It writes a real, crawlable page for each graded coach (346) and program (126) at `/coach/<name>/` and `/program/<name>/`, plus `sitemap.xml`.
  - Each page has a title, a description, a canonical address, share-preview tags, the official grade and likely range, plain facts and a link into the full report card.
  - All are noindex until `PUBLIC=1`.
- Already in place: a page title per route, share-preview tags and image, and accessible headings.

**Go-public switch (only when JC says so):**
1. `site/_headers`: remove `X-Robots-Tag: noindex, nofollow`.
2. `site/index.html`: remove `<meta name="robots" content="noindex,nofollow">`.
3. `site/robots.txt`: `Allow: /` plus `Sitemap: https://<domain>/sitemap.xml`.
4. Build with `PUBLIC=1 BASE=https://<domain>`.
5. Submit the sitemap in Google Search Console and Bing Webmaster Tools (both free; verify with a DNS record in Cloudflare).

**Known limit:** the app's own pages use `#` addresses, so search engines index the summary pages, not the app views. Moving the whole app to real paths is possible (the Worker can serve the app for any path) but it's a larger change. The summary pages cover the main search cases: coach names and program names.

## 4. Data licensing and redistribution (re-checked Dec. 23–24, 2026). I am not a lawyer; this is a working summary, not legal advice.
| Source | What we use | What its terms say | Status after the private-data change |
|---|---|---|---|
| CollegeFootballData.com (terms effective Aug. 12, 2026) | Recruits, rosters, stats, results, SRS | Commercial use and publishing derived analyses, models and rankings are allowed. Not allowed: API data "as a standalone dataset or bulk download", or a "public database mirror, proxy, substitute API" (section 5). "Reasonable portions" may be displayed inside a larger product (section 4). Section 8: you are responsible for any third-party rights your application needs. Attribution is appreciated, not required. | **Resolved by the private-data change.** No public file holds player rows; the Worker returns one view at a time (max 200 rows), rate-limited. |
| 247Sports Composite ratings (stars, composite rating) | Shown per player; used inside the expectation model | 247Sports' terms: you may not "distribute, modify, republish, or publicly display any of the Content" without CBSi's prior written permission, and Content includes statistics and data. Vetted gets the ratings through CFBD, whose terms grant no rights to them. | **Open: JC's decision.** Bulk exposure is gone, but each page still displays individual ratings. Safest: ask CBSi/247Sports for written permission before wider promotion (free to ask). Fallback: show stars only, hide composite decimals. 247Sports stops using the Composite for team rankings from the 2027 class. |
| nflverse draft picks and NFL career figures | Draft round and pick; NFL career values | nflverse loads draft picks "courtesy of PFR" (Pro Football Reference). Sports Reference allows reusing facts, but bars using its content to build a "database … that competes with or constitutes a material substitute". | **Resolved.** The 6,140 per-pick rows moved behind the Worker; only aggregates stay public. Keep the credit line. |
| Sports Reference (re-checked Dec. 24) | Facts only: draft results, seasons, starts, Pro Bowls, All-Pro teams; Approximate Value only as averages in one study | Data-use page: "facts cannot be copyrighted"; clause 5 bars using its content to create a database that "competes with or constitutes a material substitute", and bars using it for "training, fine-tuning, prompting, or instructing" AI models. Their terms bind users of their sites; Vetted gets the facts via nflverse. | **OK as built.** Per-player rows are private and page-sized. Rule going forward: never feed Pro Football Reference-derived data to an AI feature (an LLM-powered Ask Vetted would need a different data source). Hand verification uses individual pages only; no scraping. |
| Wikipedia / official school pages | Hand verification (saved URLs), award lists | Facts with citations | OK as used. |
| Google Fonts | Typefaces | Open licenses | OK. |
| Team and player names | Names only; no logos, mascots or photos | Factual, nominative use | OK; keep the standing rule. |

### Remaining exposure outside the live site
- **GitHub:** the repo is public, and its history holds every earlier public data file. New private files are encrypted, so pushing them is safe. History still needs one of: (a) make the repository private (free; recommended; Cloudflare builds keep working through its GitHub app), or (b) rewrite history (destructive; not recommended).
- **Bulk-extraction limits (Dec. 24):**
  - The data API answers only the site's own pages (a marker header).
  - 300 requests a minute per visitor.
  - A daily allowance of 3,000 units per visitor, kept free in the existing D1 database: whole-class and list views cost 5, single lookups cost 1.
  - A heavy day of browsing (about 100 class pages) uses about 500 units. Copying every class would take one visitor more than 5 days.
  - It fails open if D1 is down, so visitors never lose the site.
- **247Sports:** a permission request was drafted Dec. 24 for JC to send through 247Sports/CBS Sports' contact channel.
- **Old preview links:** `preview_urls: false` is set; it takes effect on the next deploy. After that, every old version link stops answering. Verify with two known old links after deploy.
- **Internet Archive:** not checked (the lookup needed an approval that timed out). robots.txt has disallowed crawling since launch, so captures are unlikely. JC can check at web.archive.org.

### Trademark (preliminary, free search only)
- No registered or pending US mark for "Vetted" covering sports data, analytics or media turned up.
- Nearby marks:
  - TOUR VETTED: golf, classes 41 and 44, application filed Nov. 2025, live.
  - V VETTED: veterinary services, registered.
  - VETTED: pet health software, abandoned.
  - VP VETTED PLACEMENTS: staffing and recruiting, registered.
- No unregistered football or sports-media use of the name appeared in web search.
- "Vetted" is an ordinary word, so a registration would likely need the full name ("Vetted CFB") plus a distinctive logo.
- Before paying for a filing or a big launch, have a trademark attorney run a full clearance search. The USPTO's own search is free.

## 5. Launch readiness: not yet. What's left, in order
1. Deploy the private-data change. JC sets the `DATA_KEY` secret first.
2. Make the GitHub repository private.
3. Decide on 247Sports ratings: ask for permission, or show stars only.
4. After deploy, check Cloudflare for first-request CPU errors (free-plan limit of about 10 ms; large search tables can exceed it when an instance is cold). If errors appear, split those tables further (code only).
5. Domain, analytics, go-public switch (sections 1–3).
6. Privacy note (analytics is cookieless). The contact inbox stays behind its key. Decide on the private raw-data backup.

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

## 4. Data licensing and redistribution (resolve before wider promotion)
| Source | What we use | Terms (checked Dec. 23, 2026) | Status |
|---|---|---|---|
| CollegeFootballData.com (terms effective Aug. 12, 2026) | Recruits, rosters, stats, results, SRS | Commercial use allowed. Derived analyses, models and rankings may be published. API data may not be published as a standalone dataset or bulk download, or as a public database mirror. "Reasonable portions" of factual data may be shown inside a larger product. Attribution appreciated, not required. No rights to trademarks, logos, or player names and likenesses. | **Needs action (see below).** |
| 247Sports Composite ratings (via CFBD) | Star ratings and composite rating per recruit | 247Sports' proprietary product. CFBD's terms grant no extra rights to it. Showing ratings player by player inside the site is ordinary; a downloadable all-recruits file is the risk. 247Sports stops using the Composite for its team rankings from the 2027 class (it will still publish it), so future classes may need a rating-source decision. | Needs action. Watch 2027. |
| nflverse draft picks | Draft year, round, pick, college | Public open data; draft results are facts. Keep the credit line. | OK |
| Sports Reference / Wikipedia | Hand verification with saved URLs; award lists | Facts with citations. No scraping or bulk copying (Sports Reference terms). | OK as used |
| Google Fonts | Typefaces | Open licenses | OK |
| Team and player names | Names only; no logos, mascots or photos (standing rule) | Factual, nominative use | OK. Keep the rule. |

**Required fix before promotion: stop shipping bulk-copy files.** Two site files can be downloaded whole and work as a copy of API data:
- `search.json` (4 MB): every signee since 2002, with school, stars, home state and draft result. It feeds site search and class pages.
- `players.json` (1.7 MB): individual 247Sports Composite ratings and hometowns.

The recommended fix (code only, no grade change):
1. Split both files into small per-school or per-letter pieces, loaded on demand. Page features stay identical, but no single download is the dataset.
2. Drop fields the pages don't need: exact composite decimals where stars suffice, and hometown city where state suffices.
3. Add a footer line: "Data provided by CollegeFootballData.com; recruiting ratings: 247Sports Composite; draft data: nflverse."

**Also before promotion:**
- A trademark search for "Vetted" / "Vetted CFB".
- A short privacy note (analytics is cookieless).
- The contact inbox stays behind its secret key.
- The raw-data backup decision (private) is still open.

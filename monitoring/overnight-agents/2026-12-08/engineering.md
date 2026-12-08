# Engineering · 8 December 2026 (02:47 run, resumed ~05:03 UTC)

One group PR (this one). Nothing merged or published.

## 3. Technical SEO — changed (staged in this PR, not merged)

Backlog item `company-research orphans|hub/issuer mapping` (HIGH, from the 8 Dec 00:15 discovery crawl): 13 recent company-research articles had zero inbound links from indexable pages, because their issuers have no `/stocks/<ticker>/` profile and they fall off the Wealth hub's 7-item feed.

Fix: `/stocks/` (indexable, in sitemap) gains a "More company research" section listing every published, non-automated `company-research` article that no stock, listed-watchlist or private-company profile already lists, newest first. CEO profiles are excluded (they are listed on `/stocks/profile/`). The list is derived at build time, so future research on unprofiled issuers is linked automatically and articles drop off the list once their issuer gets a profile. No index directives, canonicals, redirects or sitemap entries changed.

- Files: `compound/site/build.py`, `compound/site/templates/stocks_hub.html`, `compound/site/static/stocks-research.css` (cache-bust v2→v3 in `stocks_hub.html` and `earnings_company.html`), new `tests/test_stocks_unprofiled_research.py`.
- Evidence: local full build of the proposed code (cover images replaced by placeholders, as CI fetches them) lists all 13 orphans from discovery.md, plus a few other unprofiled pieces (e.g. Samsara, SAIC, Lands' End, Mattel, Nokia).
- Tests: full `pytest` on the proposed tree: 504 passed (two existing CSS cache-bust assertions in `tests/test_stock_research_layout.py` updated to v=3).
- Risk: low (additive internal links on one hub page). Rollback: revert the PR.

## 4. UX & Conversion — changed (same PR)

The new list is plain links with visible dates, one column under 760px, two on desktop, link rows ≥44px tall (measured 50.8px mobile / 51.2px desktop with Playwright, iPhone 13 and 1280px), no horizontal overflow, and a "More research" jump link in the page's section nav. No tracking or persuasive copy added.

## 5. Revenue Optimisation — blocked (`BLOCKED_DATA_ACCESS`)

Weekly check (last 28 Nov, due 5 Dec): on 8 Dec the connector list still has no GA4, AdSense or Supermetrics connector (only Google Calendar and Drive, both not connected). `content/site.yml` `adsense.enabled` is `true` again on the production branch (commit 3c35cbd, 8 Dec, "Restore Compound.ie advertising"); this PR does not touch ad loading. Next check due 15 Dec. No ad, consent or privacy changes.

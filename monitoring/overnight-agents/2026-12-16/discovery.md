# Discovery · 16 December 2026 (00:15 run)

Production branch confirmed via GitHub API: `claude/clever-babbage-uibieq` at fffac00 (GitHub Pages workflow `site`). Runbook incl. 14 Nov efficiency gates followed; deduplicated against 8 and 15 Dec records. No GSC/GA4 calls (Search Console Growth removed from roster).

## 1. Technical SEO — review-only (no defects needing a change)
Crawled all 3,511 `<loc>` in https://compound.ie/sitemap.xml (raw HTML, 16 Dec ~00:25 UTC).
- 3,511/3,511 returned 200; 0 canonical mismatches, 0 `noindex`, 0 missing titles/descriptions, exactly one `<h1>` each.
- Duplicate meta descriptions: **0** (the 578 duplicates reported 15 Dec are fixed live; that PR is merged).
- Duplicate titles: 3 groups, 15 pages, all Research Ireland award pages (11x "Research Ireland Fellowship 2025", 2x Fullbright, 2x SFI Centre for Research Training). Genuinely different awards with the same programme name; low priority, not changed.
- Orphans (no inbound links in sitemap pages): /stocks/kvue/, /stocks/aes/, /stocks/tech/ (registry members with `active: false`, deliberately excluded from the /stocks/ directory), /solar/for-installers/, /health/looksmaxxing-science-male-attractiveness/. The three stock pages are by design; the other two are carried over for engineering.
- Non-sitemap link targets are only /search/, /feed.xml and /tag/* (expected).

## 2. Content Gap — review-only
No new page proposed. Backlog unchanged from 15 Dec: Bill 105 enactment-watch, credit-card-costs-ireland (still no canonical page), /tag/* space-in-slug (LOW), 5 orphans above. Funding article ideas live with the funding thread, not duplicated. No search volumes claimed.

See [content.md](content.md).

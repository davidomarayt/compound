# Discovery · 17 December 2026 (00:15 run)

Production branch confirmed via GitHub API (default branch): `claude/clever-babbage-uibieq` at cb2d949 (GitHub Pages workflow `site` deploys on push to it). Runbook incl. 14 Nov efficiency gates followed; deduplicated against 8, 15 and 16 Dec records and open PRs. No GSC/GA4 calls (Search Console Growth removed from roster).

## 1. Technical SEO — measurable change (staged in group PR)
Full crawl of all 3,533 `<loc>` in https://compound.ie/sitemap.xml (raw HTML, no redirects followed, 17 Dec ~00:20 UTC; +22 since 16 Dec).
- 3,533/3,533 returned 200; 0 canonical mismatches, 0 pages with ≠1 canonical tag, 0 `noindex`, 0 missing titles/descriptions, exactly one `<h1>` each, every page has JSON-LD and all JSON-LD blocks parse.
- Duplicate meta descriptions: 0. Duplicate titles: same 3 groups / 15 Research Ireland award pages as 15–16 Dec (low priority, unchanged).
- Orphans: unchanged (/stocks/kvue/, /stocks/aes/, /stocks/tech/ by design; /solar/for-installers/, /health/looksmaxxing-science-male-attractiveness/ carried for engineering).
- Internal links to non-sitemap URLs: /tag/* (1,515; 80-URL sample all 200, indexable-by-design), /search/, /feed.xml, /finance/index.json, two /static/ files, and **one defect**: /life/why-time-off-doesnt-feel-like-a-break/ links to https://compound.ie/happiness/when-did-you-last-do-something-for-fun/, a legacy alias that serves `noindex,follow` with canonical /life/when-did-you-last-do-something-for-fun/ (checked 17 Dec). Fix: link now points to the canonical; regression test `tests/test_legacy_life_links.py` (fails on the old file, passes on the fix).
- Not changed (review-only): `social.url` front matter in two /happiness/ source files still names /happiness/ URLs; that is social-publisher config, outside this role.
- /tag/ space-in-slug (LOW) is already open as PR #388; not duplicated.

## 2. Content Gap — review-only (backlog updated)
No new page proposed. Backlog (fingerprint · source · last checked · disposition):
- credit-card-costs-ireland · Revenue stamp duty on financial cards page + bank fee schedules · 17 Dec · still no canonical page. Google autocomplete checked 17 Dec for "credit card stamp duty ireland" and "credit card interest rates ireland": returns related suggestions (e.g. "bank of ireland credit card stamp duty", "average credit card interest rate ireland"), so demand signal exists. Nearest existing page /wealth/revolut-lithuania-credit-card-pricing/ is a single-provider piece, not this intent. Priority MEDIUM; writer must verify the duty amount and charge date on Revenue directly (not verified tonight). No search volumes claimed.
- Bill 105 (Social Welfare Bill 2026) enactment watch · api.oireachtas.ie · 17 Dec · still Second Stage (9 Dec); update /wealth/state-pension-ireland/ only on enactment.
- ECB 17 Dec 2026 Governing Council decision · ECB calendar · 17 Dec · meeting is today, after this run; news writers own the story; freshness re-check next run.
- November 2026 final CPI/HICP · CSO 10 Dec release · handled as an update to the existing canonical /news/irish-inflation-november-2026/ (see content.md), not a new page.

Group PR: #609. See [content.md](content.md).

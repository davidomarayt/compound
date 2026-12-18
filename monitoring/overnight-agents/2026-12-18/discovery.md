# Discovery · 18 December 2026 (00:15 run)

Production branch confirmed via GitHub API (default branch): `claude/clever-babbage-uibieq` at a852938 (GitHub Pages workflow `site` deploys on push to it). Followed the runbook including the 14 Nov efficiency gates. Deduplicated against the 15–17 Dec records, the 17 Dec news-scanner and Irish-finance ledgers, and open/recent PRs (#623–#647). No GSC/GA4 calls were made, because Search Console Growth is removed from the roster.

## 1. Technical SEO: measurable change (staged in group PR)
Full crawl of all 3,549 `<loc>` entries in https://compound.ie/sitemap.xml (raw HTML, redirects not followed, 18 Dec ~00:20 UTC; 16 more than 17 Dec).
- 3,549 of 3,549 returned 200. Canonical mismatches: 0. No page had more than one canonical tag. `noindex`: 0. Missing titles or descriptions: 0. Every page has exactly one `<h1>` and has JSON-LD, and all JSON-LD blocks parse.
- Duplicate meta descriptions: 0. Duplicate titles: the same 3 groups covering 15 Research Ireland award pages as 15–17 Dec (LOW priority, unchanged). One of them shows a source spelling, "Fullbright"; this is a funding-data title and is left to that thread.
- Orphans: unchanged (/stocks/kvue/, /stocks/aes/, /stocks/tech/ by design; /solar/for-installers/ and /health/looksmaxxing-science-male-attractiveness/ carried).
- Internal links to non-sitemap URLs: only /search/, /feed.xml, /finance/index.json, two /static/ files and /tag/* (1,546). A 60-URL random tag sample all returned 200. The space-in-slug tag links remain in open PR #388 and are not duplicated here.
- **Defect: duplicate canonical intent.** Two automated desks published the same story about 8 minutes apart on 17 Dec. The news scanner published /news/ecb-raises-interest-rates-december-2026/ (PR #629); the Irish money desk published /news/ecb-raises-rates-december-2026-tracker-mortgages/ (PR #631). Both were live, indexable, self-canonical and in the sitemap, with near-identical SEO titles ("ECB Rate Hike December 2026: Tracker Mortgage …"), and they linked to each other.
  - Fix: retire the news-scanner copy using the existing `publication_status: merged` / `merged_into` mechanism (precedent: 14 Dec cleanup of two same-day pairs). This makes its URL a noindex + canonical redirect and removes it from the sitemap and listings.
  - Survivor chosen: the tracker-mortgages URL. It has 19 vs 11 inbound internal links, it carries the dedicated ECB TradingView chart added in #637, and its URL is the one the Irish-finance live verifier tracks.
  - Unique verified material from the retired article was folded into the survivor (see content.md). Regression assertion added to `tests/test_merged_articles.py`; it fails without the content change and passes with it.
  - Process note (review-only, not changed): the news-scanner and Irish-money desks' shared-cap/dedupe check missed this pair. Recommend the owning workflows check each other's same-day ledgers by topic, not only by URL.

## 2. Content Gap: review-only (backlog updated)
No new page proposed. Backlog (fingerprint · source · last checked · priority · disposition):
- **NEW: tracker-mortgages-ireland-explained** (evergreen: how a tracker works, ECB main refinancing rate plus margin, when lenders apply changes, worked repayment formula).
  - Sources: ECB key rates table; ECB 17 Dec decision; Central Bank retail rates. Last checked 18 Dec.
  - Gap: no canonical guide exists; three 2026 ECB news articles each re-explain trackers. Google autocomplete checked 18 Dec for "tracker mortgage ireland" (suggests "tracker mortgage rates ireland", "tracker mortgage calculator ireland", "tracker mortgage relief ireland") and "tracker mortgage ecb rate" (suggests "ecb tracker mortgage rate today"). That is a demand signal; no volumes are claimed.
  - Priority MEDIUM-HIGH. Owner: evergreen writer. Do not write it as another news article. Existing calculators (/mortgage-calculator/, /mortgage-switch-calculator/) should be linked rather than duplicated.
- **credit-card-costs-ireland** · Revenue financial-cards stamp duty · 18 Dec · MEDIUM. Partly touched by /wealth/revolut-credit-cards-ireland-uk-launch/ (17 Dec, mentions a €30 duty in a worked example). There is still no general canonical page. Two guessed Revenue URLs for the financial-cards page returned 404 tonight, so the writer must locate the current Revenue page and verify the amount and charge date there.
- **Bill 105 (Social Welfare Bill 2026)** · api.oireachtas.ie · 18 Dec. Completed its Seanad Fifth Stage on 16 Dec; no Act recorded yet. Guide wording updated (content.md). Watch for signature, then state the rates as law.
- **ECB 17 Dec decision** · closed: covered by the news desks; the duplicate is resolved above.

Group PR: [#648](https://github.com/davidomarayt/compound/pull/648).

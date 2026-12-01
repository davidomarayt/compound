# Discovery · 1 December 2026

Production branch confirmed: `claude/clever-babbage-uibieq` (GitHub Pages workflow `site`), base c149609e5e3b04e5b038fc27442aa9414d6a43bf. Read the runbook incl. 14 Nov efficiency gates, AGENTS.md, 17–30 Nov records, topic index and the 22 open PRs. Roster per routine: Technical SEO, Content Gap, Internal Linking, Content Freshness. No GSC/GA4 calls. One group PR (link in the PR body and the QA record), shared with content.md.

## 1. Technical SEO — review-only

Crawled every URL in https://compound.ie/sitemap.xml (1,725 `<loc>`, fetched 1 Dec ~00:20 Dublin; 20 more than 29 Nov) from raw served HTML.

- 1,725/1,725 HTTP 200; 0 redirects; 0 canonical mismatches; 0 `noindex` in sitemap.
- 0 missing or duplicate titles; 0 missing or duplicate meta descriptions (the 27 Nov default-description items for the service and map pages are now resolved).
- Every page has exactly one `<h1>`, at least one JSON-LD block, and every block parses.
- Every root-relative internal link on those pages resolves: all targets are in the sitemap except one, which returned 200 at its own URL. No 404s (the 27 Nov /stocks/mat/ item was closed by #319).
- https://compound.ie/news-sitemap.xml: 8 entries dated 28–30 Nov, all present in the main sitemap. robots.txt unchanged (allows all but /preview/, lists both sitemaps). /llms.txt 200.

No defect found, so nothing staged.

## 2. Content Gap — review-only, backlog updated

Deduplicated against 17–30 Nov records, publisher ledgers and open PRs. No new page proposed. Backlog (fingerprint | source | checked | owner | priority | disposition):

- `/wealth/state-pension-ireland/ + /news/state-pension-increase-budget-2027-ireland/|2027-rates` | Social Welfare Bill 2026 (Bill 105) | 1 Dec | Content Freshness | HIGH | STAGED tonight (see content.md). Improves the existing canonical guide instead of a new "2027 rates" page.
- `Bill 105|enactment-watch` | Oireachtas API | 1 Dec (Committee Stage, amended 25 Nov) | Content Freshness | MEDIUM | NEW, open. When the Bill is signed, change "proposed" to confirmed in the guide.
- `credit-card-costs-ireland|APR, minimum repayments, annual stamp duty` | needs CCPC + Revenue sources | 1 Dec | evergreen publisher | MEDIUM | NEW, open. No existing page covers credit card costs; seasonal after the CCPC Christmas borrowing research. Not auto-published.
- `/news/christmas-spending-ireland-2026/|borrowing-tool-links` | article + tools | 1 Dec | Internal Linking | MEDIUM | STAGED tonight.
- Closed: default meta descriptions (crawl shows none duplicated); duplicate H1 (#305); /stocks/mat/ (#319).
- Carried, unchanged: #254 shares CGT, #168 rent credit, #175 MyFutureFund matching, #274 fuel, #353 PIA switching (owned by PIA publisher). No query volumes, rankings or traffic claimed.

See [content.md](content.md).

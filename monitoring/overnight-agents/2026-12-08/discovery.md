# Discovery · 8 December 2026 (00:15 run)

Production branch confirmed via GitHub API: `claude/clever-babbage-uibieq` at a40f7bd (GitHub Pages workflow `site`). Runbook incl. 14 Nov efficiency gates followed. Deduplicated against the 1 Dec records, the 6 Dec records in open PR #443, recent publisher PRs (#444–#461) and open PRs (#428, #443, #445, #446, #453). No GSC/GA4 calls. One group PR shared with content.md.

## 1. Technical SEO — review-only

Crawled every URL in https://compound.ie/sitemap.xml (1,969 `<loc>`, raw served HTML, 8 Dec ~00:15 UTC; +108 since 7 Dec, mostly CEO profiles from #454–#460).

- 1,969/1,969 returned 200. 0 redirects, 0 canonical mismatches, 0 `noindex` in the sitemap, 0 missing or duplicate titles or meta descriptions, exactly one `<h1>` per page, all JSON-LD parses.
- 1,284 internal link targets outside the sitemap checked: one transient 503 (`/tag/data-platform/`, 200 on recheck), 76 tag hrefs with raw spaces (carried LOW item; resolve 200, noindex).
- New finding: 13 recent company-research articles have zero inbound links from any indexable page (sitemap-only discovery). No `/stocks/<ticker>/` page exists for any of them (all 404), so stock-page linking can't reach them, and they are not on `/wealth/earnings/`: cheniere-sabine-pass-expansion-cash-flow-per-share, embecta-debt-paydown-earnings-guidance, dycom-receivables-cash-conversion, dicks-foot-locker-breakeven, abercrombie-hollister-comparable-sales-inventory, li-auto-pricing-mix-deliveries-cash-flow, bath-body-works-buyback-store-sales, rlx-acquisition-revenue-margin-cash, frontline-tanker-rates-dividends-fleet, moog-record-results-control-weakness, bj-membership-margin-capex, shopify-merchant-sales-cash-flow, molina-healthcare-earnings-medicaid-margins (all under /wealth/). Most are also `UNMAPPED` in monitoring/earnings-review.md. Structural (hub listing / issuer mapping), so handed to the 02:47 engineering role, not forced as manual links. Also orphaned: /health/looksmaxxing-science-male-attractiveness/, /solar/for-installers/, /stocks/aes/, /stocks/kvue/, /stocks/tech/.

No defect staged.

## 2. Content Gap — review-only, backlog updated

No new page proposed. Backlog (fingerprint | source | checked | owner | priority | disposition):

- `Bill 105|enactment-watch` | api.oireachtas.ie | 8 Dec (still Dáil Committee Stage, 11 Nov; API updated 16 Nov) | Content Freshness | MEDIUM | open.
- `company-research orphans|hub/issuer mapping` | crawl | 8 Dec | engineering | HIGH | NEW, open (see above).
- `/wealth/taxsaver-commuter-ticket-ireland/|inbound links` | crawl | 8 Dec | Internal Linking | MEDIUM | STAGED tonight.
- `/wealth/medical-expenses-tax-relief-ireland/|inbound links` | — | — | Internal Linking | HIGH | staged in open #443; not repeated.
- `credit-card-costs-ireland|APR, minimum repayments, annual stamp duty` | CCPC + Revenue | 8 Dec (still no canonical page) | evergreen publisher | MEDIUM | open, carried.
- `/tag/*|space-in-slug` | crawl | 8 Dec | engineering | LOW | open, carried.
- Carried, unchanged: #254 shares CGT, #168 rent credit, #175 MyFutureFund matching, #274 fuel, #353 PIA switching. No query volumes, rankings or traffic claimed.

See [content.md](content.md).

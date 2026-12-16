# Discovery · 6 December 2026 (run late)

The scheduled 00:15 run on 6 Dec was cut off at start by an API error; it resumed and ran on 7 Dec ~14:05 UTC. Production branch confirmed: `claude/clever-babbage-uibieq` (GitHub Pages workflow `site`), base 1c659377. Runbook incl. 14 Nov efficiency gates followed. Deduplicated against the 1 Dec records (no overnight folders exist for 2–5 Dec), recent publisher PRs (#412–#436) and open PRs. No GSC/GA4 calls. One group PR shared with content.md.

## 1. Technical SEO — review-only

Crawled every URL in https://compound.ie/sitemap.xml (1,861 `<loc>`, raw served HTML, 7 Dec ~14:10 UTC; +136 since 1 Dec).

- 1,860/1,861 returned 200 on the first pass. The one exception, `/wheres-my-money/spending/votes/vote-30-agriculture-food-and-the-marine-2026/subhead-b-1/`, returned 503 once and 200 on recheck (transient GitHub Pages error, not a defect).
- 0 redirects, 0 canonical mismatches, 0 `noindex` in the sitemap, 0 missing or duplicate titles or meta descriptions, exactly one `<h1>` per page, all JSON-LD parses.
- Internal link targets: 1,234 targets outside the sitemap were checked; all resolve to 200. 78 are tag links whose href contains a raw space (e.g. `/tag/asset allocation/`). Browsers encode these and the %20 URL returns 200; tag pages are `noindex,follow`. Low-priority hygiene item, not staged (needs a tag-slug decision, not a content edit).

No defect staged.

## 2. Content Gap — review-only, backlog updated

No new page proposed. Backlog (fingerprint | source | checked | owner | priority | disposition):

- `Bill 105|enactment-watch` | oireachtas.ie bill page + api.oireachtas.ie | 7 Dec (still Dáil Committee Stage, not enacted) | Content Freshness | MEDIUM | open. Keep "proposed" on /wealth/state-pension-ireland/.
- `credit-card-costs-ireland|APR, minimum repayments, annual stamp duty` | CCPC + Revenue | 7 Dec (still no canonical page; only the Revolut Lithuania pricing article) | evergreen publisher | MEDIUM | open, carried.
- `/wealth/medical-expenses-tax-relief-ireland/|inbound links` | #429 | 7 Dec | Internal Linking | HIGH | STAGED tonight.
- `/wealth/taxsaver-commuter-ticket-ireland/|inbound links` | #429 | 7 Dec | Internal Linking | MEDIUM | NEW, open. Zero inbound links; no canonical guide mentions TaxSaver or commuter tickets in context, so no link forced tonight.
- `/tag/*|space-in-slug` | crawl | 7 Dec | engineering | LOW | NEW, open.
- Carried, unchanged: #254 shares CGT, #168 rent credit, #175 MyFutureFund matching, #274 fuel, #353 PIA switching. No query volumes, rankings or traffic claimed.

See [content.md](content.md).

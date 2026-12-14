# Discovery · 2 December 2026

Production branch confirmed: `claude/clever-babbage-uibieq` (GitHub Pages workflow `site`), base 14f712cc73f897a5b9f0b04d2ac9cc938abc273b. Read the runbook incl. 14 Nov efficiency gates, AGENTS.md, 17 Nov–1 Dec records and the 1 Dec QA record. Roster per routine: Technical SEO, Content Gap, Internal Linking, Content Freshness. No GSC/GA4 calls. One group PR: [#388](https://github.com/davidomarayt/compound/pull/388), shared with content.md. Run started after an API interruption at ~00:16; resumed ~01:03 Dublin.

## 1. Technical SEO — measurable change staged

Crawled every URL in https://compound.ie/sitemap.xml (1,741 `<loc>`, fetched 2 Dec ~01:05 Dublin; 16 more than 1 Dec) from raw served HTML.

- 1,741/1,741 HTTP 200; 0 redirects; 0 canonical mismatches; 0 `noindex`; 0 missing or duplicate titles or meta descriptions; one `<h1>` each; JSON-LD present and parsing on every page.
- New this run: previous crawls excluded `/tag/`. Tonight all 1,006 root-relative link targets outside the sitemap were checked, tags included. 952 return 200 (`/search/`, one CSV, 950 tag pages). **54 tag hrefs contain raw spaces or capitals**, e.g. `href="/tag/house deposit/"`, `/tag/Budget 2027/`. Cause: `article.html` writes the raw front-matter tag into the URL. 57 distinct tags in content are not URL-safe. Effect: invalid href characters, and split duplicate tag pages (live `/tag/house%20deposit/` lists 2 stories, `/tag/house-deposit/` lists 3; `/tag/Ireland/` vs `/tag/ireland/`). Tag pages are `noindex,follow` and excluded from the sitemap, so this is link hygiene/crawl waste, not an indexing emergency.
- Fix (staged): `tag_slug()` in `compound/site/build.py` (lower-case, whitespace → hyphen), used for article tag hrefs and to group tag pages so variants merge. Old raw-tag paths (e.g. `/tag/house deposit/`) are kept as `noindex` redirect stubs to the normalised page so no published URL 404s. Display text, article tags, related-story logic, sitemap and ads are unchanged (tag pages stay `ads_allowed=False` as before).
- Test: `tests/test_tag_urls.py` (slug cases; built site has no spaced tag hrefs; variants share one page; legacy stub redirects with noindex).
- robots.txt unchanged (allows all but /preview/, lists both sitemaps).

## 2. Content Gap — review-only, backlog updated

Deduplicated against 17 Nov–1 Dec records, publisher ledgers and open PRs. No new page proposed. Backlog (fingerprint | source | checked | owner | priority | disposition):

- `Bill 105|enactment-watch` (State Pension 2027 rates "proposed") | [Oireachtas API](https://api.oireachtas.ie/v1/legislation?bill_year=2026&bill_no=105) | 2 Dec: Current, Committee Stage, no Act | Content Freshness | MEDIUM | OPEN, unchanged.
- `Bill 98|Finance Act signing-watch` (redundancy/SFT/PIA articles say "still has to pass the Seanad") | [Oireachtas API](https://api.oireachtas.ie/v1/legislation?bill_year=2026&bill_no=98) | 2 Dec: Dáil Fifth Stage 25 Nov, no Seanad stage recorded | Content Freshness / PIA publisher | MEDIUM | OPEN, wording still correct.
- `/wealth/state-pension-ireland/|deferral-age-referenced-rates` | Bill 105 schedules | 1 Dec | Content Freshness | LOW | OPEN, carried.
- `credit-card-costs-ireland|APR, minimum repayments, stamp duty` | needs CCPC + Revenue | 1 Dec | evergreen publisher | MEDIUM | OPEN, carried. Not auto-published.
- `/tag/*|url-safe-slugs` | sitemap + link crawl | 2 Dec | Technical SEO | MEDIUM | STAGED tonight.
- `/news/irish-household-deposits-october-2026/|inbound-links` | article + guides | 2 Dec | Internal Linking | MEDIUM | STAGED tonight.
- Closed since 1 Dec (merged): #254 shares CGT, #168 rent credit, #175 MyFutureFund, #274 fuel. #353 PIA switching remains with the PIA publisher. No query volumes, rankings or traffic claimed.

See [content.md](content.md).

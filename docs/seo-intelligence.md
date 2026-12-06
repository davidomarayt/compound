# Compound SEO Intelligence

Owner-approved 6 December 2026. A private, manual-export workflow is the initial data source; a live Search Console or paid keyword-tool connection is **not required**.

## Private weekly data intake

From the same Compound.ie Search Console property, choose Web search, Last 3 months, with no country/device/page/query filter unless explicitly studying a subset. Export the seven files (Chart.csv, Pages.csv, Queries.csv, Countries.csv, Devices.csv, Search appearance.csv, Filters.csv). Retain the original date-stamped exports and private analysis off-repository. Do not send search queries, account data, raw files or derived performance values to public GitHub or the generated site. Never add private analytics to the site's build.

Run from repository root with Python 3 (standard library only):

    python scripts/seo_intelligence.py /path/to/private/export --inventory data/content-inventory.json --output-dir /path/to/private/output

Use a distinct output directory outside this repository for each reporting end date. The script outputs a JSON baseline, page-priority CSV, all base page rows, excluded URL variants, query register and cluster CSV. The local private workbook/report can use the same methods. The tool does not alter website content, publish data, request indexing or make API calls. Do not claim a fresh analysis if an updated export is unavailable.

## Method and interpretation

1. Use Chart.csv for property clicks/impressions and calculate CTR = clicks / impressions. Check date coverage; compare the latest complete 28 exported days with the preceding 28 only when the file contains at least 56 consecutive days. Preserve date/filter scope. Country/device and page/query data are independent tables. Query data may be truncated and privacy-filtered; page totals may differ from property totals.
2. Keep URL fragment/query variants separately; do not aggregate into base URL impressions or pretend these are verified canonicals. Check current live page status, redirect/canonical and inventory before changing anything.
3. Rank base pages with at least 100 impressions using a positive scenario gap = max(0, impressions × scenario CTR − clicks). Planning assumptions by average position: 1–3 = 2.5%, >3–10 = 1.5%, >10–20 = 0.75%, >20 = no CTR score. These are transparent prioritisation assumptions, not benchmarks, forecasts, or guaranteed additional clicks. Longer-term high-impression lower-ranked pages need separate ranking/intent research.
4. Classify exported queries with explicit, ordered editorial routing patterns. Verify a suggested target against current content inventory or base URL export. A proposed target is not an observed ranking URL: separate page and query tables cannot identify associations. Unmatched/ambiguous queries are manual review, not automatic new pages. Candidate new tools require a full existing-tool/intent audit.
5. Turn evidence into useful work: investigate page-filtered query intent; verify content and calculator outputs; improve useful titles, descriptions, direct answers and internal links; refresh only when substantive and factually verified. Keep original publication dates/canonicals. Compare like-for-like data after changes, accounting for reporting lag, position, seasonality and demand; do not attribute growth causally to an edit without evidence.
6. For sport topics where baseline data predates launch, use current event research and genuine search intent until new exports include them. Separate original research and recurring event updates from duplication.
7. For keyword volume, difficulty, competitor gaps, backlinks, AI citations, conversions and actual indexed state, obtain appropriate evidence or label unavailable. Site impressions are not total market search volume. Crawl eligibility is not proof of Google indexing.

## Publishing integration

Read the public-safe editorial worklist at docs/seo-editorial-priorities.md before selecting new articles. It contains possible useful reader-focused tasks only, not private analytics. Use the private current opportunity register if accessible in the authorised run, but keep data private. This policy supplements (does not replace) AGENTS.md, the normal content inventory, source and image review, site configuration, CI, and live verification. Use bounded commits against the latest head. No manual publication gate beyond the user's existing approved publishing workflow; do not bypass normal quality checks. Don't mechanically alter every priority page without inspecting its existing content.

## Weekly review

After a new export: reconcile dates and filters, regenerate the private report, compare matched pages and queries across equal reporting windows, review 50 page priorities, manually classify high-value unmatched queries, audit possible cannibalisation with page-filtered data, verify new candidate topics against inventory, and update the public-safe worklist only with non-sensitive editorial actions. Keep a private change log of date, URL, old/new title, actual content change, deployment and comparable results. New snapshots are required for new performance claims; a scheduled run cannot retrieve an unauthorised Google account. If there is no new export, ask the owner to supply one rather than fabricating a trend.

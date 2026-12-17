# Content · 17 December 2026 (00:15 run)

## 3. Internal Linking — measurable change (staged in group PR)
- /life/why-time-off-doesnt-feel-like-a-break/ → "guide to rediscovering hobbies" now links to canonical /life/when-did-you-last-do-something-for-fun/ (was the noindex /happiness/ alias). Target checked live 17 Dec: 200, self-canonical, in sitemap.
- No other link qualified: the two non-design orphans have no high-context source paragraph (checked the creatine guide for the looksmaxxing piece; no natural anchor), so none forced.

## 4. Content Freshness — measurable change (staged in group PR)
- /news/irish-inflation-november-2026/ said final HICP results were due on 10 December. CSO Consumer Price Index November 2026 (https://www.cso.ie/en/releasesandpublications/ep/p-cpi/consumerpriceindexnovember2026/, released 10 Dec 2026, checked 17 Dec): HICP +4.1% y/y (flash 4.0%), −0.3% m/m (flash −0.5%); CPI +4.2% y/y, −0.3% m/m. Added a dated "17 December 2026 update" note after the flash paragraph, kept the original flash text and table (history preserved), added the CSO release to sources, and set `research_checked` to 2026-12-17 (substantive verified review). The CSO release does not restate HICP energy/food/services aggregates (Table 20 is by ECOICOP division only), so the €200 energy example still uses flash figures and says so.
- Bill 105: api.oireachtas.ie checked 17 Dec, status Current, most recent stage Second Stage 2026-12-09, last updated 2026-12-10. Not enacted; "proposed" wording stays.
- ECB: key rates page checked 17 Dec, latest change effective 16 Sep 2026 (2.50 / 2.65 / 2.90). The December meeting is 17 Dec 2026 (ECB calendar); outcome not yet available. Re-check next run.

## Tests (on the PR commit)
- `pytest -q`: 553 passed (local, includes new `tests/test_legacy_life_links.py`; it fails against the previous article file).
- `compound build` locally stopped at the news-image prerequisite (`Published News article needs an image: motor-tax-disc-abolished-ireland`) because the CI image steps (Wikimedia/Pexels downloads, secret key) cannot run here. Unrelated to this diff; the full build is left to the CI `performance` job on the exact head. Rendered output not checked locally.

## Status
One group PR: #609 (https://github.com/davidomarayt/compound/pull/609), content fix + records. Not merged; QA is the 06:17 task. Nothing claimed live.

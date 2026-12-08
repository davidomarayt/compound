# Editorial QA · 8 December 2026

Production branch `claude/clever-babbage-uibieq` (GitHub Pages workflow `site`), head before merges `bf0ec51`. All four worker records exist. Automated QA only: this is not human editorial review.

## Worker records

- Discovery + content (~00:15): `discovery.md` and `content.md`, carried in [PR #462](https://github.com/davidomarayt/compound/pull/462).
- Research + engineering (~02:47, resumed ~05:03 UTC after a usage limit): `research.md` (`NO_DISTINCT_RESEARCH`; private companies `NO_MATERIAL_PROFILE_CHANGE`) and `engineering.md` (revenue `BLOCKED_DATA_ACCESS`), carried in [PR #465](https://github.com/davidomarayt/compound/pull/465).

## PR #462 · APPROVED · MERGED · DEPLOYED · VERIFIED LIVE

Head `f391c94c74b1104cf06a687b730c1d5605c0579b`, merged with that expected SHA as `75e0cc8`.

- **Change.** One sentence added to the Christmas late-night transport article linking to the TaxSaver break-even guide, plus monitoring records. No figures, dates or claims changed.
- **Source / target.** Link target `/wealth/taxsaver-commuter-ticket-ireland/` returned 200 live before merge. The sentence makes no new factual claim beyond "TaxSaver guide shows when an annual ticket beats pay-as-you-go".
- **Licences / duplication.** No images. Edit to an existing page; no new page.
- **Ads and consent.** Markdown-only; no template, ad or consent configuration touched.
- **CI.** `test` and `performance` success on the exact head SHA; mergeable state clean.
- **Rollback.** Revert `75e0cc8`.

## PR #465 · APPROVED · MERGED · DEPLOYED · VERIFIED LIVE

Head `8b6dcd70dfd8660aae0ad027a87daaf8842ebd1f`, merged with that expected SHA as `760a9f7` (mergeable state re-checked clean after #462 landed).

- **Change.** `/stocks/` gains a build-time "More company research" list of published, non-automated `company-research` articles that no stock, listed or private-company profile already lists (CEO profiles excluded). Additive internal links only; no canonical, robots, redirect or sitemap changes. CSS cache-bust v2→v3 with matching test updates.
- **Code safety.** Read the full diff: pure list derivation in `build.py` and Jinja template output via autoescaped fields; no new dependencies, scripts, network calls or tracking.
- **Tests.** New `tests/test_stocks_unprofiled_research.py` (deterministic fixture build: listed, newest-first, excludes profiled research, guides and CEO profiles; section omitted when empty). CI `test` and `performance` success on the exact head SHA.
- **Ads and consent.** No ad, consent or privacy file touched.
- **Rollback.** Revert `760a9f7`.

## Deploy

[`site` run 48001201066](https://github.com/davidomarayt/compound/actions/runs/48001201066) on `760a9f7`: build, deploy, verify-live, mobile-audit, verify-finance-discovery all success. (The earlier `site` run for `75e0cc8` was cancelled by the newer run, which includes both changes.)

## Live verification (compound.ie, cache-busted, after deploy)

- [Christmas late-night transport](https://compound.ie/news/christmas-late-night-transport-dublin-2026/): 200, self-canonical, links to `/wealth/taxsaver-commuter-ticket-ireland/`, AdSense loader present, consent hooks present, not noindex.
- [Stocks directory](https://compound.ie/stocks/): 200, self-canonical, `#sr-more-research` section present with 31 links, all 31 returned 200; all 13 orphans named in discovery.md are listed. AdSense loader and consent hooks present, not noindex. `/static/stocks-research.css?v=3` serves the new list styles.

## Held / skipped

- Nothing held tonight. Older open PRs (#414–#453 and earlier) belong to other routines and were not reviewed here.
- Carried follow-ups: Bill 105 enactment watch; re-check November HICP after the 10 Dec CPI release; credit-card-costs page gap; tag hrefs with raw spaces (LOW); other orphans (/health/looksmaxxing-science-male-attractiveness/, /solar/for-installers/, /stocks/aes/, /stocks/kvue/, /stocks/tech/).

Overnight totals: 2 PRs merged, 2 existing pages updated and verified live, 0 new articles.

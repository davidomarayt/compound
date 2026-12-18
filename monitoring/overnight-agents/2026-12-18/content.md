# Content · 18 December 2026 (00:15 run)

## 3. Internal Linking: measurable change (staged in group PR)
- Folding the retired ECB article into the survivor would have dropped four high-context links. They are now in /news/ecb-raises-rates-december-2026-tracker-mortgages/:
  - /regular-savings-calculator/ (savers example)
  - /news/irish-household-deposits-october-2026/ (anchor: "where Irish household deposits are sitting"; that page reports overnight deposits at 0.23%)
  - /news/ecb-rates-lagarde-departure-ireland-october-2026/ (leadership note)
  - /news/fed-raises-rates-december-2026/ (leadership note)
- All 11 internal targets in the survivor body were checked in the 18 Dec crawl: each returned 200, is self-canonical, is indexable and is in the sitemap.
- No body links anywhere in `content/` point to the retired URL. Related-article listings drop it automatically once it is `merged`.
- No other link qualified. The two non-design orphans still have no natural source paragraph.

## 4. Content Freshness: measurable change (staged in group PR)
- **ECB:** the key rates table (checked 18 Dec) shows a 25bp rise decided 17 Dec 2026, effective 23 Dec: deposit facility 2.75%, main refinancing 2.90%, marginal lending 3.15%.
  - Source: ECB press release https://www.ecb.europa.eu/press/pr/date/2026/html/ecb.mp261217~97b834c192.en.html (17 Dec), including "not pre-committing to a particular rate path".
  - Searched all content for statements of a *current* ECB rate outside the dated news articles. Only /news/ireland-inflation-september-2026-energy-prices/ mentions one, as a dated September description, so it is correct as history. No correction needed.
- **ECB survivor article:** every figure in /news/ecb-raises-rates-december-2026-tracker-mortgages/ was re-checked against primary sources, and the material folded in was verified the same way:
  - MRO path 2.15 → 2.40 (17 Jun) → 2.65 (16 Sep) → 2.90 (23 Dec): ECB key rates table.
  - Staff projections: ECB 17 Dec release.
  - New Irish mortgage agreements averaged 3.50% in October 2026, 22bp below the euro-area 3.72%: Central Bank retail interest rates, October 2026 release, checked 18 Dec.
  - Hernández de Cos to start 8 Feb 2027, immediately after Lagarde steps down: ECB press release 14 Dec 2026.
  - Every repayment figure in both tables was recomputed with the annuity formula and matches to the cent.
  - The article's original date (17 Dec) and photo are unchanged. A dated "Update, 18 December 2026" note records the consolidation. `research_checked` is set to 2026-12-18 for this substantive verified review.
- **State Pension guide (/wealth/state-pension-ireland/):** api.oireachtas.ie checked 18 Dec. Bill 105 completed its Seanad Fifth Stage on 16 Dec (Dáil Fifth Stage 2 Dec), and no Act is recorded.
  - The "Proposed rates" paragraph now says this and that the Bill is not law until signed.
  - The 1 December check sentence is kept as history. The €309.30 and €298 proposed rates are unchanged, and the guide's 4 Oct "rules checked" date was not bumped.
  - Whether the Seanad made recommendations could not be confirmed from the API (a Seanad Committee amendment list exists, but no "as passed" version). So the text does not claim the Bill is awaiting signature only.

## Tests (on the PR commit)
- `pytest -q`: 560 passed, 2 subtests passed (local).
- `tests/test_merged_articles.py::test_live_merges_point_at_published_articles` fails when the content change is removed and passes with it.
- Article bodies were rendered via `load_articles` and checked: 4 tables, folded sections present, and all internal links listed above.
- `compound build` locally stopped at the same unrelated prerequisite as 17 Dec (`Published News article needs an image: motor-tax-disc-abolished-ireland`). The CI image steps need secrets and network downloads unavailable here. The full build and rendered-page check are left to CI (`test`, `performance`) on the exact head and to the 06:17 QA. The rendered redirect stub of the retired URL was **not** checked locally; the mechanism is covered by `test_merged_article_redirects_and_leaves_listings`.
- Generated inventory files (`CONTENT_INVENTORY.md`, `data/content-inventory.json`, `EDITORIAL_TOPIC_INDEX.md`) were not hand-edited. The content-inventory workflow regenerates them after merge.

## Risk and rollback
- Risk: LOW–MEDIUM. One URL is retired to a noindex canonical redirect, using the established mechanism with 3 prior uses. Ads and consent are untouched: the survivor keeps the standard article template and `adsense.enabled` is unchanged.
- Rollback: revert the squash commit. The retired article file is kept intact (body unchanged), so restoring `publication_status: published` brings it back.

## Status
One group PR: [#648](https://github.com/davidomarayt/compound/pull/648). Not merged; QA is the 06:17 task. Nothing is claimed live.

Blockers: none for this group. Local full build not possible (see Tests). Analytics not used (role removed).

# Editorial QA · 19 December 2026 (06:21 run)

Automated QA, not human review. Production branch `claude/clever-babbage-uibieq` (GitHub default; Pages workflow `site`). Vercel deployments were not used as evidence.

Both worker runs completed. discovery.md and content.md came from the 00:15 run (PR #671). research.md and engineering.md came from the 02:51 run (PR #672). All four records were present.

| Item | Approved | Merged | Deployed | Verified live |
|---|---|---|---|---|
| [PR #671](https://github.com/davidomarayt/compound/pull/671): CSO November 2026 CPI and September 2026 household-inflation update on the personal-inflation article; one contextual link from the oestrogen medicine page to the orphaned HPRA HRT article | Yes | Yes: squash, head ab3ace8 → e8209e3 | Yes: `site` run 50454314847 (build, deploy, verify-live, mobile-audit, verify-finance-discovery passed). The earlier run 50454271613 on e8209e3 was cancelled because the next merge superseded it. | Yes |
| [PR #672](https://github.com/davidomarayt/compound/pull/672): makes the 18 sideways-scrolling funding-tracker tables keyboard-focusable named regions, adds a `:focus-visible` style and bumps funding.css to v=5, adds a regression test and records | Yes | Yes: squash, head b441653 → 1281bb8 | Yes: same `site` run 50454314847 | Yes |

## Checks
- **CI on the exact heads:**
  - `test` and `performance` succeeded on ab3ace8 and b441653.
  - #671 reported mergeable/clean at merge time. #672's state was still recomputing after the first merge, but it merged cleanly. Each was merged with its expected head SHA, and nothing was forced.
- **Combined merge on the current base (8800ee2):** both PRs merged without conflict, and `pytest -q` gave 568 passed.
- **Sources (#671):**
  - CSO "Consumer Price Index November 2026" was fetched by this run. It is dated 10 December 2026: CPI 4.2% (down from 4.3% in October) and HICP 4.1%. This matches the note and the meta description.
  - CSO "Estimated Inflation by Household Characteristics September 2026" was fetched by this run. It is dated 27 October 2026 and is a Frontier Series output. Its figures all match the note:

    | Measure | CSO figure |
    |---|---|
    | Headline CPI | 4.1% |
    | Under-35 households | 4.4% |
    | Renters | 4.3% |
    | Mortgage holders | 4.1% |
    | Outright owners | 3.7% |
    | Lowest incomes | 4.2% |
    | Some higher-income households | 4.0% |
    | Rural | 4.2% |
    | Urban | 4.0% |

  - The June analysis, the 6 Dec note, the dates and the photo are preserved. The new note is dated.
- **Link (#671):** the target /health/hpra-hrt-accidental-exposure-children/ returns 200. The anchor text ("reminded users of estradiol gels and sprays to prevent skin transfer") matches the target's description of the HPRA reminder. The change adds no medical claim beyond the existing article.
- **Duplication:** neither PR adds a page. #671 updates the existing canonical instead of creating a new household-inflation page.
- **Licences/images:** no images were added or changed.
- **Code safety (#672):**
  - It adds attributes (tabindex/role/aria-label) and one CSS rule, and bumps the cache version.
  - The people templates changed only to load funding.css?v=5.
  - It does not touch ad slots, consent, tracking, canonicals or index flags. The new test fails on the old templates.
- **Ads/consent:** `adsense` config and consent controls were untouched. The ad loader and the consent markers (`CONSENT_DATA_READY`/consent-set) are present on every changed live page.
- **Rollback:** revert squash commits e8209e3 and/or 1281bb8.

## Live verification (fetched after deploy, cache-busted)
- https://compound.ie/news/personal-inflation-rate-ireland-households-2026/: 200, self-canonical, no noindex. It shows the "19 December 2026 update" note with the September household figures and the new "November 2026 headline CPI was 4.2%" meta description. The ad loader is present.
- https://compound.ie/health/medicines/oestrogen-tablets-patches-gel-spray/: 200, self-canonical, no noindex. The new link to the HPRA HRT article is present, and so is the ad loader.
- https://compound.ie/funding/, https://compound.ie/funding/research-ireland-awards/, https://compound.ie/funding/institutions/ucd/: 200, self-canonical, `funding.css?v=5` and focusable named table regions present, ad loader present.
- https://compound.ie/people/: `funding.css?v=5` loads, self-canonical, ad loader present.
- Live funding.css contains the `.fd-table-wrap:focus-visible` rule.
- Rendered axe-core 4.10.2 at iPhone 13 width after deploy: `scrollable-region-focusable` gave 0 violations on /funding/, /funding/research-ireland-awards/ and /funding/institutions/ucd/. Before the fix it flagged 2, 1 and 2 respectively.

## Held / skipped
- Held: none.
- Review-only:
  - Technical SEO: full sitemap crawl and 45 recent URLs, no defects.
  - Content Gap: backlog only (tracker-mortgage guide, credit-card stamp duty).
  - Original Research: CSO Vehicles Licensed Nov 2026 brief (no page).
- Skipped: Private Company Intelligence, NO_MATERIAL_PROFILE_CHANGE.
- Blocked: Revenue Optimisation, BLOCKED_DATA_ACCESS (next check 22 Dec).
- Carried: Bill 105 still has no Act recorded. Discovery flags open [PR #428](https://github.com/davidomarayt/compound/pull/428) (small benefit exemption guide, 7 Dec), which is time-sensitive for the Christmas season. It is not part of tonight's chain and was not reviewed or merged by this run.

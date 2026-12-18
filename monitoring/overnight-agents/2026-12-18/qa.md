# Editorial QA · 18 December 2026 (06:17 run)

Automated QA, not human review. Production branch `claude/clever-babbage-uibieq` (GitHub default; Pages workflow `site`). Vercel deployments were not used as evidence.

Both worker runs completed. discovery.md and content.md came from the 00:15 run (PR #648). research.md and engineering.md came from the 02:51 run (PR #650). All four records were present.

| Item | Approved | Merged | Deployed | Verified live |
|---|---|---|---|---|
| [PR #648](https://github.com/davidomarayt/compound/pull/648): merges the duplicate ECB rate-rise article into the canonical page, updates Bill 105 status on the State Pension guide, adds a regression assertion and records | Yes | Yes: squash, head 164c8b7 → 66ba542 | Yes: `site` run 50240777169 (build, deploy, verify-live, mobile-audit, verify-finance-discovery passed). The earlier run 50240725998 on 66ba542 was cancelled because the next merge superseded it. | Yes |
| [PR #650](https://github.com/davidomarayt/compound/pull/650): makes CEO pay tables and calculator scenario charts keyboard-focusable named regions, adds a regression test and records | Yes | Yes: squash, head 2321219 → 4afa188 | Yes: same `site` run 50240777169 | Yes |

## Checks
- **CI on the exact heads:** `test` and `performance` succeeded on 164c8b7 and 2321219. Both PRs reported mergeable/clean at merge time. Each was merged with its expected head SHA, and nothing was forced.
- **Combined merge on the current base (db4d2af, which includes #649 and #651):** both PRs merged without conflict, and `pytest -q` gave 567 passed.
- **Sources (#648):**
  - I recomputed both tracker repayment rows with the stated annuity formula. All figures match: €1,046.73 / €1,083.41 / €1,102.03 and €1,405.34 / €1,469.24 / €1,501.81, and the deltas match too.
  - ECB 10 Sept 2026 decision page: main refinancing rate 2.65% effective 16 Sept. This matches the since-June path.
  - Bill 105 on the Oireachtas API, checked by this run: Committee, Report and Fifth Stage all on 16 Dec 2026, no Act recorded. This matches the new wording.
  - The CBI 3.50% figure, the €20k example and the leadership note were moved in from the already published sibling article. They were not re-fetched here because the direct ECB and CBI page fetches were unavailable to this run.
  - Original date and photo are unchanged. The update note is dated.
- **Duplication:** the change *reduces* duplication. The retired URL now uses the existing `merged_into` mechanism: noindex, canonical to the survivor, meta-refresh redirect, and removed from the sitemap.
- **Licences/images:** no images were added or changed.
- **Code safety (#650):**
  - It adds attributes (tabindex/role/aria-label) and `:focus-visible` CSS only, and bumps the cache version.
  - It does not touch ad slots, consent, tracking, canonicals or index flags.
  - The test fails on the old templates.
- **Ads/consent:** `adsense` config and consent controls were untouched. The ad loader and consent markers are present on the live changed pages. The retired redirect stub has no ads, which is expected because it is not a published article.
- **Rollback:** revert squash commit 66ba542 (or set the retired file back to `publication_status: published`) and/or revert 4afa188.

## Live verification (fetched after deploy, cache-busted)
- https://compound.ie/news/ecb-raises-rates-december-2026-tracker-mortgages/: 200, self-canonical, indexable. It shows the "Update, 18 December 2026" note, the since-June table (€1,501.81) and the ad loader.
- https://compound.ie/news/ecb-raises-interest-rates-december-2026/: 200 stub, `noindex,follow`, canonical and refresh to the survivor. It is absent from sitemap.xml, and the survivor is present there.
- https://compound.ie/wealth/state-pension-ireland/: shows the "completed its final Seanad stage on 16 December" text, is self-canonical and has the ad loader.
- https://compound.ie/people/ and https://compound.ie/people/jensen-huang/: `people.css?v=3` and the focusable named table regions are present. Both are self-canonical and have the ad loader.
- https://compound.ie/mortgage-calculator/: `tools.css?v=20261218-chart-focus` and the focusable scenario-chart region are present. It is self-canonical and has the ad loader.

## Held / skipped
- Held: none.
- Not checked by this run: a rendered axe re-run after deploy. Live attributes were confirmed in the HTML only.
- Review-only:
  - Research: CSO Planning Permissions Q3 brief (no page).
  - Private Company Intelligence: NO_MATERIAL_PROFILE_CHANGE.
  - Technical SEO: review-only.
- Blocked: Revenue Optimisation, BLOCKED_DATA_ACCESS (next check 22 Dec).
- Carried: Bill 105 still awaits signature (re-check, and update the State Pension rates once it is enacted).

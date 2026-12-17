# Editorial QA · 17 December 2026 (06:17 run)

Automated QA, not human review. Production branch `claude/clever-babbage-uibieq` (GitHub default; Pages workflow `site`).

Both worker runs completed: discovery.md, content.md (00:15, PR #609), research.md and engineering.md (02:48, PR #612) were all present.

| Item | Approved | Merged | Deployed | Verified live |
|---|---|---|---|---|
| [PR #609](https://github.com/davidomarayt/compound/pull/609): final November HICP update note + canonical /life/ link + regression test + records | Yes | Yes: squash, head 3187f94 → 69a6ae3 | Yes: `site` run 49992381142 (build, deploy, verify-live passed) | Yes |
| [PR #612](https://github.com/davidomarayt/compound/pull/612): remove duplicate newsletter form on 61 calculator pages + regression test + records | Yes | Yes: squash, head abf5873 → 30ad4fb | Yes: same `site` run | Yes |

## Checks
- **CI on the exact heads:** `test` and `performance` succeeded on 3187f94 and abf5873. Both PRs reported mergeable/clean at merge time. Each merged with its expected head SHA; nothing was forced.
- **Combined merge on the current base (692fa31, which includes #613–617):** `pytest -q` gave 558 passed.
- **Sources:** the CSO final November figures (HICP +4.1% y/y, −0.3% m/m; CPI +4.2%) were cross-checked against two independent reports: Newsquawk (10 Dec 2026) and Alliance News via Morningstar. A direct CSO page fetch was not available to this run. Flash text and table kept as history. The note explains why components stay on flash figures. Original date and photo were unchanged.
- **Licences/images:** no images were added or changed.
- **Duplication:** no new URLs were created. The inflation change updated the existing canonical page.
- **Code safety (#612):** `tool.html` is rendered only with `tools_page=True`, and base.html renders the tool form in that case, so exactly one form remains. The removed include holds no ad slot, consent control or tracking.
- **Ads/consent:** `adsense.enabled` and consent controls were untouched. The live pages below show the AdSense loader, and the signup consent checkbox is present.
- **Rollback:** revert squash commit 69a6ae3 and/or 30ad4fb.

## Live verification (fetched after deploy, cache-busted)
- https://compound.ie/news/irish-inflation-november-2026/: "17 December 2026 update" note present, CSO November source linked, self-canonical, indexable, ad loader present.
- https://compound.ie/life/why-time-off-doesnt-feel-like-a-break/: hobbies link now `/life/when-did-you-last-do-something-for-fun/` (target 200), self-canonical, ad loader present.
- https://compound.ie/mortgage-calculator/, /inflation-calculator/, /regular-savings-calculator/, /savings-goal-calculator/: `id="club-email-tool"` ×1 and tool placement ×1 (was ×2), self-canonical, ad loader present.

## Held / skipped
- Held: none.
- Research: CSO Household Saving Q3 brief is review-only (no page). Private Company Intelligence: NO_MATERIAL_PROFILE_CHANGE. Revenue Optimisation: BLOCKED_DATA_ACCESS (next check 22 Dec).
- Carried: Bill 105 not enacted; ECB 17 Dec decision pending; credit-card costs page backlog (needs Revenue verification); 2 orphan pages; `social.url` legacy /happiness/ URLs in two source files; company-watchlist `checked` date stale.

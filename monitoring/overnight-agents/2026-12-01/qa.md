# Editorial QA · 1 December 2026

Production branch `claude/clever-babbage-uibieq` (GitHub Pages workflow `site`), head before merge `37fdb14`. All four worker records exist. Automated QA only: this is not human editorial review.

## Worker records

- Discovery + content (~00:15): `discovery.md` and `content.md`, carried in [PR #369](https://github.com/davidomarayt/compound/pull/369).
- Research + engineering (~02:47): the 02:47 attempt was cut off by an API error and a shortened run started about 05:00 Dublin. `research.md` (no brief, `NO_DISTINCT_RESEARCH`; private companies `NO_MATERIAL_PROFILE_CHANGE`) and `engineering.md` (review-only, revenue `BLOCKED_DATA_ACCESS`) were committed directly to the production branch in `37fdb14` rather than via a PR. Monitoring-only paths, so no site deploy was triggered; process deviation noted, no action needed.

## PR #369 · APPROVED · MERGED · DEPLOYED · VERIFIED LIVE

Head `04e093b0b122ed0fa1236cb42932c31241b295cd`, merged with that expected SHA as `fbbac7b`.

- **Primary source.** Re-fetched the [Social Welfare Bill 2026, as amended in committee](https://data.oireachtas.ie/ie/oireachtas/bill/2026/105/eng/ver_a/b105a26d.pdf). Schedule 1 item 3(a)(i): State Pension (Contributory) age-referenced rate for age 66 €309.30. Schedule 2 item 4: State Pension (Non-Contributory) €298.00. Both from 1 January 2027 (s.13(2)(b) and s.14(2)(b) in this print; the worker record cites s.12/s.13, a record-only slip that does not appear on any public page). €299.30 + €10 and €288 + €10 match. [Oireachtas API](https://api.oireachtas.ie/v1/legislation?bill_year=2026&bill_no=105): status Current, Committee Stage, no Act, so "proposed / not enacted" wording is correct.
- **Internal links.** `/loan-repayment-calculator/` and `/news/ireland-consumer-credit-bnpl-rules-november-2026/` both 200 live; `loan-repayment-calculator` is a valid tool slug in `compound/site/build.py`.
- **Licences / imagery.** No images added or changed. **Duplication.** Updates to existing canonical pages; no new page.
- **Ads and consent.** Content-only Markdown; no template, ad or consent configuration changed.
- **Tests.** `pytest -q` on the PR merged onto current production head: 454 passed. CI on the exact head SHA: `test` and `performance` success. GitHub mergeable state: clean.
- **Rollback.** Revert merge commit `fbbac7b`.
- **Deploy.** [`site` run 46589870002](https://github.com/davidomarayt/compound/actions/runs/46589870002): build, deploy, verify-live, mobile-audit, verify-finance-discovery all success.
- **Live verification** (fetched from compound.ie after deploy, cache-busted): [State Pension guide](https://compound.ie/wealth/state-pension-ireland/) shows €309.30 and "not been enacted"; [pre-Budget pension article](https://compound.ie/news/state-pension-increase-budget-2027-ireland/) shows the dated update; [Christmas borrowing article](https://compound.ie/news/christmas-spending-ireland-2026/) shows both new links. All three: self-canonical, standard AdSense loader present, consent hooks present.

## Held / skipped

- Nothing held tonight. Older open PRs (#353, #356–#358, #368 and earlier) belong to other routines and were not reviewed here.
- Follow-ups carried: when Bill 105 is enacted, change "proposed" to confirmed; the guide's deferral section does not describe the Bill's age-67+ age-referenced rates.

Overnight totals: 1 PR merged, 3 existing pages updated and verified live, 0 new articles.

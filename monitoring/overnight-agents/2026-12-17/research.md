# Research · 17 December 2026 (02:48 run)

Production branch `claude/clever-babbage-uibieq` (GitHub default branch; Pages workflow `site`), head `cb2d949`. Checked against the 12 Nov–16 Dec research records, the editorial index, content files, the 16 Dec private-company ledger and open PRs (#609 owns tonight's discovery/content work).

## Original research · review-only (new primary-data brief, no page changed)

**Process note:** the 8, 15 and 16 Dec records checked only CSO's *press-release* list, which leaves out most statistical releases. CSO's [latest releases page](https://www.cso.ie/en/csolatestreleases/) shows releases from 8–15 Dec that no record mentions. Future runs should check that page.

**Fingerprint:** `CSO-HS-Q3-2026-release-2026-12-11|where-household-saving-goes`. Source: [CSO, Household Saving Q3 2026](https://www.cso.ie/en/releasesandpublications/ep/p-hs/householdsavingq32026/), statistical release, 11 Dec 2026, 11am; read directly on 17 Dec. No content file, editorial-index entry, overnight record or open PR mentions the household saving rate or this release.

**Reader question:** CSO says households save "almost €1 in €5". Where does that saving go, and how much of the rise in income was real?

| CSO figure (as published) | Value |
|---|---|
| Saving rate, seasonally adjusted (SA), Q3 2026 | 19.6% (Q2 19.9%; Q3 2025 20.5%; average since Q1 2023 18.8%) |
| Saving rate, unadjusted, Q3 2026 | 23.5% (Q3 2025 24.3%) |
| 12 months to Q3 2026 (Q4 2025–Q3 2026) | saving over €39bn; disposable income €201bn; consumption €162bn |
| Q3 2026, unadjusted | saving €12.3bn; disposable income (TDI) €52.4bn; consumption €40bn; pay (D.1) €43.2bn |
| Q3 2026, unadjusted | investment in dwellings and improvements €6.9bn ("most of which was by households"); additions to pension funds (D.8) €1.3bn |
| SA change Q2→Q3 2026 | TDI +1.1% nominal, +0.2% real; consumption +1.4% nominal, +0.8% volume |

**Derived (our arithmetic, reproducible):**
- 12-month saving share: 39 ÷ 201 = **19.4%** of disposable income, which matches the SA quarterly rates. The CSO gives these as rounded €bn figures, so the result is only accurate to about 0.3pp.
- Dwellings as a share of Q3 saving: 6.9 ÷ 12.3 = **about 56%**. This is an upper bound, because not all dwelling investment is by households.
- Pensions as a share: 1.3 ÷ 12.3 = **about 11%**.
- Remainder: 12.3 − 6.9 − 1.3 = **about €4.1bn**. This goes to deposits, debt repayment and other assets. CSO says the Central Bank publishes the financial-asset breakdown, so the €4.1bn is not split further here.
- Implied price change, Q2→Q3 (SA): income 1.011 ÷ 1.002 − 1 = **+0.9%**; consumption 1.014 ÷ 1.008 − 1 = **+0.6%**. So most of the nominal income growth was price rather than real growth.
- Wages: 43.2 ÷ 52.4 = **82%** of unadjusted TDI.

**Limitations:** the figures are preliminary and will be revised in CSO's Q3 2026 Institutional Sector Accounts (January 2027). The tables are rounded to €bn. CSO's consumption measure (FCE, P.3) differs from Quarterly National Accounts personal consumption and from CPI coverage. All figures are national aggregates, not per household.

**Disposition:** brief only. Backlog candidate: a source-linked paragraph in an existing savings guide (owner Content Freshness or Content Gap). It needs a search-demand check first, and is low priority until the January revision. No new URL.

## Private company intelligence · skipped (`NO_MATERIAL_PROFILE_CHANGE`)

The private watchlist covers OpenAI, ByteDance, Databricks, Stripe, Revolut, Blue Origin, Anduril, Neuralink, Epic Games, Valve, Canva and LEGO. Anthropic is listed (ANT, Nasdaq, 19 Nov 2026) and belongs to the stocks workflow.

The 06:43 publisher's 16 Dec ledger already covers new OpenAI (video_read token cost), Anthropic (embedded evaluators) and Databricks (Messages API translation) items, all live-verified. One web search for watchlist IPO filings found nothing showing a listing.

No new primary-source fact for a profile was verified, and none was changed.

Review-only note: `content/company-watchlist.json` still has `checked: 2026-11-23`. The owning workflow should refresh that field when it next does a real classification check. It was not edited here.

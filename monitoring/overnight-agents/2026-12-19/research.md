# Research · 19 December 2026 (02:51 run)

Production branch `claude/clever-babbage-uibieq` (GitHub default; Pages workflow `site`), base `8800ee2`. Checked against the 19 Nov–18 Dec research records, content files, the editorial index, the 18 Dec private-company ledger and open PRs. #671 owns tonight's discovery/content work (CSO CPI November and the September household-inflation estimates), so those releases were avoided.

## Original research · review-only (new primary-data brief, no page changed)

**Fingerprint:** `CSO-VLFTM-Nov-2026-release-2026-12-09|bev-share-and-used-import-surge`. Source: [CSO, Vehicles Licensed for the First Time November 2026](https://www.cso.ie/en/releasesandpublications/ep/p-vlftm/vehicleslicensedforthefirsttimenovember2026/), statistical release, 9 Dec 2026, 11am (tables TEM01, TEM12). The 18 Dec record named this release as uncovered. No content file, overnight record or open PR cites `p-vlftm` or this release (searched 19 Dec).

**Reader question:** are Irish car buyers really switching to electric, and what is happening to used imports?

| CSO figure (as published), private cars | Nov 2026 | Nov 2025 | Jan–Nov 2026 | Jan–Nov 2025 |
|---|---|---|---|---|
| New private cars | 2,222 | 1,901 | 126,254 | 119,959 |
| Used imported private cars | 7,130 | 6,413 | 85,180 | 66,096 |
| New battery electric (BEV) | 923 | 521 | 36,406 | 23,134 |
| New plug-in hybrid | 325 | 277 | 19,264 | 18,137 |
| New hybrid | 293 | 305 | 30,748 | 27,255 |
| New petrol | 396 | 462 | 24,372 | 31,031 |
| New diesel | 285 | 336 | 15,464 | 20,402 |
| New goods vehicles | 1,817 | 1,921 | 33,401 | 31,384 |

**Derived (our arithmetic, reproducible):**
- Fuel rows reconcile with the totals: the five fuel types sum to 126,254 (2026 YTD), 119,959 (2025 YTD) and 2,222 (Nov 2026).
- BEV share of new cars: Nov 2026 923 ÷ 2,222 = **41.5%**. YTD 36,406 ÷ 126,254 = **28.8%**, against 23,134 ÷ 119,959 = **19.3%** a year earlier.
- YTD BEV growth: +13,272 units (+57.4%). This is more than double the total new-car growth of +6,295. So non-BEV new cars fell: 89,848 against 96,825, which is **−6,977 (−7.2%)**.
- Petrol plus diesel share of new cars YTD: (24,372 + 15,464) ÷ 126,254 = **31.6%**, against 42.9% in 2025.
- Used imports YTD: +19,084 (+28.9%). Imports were 85,180 ÷ (85,180 + 126,254) = **40.3%** of all private cars licensed for the first time, against 35.5% in 2025.
- In November alone, 7,130 ÷ 2,222 = **3.2** used imports were licensed for every new car. This is seasonal, since November is a low month for new registrations.

**Limitations:**
- These are first-time licensings, not sales or the fleet in use.
- Used imports are not split by fuel in these figures.
- A single month swings with seasonal registration patterns and the "261"/"262" plate periods. The YTD comparison is the more robust measure.
- The release was read through a fetched copy of the CSO page. Shares marked as computed are our arithmetic, not CSO statements.

**Disposition:** brief only. Backlog candidate: a dated, source-linked context paragraph in `/wealth/ev-vs-petrol-vs-diesel-ireland/`, covering the BEV share and the fall in non-BEV new cars. Owner: Content Freshness. A search-demand check is needed first. No new URL.

## Private company intelligence · skipped (`NO_MATERIAL_PROFILE_CHANGE`)

Anthropic has been listed since 19 Nov 2026 (Nasdaq: ANT) and belongs to the stocks workflow.

The 18 Dec private-company ledger covers:
- OpenAI (Jalapeño chip) and Valve, published;
- an Anthropic piece held for a photo, with the draft kept in `held/`;
- the rotation exclusions Canva, Databricks, Neuralink, Revolut, Stripe and Blue Origin.

One web search for new IPO filings or primary disclosures across the watchlist found only secondary listicles, with no new primary-source fact. No profile was changed, to avoid duplicating the 06:47 publisher.

Carried: `content/company-watchlist.json` still has `checked: 2026-11-23`. The owning workflow should update it.

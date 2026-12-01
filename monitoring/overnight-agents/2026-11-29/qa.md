# Editorial QA · 29 November 2026

Independent automated review of the four dated worker ledgers and their two substantive PRs. Checked the diff against production, each change's source or rendered evidence, its regression tests, and concurrent work. The source checks included CSO Q2 vital registrations, Revenue's pension contribution limits and the existing live page metadata. Research and linking were review-only. The revenue role's verified limitation stands. No human review is implied.

| Change | Head tested | Exact-head CI | Merge commit |
| --- | --- | --- | --- |
| [#333, six static page descriptions](https://github.com/davidomarayt/compound/pull/333) | 95bf981b50cd16a1e17fd444e446fcf867ff8e39 | [test and performance passed](https://github.com/davidomarayt/compound/actions/runs/46236758863) | 793872759f6a283b2ae355f68ac3d9289a161cca |
| [#335, truthful social-image dimensions](https://github.com/davidomarayt/compound/pull/335) | e624a80dbc36f4310714e444e454c177d296d31b | [test and performance passed](https://github.com/davidomarayt/compound/actions/runs/46237102272) | 461f2395de807df6600564f3e9ef20c1b550a33e |

Both merges used expected head SHAs. Intervening records and independently reviewed changes reconciled without conflict. Revert either PR to roll back its scoped change. Neither changed ad or consent configuration, canonical URLs, editorial attribution or imagery. The independently reviewed [LEGO publication #334](https://github.com/davidomarayt/compound/pull/334) belongs to the private-company ledger and is excluded from overnight publication totals.

## Verified in production

Cumulative [Pages release 46237497081](https://github.com/davidomarayt/compound/actions/runs/46237497081) built and deployed merge af4f81dda9a77bb516862dea0fa8d2bc3022a560. All five release jobs passed, including build, deploy, live verification, mobile audit and finance discovery. Direct HTTP checks after deployment found the following:

- All six updated descriptions exactly match the tested front matter. Each served HTTP 200 with the correct canonical: [About](https://compound.ie/about/), [Contact](https://compound.ie/contact/), [Cookies](https://compound.ie/cookies/), [Disclaimer](https://compound.ie/disclaimer/), [Editorial policy](https://compound.ie/editorial-policy/), [Privacy](https://compound.ie/privacy/).
- The [Budget 2027 guide](https://compound.ie/wealth/budget-2027-what-to-watch/) serves the original 640×360 WebP and omits the incorrect Open Graph dimensions. The new LEGO article served a genuine generated 1200×675 social derivative. Both template paths are covered by the exact-head regression.

Overnight totals: two validated improvements merged and verified live, zero new overnight articles. No current-date overnight PR held. Google Search Console was outside the roster, GA4 and AdSense reporting access remained unverified, and no human editorial approval is claimed.

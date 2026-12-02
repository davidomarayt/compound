# Existing content · 2 December 2026

[PR #388](https://github.com/davidomarayt/compound/pull/388) carries the Internal Linking item below and the Technical SEO fix (see [discovery.md](discovery.md)). Base 14f712cc73f897a5b9f0b04d2ac9cc938abc273b. Not merged or published by this worker; QA (06:17) owns release.

## 3. Internal Linking — measurable change staged

The [household deposits article](https://compound.ie/news/irish-household-deposits-october-2026/) (published 1 Dec) had no inbound links from other Compound pages (repo search). It already links out to the Bank of Ireland savings article, so one link back makes the pair bidirectional.

- [Bank of Ireland KickstartSaver article](https://compound.ie/news/bank-of-ireland-5-percent-savings-account/): one sentence after the rates table linking to the deposits article, stating the 0.23% average overnight rate (September 2026).
- [Before You Invest in Ireland](https://compound.ie/wealth/before-you-invest-ireland/): one sentence in "Cash is not failing to invest" linking to the deposits article.
- Figures re-verified 2 Dec against primary sources: [Central Bank Money and Banking Statistics, October 2026](https://www.centralbank.ie/docs/default-source/statistics/data-and-analysis/credit-and-banking-statistics/bank-balance-sheets/2026m10_ie_monthly_statistics.pdf?sfvrsn=b2e0751a_4) (€178.7bn stock; +€8.2bn / 4.8% in 12 months, of which overnight €6.5bn) and [Retail Interest Rates, September 2026](https://www.centralbank.ie/docs/default-source/statistics/data-and-analysis/credit-and-banking-statistics/retail-interest-rates/interest-rate-statistics-september-2026.pdf?sfvrsn=6c74751a_4) (household overnight 0.23%).
- All three URLs fetched 2 Dec: HTTP 200, self-canonical. No `reviewed:` dates changed.

## 4. Content Freshness — review-only (verified, no correction needed)

- [Household deposits article](https://compound.ie/news/irish-household-deposits-october-2026/): €178.7bn, €8.2bn (4.8%), €6.5bn overnight, €1.3bn up-to-2-year, €560m notice and 0.23% all match the two Central Bank PDFs above. (The Central Bank text prints "€1.3 million" in one paragraph; its highlights say €1.3 billion, which the article uses.)
- [Finance Bill 2026 redundancy/SFT article](https://compound.ie/news/finance-bill-2026-redundancy-lump-sum-sft-pension-changes/) and redundancy guide: "completed its Dáil stages on 25 November … still has to pass the Seanad" matches the Oireachtas stage list for Bill 98 read 2 Dec (last event Dáil Fifth Stage, 25 Nov).
- State Pension guide: Bill 105 still at Committee Stage, so "proposed / not enacted" stays correct.
- gov.ie / citizensinformation.ie not fetched (403 to automated fetches on 1 Dec).

Tests: `pytest -q` 465 passed (incl. new `tests/test_tag_urls.py`); `tests/test_content_internal_links.py` re-run after the content edits: passed.

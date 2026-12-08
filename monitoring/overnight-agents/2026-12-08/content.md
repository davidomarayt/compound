# Content · 8 December 2026 (00:15 run)

## 3. Internal Linking — measurable change (staged, not merged)

https://compound.ie/wealth/taxsaver-commuter-ticket-ireland/ (published 7 Dec) had zero inbound links from indexable pages. Added one in-context link in `content/wealth/christmas-late-night-transport-dublin-2026.md`, in the paragraph that says valid weekly, monthly and annual season tickets cover the late trains: one sentence pointing readers whose employer offers TaxSaver to the break-even guide. Target checked live (200, self-canonical). No other text changed. No other canonical guide mentions season or commuter tickets in context, so no further link forced. The 13 orphaned company-research articles are a structural issue (see discovery.md) and were not hand-linked.

Tests: `tests/test_content_internal_links.py` and `tests/test_article_single_h1.py` pass (9 passed).

## 4. Content Freshness — review-only

- State Pension Jan 2027 rates (/wealth/state-pension-ireland/): Social Welfare Bill 2026 (Bill 105) checked on api.oireachtas.ie 8 Dec: still Dáil Committee Stage. "Proposed" wording stays correct.
- November HICP flash (/wealth/irish-inflation-november-2026/): 4.0% annual, −0.5% monthly, energy +15.7% and final release on 10 Dec all match the CSO press statement (30 Nov), checked 8 Dec. Re-check after the 10 Dec CPI release.
- ECB rates: ECB key-rates page (fetched 8 Dec) shows deposit facility 2.50%, MRO 2.65%, MLF 2.90% from 16 Sep 2026. Site mentions (fed-rate-hike, ecb-rates-lagarde, inflation September) match. No correction.

## Status

One group PR (link in PR body). Never merged here; final QA is the 06:17 task.

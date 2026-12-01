# Existing content · 1 December 2026

One group PR carries both items below (link in the PR body and the QA record). Base c149609e5e3b04e5b038fc27442aa9414d6a43bf. Not merged or published by this worker; QA (06:17) owns release.

## 3. Internal Linking — measurable change staged

[Christmas borrowing article](https://compound.ie/news/christmas-spending-ireland-2026/) (published 30 Nov by the Irish money news workflow, 1 internal link). Chosen as the newest Irish personal-finance article with the fewest internal links; over 24 hours old, no open PR or record in the last 14 days touches it.
- Added the [loan repayment calculator](https://compound.ie/loan-repayment-calculator/) right after the €691 / €480 / €211 repayment-gap example.
- Added Compound's [consumer credit rules guide](https://compound.ie/news/ireland-consumer-credit-bnpl-rules-november-2026/) in the instalment paragraph (that guide covers Buy Now Pay Later and loans under €200 from 20 November).
- `related_tools` set to `savings-goal-calculator` (already linked in the body) and `loan-repayment-calculator`, so the article also lists on those calculator pages.
- All targets fetched 1 Dec: HTTP 200 and self-canonical. Rendered with `load_articles`: the three links appear in the article HTML.

## 4. Content Freshness — measurable change staged

The [State Pension guide](https://compound.ie/wealth/state-pension-ireland/) was last checked 4 October, before Budget 2027, and gives 2026 rates only. The [pre-Budget news piece](https://compound.ie/news/state-pension-increase-budget-2027-ireland/) (26 Sep) still says "at least €7.50".

Primary source: [Social Welfare Bill 2026, as amended in Dáil Select Committee, 25 Nov 2026](https://data.oireachtas.ie/ie/oireachtas/bill/2026/105/eng/ver_a/b105a26d.pdf), read 1 Dec. Schedule 1 item 3(a)(i): State Pension (Contributory) age-referenced rate for age 66 €309.30; Schedule 2 item 4: State Pension (Non-Contributory) €298.00; s.12(2)(b) and s.13(2)(b): both from 1 January 2027. The [as-initiated text](https://data.oireachtas.ie/ie/oireachtas/bill/2026/105/eng/initiated/b10526d.pdf) (6 Nov) has the same €309.30. The [Oireachtas API](https://api.oireachtas.ie/v1/legislation?bill_year=2026&bill_no=105) shows status Current, latest stage Committee: not yet enacted. €299.30 + €10 = €309.30; €288 + €10 = €298.

- Guide: added one dated "Proposed rates from January 2027" paragraph and the Bill as a source. 2026 rates, `reviewed:` date and all other text unchanged.
- News piece: added one dated update line at the top linking the Bill and the guide; the original pre-Budget analysis is kept as written.
- Not changed: gov.ie and citizensinformation.ie returned 403 to automated fetches, so the Budget 2027 press material itself was not read; the Bill text is the stronger source. The new age-67+ "age-referenced" rates in the Bill (deferral) are not described; flagged for a later review of the guide's deferral section.

Also checked, no change: [November inflation article](https://compound.ie/news/irish-inflation-november-2026/) against the [CSO flash estimate of 30 Nov](https://www.cso.ie/en/csolatestnews/pressreleases/2026pressreleases/pressstatement-flashestimatefortheharmonisedindexofconsumerpricesnovember2026/). All table figures (−0.5/+4.0, −1.5/+15.7, 0.0/+0.9, −0.2/+3.6), the 4.2% October rate and the 10 December CPI date match; €200 × 1.157 = €231.40 and €231.40 / 0.985 = €234.92 check out.

Tests: `pytest -q` on the change: 454 passed.

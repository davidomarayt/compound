# Content · 19 December 2026 (00:15 run)

## 3. Internal Linking: measurable change (staged in group PR)
- /health/medicines/oestrogen-tablets-patches-gel-spray/ ("When to ask for help or a medication review") already told readers to check precautions about another person touching the application area. One sentence now links that point to /health/hpra-hrt-accidental-exposure-children/ (anchor: "reminded users of estradiol gels and sprays to prevent skin transfer to children").
- The link is bidirectional: the HPRA article already links back to the oestrogen guide and to /health/medicines/hrt/.
- Target checked 19 Dec: 200, self-canonical, in the sitemap, published. Source checked: 200, live. The rendered `body_html` contains the anchor (checked via `load_articles`).
- This removes the only new orphan found by Technical SEO. No other link qualified.

## 4. Content Freshness: measurable change (staged in group PR)
- **/news/personal-inflation-rate-ireland-households-2026/** was two releases out of date:
  - Its meta description and 6 Dec note cited October CPI (4.3%). The CSO [Consumer Price Index November 2026](https://www.cso.ie/en/releasesandpublications/ep/p-cpi/consumerpriceindexnovember2026/) (10 Dec 2026, fetched 19 Dec) reports CPI 4.2% and HICP 4.1% in the 12 months to November.
  - The 6 Dec note said the household breakdown "relates specifically to June 2026", but the CSO published [Estimated Inflation by Household Characteristics September 2026](https://www.cso.ie/en/releasesandpublications/fp/fp-eihc/estimatedinflationbyhouseholdcharacteristicsseptember2026/) on 27 Oct 2026 (fetched 19 Dec): CPI 4.1%; under-35 4.4%; renters 4.3%; mortgage holders 4.1%; outright owners 3.7%; lowest income 4.2%; some higher incomes 4.0%; rural 4.2% vs urban 4.0%. No October/November edition exists (404 on 19 Dec).
  - Change: the meta description now cites November CPI (4.2%). A new dated "19 December 2026 update" note gives the November CPI/HICP and the September household estimates. Both CSO releases were added to `sources`.
  - Preserved: the 6 Dec note (history), the June 2026 body analysis, the original 29 Sep date and the `reviewed` date. No date fields were bumped and the photo is unchanged.
  - Each figure in the note was checked against the fetched CSO text. The "pattern held" sentence compares June (under-35 3.9%, renters 3.7%, outright owners 3.1%, from the article body and June release) with the September figures above.
- **State Pension guide / Bill 105:** re-checked on api.oireachtas.ie 19 Dec. There is still no Act, so no change.
- **HPRA source** for the linked article (Drug Safety Newsletter Edition 124) returned 200 on 19 Dec.

## Tests (on the PR commit)
- `pytest -q`: 567 passed, 2 subtests passed (local).
- Both edited pages were loaded with `compound.site.build.load_articles`. The new anchor and the September source link are present in the rendered `body_html`.
- The full `compound build` and rendered-page/axe checks are left to CI (`test`, `performance`) on the exact head and to the 06:17 QA. The 18 Dec run found that the local build stops at an unrelated image prerequisite that needs CI secrets. This run did not re-try it.
- Generated inventory files were not hand-edited.

## Risk and rollback
- Risk: LOW. Two content files changed (a dated note, a meta description, two sources, one sentence with one link). No template, ads, consent, canonical or index changes; `adsense.enabled` is untouched.
- Rollback: revert the squash commit.

## Status
One group PR: [#671](https://github.com/davidomarayt/compound/pull/671). Not merged; QA is the 06:17 task. Nothing is claimed live.

Blockers: none. Revenue SBE page not readable from this run (client-side rendering). Analytics not used (role removed).

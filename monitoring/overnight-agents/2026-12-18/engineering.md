# Engineering · 18 December 2026 (02:51 run)

Group PR: `overnight/research-engineering-2026-12-18` (`Overnight-Agents: 2026-12-18`). Not merged; left for the 06:17 QA.

## UX & Conversion · changed (staged in PR)

**Defect:** axe-core 4.10.2 (WCAG 2 A/AA) was run on live pages at iPhone 13 width on 18 Dec. It flagged `scrollable-region-focusable` (serious, WCAG 2.1.1) in two places:
- /people/jensen-huang/: `#breakdown` and `#performance` `.fd-table-wrap`.
- /mortgage-calculator/: `.tool-chart-scroll`.

These wrappers scroll sideways on phones but cannot take keyboard focus, so keyboard users cannot reach the hidden columns. The same markup is used on every /people/ CEO page, the /people/ hub, the pay-vs-performance page and all generic calculators.

**Fix:** each wrapper in `people_hub.html`, `people_pvp.html`, `people_person.html` and `tool.html` now gets `tabindex="0" role="region"` and a unique `aria-label`. This is the pattern already used by the earnings and stocks directories. Visible `:focus-visible` outlines were added in people.css and tools.css, with cache versions bumped.

Evidence: with the same attributes injected on the live pages, axe reports no violations on /people/, /people/jensen-huang/ and /mortgage-calculator/.

**Regression test:** `tests/test_scroll_regions_focusable.py` renders every person page, the hub, the pvp page and all tool pages. It fails on the old templates (3 failed) and passes on the fix. Full `pytest -q`: 563 passed.

No ad slot, consent control or tracking was touched.

## Technical SEO · review-only

Checked the sitemap URLs with lastmod ≥ 15 Dec on the live site. This was a recent-change sample, not a repeat of the 17 Dec full crawl, and found:
- all JSON-LD blocks parse;
- canonicals are self-referencing;
- no noindex;
- one description each;
- no duplicate ids.

Not changed (design decision, not a defect fix): /stocks/<ticker>/, /people/<name>/ and /companies/<name>/ pages have no `og:image`. Adding one would need a publisher decision under the photo policy, which rules out generic stand-in images.

Review-only: axe flags colour contrast on `#sr-title` on /stocks/. This is the large 45px heading with an `em` in #dcb496 on the dark hero, and is probably a background-detection false positive. It needs a manual check.

Backlog: funding pages (`funding_*.html`, 21 wrappers) use the same `.fd-table-wrap` and need the same fix. They were kept out of tonight's PR to keep it narrow.

## Revenue Optimisation · `BLOCKED_DATA_ACCESS`

There is no GA4, AdSense or Supermetrics connector in this session. The last weekly check was 15 Dec and the next is due 22 Dec, so no query was attempted. No metrics are claimed, and ad, consent and privacy settings are untouched.

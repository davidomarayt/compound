# Engineering · 19 December 2026 (02:51 run)

Group PR: `overnight/research-engineering-2026-12-19` (`Overnight-Agents: 2026-12-19`). Not merged; left for the 06:17 QA.

## UX & Conversion · changed (staged in PR)

This carries forward the 18 Dec backlog item: the funding-tracker tables use the same `.fd-table-wrap` wrapper that was fixed on /people/.

**Pre-change evidence:** axe-core 4.10.2 (WCAG 2 A/AA) was run on live pages at iPhone 13 emulation on 19 Dec. It flagged `scrollable-region-focusable` (serious, WCAG 2.1.1) as follows:

| Page | Nodes flagged |
|---|---|
| /funding/ | 2 |
| /funding/research-ireland-awards/ | 1 |
| /funding/institutions/ucd/ | 2 |
| /funding/eu-research-funding/ | 0 |
| /funding/projects/eu/239685-collregen/ | 0 |
| /funding/projects/research-ireland/23-spp-12064/ | 0 |

Which tables overflow depends on content width. With `tabindex`, `role` and `aria-label` injected on every `.fd-table-wrap`, axe reports no violations on all six pages.

**Fix:** all 18 `.fd-table-wrap` wrappers in the six `funding_*.html` templates now get `tabindex="0" role="region"` and a unique, descriptive `aria-label`. Institution labels include the institution's name. A `:focus-visible` outline was added to funding.css, and `funding.css` moved from `?v=4` to `?v=5` in all nine templates that load it. This is the same pattern as #650.

**Regression test:** `tests/test_scroll_regions_focusable.py::test_funding_tables_are_focusable_named_regions` renders the hub, EU, Research Ireland, every institution page and every project page. It checks for focusable named regions with unique labels per page. The focus-visible test now also covers funding.css. Both tests fail on the old templates (2 failed) and pass on the fix.

Full `pytest -q` after `pip install -e ".[dev]"`: **568 passed**.

No ad slot, consent control, tracking, canonical or index flag was touched.

## Technical SEO · review-only (no defect found)

Checked the 45 sitemap URLs with lastmod ≥ 18 Dec on the live site. These are the new peptides hub pages, the 18 Dec articles and the updated stock pages. All 45 have:
- a self-referencing canonical;
- no noindex;
- exactly one meta description and one H1;
- JSON-LD that parses;
- no duplicate ids;
- the AdSense loader present.

The sitemap has 3,579 `<url>` entries, which matches #671's crawl count. 57 of them have no `<lastmod>`; this is noted only and not investigated.

## Revenue Optimisation · `BLOCKED_DATA_ACCESS`

There is no GA4, AdSense or Supermetrics connector in this session. The last weekly check was 15 Dec and the next is due 22 Dec, so no query was attempted. No metrics are claimed, and ad, consent and privacy settings are untouched.

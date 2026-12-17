# Engineering · 17 December 2026 (02:48 run)

Group PR: see the `Overnight-Agents: 2026-12-17` research/engineering PR (`overnight/research-engineering-2026-12-17`). Not merged; left for the 06:17 QA.

## UX & Conversion · changed (staged in PR)

**Defect:** every generic calculator page (61 tools rendered from `tool.html`) shows the newsletter form twice:
- `base.html` renders the compact `tool` signup for every `tools_page`.
- `tool.html` added a second copy after the article.

Both copies used `id="club-email-tool"`, so the second email field's `<label for>` pointed at the first field. Screen readers got no name for the second field, and readers on phones saw a duplicate form.

**Live evidence (17 Dec, raw HTML):** the id was duplicated on /mortgage-calculator/, /inflation-calculator/, /regular-savings-calculator/ and /savings-goal-calculator/. /compound-interest-calculator/ and /stocks/ use other templates and were clean.

**Fix:** removed the duplicate include from `tool.html`. The tested `base.html` placement stays.

**Regression test:** `tests/test_tool_single_signup.py` renders all 61 tool pages through the real build environment. It checks for exactly one tool signup and no duplicate ids. It fails on the old template and passes on the fix.

Full `pytest -q`: 553 passed. Ads, consent and analytics are untouched: the removed block contains no ad slot or tracking.

## Technical SEO · review-only

Tonight's 00:15 run already did a full crawl of the 3,533-URL sitemap (#609). It found no canonical, noindex, title or description defects, so no repeat crawl was done here. The duplicate-id defect above is the only new technical finding, and it is fixed in the PR.

Carried items:
- Orphans: /solar/for-installers/ and /health/looksmaxxing-science-male-attractiveness/.
- 15 same-name Research Ireland award titles (low priority).

## Revenue Optimisation · `BLOCKED_DATA_ACCESS`

There is no GA4, AdSense or Supermetrics connector in this session. The last weekly check was 15 Dec and the next is due 22 Dec, so no query was attempted. No metrics are claimed, and ad, consent and privacy settings are untouched.

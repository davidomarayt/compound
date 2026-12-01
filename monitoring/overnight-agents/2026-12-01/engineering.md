# Engineering · 1 December 2026

Production branch `claude/clever-babbage-uibieq`, head `c149609`. Shortened run, started about 05:00 Dublin after the 02:47 attempt was cut off.

## Technical SEO · review-only

Fetched every URL in the live sitemap (1,725). All returned HTTP 200 with no redirect. Every page had exactly one self-referencing HTTPS canonical, one meta description and one H1. None carried noindex. All JSON-LD blocks parsed, and no two pages shared a `<title>`. Some articles contain several `<title>` tags, but the extra ones sit inside SVG chart bars as accessible tooltips. That is valid and not a defect. No technical change was needed. [Sitemap](https://compound.ie/sitemap.xml)

## UX and conversion · review-only

The same sweep found no duplicate IDs, no images without alt text and a viewport tag on every page. A 360px mobile render (Playwright Chromium, which worked tonight) of the home page, tools, stocks directory, six calculators, the November inflation article, NVDA and the OpenAI profile showed no horizontal page overflow and no unlabelled form fields. The stocks directory has about 500 company-name links that are 16px tall. The rows are about 58px apart, so they meet the WCAG 2.5.8 spacing exception. No change was made.

## Revenue optimisation · blocked (`BLOCKED_DATA_ACCESS`)

The last real connection check was 28 November (no GA4, AdSense or Supermetrics connector; 21 November: GA4 not authenticated, AdSense trial expired). The next check is due 5 December, so no metric query was attempted. In the sitemap sweep, 1,720 of 1,725 pages load the standard AdSense script. The five that do not are excluded on purpose in `compound/site/build.py`: the news index, the private-companies index, two solar contact/registration forms, and `/stocks/okta/`. Okta is an uncovered stock page (no saved earnings profile, already in the earnings review queue), and these pages are designed to run without ads. No ad, consent or privacy settings were changed.

No substantive PR opened. These are dated operational records; no publication or deployment is attributed to engineering.

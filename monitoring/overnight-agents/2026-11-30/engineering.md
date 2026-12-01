# Engineering · 30 November 2026

## Technical SEO · review-only

Fetched the production tools directory, stocks directory, PIA calculator, Stripe private profile, Anthropic listed profile and Apple deferred-revenue article. All six returned HTTP 200, declared their own HTTPS canonical, had a unique title within the sample, one description and one H1, and appeared in the live sitemap. All 12 JSON-LD blocks across the sample parsed. No technical change was indicated by these checks. [Tools](https://compound.ie/tools/) · [Stocks](https://compound.ie/stocks/) · [PIA calculator](https://compound.ie/pia-calculator/) · [Stripe](https://compound.ie/companies/stripe/) · [Anthropic](https://compound.ie/stocks/ant/) · [Apple article](https://compound.ie/wealth/apple-deferred-revenue/) · [Sitemap](https://compound.ie/sitemap.xml)

## UX and conversion · review-only

All six pages declared a device-width viewport. HTML inspection found zero duplicate IDs, images missing alt attributes, or native buttons without text, title or ARIA labelling across the sample. Presence checks do not assess whether labels are descriptive in context. A fresh 360px layout test could not launch because the installed Chromium wrapper had no browser executable. GitHub reports a successful mobile audit on the latest verified site release preceding these checks. No changed layout or new visual result is claimed. [29 November production build and mobile audit](https://github.com/davidomarayt/compound/actions/runs/46295687045)

## Revenue optimisation · blocked

The 28 November connectivity record cites GA4 authentication failure and an expired AdSense reporting trial on 21 November. The next planned availability check is 5 December. No revenue query was repeated. Independently, all six production responses included the standard adsbygoogle.js loader and zero explicit data-ad-slot elements. The sample establishes loader presence only. Ad fill, revenue and consent interactions were not measured. No settings were changed.

No substantive PR opened. These are dated operational records on the publishing branch. No publication or deployment is attributed to engineering.

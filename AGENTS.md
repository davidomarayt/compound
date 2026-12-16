# Compound.ie editorial duplication check

## Site-wide advertising master switch (publisher instruction, 4 December 2026)

- `content/site.yml` → `adsense.enabled` is the authoritative site-wide switch. It is currently `true`: ads are on by default. Do not change it unless the publisher explicitly requests a site-wide change.
- `adsense.club_ad_free` independently enables the browser-local Club benefit after an accepted signup. Set it to `false` and publish to restore normal ads for Club readers and remove the offer; never change newsletter subscriptions. Keep consent and the site-wide master switch intact.
- When false, suppress all AdSense scripts and ad slots while preserving publisher/slot IDs and ads.txt. All publishing and verification workflows must respect this setting. The requirements below apply only when the master switch is enabled.

## Advertising from publication (publisher instruction, 11 November 2026)

- Enable standard site advertising immediately on every published article, including automated articles, and covered company profiles. Human editorial review status must not disable or delay advertising.
- Preserve existing consent/privacy controls and ad placements. Verify the rendered loader and configured slots; ad availability does not guarantee that Google fills every impression.
- Keep all fact-checking, originality, duplication, licensing and build checks. Keep truthful attribution and internal review records; never invent human approval, review dates or AdSense compliance.
- This instruction supersedes earlier pending-review/no-ads requirements in publishing workflows and runbooks.

Before proposing, writing or publishing any new article, evergreen guide, calculator, series chapter or company research piece:

1. Start with `EDITORIAL_TOPIC_INDEX.md` for a fast alphabetical lookup of published articles and calculators. Then check `CONTENT_INVENTORY.md` and search `data/content-inventory.json` for the requested title, search intent, close synonyms, audience question and related topics.
2. Check existing tools and embedded explanatory guides as well as editorial articles. A topic may already be covered by a tool, a guide, a chapter or an existing news article.
3. If existing content answers substantially the same user question, improve the original canonical page instead of publishing a competing article. Preserve established URLs and internal links.
4. If creating a new page for a genuinely distinct search intent, link it to other related guides and calculators, and use a relevant, non-repeated hero image. **For approved stock photography, set `hero_image_url`, `hero_image_alt`, `hero_image_credit`, `hero_image_source` and `require_pinned_hero: true` in front matter. Do not rely on only `image:`; `scripts/news_images.py` may otherwise replace it with an unrelated generic fallback. Check the actually rendered hero and social image on the live page.**
5. Earnings: never publish quarter-by-quarter article spam. Consolidate current and earlier fiscal-year quarterly results in each company's continuous stock research report, using actual company fiscal periods and confirmed reported numbers.
6. The inventory is generated from source by `python scripts/update_content_inventory.py`. The GitHub Actions inventory workflow regenerates it when content changes. When accuracy matters, check the live publishing files too: the inventory is a snapshot, not a substitute for validating publication status or factual claims.

This is a content *title and URL* catalogue, not evidence that all pages rank or have received organic traffic.

## Article cover photography policy (effective 16 October 2026)

- The publisher does **not** want AI-generated, synthetic, drawn, model-rendered or branded graphic/data article hero and social images (David, 16 December 2026: "I want proper accurate and relevant photos"). **Real photographs only; there is no graphic fallback.** Use genuine, topic-specific photography with a source and permission/licence appropriate for editorial reuse.
- **Quality bar: covers must be accurate, relevant, recent and sharp.** The photo must show the actual subject of the story (the person, place, building, product or event), not a stand-in. Photo taken or uploaded within the last ~4 years, at least 2400px wide originally, landscape. No unrelated building, "archival", file or generic stand-in photo, and no photo already used on another article. Archival photos only for a genuinely historic subject where the age is the point, labelled as such.
- **Where to look, in order:** (1) a recent photo of the actual subject from Wikimedia Commons, the organisation's press kit or another openly licensed source; (2) Unsplash via `python scripts/cover_photo.py search "<words>"` then `pin <slug> unsplash:<id> --alt "..."` (needs `UNSPLASH_ACCESS_KEY`, kept in project memory, never committed; the script triggers Unsplash's download endpoint and writes the credit/link front matter); (3) Pexels via `hero_image_url`. Try several search wordings (the place, the object, the person, the activity). LOOK at the photo before pinning it.
- If, after a real search, no accurate photo exists, do not publish a graphic: pick the closest accurate photo of the real subject area (e.g. the actual institution, street, vehicle type or product) or hold the article and flag it to David.
- Run `python scripts/cover_photo.py check <files>` on new articles; it flags archival, old, graphic or uncredited covers.
- Preserve the real subject and date. Never represent a photo as footage of a newer event.
- Include photographer/publisher credit, original source URL, licence/permission basis, accurate image alt text and corresponding Open Graph/Twitter image. Never scrape or republish unlicensed news-agency images.
- Fail build rather than substitute a generic calculator, desk, AI art or unrelated stock image. The Mag 7 publishing workflow enforces documentary photograph metadata before publication.

## Anthropic article imagery

- Apply this rule to manually written and scheduled Anthropic coverage. Exclude photographs depicting Dario Amodei from covers, in-article imagery and social previews, including archival and group photographs.
- Choose a distinct, licensed visual that directly relates to the story, such as a documentary photo of the listing venue, an Anthropic location or the infrastructure discussed. Verify the rendered cover and social crop before calling the article live.

## Required image QA for manually authored news

- Manually authored news must not silently reuse generic finance photos, calculators, desks, laptops, kitchens or unrelated stock images.
- Before publishing a new manual article, assign a unique, topic-specific cover and social image. Prefer an original illustration or an approved attributed photograph. For a custom local cover, set `image`, `social_image`, `image_alt`, `image_credit`, `image_source` and `require_pinned_hero: true`; ensure the asset actually exists before the news-image processor runs. Stock photos use the separately supported `hero_image_url` and approved credit fields.
- The pipeline must fail the build, rather than show a generic placeholder, if a required pinned image is absent or invalid.
- Verify the rendered article cover AND actual Open Graph/Twitter image after building, not just the markdown image description. These checks are part of publication, not optional polish.

## Sport finance desk

- `/sport/` covers the business, economics and personal-finance aspects of sport, with an Irish audience in mind, though international sport-finance stories with real search demand are also eligible. Cover club and league finances, athlete compensation, transfers and salary rules, broadcasting and sponsorship, sports companies, public funding, venue economics and the cost of participation. Do not publish general match reports, results or transfer rumours without a substantive financial angle.
- New dedicated coverage belongs in `content/sport/` with `pillar: sport`. For new articles, set `sport_category` to one of `football`, `gaa`, `rugby`, `golf`, `formula-1`, `tennis`, `boxing`, `mma`, `basketball`, `american-football`, `darts`, or `business`. The resulting canonical route is `/sport/<sport_category>/<slug>/`; preserve explicit or previously published canonical paths. Use `tags: [news, ...]` for timely news. Use the existing editorial photo and duplication rules, including a verified topic-specific pinned photo for manual news. Do not use generic sports or finance images as substitutes.
- Existing finance-related articles remain at their canonical routes and appear on the hub through explicit sports-finance tags such as `football-finance` or `sport-finance`. Do not duplicate or move existing coverage merely to populate the new hub.

- Each sport has its own generated category homepage. It becomes indexable and enters the sitemap when it has at least one published finance article; until then the page is accessible through navigation but marked noindex,follow. Keep financial examples clearly hypothetical and verify factual numerical claims before publication.

### Transfer-rumour "transfer money" pages (publisher instruction, 16 December 2026, trial)

- Plain transfer rumours are still not published. The exception is a "transfer money" page in `content/sport/` with `sport_category: football` (canonical `/sport/football/<slug>/`), allowed only when a rumour has checkable money figures: contract length and reported wage, the fee previously paid, club wage bill or financial rules, taken from a source read directly and clearly attributed.
- Name the rumour once, briefly, labelled "reported, not confirmed by either club", with the outlet named. Never state it as fact. The page is about the numbers: our own arithmetic of what such a deal would cost a club over the contract (fee plus wages), euro conversion at the dated ECB rate with the working shown, and what happens if the move does not happen.
- Check Google autocomplete for the player or club query first; no demand means skip. Skip any rumour with no checkable money figures.
- Maximum 2 a day, counted inside the news scanner daily cap of 5. Link to `/sport/football/how-football-transfers-work-financially/` and related pages.
- Before writing, check for an existing page for that player. If a move is later officially confirmed, update the same page instead of creating a second one.
- Trial: review in Search Console about 23 December 2026 before doing more.

### Sport category names and euro amounts (publisher instruction, 6 December 2026)

- Display plain sport/category names on navigation, directory cards and category homepages (Football, GAA, Rugby, Golf, Formula 1, Tennis, Boxing, MMA, Basketball, American Football, Sports Business and Darts). Do not mechanically append "finance" to every category name. Keep the financial/business editorial angle in descriptions, article topics and SEO context.
- For every new or updated sport article, provide approximate euro equivalents next to relevant foreign-currency prize money, salaries, purses, fees, costs, revenues, valuations and meaningful financial totals, including every relevant amount in payout/ranking/comparison tables. Keep the original currency and numerical figure intact; use an explicit EUR column or a concise parenthetical equivalent. Give the important euro equivalent in the introduction/standfirst where practical. Do not convert euro amounts again or imply that rounded conversions are actual take-home pay.
- Verify a dated official ECB euro reference rate (latest working day available on publication/update, or the appropriate explicitly dated historical rate). Cite the date and source, divide the foreign-currency amount by the corresponding units-per-euro rate, and clearly label conversions approximate. Preserve reported currency, period and confirmed/estimated/hypothetical distinctions; never invent a rate or convert percentages or non-monetary numbers. For historical comparisons, state whether all values are converted at one common reference date. On future substantive updates, refresh conversions consistently when appropriate and update the dated source. The ECB reference rates are illustrative and not transaction rates.

## SEO intelligence integration (publisher instruction, 6 December 2026)

- Before choosing a new evergreen article, guide, calculator or substantive update, consult `docs/seo-intelligence.md` and `docs/seo-editorial-priorities.md` alongside the existing content inventory. Apply the same-intent canonical update rule across Sport, Irish news, PIA, company research and all editorial desks. Fresh material news remains eligible subject to normal quality gates.
- When the owner supplies a private Search Console report, prioritise observed opportunities, but distinguish search impressions from total market volume, proposed keyword-to-page matches from actual page-filtered query evidence, and illustrative uplift from measured outcomes. No fresh data means no new metrics claims. Preserve original URLs and verify facts, metadata, sources and normal deployment checks.
- The repository is public: never commit private analytics exports, raw query data, private report/workbook files, exact internal performance metrics, account credentials or tracking reports. Only public-safe editorial topics, canonical URLs and proposed actions belong in the shared priority register.

## SEO intelligence and search demand (publisher-approved, 6 December 2026)

- Before planning new pages, read `docs/seo-intelligence.md` and `docs/seo-editorial-priorities.md` alongside the normal content inventory. Apply the relevant priorities to daily Sport, Irish money news, PIA, company research, evergreen and calculator work. Prefer a substantive update of the existing canonical when it satisfies the same search intent. New pages must solve a genuinely distinct problem.
- If a current private Search Console export or private opportunity register is available to the run, use it for topic selection, CTR opportunities and content decay. Record the reporting period, methodology and verified evidence privately. If the run cannot access fresh analytics, use the public-safe editorial worklist and normal current research; never invent metrics, keyword volumes, search positions, attribution or indexing outcomes.
- The CSV analysis is an offline planning tool, not a public endpoint. Do not commit raw exports, private query strings, analytics metrics, account credentials, derived rankings or private reports to this repository or rendered site. No build task reads private analytics. The public-safe worklist contains editorial tasks only, not performance data.
- Separate site totals, page-level rows, query-level rows, and date windows. Do not sum fragment/parameter variants into canonical totals, infer query-to-page relationships from independent exports, or treat a provisional suggested route as proof of indexing. Verify actual canonical routes and use page-filtered query data when available before major title/intent changes. Preserve canonical URLs, factual/source standards, medical/financial safeguards, photography requirements, the advertising master switch and deployment checks. Improve useful answers and internal links rather than keyword stuffing or mass duplication.

## Automation housekeeping rules (publisher-approved, 16 December 2026)

- **Search demand first.** Every automated writer (company, Irish news, PIA, news scanner, transfers) checks real search demand before writing a new page, for example Google autocomplete (`https://suggestqueries.google.com/complete/search?client=firefox&q=<words>`). No demand means update the existing canonical page or skip. Record the queries checked in the claim-check or ledger.
- **Audience: search demand, not Irish-only (publisher instruction, 16 December 2026).** Stories no longer need an Irish angle. UK, US and international money, business, markets, consumer and sport-finance stories are eligible when they have real search demand (for example UK inflation, UK broadband or energy price changes, US stocks). Judge on search demand generally, not Irish-only demand; check autocomplete without an Ireland qualifier as well as with one. An Irish angle is a plus, not a requirement. Write for the story's own audience (use GBP for UK readers, USD for US, with euro equivalents per the conversion rules) and never claim an Irish effect that is not verified. The Irish money news task keeps its Irish focus; this rule widens the news scanner writer and other desks. All other gates (primary sources, originality, duplication, covers, caps) are unchanged.
- **Ledger and record PRs must not pile up.** Put the ledger entry in the same PR as the article where the repo convention allows. Where a separate ledger or QA-record PR is needed, the run that opened it merges it itself once the exact head's `test` and `performance` checks pass, and says so in its reply. A run never ends with its own ledger PR left open without saying why.
- **Shared daily caps.** The news scanner writer (max 5 a day) and the confirmed-transfers writer (max 6 a day) read each other's ledgers under `monitoring/news-scanner/<Dublin date>.json` and never write the same story or deal twice. Company tasks never repeat a company or thesis from the last 14 days.
- **Retired automation.** The 2-hourly News Radar and the S&P 500 historical backfill schedules are retired; the 30-minute news scanner replaces the radar. Do not re-enable them.

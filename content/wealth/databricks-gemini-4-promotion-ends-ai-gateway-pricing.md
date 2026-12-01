---
slug: "databricks-gemini-4-promotion-ends-ai-gateway-pricing"
pillar: "wealth"
canonical_path: "/wealth/databricks-gemini-4-promotion-ends-ai-gateway-pricing/"
date: "2026-12-01"
research_checked: "2026-12-01"
publication_status: "published"
editorial_review_status: "pending"
author: "Compound Research"
social: {"enabled": false}
require_pinned_hero: true
title: "Gemini 4 on Databricks just doubled in price. What the end of a launch discount tests"
summary: "Databricks' 50% promotion on Google's Gemini 4 Argon and Carbon models ran to 30 November. Standard rates are twice as high. Here is what that means for customer bills, and for Databricks' bet on reselling other companies' AI models."
meta_description: "Databricks' half-price offer on Gemini 4 Argon and Carbon ended on 30 November. At its example rate, input goes from $2.50 to $5 per million tokens. What it tests."
tags: ["wealth", "company-research", "private-company", "company-databricks", "databricks", "artificial-intelligence", "cloud-economics"]
image: "/static/images/evergreen/databricks-gemini-4-promotion-ends-ai-gateway-pricing.jpg"
social_image: "/static/images/evergreen/databricks-gemini-4-promotion-ends-ai-gateway-pricing.jpg"
image_source: "https://commons.wikimedia.org/wiki/File:DatabricksBooth.jpg"
image_credit: "Raysonho @ Open Grid Scheduler / Scalable Grid Engine, 22 June 2023. Archival photograph, CC0 1.0 public domain dedication. Cropped and resized for display."
image_alt: "A Databricks exhibitor table with branded tablecloth and giveaways at a June 2023 event; archival photograph."
sources: [{"title": "Databricks, Proprietary foundation model serving pricing (DBU rates and promotion footnotes)", "url": "https://www.databricks.com/product/pricing/proprietary-foundation-model-serving"}, {"title": "Databricks, Foundation model serving pricing (how to convert DBU rates, $0.07 example)", "url": "https://www.databricks.com/product/pricing/foundation-model-serving"}, {"title": "Databricks release notes, November 2026 (Gemini 4 Carbon, budget webhooks)", "url": "https://docs.databricks.com/aws/en/release-notes/product/2026/november"}, {"title": "Databricks release notes, October 2026 (Gemini 4 Argon)", "url": "https://docs.databricks.com/aws/en/release-notes/product/2026/october"}]
---

[Databricks](/companies/databricks/) sells access to other companies' AI models through its own platform, alongside its data tools. Since October it has offered Google's newest Gemini 4 models at half price. That offer ended yesterday.

Databricks' pricing page says the rates it lists for **Gemini 4 Argon and Gemini 4 Carbon** "reflect a 50% promotion in effect through November 30, 2026. Afterward, the standard rates, twice those shown, will take effect." As of the morning of 1 December, the page still showed the promotional figures with that footnote, so the standard rate is the listed rate multiplied by two.

The models arrived recently. According to Databricks' release notes, Gemini 4 Argon became available on its Unity Gateway on 13 October 2026 and Gemini 4 Carbon on 10 November (Databricks notes that releases are staged, so some accounts get features later). For Carbon, the discount window was about three weeks.

## What the change means in dollars

Databricks charges for AI models in DBUs (Databricks Units). The final price is the DBU rate multiplied by a customer's price per DBU, which depends on the cloud, region and contract. Databricks' own worked example on its model pricing page uses **$0.07 per DBU** (AWS, US East). At that example rate:

| Gemini 4 Argon or Carbon, per million tokens | Promotional (to 30 Nov) | Standard (from 1 Dec) |
|---|---|---|
| Input (35.714 DBU promotional) | about $2.50 | about $5.00 |
| Output (178.571 DBU promotional) | about $12.50 | about $25.00 |
| Cached input read (1.786 DBU promotional) | about $0.125 | about $0.25 |

Customers who turn on regional data processing (data residency) pay a further 10% on these models, according to the same page.

To make it concrete, take a hypothetical internal assistant that reads 300 million tokens and writes 30 million tokens a month. At the example rate, that was about $1,125 a month on the promotion and becomes about $2,250 at standard rates. The figures are illustrative; a real bill depends on the customer's DBU price, caching and any committed-spend discount.

Nothing in a customer's code has to change for this to happen. The same API call simply costs twice as much from today.

## A pricing page full of expiry dates

The Gemini 4 discount is not the only promotion on the page. Databricks also lists:

- a 50% promotion on Gemini 3.6, 3.7 and 3.8 Flash running **to 31 December 2026**;
- a 20% promotional discount on several other Gemini models, not reflected in the table, that expires on **31 January 2027**;
- a note that rates for OpenAI's GPT-5.6 Sol reflected "OpenAI's promotional pricing" until 21 November.

That last footnote names who set the discount. The Gemini 4 footnote does not say whether the promotion was funded by Databricks, by Google, or shared. Databricks is privately held and does not publish how much of its revenue comes from reselling third-party models, so outsiders cannot tell who absorbs the cost.

## Why this matters for Databricks

Compound's reading is that the promotions are a customer-acquisition tool for the gateway. Databricks wants companies to call AI models from inside the platform where their data already sits, and pay for that through the same DBU bill. Cheap early access gets teams to build on a new model quickly.

The end of a discount is when that strategy gets tested. A team that adopted Gemini 4 only because it was half price on Databricks can now compare it at full price with Google's own channels, or with the many other models on the same gateway, including open models such as Kimi and GLM that Databricks also lists. Switching between models on the gateway is relatively easy. That makes the gateway convenient for customers, but it also means Databricks' AI resale revenue depends on convenience and data location rather than lock-in.

There is a less visible risk too: surprise bills. Databricks added a beta feature on 10 November that lets budget alerts trigger webhooks when spending thresholds are reached. A finance team that set a budget during the promotion should check that its thresholds still make sense now that the per-token price has doubled.

## What to check if your company uses it

1. **Find Gemini 4 Argon and Carbon usage** in your Databricks billing data and multiply November's DBU usage by two to estimate December.
2. **Check the Gemini Flash dates.** The 3.6 to 3.8 Flash discount ends on 31 December, so a similar step-up arrives in January.
3. **Re-run model comparisons at standard prices.** A model chosen at half price may no longer be the cheapest option that does the job.

Databricks remains private and has not published financial results for this business line. What the pricing page does show is that its AI gateway is now selling dozens of models with time-limited prices, and that each promotion's end is a small, public test of whether customers stay.

Related: our earlier coverage of [Databricks' cross-cloud data sharing](/wealth/databricks-cross-regulatory-cloud-sharing-governance-economics/) and [its always-on Genie agents](/wealth/databricks-always-on-genie-enterprise-agent-economics/).

*Archival photograph of a Databricks exhibitor table taken on 22 June 2023 by Raysonho @ Open Grid Scheduler / Scalable Grid Engine, via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:DatabricksBooth.jpg), dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). Cropped and resized. The photograph predates the pricing change described.*

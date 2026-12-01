---
slug: "anthropic-sonnet-4-5-retirement-migration-economics"
pillar: "wealth"
canonical_path: "/wealth/anthropic-sonnet-4-5-retirement-migration-economics/"
date: "2026-12-01"
research_checked: "2026-12-01"
publication_status: "published"
editorial_review_status: "pending"
author: "Compound Research"
social: {"enabled": false}
require_pinned_hero: true
title: "Anthropic retired Claude Sonnet 4.5 yesterday. Why the cheaper replacement is not a third cheaper"
summary: "Claude Sonnet 4.5 stopped working on Anthropic's own platforms on 30 November, its first big retirement as a listed company. The replacement's list price is a third lower, but a new tokenizer narrows the gap. What it means for customers and ANT."
meta_description: "Anthropic retired Claude Sonnet 4.5 on 30 November. Sonnet 5.5 is a third cheaper per token, but about 13% cheaper per text. What the switch means for ANT."
tags: ["wealth", "company-research", "company-anthropic", "stock-ant", "anthropic", "artificial-intelligence"]
image: "/static/images/evergreen/anthropic-sonnet-4-5-retirement-migration-economics.jpg"
social_image: "/static/images/evergreen/anthropic-sonnet-4-5-retirement-migration-economics.jpg"
image_source: "https://commons.wikimedia.org/wiki/File:AWS_-_Amazon_Web_Services_Office_in_Houston,_Texas_(46600198075).jpg"
image_credit: "Tony Webster, 31 March 2019. Archival photograph via Flickr and Wikimedia Commons, CC BY 2.0. Cropped and resized for display."
image_alt: "The AWS logo on the Amazon Web Services office at CityCentre Five in Houston, Texas, photographed in March 2019."
sources: [{"title": "Claude Platform docs, Model deprecations", "url": "https://docs.claude.com/en/docs/about-claude/model-deprecations"}, {"title": "Claude Platform docs, Pricing (model prices and tokenizer note)", "url": "https://docs.claude.com/en/docs/about-claude/pricing"}, {"title": "Claude Platform docs, Release notes (Opus 4.5 deprecation, 23 November 2026)", "url": "https://docs.claude.com/en/release-notes/overview"}, {"title": "Anthropic, PBC final prospectus (424B4), 19 November 2026", "url": "https://www.sec.gov/Archives/edgar/data/2130357/000162828026074944/anthropicpbc-424b4.htm"}]
---

On 30 November, Claude Sonnet 4.5 stopped answering requests on [Anthropic's](/stocks/ant/) own platforms. Any application still calling `claude-sonnet-4-5-20250929` through the Claude API, Claude Platform on AWS, Anthropic-managed Claude on Google Cloud or Microsoft Foundry now gets an error. It is the first retirement of a Claude model since Anthropic listed on Nasdaq as ANT on 19 November.

Model retirements are routine for AI companies. This one is worth a closer look for two reasons. Anthropic's own prospectus describes retirements as a business risk, and the price of the recommended replacement is not as simple as the rate card makes it look.

## What happened, and where the model still runs

Anthropic gave developers notice on 30 September and named Claude Sonnet 5.5 as the replacement. Its deprecations page says Anthropic gives "at least 60 days' notice" before retiring publicly released models, and the 30 September to 30 November window matches that minimum.

The retirement did not happen everywhere. The page says Sonnet 4.5 "is available as a deprecated model on Amazon Bedrock (bedrock-runtime)". Anthropic explains that partner-operated platforms, Amazon Bedrock and the Google-managed version of Claude on Google Cloud, "set their own retirement schedules". So a business that reached the model through AWS's own Bedrock service still has it for now, while a business that used Anthropic's API directly does not.

The next retirement is already scheduled. On 23 November Anthropic announced that Claude Opus 4.5 retires on **22 January 2027**, with Claude Opus 5.5 as the recommended replacement. Earlier this year the pattern was the same: Claude Sonnet 4 and Opus 4 were notified on 14 April and retired on 15 June, and Opus 4.1 was notified on 5 June and retired on 5 August.

## The replacement is cheaper, but by less than it looks

On Anthropic's price list, Sonnet 4.5 cost **$3 per million input tokens and $15 per million output tokens**. Sonnet 5.5 costs **$2 and $10**. That is a third less per token.

The same pricing page adds an important caveat. Claude 4.7 and later models use a newer tokenizer, the system that splits text into the units that are billed. Anthropic says it "produces approximately 30% more tokens for the same text", and that Sonnet 4.6 and earlier models use the old one.

Here is what that does to the cost of the same piece of text, using Anthropic's approximate 30% figure:

| | Sonnet 4.5 | Sonnet 5.5 |
|---|---|---|
| Tokens for a fixed amount of text | 1.0 million | about 1.3 million |
| Input cost | $3.00 | about $2.60 |
| Output cost (same text as output) | $15.00 | about $13.00 |

So for the same work, a customer moving from Sonnet 4.5 to Sonnet 5.5 pays roughly **13% less**, not 33% less. Anthropic says the exact increase in tokens "depends on the content and workload shape", so a customer's actual saving could be larger or smaller. These are list prices before caching, batch discounts or negotiated contracts.

For a customer that is still a price cut, and the newer model is meant to do more for the money. For Anthropic, the arithmetic is less painful than the headline price change suggests: list-price revenue for the same job falls by roughly 13% on this example, not by a third.

## What the prospectus says about retirements

Anthropic's final prospectus, filed with the SEC on 19 November, lists model retirements among its risk factors. It says safety, interpretability, alignment and welfare considerations "may lead us to limit or delay the deprecation of older models or to continue supporting legacy versions alongside newer releases". It says this creates trade-offs that "could adversely affect innovation velocity, infrastructure utilization, and revenue".

It also names the opposite risk. Customers "may resist migration to newer versions", and "any accelerated or forced deprecation could result in customer attrition, contractual disputes, or reputational harm".

In plain terms: keeping old models running ties up computing power that could serve newer ones, but switching them off too fast can lose customers. The 60-day notice period is short compared with OpenAI's stated minimum of six months for its generally available models, which puts Anthropic towards the faster end of that trade-off.

## Why the cloud channel matters for ANT shareholders

The prospectus says Claude is sold through all three big cloud providers and that, under a joint go-to-market approach, Anthropic contracts directly with customers "while paying a fee to each CSP" (cloud service provider). It says that where it uses cloud marketplaces, it is the principal and records revenue gross.

The Sonnet 4.5 case shows that the cloud partners also control part of the product lifecycle. On Bedrock, AWS decides when a Claude model is switched off. The prospectus does not break out revenue by model or by partner-operated platform, so investors cannot yet see how much Sonnet 4.5 demand had already moved to newer models or how much remains on Bedrock.

What to watch, in Compound's view:

- Whether Anthropic's first quarterly report as a public company comments on migration to Sonnet 5.5 and Opus 5.5, or on any revenue effect from lower per-token prices.
- Whether the Opus 4.5 retirement on 22 January also leaves the model running on Bedrock for longer.
- Whether the 60-day minimum notice changes now that Anthropic has public shareholders and large enterprise contracts.

For developers in Ireland and elsewhere, the practical step is simple. Anthropic's Console offers a usage export by API key and model; checking it for Opus 4.5 now gives about seven weeks to test the replacement.

Related: [what Anthropic's prospectus numbers show](/wealth/anthropic-ipo-2026-prospectus-numbers-valuation/), the [Fable and Mythos 5.2 pricing analysis](/wealth/anthropic-fable-mythos-52-pricing-routing-economics/) and the [December lock-up schedule](/news/anthropic-ipo-lockup-release-schedule/).

*Archival photograph of the Amazon Web Services office at CityCentre Five, Houston, Texas, taken on 31 March 2019 by Tony Webster, via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:AWS_-_Amazon_Web_Services_Office_in_Houston,_Texas_(46600198075).jpg) (originally on Flickr), [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/). Cropped and resized. The photograph illustrates Amazon's cloud business, through which Amazon Bedrock is offered, and predates the events described.*

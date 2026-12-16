---
title: "Databricks Lets Claude Code Run on Rival Models. What Does That Do to the Bill?"
seo_title: "Databricks Unity Gateway: Claude Code With GPT, Gemini, GLM and Kimi Costs"
slug: databricks-unity-gateway-claude-code-non-claude-models-cost
pillar: wealth
canonical_path: /wealth/databricks-unity-gateway-claude-code-non-claude-models-cost/
publication_status: published
date: '2026-12-16'
research_checked: '2026-12-16'
editorial_review_status: pending
author: Compound Research
social: {enabled: false}
summary: "Databricks said on 15 December that Unity Gateway translates Anthropic Messages API requests for GPT, Gemini, GLM, Kimi and DeepSeek models. Listed prices vary widely, and a cheaper token is not automatically a cheaper finished task."
meta_description: "Databricks Unity Gateway now lets Claude Code and other Messages API clients use GPT, Gemini, GLM, Kimi and DeepSeek models. Published list prices and a worked cost example, with limits."
tags: [wealth, company-research, company-databricks, databricks, artificial-intelligence, enterprise-software]
hero_image_alt: "Databricks booth at a trade event, photographed on 22 June 2023; archival photograph, not related to the December 2026 gateway change."
hero_image_credit: "Raysonho @ Open Grid Scheduler / Scalable Grid Engine via Wikimedia Commons, CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/). Archival photograph taken 22 June 2023; resized and cropped."
hero_image_source: https://commons.wikimedia.org/wiki/File:DatabricksBooth.jpg
require_pinned_hero: true
image: /static/images/evergreen/databricks-unity-gateway-claude-code-non-claude-models-cost.jpg
social_image: /static/images/evergreen/databricks-unity-gateway-claude-code-non-claude-models-cost.jpg
image_alt: "Databricks booth at a trade event, photographed on 22 June 2023; archival photograph, not related to the December 2026 gateway change."
image_credit: "Raysonho @ Open Grid Scheduler / Scalable Grid Engine, CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/), archival 22 June 2023; resized and cropped."
image_source: https://commons.wikimedia.org/wiki/File:DatabricksBooth.jpg
sources:
- title: Databricks — Platform release notes, December 2026 (15 December entries)
  url: https://docs.databricks.com/aws/en/release-notes/product/2026/december
- title: Databricks — Supported coding and work agents, including the supported-models table
  url: https://docs.databricks.com/aws/en/ai-gateway/coding-agent-supported-agents
- title: Databricks — Get started with coding agents (ug CLI, /model, usage limits)
  url: https://docs.databricks.com/aws/en/ai-gateway/coding-agent-quickstart
- title: Databricks — Foundation Model Serving pricing and DBU rates
  url: https://www.databricks.com/product/pricing/foundation-model-serving
- title: Anthropic — Claude API pricing
  url: https://platform.claude.com/docs/en/about-claude/pricing
- title: OpenAI — API pricing (GPT-6.3 Astra)
  url: https://developers.openai.com/api/docs/pricing
- title: Wikimedia Commons — Databricks booth photograph, capture date and CC0 1.0 dedication
  url: https://commons.wikimedia.org/wiki/File:DatabricksBooth.jpg
---

A coding agent and the model behind it used to come as a pair. On **15 December 2026**, [Databricks' release notes](https://docs.databricks.com/aws/en/release-notes/product/2026/december) said its Unity Gateway "translates Anthropic Messages API requests for supported GPT, Gemini, GLM, Kimi, and DeepSeek models". Coding agents and other clients that speak the Messages API can therefore use those models "in addition to Claude models". The same day, Databricks updated its supported-models table, which lists Claude Code working with all six families.

[Databricks](/companies/databricks/) is privately held and discloses no revenue for this feature, so we make no claim about its financial effect. The question for a buyer is simpler: if you can swap the model behind your coding agent in one command, which swap saves money?

## What Databricks documents

From the [supported-agents page](https://docs.databricks.com/aws/en/ai-gateway/coding-agent-supported-agents) and the [quickstart](https://docs.databricks.com/aws/en/ai-gateway/coding-agent-quickstart):

- **Claude Code** works with Claude Opus 5.5, Sonnet 5.5, Haiku 5.5 and Fable 5.2; GPT-6.3 Astra, 6.2 Sol, 6.1 Terra and 6 Luna; Gemini 4 Neon, Carbon and Argon, Gemini 3.8 Flash and 3.1 Pro Preview; GLM 5.4; Kimi K3; and DeepSeek V4.1 Flash (1017). "For Claude Code, Unity Gateway translates requests for non-Claude models."
- The table shows **Codex CLI** working with GPT, GLM, Kimi and DeepSeek models, but not Claude or Gemini. Availability also depends on region and cloud.
- Users start an agent with Databricks' `ug` command, switch models mid-session with `/model`, and can check personal and shared spend limits with `ug usage`.
- Databricks says choosing an open-source model "can reduce your coding agent costs".

A separate 15 December note says DeepSeek V4.1 Flash (1214) is now on the gateway in the us-west-2 region, with parallel tool calling to cut tool-call round trips. We could not find a price row for that version, so it is left out of the comparison below.

## What the models cost on paper

Databricks' [pricing page](https://www.databricks.com/product/pricing/foundation-model-serving) quotes rates in Databricks units (DBUs) per million tokens, and its worked example uses $0.07 per DBU for AWS US East. Using that example rate (the page notes prices vary by cloud, tier and region), the listed open-weight models come to:

| Model (Databricks pay-per-token) | DBU in / out per 1M | Input $ per 1M | Output $ per 1M |
| --- | --- | --- | --- |
| DeepSeek V4.1 Flash (1017) | 4.286 / 17.143 | $0.30 | $1.20 |
| GLM-5.3 | 20.000 / 62.857 | $1.40 | $4.40 |
| Kimi K3 | 42.857 / 214.286 | $3.00 | $15.00 |

The page does not list Claude or GPT rates, so for those we use each vendor's own list prices, which may differ from what you would pay through Databricks:

| Model (vendor list price) | Input $ per 1M | Output $ per 1M |
| --- | --- | --- |
| Claude Haiku 5.5 (prompts up to 100,000 tokens) | $0.10 | $0.50 |
| Claude Sonnet 5.5 | $2 | $10 |
| Claude Opus 5.5 | $4 | $20 |
| Claude Fable 5.2 | $8 | $40 |
| GPT-6.3 Astra (Standard, short context) | $8.00 | $40.00 |

Two things stand out. First, "open-weight" is not automatically cheaper: Kimi K3's listed rates ($3 and $15) are above Claude Sonnet 5.5's ($2 and $10), though below Opus 5.5's ($4 and $20). Second, the spread is enormous. DeepSeek V4.1 Flash's listed input price is 15% of Sonnet's (0.30 ÷ 2).

## A worked, hypothetical session

Suppose a coding agent session uses 2 million input tokens and 200,000 output tokens, with no caching. That is an invented workload for illustration, not a measurement.

| Model | Calculation | Cost |
| --- | --- | --- |
| DeepSeek V4.1 Flash (1017) | 2 × 0.30 + 0.2 × 1.20 | $0.84 |
| GLM-5.3 | 2 × 1.40 + 0.2 × 4.40 | $3.68 |
| Claude Sonnet 5.5 | 2 × 2 + 0.2 × 10 | $6.00 |
| Kimi K3 | 2 × 3 + 0.2 × 15 | $9.00 |
| Claude Opus 5.5 | 2 × 4 + 0.2 × 20 | $12.00 |
| GPT-6.3 Astra | 2 × 8 + 0.2 × 40 | $24.00 |

The session price differs by a factor of about 29 between the cheapest and the dearest row ($24.00 ÷ $0.84). That is why token price alone is a poor guide. The measure that matters is **cost per accepted change**: session cost divided by the share of attempts a reviewer accepts, plus the reviewer's time. A model that costs a quarter as much but needs four attempts to get one accepted change has no cost advantage. [Databricks' own coding-agent study](/wealth/databricks-coding-agent-retries-cost-per-task/) makes a related point about repeated attempts and rankings.

## Why the gateway matters commercially

Our interpretation: a gateway that makes the model replaceable moves the buyer's attention from the model to the layer that does routing, permissions and spending limits, which is where Databricks sells. It also means a coding agent's interface no longer guarantees spend with its model's maker in setups like this one. We have not seen a statement from Anthropic or OpenAI about this arrangement, and nothing we read says how Databricks' terms with either company treat it. For [Anthropic's listed shares](/stocks/ant/), no revenue effect is disclosed.

## What to check before relying on it

1. **Quality on your own repositories.** Translation between API formats can change tool-call behaviour. Databricks lists support, not equivalence.
2. **Real prices in your account.** Rates vary by cloud, region, tier and data-residency settings, and promotions end. See our note on [the Gemini 4 promotion ending](/wealth/databricks-gemini-4-promotion-ends-ai-gateway-pricing/).
3. **Caching.** Our table ignores cached-input prices, which can change the ranking for long sessions.
4. **Spend limits.** Databricks says `ug usage` shows personal and shared limits. Check who sets them and what happens at the cap.

*Compound Research; research checked 16 December 2026. Product facts are from Databricks' documentation, pricing pages and release notes as read that day; vendor prices are list prices and may change. The session costs are Compound arithmetic on a hypothetical workload, not measured results. Cover: archival Databricks booth photograph taken 22 June 2023 (CC0 1.0), not an image of the new feature. This is not investment advice.*

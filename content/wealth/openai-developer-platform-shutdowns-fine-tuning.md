---
slug: "openai-developer-platform-shutdowns-fine-tuning"
pillar: "wealth"
canonical_path: "/wealth/openai-developer-platform-shutdowns-fine-tuning/"
date: "2026-12-01"
research_checked: "2026-12-01"
publication_status: "published"
editorial_review_status: "pending"
author: "Compound Research"
social: {"enabled": false}
require_pinned_hero: true
title: "OpenAI switched off Agent Builder and Evals. Fine-tuning is next"
summary: "On 30 November OpenAI shut Agent Builder, its Evals dashboard and stored prompts. Self-serve fine-tuning jobs stop on 15 December. Here is what the clear-out says about where OpenAI wants developers to build."
meta_description: "OpenAI shut Agent Builder, Evals and stored prompts on 30 November, and new self-serve fine-tuning jobs stop on 15 December. What it means for developers and OpenAI."
tags: ["wealth", "company-research", "private-company", "company-openai", "artificial-intelligence"]
image: "/static/images/evergreen/openai-developer-platform-shutdowns-fine-tuning.jpg"
social_image: "/static/images/evergreen/openai-developer-platform-shutdowns-fine-tuning.jpg"
image_source: "https://commons.wikimedia.org/wiki/File:Pioneer_Building,_San_Francisco_(2019)_-1.jpg"
image_credit: "HaeB, 27 July 2019. Archival photograph, CC BY-SA 4.0. Cropped and resized for display."
image_alt: "The Pioneer Building in San Francisco's Mission District, which housed OpenAI's offices, photographed in July 2019."
sources: [{"title": "OpenAI API docs, Deprecations (feature and endpoint shutdowns, fine-tuning timeline)", "url": "https://developers.openai.com/api/docs/deprecations"}, {"title": "OpenAI API docs, Migrate from Agent Builder", "url": "https://developers.openai.com/api/docs/guides/agent-builder/migrate-from-agent-builder"}, {"title": "OpenAI API docs, Evals guide (shutdown notice and Promptfoo migration)", "url": "https://developers.openai.com/api/docs/guides/evals"}, {"title": "OpenAI, OpenAI to acquire Promptfoo, 9 March 2026", "url": "https://openai.com/index/openai-to-acquire-promptfoo/"}, {"title": "Claude Platform docs, Model deprecations (notice period)", "url": "https://docs.claude.com/en/docs/about-claude/model-deprecations"}]
---

Yesterday, 30 November, [OpenAI](/companies/openai/) switched off three parts of its developer platform at once. Agent Builder, its visual tool for wiring together AI agents, is gone. So are the Evals API and dashboard, which let developers score a model's answers against test cases, and the `/v1/prompts` endpoint that stored reusable prompt objects on OpenAI's servers. All three shutdowns were announced on 3 June, according to OpenAI's deprecations page.

The next step lands in two weeks. From **15 December 2026**, no organisation can create a new self-serve fine-tuning job. That cut-off was originally 6 January 2027 and has been moved forward.

Taken one at a time, each of these looks like housekeeping. Taken together, they show a company narrowing what it offers developers to a small number of things: its models, its code libraries, and ChatGPT itself.

## What closed, and what OpenAI says to use instead

OpenAI's own documentation gives a replacement for each product:

- **Agent Builder** → the open-source Agents SDK (agents built in code), or **ChatGPT Workspace Agents** (agents built by describing them in ChatGPT).
- **Evals API, dashboard, Datasets, prompt optimiser and graders** → **Promptfoo**, an open-source testing tool.
- **Stored prompt objects** → "Move prompts into code".

The migration guide for Agent Builder is blunt about the trade-offs. Using Workspace Agents requires "a ChatGPT Business, Enterprise, or Edu workspace". The guide also warns that "workflows with strong determinism at their core may not migrate faithfully to a workspace agent". In other words, a developer who drew a precise flowchart in Agent Builder may get something less predictable back.

Promptfoo is not a neutral third party. OpenAI announced on 9 March 2026 that it was acquiring the company and would integrate its testing technology into OpenAI Frontier, its enterprise agent platform, while continuing the open-source project. So the evaluation work moves from a free OpenAI dashboard to an OpenAI-owned open-source tool, with a paid enterprise version sitting inside Frontier.

## Fine-tuning is being closed in stages

Fine-tuning lets a customer train a version of an OpenAI model on its own examples. OpenAI has been closing it to new work gradually. According to its timeline:

| Date | What changed |
|---|---|
| 7 May 2026 | Organisations that had never run a fine-tuning job could no longer start one |
| 2 July 2026 | Organisations with no inference on a fine-tuned model in the previous 60 days lost the ability to train |
| 15 December 2026 | No organisation can create new self-serve fine-tuning jobs |

Existing fine-tuned models keep working until OpenAI retires the base model underneath them. That matters because the base models are retiring too. The same page lists GPT-5, GPT-5 mini, GPT-5 nano, o3 and o3-pro for shutdown on **11 December 2026**, with the GPT-6.x family as replacements, and says fine-tuned versions "follow the same shutdown schedule as their underlying base models".

## Why OpenAI might want fewer products

OpenAI is private and does not publish product-level revenue, so the motive below is Compound's interpretation, not a disclosed figure.

Every product a platform keeps alive costs engineers, support and, in the case of older models and custom fine-tunes, dedicated serving capacity. Retiring a visual builder, a free evaluation dashboard and a training service frees those resources for the newest models.

The replacements also point developers towards places where OpenAI can earn more per customer. Agent Builder was part of OpenAI's developer platform. Its suggested replacement for non-programmers is an agent inside a paid ChatGPT Business, Enterprise or Edu workspace. Developers who choose the code route instead keep paying per token, but on OpenAI's newest models rather than on a custom fine-tune of an older one.

There is a risk on the other side. Every forced migration is a moment when a customer re-tests its options. A team rebuilding an agent in the Agents SDK, or re-running its tests in Promptfoo, can point the same code at a competing model with relatively little extra work. OpenAI's notice periods are long (its policy promises at least six months before retiring a generally available model, against the 60 days [Anthropic](/stocks/ant/) promises for publicly released Claude models), but notice does not remove the cost of the rebuild.

## What a business using OpenAI should check now

For an Irish software firm or in-house team, three practical questions follow:

1. **Do you have any fine-tuning work planned?** If a new job has to run on OpenAI's self-serve service, it must start before 15 December.
2. **Which base model do your fine-tunes sit on?** If it is in the 11 December list, the custom model stops working with it.
3. **Did anything depend on Agent Builder, Evals or stored prompts?** Those calls stopped working yesterday. The migration guides describe the rebuild path, but OpenAI says the results should be validated before production use.

The underlying question for investors in AI companies is whether platform simplification raises revenue per customer faster than it raises the chance that customers leave. OpenAI's private status means outsiders cannot yet measure that. The dates are public; the outcome is not.

Related: our analysis of [OpenAI's shared ChatGPT usage allowance](/wealth/openai-chatgpt-shared-usage-allowance-codex-metering-economics/) and [the cost of an AI voice support call](/wealth/openai-voice-standby-cost/).

*Archival photograph of the Pioneer Building in San Francisco's Mission District, which housed OpenAI's offices, taken on 27 July 2019 by HaeB, via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Pioneer_Building,_San_Francisco_(2019)_-1.jpg), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Cropped and resized; the crop shares the same licence. The photograph predates the events described.*

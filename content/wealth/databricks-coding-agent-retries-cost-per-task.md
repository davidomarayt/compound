---
title: "Databricks Finds Coding Agents Improve With Retries. Do the Extra Attempts Pay?"
seo_title: "Databricks Coding-Agent Retries: Cost Per Successful Task"
slug: databricks-coding-agent-retries-cost-per-task
pillar: wealth
canonical_path: /wealth/databricks-coding-agent-retries-cost-per-task/
publication_status: published
date: '2026-12-03'
research_checked: '2026-12-03'
editorial_review_status: pending
author: Compound Research
social: {enabled: false}
summary: "Databricks' 3 December study finds that repeated attempts can change coding-agent rankings. A higher completion rate still needs to justify additional model, review and waiting costs."
meta_description: "Databricks' new coding-agent retry study changes model rankings. Examine the benchmark limits and calculate cost per successful task, including failed attempts."
tags: [wealth, company-research, company-databricks, databricks, artificial-intelligence, enterprise-software]
hero_image_alt: "Databricks chief executive Ali Ghodsi presenting at the Data and AI Summit on 16 June 2026; archival photograph, not the December coding-agent study."
hero_image_credit: "MockingBird45, via Wikimedia Commons, CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/). Archival 16 June 2026 photograph; resized and cropped, adaptation available under the same licence."
hero_image_source: https://commons.wikimedia.org/wiki/File:Databricks_CEO_and_co-founder_Ali_Ghodsi_presents_the_keynote_at_the_2026_Data_%2B_AI_Summit.jpg
require_pinned_hero: true
image: /static/images/evergreen/databricks-coding-agent-retries-cost-per-task.jpg
social_image: /static/images/evergreen/databricks-coding-agent-retries-cost-per-task.jpg
image_alt: "Ali Ghodsi at Databricks' Data and AI Summit in June 2026; archival photograph."
image_credit: "MockingBird45, CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/), archival 16 June 2026; resized and cropped under the same licence."
image_source: https://commons.wikimedia.org/wiki/File:Databricks_CEO_and_co-founder_Ali_Ghodsi_presents_the_keynote_at_the_2026_Data_%2B_AI_Summit.jpg
sources:
- title: Databricks AI Research Team — One attempt isn't enough, 3 December 2026
  url: https://www.databricks.com/blog/one-attempt-isnt-enough-letting-coding-agents-try-again-changes-leaderboard
- title: Databricks — Benchmarking coding agents on its codebase, 8 July 2026
  url: https://www.databricks.com/blog/benchmarking-coding-agents-databricks-multi-million-line-codebase
- title: Databricks — Coding-agent model selection and Smart Routing, current product limits
  url: https://docs.databricks.com/aws/en/ai-gateway/coding-agent-model-selection
- title: Databricks — Coding-agent cost controls, estimates and in-progress requests
  url: https://docs.databricks.com/aws/en/ai-gateway/coding-agent-costs
- title: Wikimedia Commons — Ali Ghodsi photograph, capture date and CC BY-SA 4.0 licence
  url: https://commons.wikimedia.org/wiki/File:Databricks_CEO_and_co-founder_Ali_Ghodsi_presents_the_keynote_at_the_2026_Data_%2B_AI_Summit.jpg
---

Letting an AI coding agent try again can change which model appears best. [Databricks' research published on 3 December 2026](https://www.databricks.com/blog/one-attempt-isnt-enough-letting-coding-agents-try-again-changes-leaderboard) makes that case with repeated attempts on two task sets. For a software buyer, the next question is economic: are the additional successful tasks worth the resources consumed by the attempts that succeed and those that still fail?

That question also matters to [Databricks' business](/companies/databricks/). A platform that helps customers choose models, measure outcomes and control spending could become more useful as AI work becomes more varied. A stronger benchmark result alone does not establish additional platform revenue or customer savings.

## What the experiment measures

The study gives agents **up to five total attempts**, continuing in the same workspace and stopping after success. Feedback says how many checks passed, without identifying which failed or why. The datasets contain **97 curated SWE-bench-Live tasks** and **100 internal Databricks Bench V2 tasks**.

On the public task set, Sonnet 5 starts nearly ten percentage points ahead of GPT-6 Sol; after repeated attempts, GPT-6 Sol finishes five points ahead. The tested GPT-6 configurations solve roughly **55–67% more tasks** by the fifth attempt than the first. That is a relative increase in tasks solved, not a gain of 55–67 percentage points.

Databricks reports detecting contamination for some recent models on the public benchmark and uses the last versions where none was detected. Its internal evaluation uses the latest models. These are bounded experiments, not a universal ranking of every current product or software task.

## A higher success rate can cost more per success

An evaluation should include the resources consumed by failures in its cost numerator. Otherwise, a model that spends heavily on unsuccessful work can look cheaper than it is.

Consider **100 hypothetical coding tasks**. The first attempt costs €100 in total and solves 60. Retrying the remaining 40 solves another 20. The following comparison changes only the aggregate cost of those retries; it is not Databricks pricing or a reconstruction of its experiment.

| Illustrative strategy | Total model cost | Tasks solved | Model cost per solved task |
| --- | ---: | ---: | ---: |
| First attempts only | €100 | 60 | €1.67 |
| Retry, adding €60 | €160 | 80 | €2.00 |
| Retry, adding €20 | €120 | 80 | €1.50 |

Both retry cases improve completion from **60% to 80%**. One raises average model cost per solved task; the other reduces it. With 20 extra successes, the additional model-cost break-even point is **€33.33**, or about €0.83 for each of the 40 retried tasks. Below that total retry spend, the average model cost per success falls.

This calculation excludes review, infrastructure and waiting time. It also does not determine the best business choice on its own. In the €60 case, each additional success costs **€3** in model spending. That may still be attractive if it avoids a much more expensive manual completion. A failed retry that delays urgent work may have the opposite effect.

## Token prices miss part of the workload

Databricks' [earlier July benchmark](https://www.databricks.com/blog/benchmarking-coding-agents-databricks-multi-million-line-codebase) provides useful historical context. It reported Sonnet 5 costing $2.09 per task against Opus 4.8's $1.94, despite Sonnet having a lower token price. Sonnet consumed more tokens and had a lower completion rate on those tasks. These are results from that dated experiment, not today's universal price comparison.

A retry policy adds another source of variation. Longer attempts can read more context, call more tools and create more material for a reviewer. The relevant comparison is therefore a complete strategy: model, surrounding software, feedback, attempt limit and human acceptance process.

Our suggested buyer measure is **total cost per accepted task**. Record all model and infrastructure spending for a comparable batch, add the cost of review and corrections, then divide by the number meeting a pre-agreed acceptance standard. Track remaining failures separately so that improving this ratio by abandoning difficult but valuable work does not appear to be a productivity gain.

## Databricks has a role in the decision, with limits

The company's [Smart Routing documentation](https://docs.databricks.com/aws/en/ai-gateway/coding-agent-model-selection) describes a beta capability for selecting models for coding subagents. Current support is limited: the documentation lists Claude Code support and says Codex Smart Routing is paused. Buyers should check the product configuration available to them before treating a research result as a deployable feature.

Its [cost-control documentation](https://docs.databricks.com/aws/en/ai-gateway/coding-agent-costs) also describes budgets and actions based on estimated spend. In-progress requests can finish after a threshold is reached, so a configured limit is not an exact final invoice cap. That matters when several expensive attempts are already underway.

Our interpretation is that model choice and monitoring can be commercially useful together. Customers need a way to discover which strategy works, keep it within an operating budget and revisit it as models and prices change. Our earlier coverage of [Databricks' expired Gemini promotion](/wealth/databricks-gemini-4-promotion-ends-ai-gateway-pricing/) shows why a measured strategy also needs a dated price assumption.

## The next pilot should test when to stop

For a small engineering team, the useful follow-up is a bounded trial on its own representative work. Keep acceptance criteria constant, record each attempt and measure the extra successes purchased by the next retry. A policy can then stop when another attempt is unlikely to justify its full cost, or escalate a valuable task to a person.

Databricks' study gives a reason to question rankings based on a single attempt. The stronger commercial evidence would pair completion gains with spending, review effort and elapsed time on the same workload. That is the evidence needed to turn a better solve rate into a credible operating decision.

*Research checked 3 December 2026. Benchmark and product claims are attributed to Databricks; the euro scenarios and commercial interpretation are Compound analysis. Cover: Ali Ghodsi photographed on 16 June 2026 by MockingBird45; the cropped photograph is available under CC BY-SA 4.0.*

---
title: "OpenAI's 24-Hour Persistent Reasoning Caps the Clock, Not the Bill"
seo_title: "OpenAI Persistent Reasoning: 24-Hour Limit and Token Cost"
slug: "openai-persistent-reasoning-24-hour-deadline-token-cost"
pillar: "wealth"
canonical_path: "/wealth/openai-persistent-reasoning-24-hour-deadline-token-cost/"
publication_status: "published"
date: "2026-12-15"
research_checked: "2026-12-15"
editorial_review_status: "pending"
author: "Compound Research"
social: {"enabled":false}
summary: "OpenAI's new persistent reasoning lets GPT-6.3 Astra work for up to 24 hours on one task. The limit is time, and OpenAI's own docs warn it can raise token use and cost, so buyers need a spending test."
meta_description: "OpenAI's persistent reasoning for GPT-6.3 Astra sets a 24-hour deadline, not a token budget. What the docs say, the listed Astra prices and how to test cost before scaling."
tags: ["wealth","company-research","private-company","company-openai","openai","artificial-intelligence","enterprise-software"]
hero_image_url: "https://upload.wikimedia.org/wikipedia/commons/thumb/5/54/OpenAI_OpenAI_on_a_phone.jpg/1280px-OpenAI_OpenAI_on_a_phone.jpg"
hero_image_crop_y: 0.5
hero_image_alt: "A smartphone screen showing the OpenAI name, photographed in June 2023; archival stock photograph, not a GPT-6.3 Astra screen."
hero_image_credit: "Focal Foto via Wikimedia Commons, CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/), 7 June 2023; resized/cropped."
hero_image_source: "https://commons.wikimedia.org/wiki/File:OpenAI_OpenAI_on_a_phone.jpg"
require_pinned_hero: true
image: "/static/images/evergreen/openai-persistent-reasoning-24-hour-deadline-token-cost.jpg"
social_image: "/static/images/evergreen/openai-persistent-reasoning-24-hour-deadline-token-cost.jpg"
image_alt: "A smartphone screen showing the OpenAI name, photographed in June 2023; archival stock photograph, not a GPT-6.3 Astra screen."
image_credit: "Focal Foto via Wikimedia Commons, CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/), 7 June 2023; resized/cropped."
image_source: "https://commons.wikimedia.org/wiki/File:OpenAI_OpenAI_on_a_phone.jpg"
sources: [{"title":"OpenAI API changelog — GPT-6.3 Astra and persistent reasoning beta, 11 December 2026","url":"https://developers.openai.com/api/docs/changelog"},{"title":"OpenAI API docs — Persistent reasoning","url":"https://developers.openai.com/api/docs/guides/persistent-reasoning"},{"title":"OpenAI API docs — Pricing","url":"https://developers.openai.com/api/docs/pricing"},{"title":"Wikimedia Commons — OpenAI on a phone, author, date and licence","url":"https://commons.wikimedia.org/wiki/File:OpenAI_OpenAI_on_a_phone.jpg"}]
---

Most AI pricing lets a buyer set a ceiling on how much thinking a task gets. OpenAI's newest option for developers sets a ceiling on time instead. The [OpenAI API changelog](https://developers.openai.com/api/docs/changelog) says persistent reasoning went into beta on **11 December 2026** with GPT-6.3 Astra, letting the model take "up to 24 hours per turn" to use tools, check its work and try another approach.

For a company building on the API, that is useful and slightly unnerving. A 24-hour clock is not a budget. OpenAI's own documentation says so.

## What persistent reasoning does

Per the [persistent reasoning guide](https://developers.openai.com/api/docs/guides/persistent-reasoning), the mode gives GPT-6.3 Astra "more time to work on a single task than it would typically spend, even at max reasoning effort". OpenAI points to tasks such as code migrations, game development or monitoring long-running jobs. The practical rules are:

- The only supported deadline is **"24h"**. Developers include OpenAI's hosted clock tool and leave reasoning effort unset. It cannot be combined with a fixed effort setting.
- It is a **beta** in the Responses API, and "the API may change".
- Time in the queue and time spent waiting for tools both count toward the deadline. A step already running can finish after the cutoff. If time runs out before the next step, the response comes back with a status of "incomplete".
- It is not supported with the Conversations API, the truncation parameter, or multi-agent in the Responses API.
- OpenAI recommends background mode for long requests.

Our earlier piece on the [GPT-6.3 Astra launch](/news/gpt-6-3-astra-release-features-chatgpt-2026/) covered the model's wider features. This article is only about what the new mode means for cost.

## The warning in the docs

The sentence that matters most for a finance team is short: "Persistent reasoning can increase token usage and cost." OpenAI suggests comparing output quality and token usage against a reasoning-effort setting "before making a decision on what to use at scale".

Nothing on the pages we read sets a token cap for the mode, or a separate price for it. Our reading is that usage is charged at the model's listed token rates, but OpenAI does not state this on those pages. As of our check on 15 December, the [pricing page](https://developers.openai.com/api/docs/pricing) lists GPT-6.3 Astra at **$8.00 per million input tokens, $0.40 per million cached input tokens and $40.00 per million output tokens** at the Standard speed tier. Fast mode is listed at twice those rates. The docs we read do not say how reasoning tokens are billed under this mode, so confirm that on a test invoice.

## What the arithmetic looks like

OpenAI does not say how many tokens a 24-hour run uses, and neither do we. The table below is a **hypothetical** at the listed $40 output rate. It ignores input tokens and is not a prediction.

| Output tokens in one task | Output cost at $40 per million |
|---:|---:|
| 1 million | $40 |
| 5 million | $200 |
| 25 million | $1,000 |
| 100 million | $4,000 |

A $200 task is cheap if it replaces a day of senior engineering time and expensive if it replaces a script. The point is the spread. Because the limit is hours rather than tokens, a team that does not measure could see a wide range between two jobs that look alike.

## A cost test before scaling

The sensible adoption path follows OpenAI's own advice, with numbers attached:

1. Pick 20 representative tasks with a known right answer, such as a migration with a test suite.
2. Run each at high reasoning effort and again with the 24-hour mode.
3. Record tokens, dollars, wall-clock time, success rate and human review minutes.
4. Compare the cost per **accepted** result, not per attempt. Check whether runs that end "incomplete" are billed for the tokens they used.
5. Set an internal spending alert per job before any wider rollout.

## What this means for OpenAI

Usage-based pricing gives OpenAI more revenue when customers hand it harder, longer jobs. It also makes customers' bills less predictable, which can slow approval in procurement-heavy firms. OpenAI is privately held and has not disclosed how many customers use the beta or what it adds to revenue, so we draw no revenue conclusion.

The company has built a feature that is easy to try and hard to budget. Whether it becomes a habit will depend on whether the extra tokens buy results that cost less than the human alternative.

Related reading: [GPT-6.2 Astra and Sol pricing](/news/openai-gpt-6-2-astra-sol-pricing-performance-2026/) and the [OpenAI company profile](/companies/openai/).

*Compound Research; research checked 15 December 2026. Product details and prices are from OpenAI's developer documentation on that date and may change. Cost tables are hypothetical illustrations, not OpenAI or customer data. OpenAI is privately held. This is not investment advice.*

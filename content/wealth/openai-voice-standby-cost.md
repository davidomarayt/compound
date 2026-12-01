---
slug: "openai-voice-standby-cost"
pillar: "wealth"
canonical_path: "/wealth/openai-voice-standby-cost/"
date: "2026-11-30"
research_checked: "2026-11-30"
publication_status: "published"
editorial_review_status: "pending"
author: "Compound Research"
social: {"enabled": false}
require_pinned_hero: true
title: "What does an eight-minute AI support call cost with OpenAI?"
summary: "OpenAI charges different rates for active and standby voice time. An eight-minute example shows how to measure the cost per support case a team actually resolves."
meta_description: "OpenAI charges different rates for active and standby voice time. An eight-minute example shows how to measure the cost per support case a team actually resolves."
tags: ["wealth", "company-research", "private-company", "company-openai"]
image: "/static/images/evergreen/openai-voice-standby-cost.jpg"
social_image: "/static/images/evergreen/openai-voice-standby-cost.jpg"
image_source: "https://commons.wikimedia.org/wiki/File:Femme_dans_un_centre_d%27appel.jpg"
image_credit: "Chifa79, 20 October 2017, archival photograph, CC BY-SA 4.0. Social crop under the same licence."
image_alt: "A customer-service worker in Tunisia assists callers using a headset in an October 2017 archival photograph."
sources: [{"title": "OpenAI API changelog, 19 November 2026", "url": "https://developers.openai.com/api/docs/changelog"}, {"title": "OpenAI, GPT-Live-1.1 model pricing", "url": "https://developers.openai.com/api/docs/models/gpt-live-1.1"}]
---

A customer calls to change a delivery address, then spends two minutes looking for the order number. The line is still open. For a company running [OpenAI's](/companies/openai/) voice model in a browser, the bill for those two minutes can depend on whether its application actually paused inference. Silence alone is an unreliable budgeting assumption.

OpenAI's 19 November API update lets developers configure standby for GPT-Live-1 and GPT-Live-1.1 WebRTC sessions. When inference pauses during inactivity, the call stays connected and can resume when someone speaks. The published GPT-Live-1.1 rate is **five US cents per active minute and two cents per standby minute**. That leaves two separate business decisions for a support operator. How cheaply can it keep a call open, and how often can it finish the customer's job?

## What eight minutes cost

Consider a hypothetical eight-minute browser call. If all eight minutes remain active, the model session costs $0.40. If five are active and three qualify for standby, it costs $0.25 plus $0.06, or **$0.31**. At 10,000 calls with exactly that pattern, the session bills would be $4,000 and $3,100 respectively. The $900 difference is the price of changing the state of 30,000 minutes, assuming the same call volume, duration and published rates.

| Eight-minute session | Active minutes | Standby minutes | Model session charge |
|---|---:|---:|---:|
| Active throughout | 8 | 0 | $0.40 |
| Brief pause | 7 | 1 | $0.37 |
| Three minutes paused | 5 | 3 | $0.31 |

Every minute shifted from active inference to qualifying standby saves three cents. Every minute **added** to a call already on standby costs two cents. The distinction matters when choosing between keeping the line open and ending a stalled interaction. Ending the session avoids additional model minutes but can make a caller start again. Standby buys continuity at a price the buyer can measure.

## Why cost per call can give the wrong answer

Suppose 1,000 calls each cost $0.31 in model time. If 800 cases are resolved without further support, that is about **$0.39 of session cost per resolved case** when the whole $310 bill is allocated across those 800 cases. At 600 resolutions, it rises to about $0.52. Both figures exclude human follow-up, software integration and the cost of completing the underlying transaction. Neither resolution rate is an OpenAI result.

A pilot should therefore match session records with the outcome in the support system. Did the amended order actually go through? Did the customer call back about the same problem? An apparently short, inexpensive call can simply move work into a second queue. This is a different budget from the token allowances discussed in our [analysis of ChatGPT's shared usage meter](/wealth/openai-chatgpt-shared-usage-allowance-codex-metering-economics/).

OpenAI says the new version improves pronunciation, accent consistency and transcription in multilingual conversations. A support team serving Irish customers could test that claim on its own place names, order references and product names. A correction that takes ten seconds during the call may be cheap. A confidently misheard address that enters a fulfilment system can be much more expensive. The model announcement does not quantify that downstream cost or establish any buyer's resolution rate.

## What to put in a purchasing trial

Start with one queue where completion is observable. Measure active and standby time separately, mark transfers and repeat contacts, and reconcile the resulting model charges to invoices. Also count backend operations and staff minutes. The model documentation gives GPT-Live-1 and GPT-Live-1.1 separate concurrent-session limits. A team planning for a busy hour should verify its own account limit before extrapolating from ten successful test calls.

For a buyer, the publishable price makes one part of the decision unusually transparent. The reason to keep a customer connected through a pause is the value of the case they can complete afterwards. That value has to be demonstrated in the buyer's operation.

*Archival photograph of a customer-service worker in Tunisia on 20 October 2017 by Chifa79, via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Femme_dans_un_centre_d%27appel.jpg), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Cropped social previews share the same licence. The photograph illustrates customer support and predates this API release.*

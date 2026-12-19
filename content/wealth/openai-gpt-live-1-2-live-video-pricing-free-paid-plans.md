---
title: "GPT-Live-1.2 Pricing: What OpenAI Charges for Live Video, and Why Free Users Don't Get It"
seo_title: "GPT-Live-1.2 Cost: $0.07 a Minute With Video, and Who Gets It"
slug: openai-gpt-live-1-2-live-video-pricing-free-paid-plans
pillar: wealth
canonical_path: /wealth/openai-gpt-live-1-2-live-video-pricing-free-paid-plans/
publication_status: published
date: '2026-12-19'
research_checked: '2026-12-19'
editorial_review_status: pending
author: Compound Research
social: {enabled: false}
summary: "OpenAI's GPT-Live-1.2, released on 18 December, lets ChatGPT see through a phone camera while it talks. In the API it costs $0.07 a minute with video against $0.05 for voice alone, the same voice price as the model it replaces. In ChatGPT, live video is reserved for paid plans. The pricing says more about OpenAI's strategy than the benchmarks do."
meta_description: "GPT-Live-1.2 costs $0.05 a minute for voice and $0.07 with live video in the OpenAI API. Live video in ChatGPT is for paid plans only; Free and Go get Quip. What it costs, and what it means for OpenAI."
tags: [wealth, private-company, company-research, company-openai, openai, artificial-intelligence]
require_pinned_hero: true
image: /static/images/evergreen/openai-gpt-live-1-2-live-video-pricing-free-paid-plans.jpg
social_image: /static/images/evergreen/openai-gpt-live-1-2-live-video-pricing-free-paid-plans.jpg
image_alt: "A hand holds a smartphone showing ChatGPT's voice conversation screen, with a coffee cup on a café table behind it, photographed on 30 March 2024. The photo shows an earlier version of ChatGPT voice, not GPT-Live-1.2."
image_credit: "Solen Feyissa via Pexels (Pexels licence, https://www.pexels.com/license/), taken 30 March 2024; cropped and resized."
image_source: "https://www.pexels.com/photo/chatgpt-voice-chat-on-phone-20870796/"
hero_image_alt: "A hand holds a smartphone showing ChatGPT's voice conversation screen, with a coffee cup on a café table behind it, photographed on 30 March 2024. The photo shows an earlier version of ChatGPT voice, not GPT-Live-1.2."
hero_image_credit: "Solen Feyissa via Pexels (Pexels licence, https://www.pexels.com/license/), taken 30 March 2024; cropped and resized."
hero_image_source: "https://www.pexels.com/photo/chatgpt-voice-chat-on-phone-20870796/"
sources:
- title: OpenAI — Introducing GPT-Live-1.2 with full-duplex video, 18 December 2026
  url: https://openai.com/index/introducing-gpt-live-1-2/
- title: OpenAI API — Pricing (GPT-Live), read 19 December 2026
  url: https://developers.openai.com/api/docs/pricing
- title: Pexels — ChatGPT voice chat on phone (Solen Feyissa, March 2024)
  url: https://www.pexels.com/photo/chatgpt-voice-chat-on-phone-20870796/
---

OpenAI's newest voice model can now watch as well as listen. **GPT-Live-1.2**, [released on 18 December 2026](https://openai.com/index/introducing-gpt-live-1-2/), lets ChatGPT see what a phone camera or shared screen shows while it talks, so it can walk someone through assembling furniture, translating a menu or filling in a form in real time.

The benchmarks in the launch post are OpenAI's own. The more useful numbers for anyone following [OpenAI](/companies/openai/) as a business are on its price list and in its plan rules. They show a company keeping the price of voice flat, charging a modest premium for video, and holding live video back as a reason to pay for ChatGPT.

## What it costs in the API

OpenAI's [API pricing page](https://developers.openai.com/api/docs/pricing), read on 19 December, lists three per-minute rates for `gpt-live-1.2`:

| GPT-Live model | Active audio | Active audio and video | Standby |
|---|---:|---:|---:|
| gpt-live-1.2 | $0.05 / minute | $0.07 / minute | $0.02 / minute |
| gpt-live-1.1 | $0.05 / minute | not offered | $0.02 / minute |

Source: OpenAI API pricing page. Sessions are billed per second.

OpenAI says the $0.07 video rate is made up of $0.05 for audio plus $0.02 for video, and that the extra two cents "applies only while the caller shares video". Backend model and tool charges are billed separately.

Three things follow from that table:

- **Voice did not get more expensive.** The new model's audio rate is the same five cents a minute as GPT-Live-1.1, which it replaces as the default. Any quality gain comes at no extra list price.
- **Video is a 40% premium, not a multiple.** A minute with the camera on costs $0.07 against $0.05 (0.02 ÷ 0.05 = 40%, our arithmetic). An hour of continuous video conversation would be $4.20, against $3.00 for voice alone.
- **The per-minute price is a floor.** OpenAI says the model "determines when to speak or when to delegate more complex reasoning tasks to our frontier models". Those backend calls, and any tools an agent uses, are charged on top. A developer cannot budget a video support agent from the per-minute rate alone.

A worked example, using OpenAI's published rates: a ten-minute call in which a customer shares their camera for six minutes while setting up a router would cost $0.50 for audio plus $0.12 for video, or **$0.62** in session charges, before backend model and tool costs. For how standby minutes change the bill on a support call, see our earlier [analysis of GPT-Live standby pricing](/wealth/openai-voice-standby-cost/).

## Who gets live video in ChatGPT

In ChatGPT itself, OpenAI has drawn a clear line between free and paid users:

- **Plus, Pro, Business and Enterprise** users get GPT-Live-1.2 as the default voice model, with live video and screen sharing on iOS and Android. OpenAI says it also powers voice in Codex and in calls with dots.
- **Free and Go** users get **GPT-Live-1.2 Quip**, a lighter version that OpenAI says is smarter than GPT-Live-1.1 and better at following instructions. The launch post does not offer live video or screen sharing on these plans.

OpenAI also says live video and screen sharing "are no longer powered by Advanced Voice, which we retired earlier this month".

That split matters commercially. Live video is the most visibly new thing in the release, and OpenAI has put it only on paid plans. It is a straightforward upgrade incentive: a free user who wants ChatGPT to look at a broken dishwasher has a reason to subscribe. Video conversations are also likely to cost more to serve than voice. OpenAI's own API pricing puts video 40% above audio, although API list prices are not a measure of OpenAI's internal costs, which it does not disclose.

What OpenAI has not said is how many people use voice, how many pay for it, or whether voice features change subscription conversion. Without those figures, the paid-only video decision is a signal of intent, not evidence of revenue.

## What customers say, and the limits

The launch post quotes several businesses testing GPT-Live-1.2 in the API. HubSpot said the model "successfully delegated 79 of 80 spoken requests" to its Breeze assistant for action in its CRM. Fin said it "reduced hallucinations in voice generation by an order of magnitude" and improved answer reliability by about 20% compared with GPT-Live-1.1. Sable said its AI agent timed browser clicks correctly 94% of the time in early tests. These are customer statements selected by OpenAI, from their own tests; Compound has not reproduced them.

OpenAI is also candid about weaknesses. With live video, it says, the model "may make mistakes, such as missing quick movements, misreading small text, or claiming you completed a step you actually skipped". For a business building a guided-repair or setup agent, that last failure is the costly one: an agent that tells a customer a step is done when it is not can turn a cheap call into a return or a repeat contact.

## The Irish angle

OpenAI added 15 new voices in ChatGPT, including English voices with UK, Indian, Australian and **Irish** accents, bringing the total to 41 voices across 11 languages. The API gains 10 new voices, for 40 in total, but OpenAI lists those as Turkish, Mandarin, Spanish, Korean, Egyptian Arabic and Indian English, so the new Irish voice appears to be a ChatGPT addition only. For Irish businesses considering voice agents, accent is a small but real factor in whether callers accept an automated line, and it is worth testing on local place names and addresses before committing.

## What would confirm or weaken the strategy

- **Confirm:** OpenAI or its customers report that live video lifts paid conversions or support-case resolution, or the per-minute API rates hold steady as competitors price their own live video models.
- **Weaken:** live video moves to free plans quickly (suggesting competitive pressure rather than an upsell), backend delegation turns out to dominate session costs, or reliability problems such as skipped-step errors keep businesses from deploying it on customer calls.

OpenAI is privately held and does not publish revenue by product, so none of this can yet be tied to its accounts.

*Compound Research; research checked 19 December 2026. Prices are OpenAI's published API list prices on 19 December 2026 in US dollars, excluding tax, and may change. Product details and customer quotes are from OpenAI's 18 December launch post; benchmark and customer claims are OpenAI's and its customers', not independently verified. Arithmetic is Compound's. This is not investment advice.*

*Cover: ChatGPT's voice conversation screen on a smartphone, photographed on 30 March 2024 by Solen Feyissa via [Pexels](https://www.pexels.com/photo/chatgpt-voice-chat-on-phone-20870796/) ([Pexels licence](https://www.pexels.com/license/)); cropped. It shows an earlier version of ChatGPT voice, before GPT-Live-1.2 and live video.*

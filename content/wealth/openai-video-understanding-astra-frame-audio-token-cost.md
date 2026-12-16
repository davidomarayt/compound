---
title: "OpenAI's New Video Tool Bills by the Frame. Here Is What a Minute of Footage Costs"
seo_title: "OpenAI Video Understanding Cost: GPT-6.3 Astra Frame and Audio Tokens"
slug: openai-video-understanding-astra-frame-audio-token-cost
pillar: wealth
canonical_path: /wealth/openai-video-understanding-astra-frame-audio-token-cost/
publication_status: published
date: '2026-12-16'
research_checked: '2026-12-16'
editorial_review_status: pending
author: Compound Research
social: {enabled: false}
summary: "OpenAI's 11 December video tool has no separate fee, but frames and audio are billed as input tokens. On OpenAI's own example settings, one fully read minute is about 49,700 tokens, and a long request can double the rate."
meta_description: "OpenAI's GPT-6.3 Astra video_read tool bills frames and audio as input tokens. Worked cost examples from OpenAI's docs, including the 272,000-token long-context cliff."
tags: [wealth, company-research, company-openai, openai, artificial-intelligence, enterprise-software]
hero_image_alt: "Glass-fronted office building at 1515 Third Street in San Francisco's Mission Bay, photographed on 15 June 2025, when it housed OpenAI's headquarters; archival photograph, not related to the December 2026 video tool."
hero_image_credit: "Coolcaesar via Wikimedia Commons, CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/). Archival photograph taken 15 June 2025; resized and cropped under the same licence."
hero_image_source: https://commons.wikimedia.org/wiki/File:1515_Third_Street.jpg
require_pinned_hero: true
image: /static/images/evergreen/openai-video-understanding-astra-frame-audio-token-cost.jpg
social_image: /static/images/evergreen/openai-video-understanding-astra-frame-audio-token-cost.jpg
image_alt: "Glass-fronted office building at 1515 Third Street in San Francisco's Mission Bay, photographed on 15 June 2025, when it housed OpenAI's headquarters; archival photograph, not related to the December 2026 video tool."
image_credit: "Coolcaesar, CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/), archival 15 June 2025; resized and cropped under the same licence."
image_source: https://commons.wikimedia.org/wiki/File:1515_Third_Street.jpg
sources:
- title: OpenAI API changelog, 11 December 2026 entries (video understanding tool, GPT-6.3 Astra)
  url: https://developers.openai.com/api/docs/changelog
- title: OpenAI — Video understanding guide, including "Estimate cost"
  url: https://developers.openai.com/api/docs/guides/tools-video-understanding
- title: OpenAI — API pricing (GPT-6.3 Astra text rates, audio understanding, built-in tools)
  url: https://developers.openai.com/api/docs/pricing
- title: OpenAI — Audio understanding guide (token counts per minute)
  url: https://developers.openai.com/api/docs/guides/audio-understanding
- title: Wikimedia Commons — 1515 Third Street photograph, capture date and CC BY-SA 4.0 licence
  url: https://commons.wikimedia.org/wiki/File:1515_Third_Street.jpg
---

On 11 December 2026, OpenAI added a `video_read` tool to its Responses API. [The changelog entry](https://developers.openai.com/api/docs/changelog) says it lets GPT-6.3 Astra "choose which parts of a video to inspect", and the model can revisit a segment to sample more frames or listen to the audio. The headline for a buyer is in the pricing notes: there is no separate fee for the tool. You pay for the frames and audio the model reads, as input tokens.

That sounds cheap until you do the arithmetic. This piece works through OpenAI's own example numbers to show what a minute of video costs if the model reads all of it, where the bill jumps, and what to measure before you build a product on it. [OpenAI](/companies/openai/) is privately held and has not published revenue for this feature, so nothing here is a claim about its business.

## What OpenAI has published

From [OpenAI's video understanding guide](https://developers.openai.com/api/docs/guides/tools-video-understanding) and [pricing page](https://developers.openai.com/api/docs/pricing):

- Only GPT-6.3 Astra currently supports video understanding.
- The pricing table lists video understanding as "Frames and audio", billed at "Model input rates", with "No additional fee per call".
- If the model reads the same segment twice, both reads count. Replaying an earlier result adds input to a request without a new read, and cached input may qualify for the cached rate.
- In OpenAI's client-read example, four frames of 768 × 432 pixels use "about 1,616 image tokens before compression", and two seconds of audio add 40 billable input tokens.
- The cost calculator uses Standard input rates for uncached frames and audio. Text input and model output cost extra.
- GPT-6.3 Astra Standard short-context rates are $8.00 per million input tokens and $40.00 per million output tokens. Above 272,000 input tokens, long-context rates apply "to the entire request": $16.00 input and $60.00 output per million.
- The [audio guide](https://developers.openai.com/api/docs/guides/audio-understanding) says OpenAI bills 20 input tokens per second, or 1,200 per minute, for audio.

## Turning the example into a per-minute figure

The 1,616 tokens for four frames works out at 404 tokens per frame (our arithmetic). The example's frames were sampled at 2 frames per second. OpenAI says requested frame rate, size and a `compression` value are returned in each read call, so real reads will vary. Using only the example settings, a fully read minute looks like this:

| Item | Calculation | Tokens |
| --- | --- | --- |
| Frames | 2 per second × 60 seconds × 404 | 48,480 |
| Audio | 20 per second × 60 seconds | 1,200 |
| **One minute, fully read** | | **49,680** |

At $8.00 per million input tokens, that is $0.397 per minute, about 40 cents (49,680 × 8 ÷ 1,000,000). It excludes your prompt text and the model's answer, and it is an upper bound under these settings because OpenAI says compression can reduce the context used for similar frames. The documentation does not say how compression changes the billed token count, so treat it as unquantified.

## Where the bill jumps

Because long-context rates apply to the whole request, a long recording that lands in one context window can cross a pricing line. All of the following are hypothetical, using the 49,680 tokens per minute above and input only:

| Video fully read | Input tokens | Rate used | Approx. input cost |
| --- | --- | --- | --- |
| 1 minute | 49,680 | $8.00 per million | $0.40 |
| 5 minutes | 248,400 | $8.00 per million | $1.99 |
| 6 minutes | 298,080 | $16.00 per million | $4.77 |
| 10 minutes | 496,800 | $16.00 per million | $7.95 |

The crossover is at 272,000 ÷ 49,680, or about 5.5 minutes. Going from five minutes to six adds 20% more footage but raises the input cost by about 140% ($1.99 to $4.77). The point is not that anyone will read every frame. It is that a design which sends whole recordings in one request pays a doubled rate once it passes the threshold, while one that asks for narrow windows can stay under it.

## The targeted-read case

OpenAI's own example of finding a price change in a long video involves inspecting about two seconds, "12:29 to 12:31", at two frames per second. That is four frames and two seconds of audio: 1,616 plus 40, or 1,656 tokens, about $0.013 at the Standard rate. Three such windows cost about four cents. The same arithmetic gives the practical lesson: the model choosing where to look is the cost control. The guide also tells developers to check the returned `video_read_call` for the time range, frame rate and resolution, so you can audit what was actually read.

## What to measure before you commit

1. **Tokens per read, from real responses.** Log the usage fields and the returned frame counts. Our figures come from one documented example.
2. **Repeated reads.** The guide says repeated reads of the same segment count each time. An agent that keeps revisiting a segment can cost more than the first read suggests.
3. **Where requests cross 272,000 tokens.** Test long recordings with and without chunking, and compare the cost and the quality of the answers.
4. **The rest of the request.** Output tokens at $40.00 per million are five times the input rate. A detailed answer about a short clip can cost more than the frames.
5. **Retention and location.** OpenAI says hosted processing uses a temporary copy and that a client-side option keeps the original file in your own storage, which matters for regional processing restrictions.

## Our read

Pricing video as ordinary input tokens makes the cost predictable for anyone who can count frames. It also means the bill follows how the agent behaves, not how long the video is. We would budget from measured reads on representative footage, set a ceiling per request, and treat the 272,000-token line as a design constraint. The per-minute numbers above are scenarios built from OpenAI's documentation, not measured customer costs.

Related reading: [OpenAI's 24-hour persistent reasoning and the token bill](/wealth/openai-persistent-reasoning-24-hour-deadline-token-cost/), [what GPT-6.3 Astra launched with](/news/gpt-6-3-astra-release-features-chatgpt-2026/) and the [OpenAI company profile](/companies/openai/).

*Compound Research; research checked 16 December 2026. Product and pricing facts are from OpenAI's documentation as read that day; token and cost examples are Compound arithmetic from those figures, and prices may change. Cover: archival photograph of 1515 Third Street, San Francisco, taken 15 June 2025 by Coolcaesar, available under CC BY-SA 4.0; it is not a picture of the new tool. This is not investment advice.*

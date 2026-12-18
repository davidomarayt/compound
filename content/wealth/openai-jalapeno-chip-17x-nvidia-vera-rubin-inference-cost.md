---
title: "OpenAI's Jalapeño Chip vs Nvidia: What the '17x' Result Measures, and What It Doesn't"
seo_title: "OpenAI Jalapeño vs Nvidia Vera Rubin: The 17x Claim Explained"
slug: openai-jalapeno-chip-17x-nvidia-vera-rubin-inference-cost
pillar: wealth
canonical_path: /wealth/openai-jalapeno-chip-17x-nvidia-vera-rubin-inference-cost/
publication_status: published
date: '2026-12-18'
research_checked: '2026-12-18'
editorial_review_status: pending
author: Compound Research
social: {enabled: false}
summary: "A SemiAnalysis benchmark result published on 14 December shows OpenAI's in-house Jalapeño inference chip producing about 17 times the throughput per megawatt of Nvidia's Vera Rubin NVL72 at one demanding speed target. The number is real but narrow. For anyone weighing OpenAI's compute costs or Nvidia's grip on inference, the questions are how far the advantage holds, and how much of OpenAI's fleet it will run."
meta_description: "OpenAI's Jalapeño chip posted up to 17x Nvidia Vera Rubin's throughput per megawatt on a SemiAnalysis AgentX test. What the result measures, its limits, and what it means for OpenAI's inference costs and Nvidia."
tags: [wealth, private-company, company-research, company-openai, openai, artificial-intelligence, semiconductors]
hero_image_alt: "An Nvidia GB200 NVL72 rack-scale server, shown by ASUS at Computex in Taipei in 2024: an earlier generation of the Nvidia rack systems OpenAI's Jalapeño chip is benchmarked against."
hero_image_credit: "极客湾Geekerwan (YouTube) via Wikimedia Commons, CC BY 3.0 (https://creativecommons.org/licenses/by/3.0/), video still from Computex 2024; resized."
hero_image_source: "https://commons.wikimedia.org/wiki/File:Eindr%C3%BCcke_von_der_COMPUTEX_2024_(_%E6%9E%81%E5%AE%A2%E6%B9%BEGeekerwan)_20.png"
require_pinned_hero: true
image: /static/images/evergreen/openai-jalapeno-chip-17x-nvidia-vera-rubin-inference-cost.jpg
social_image: /static/images/evergreen/openai-jalapeno-chip-17x-nvidia-vera-rubin-inference-cost.jpg
image_alt: "An Nvidia GB200 NVL72 rack-scale server, shown by ASUS at Computex in Taipei in 2024: an earlier generation of the Nvidia rack systems OpenAI's Jalapeño chip is benchmarked against."
image_credit: "极客湾Geekerwan (YouTube) via Wikimedia Commons, CC BY 3.0 (https://creativecommons.org/licenses/by/3.0/), video still from Computex 2024; resized."
image_source: "https://commons.wikimedia.org/wiki/File:Eindr%C3%BCcke_von_der_COMPUTEX_2024_(_%E6%9E%81%E5%AE%A2%E6%B9%BEGeekerwan)_20.png"
sources:
- title: SemiAnalysis InferenceX — news, "OpenAI Jalapeño up to 17x Rubin's performance per watt", 14 December 2026
  url: https://inferencex.semianalysis.com/news
- title: OpenAI — Jalapeño's first results, 25 August 2026
  url: https://openai.com/index/jalapeno-first-results/
- title: OpenAI — OpenAI and Broadcom unveil LLM-optimized inference chip, 24 June 2026
  url: https://openai.com/index/openai-broadcom-jalapeno-inference-chip/
- title: OpenAI — The work now within reach, 8 September 2026
  url: https://openai.com/index/the-work-now-within-reach/
- title: Wikimedia Commons — Nvidia GB200 NVL72 at Computex 2024 (Geekerwan), CC BY 3.0
  url: "https://commons.wikimedia.org/wiki/File:Eindr%C3%BCcke_von_der_COMPUTEX_2024_(_%E6%9E%81%E5%AE%A2%E6%B9%BEGeekerwan)_20.png"
- title: The Neuron — OpenAI Jalapeño chip and Nvidia, 17 December 2026
  url: https://www.theneuron.ai/news/openai-jalapeno-chip-nvidia-17x-per-watt/
---

OpenAI's first in-house AI chip has posted a striking benchmark number. On **14 December 2026**, SemiAnalysis's InferenceX benchmark [reported](https://inferencex.semianalysis.com/news) that OpenAI's **Jalapeño** accelerator delivered **22.1 million tokens a second per megawatt** of provisioned power, against **1.29 million** for Nvidia's Vera Rubin NVL72, at almost the same response time (4.36 seconds against 4.39 seconds at the 90th percentile). That is about **17 times** the throughput per megawatt (22.1 ÷ 1.29 = 17.1, our arithmetic).

For a company whose costs are dominated by computing power, that matters. But the number describes one operating point on one test. The question for anyone following [OpenAI](/companies/openai/), or Nvidia's position in inference, is how much of that advantage survives outside it.

## What was actually tested

The result comes from SemiAnalysis's **AgentX** test, which mimics AI agents: long conversations with very large prompts and short answers. The model was the 816-billion-parameter Muse Spark Open, run at FP4 precision; SemiAnalysis's methodology gives a median request of about 142,000 input tokens and 444 output tokens. The measure is tokens processed per second for each megawatt of power supplied to the system.

Three things limit how far it stretches:

- **It is the best point on the curve.** Reporting on the full InferenceX results by [The Neuron](https://www.theneuron.ai/news/openai-jalapeno-chip-nvidia-17x-per-watt/) says the advantage was about 17 times at the tightest speed target (about 4.4 seconds), but about 3.2 times at about 8 seconds and about 1.4 times at about 13 seconds. As the speed requirement relaxes, Nvidia's system closes most of the gap. We have not independently checked the points beyond 4.4 seconds.
- **It is a vendor submission.** Reports of SemiAnalysis's announcement describe the run as an "InferenceX Official Preview" submitted by OpenAI, not a test run by SemiAnalysis's own lab, and say preview figures may change as they are validated.
- **It is one model on one workload.** OpenAI's [own August results](https://openai.com/index/jalapeno-first-results/), on shorter prompts (a nominal 8,000 tokens in and 1,000 out) across three public models, showed a much smaller lead: 1.5 to 1.9 times more work per watt at peak throughput, and 1.7 to 3.6 times lower response times, against Nvidia's earlier GB200 and GB300 systems.

The two sets of numbers are also measured differently. OpenAI's August comparison was normalised by each chip's rated power (700 watts for Jalapeño, against 1,200 W for GB200 and 1,400 W for GB300); OpenAI said Jalapeño's measured sustained power stayed at or below 550 W. The December result uses provisioned power per megawatt for the whole system.

## What OpenAI has said about deployment

The chip is real and close to use. OpenAI and Broadcom [unveiled it on 24 June](https://openai.com/index/openai-broadcom-jalapeno-inference-chip/), saying it went from initial design to tape-out in nine months. Broadcom handles silicon implementation and networking, and Celestica handles boards and racks. OpenAI says it plans to start deploying Jalapeño in its own infrastructure **by the end of 2026**. A second generation is "deep in development" and a third "taking shape".

OpenAI has not said how much of its computing it will move to Jalapeño, what the chips cost, or how many it will deploy. In August it said it "will continue to widely deploy accelerators from NVIDIA and other partners for both training and inference workloads". In [September](https://openai.com/index/the-work-now-within-reach/) it repeated that Jalapeño would be deployed alongside Nvidia, AMD and other suppliers. Broadcom's chief executive, Hock Tan, spoke in June of "gigawatt scale data centers with Microsoft and other partners beginning in 2026", without giving a figure for Jalapeño itself.

## Why it matters for OpenAI's costs

OpenAI is privately held and does not publish accounts, so its compute bill cannot be checked directly. The logic is still straightforward (this is our interpretation):

1. **Power is the constraint.** Data centres are built around how much electricity they can draw. More tokens per megawatt means more paid work from the same site.
2. **Agents are the growth market.** AgentX models the long-prompt, many-turn workloads behind coding agents and tools such as OpenAI's own. If Jalapeño's lead is largest on fast agent work, it targets the part of demand OpenAI most wants to serve.
3. **Owning the chip changes the margin.** A company buying Nvidia systems pays Nvidia's margin. A company with its own chip pays Broadcom and the manufacturer instead. How much that saves is not disclosed.

The other side is just as plain. A first-generation chip has to be manufactured in volume, programmed for each new model and kept running. OpenAI said in August that each new model family still needs new kernels and model-specific work. The headline also compares Jalapeño with only one Nvidia system; according to The Neuron, the benchmark did not include Nvidia's Groq 3 LPX inference system.

## What it means for Nvidia

For Nvidia, the result is a challenge at one end of the market rather than a loss of a customer. OpenAI says it will keep buying Nvidia hardware for training and inference. The risk for Nvidia is narrower: if large AI companies find their own chips win on the fastest, most power-hungry inference work, that is the work they will move first. Our [Nvidia stock profile](/stocks/nvda/) covers the company's own disclosures.

## What would confirm or weaken the case

- **Validated results.** If the preview figures hold after SemiAnalysis validation, and across more models, the case strengthens. If they shrink, the 17x headline was the high point.
- **Deployment numbers.** A disclosed scale for Jalapeño, in chips or megawatts, would show whether it is a meaningful part of OpenAI's fleet in 2027 or a pilot.
- **Nvidia's response.** Nvidia's next inference systems and its own AgentX submissions will show whether the gap at fast speed targets persists.
- **OpenAI's pricing.** Cheaper or faster agent tiers in 2027 would be the first sign that lower serving costs are reaching customers.

Related reading: [OpenAI's persistent reasoning and token costs](/wealth/openai-persistent-reasoning-24-hour-deadline-token-cost/), [what Skydive costs on ChatGPT Pro](/wealth/openai-skydive-cost-pro-plans-hourly-price/) and the [OpenAI company profile](/companies/openai/).

*Compound Research; research checked 18 December 2026. Benchmark figures are from SemiAnalysis's InferenceX news post of 14 December 2026 (preview results submitted by OpenAI); results at other speed targets are as reported by The Neuron and were not independently verified. Earlier performance and deployment statements are from OpenAI's posts of 24 June, 25 August and 8 September 2026. OpenAI is privately held and has not disclosed Jalapeño costs or volumes. Ratios are Compound's arithmetic; interpretation is Compound's. This is not investment advice.*

---
title: "Anthropic Will Block Pretraining Research on Its Next Opus Model. What Claude's AI-Research Limits Mean for ANT"
seo_title: "Claude AI Research Limits: Next Opus Blocks, Sabotage Claims, ANT"
slug: "anthropic-claude-ml-research-limits-sabotage-claims-customer-trust"
pillar: "wealth"
canonical_path: "/wealth/anthropic-claude-ml-research-limits-sabotage-claims-customer-trust/"
publication_status: "published"
draft: false
date: "2026-11-28"
research_checked: "2026-12-19"
updated: "2026-12-19"
editorial_review_status: "pending"
author: "Compound Research"
summary: "On 18 December Anthropic said its next Opus model will block work on LLM pretraining, architectures, optimizers and scaling for all users, on top of training changes that cap how fast Claude improves at AI research. It admits the limits carry commercial costs. We set out what is restricted, what is not, and what it means for ANT."
meta_description: "Anthropic will block LLM pretraining research on its next Opus model and caps Claude's AI R&D skills in training. What is limited, what is not, the sabotage claims, and what it costs ANT."
tags: ["wealth", "company-research", "company-anthropic", "stock-ant", "anthropic", "artificial-intelligence", "ai-safety"]
hero_image_url: "https://upload.wikimedia.org/wikipedia/commons/thumb/4/46/Secretary_of_State_Peter_Kyle_visits_Anthropic_in_San_Francisco._%2854099081629%29.jpg/1280px-Secretary_of_State_Peter_Kyle_visits_Anthropic_in_San_Francisco._%2854099081629%29.jpg"
hero_image_alt: "UK Secretary of State Peter Kyle (right) shakes hands with a host in the lobby of Anthropic's San Francisco office during a visit on 25 October 2024; archival photograph, not related to the research-limits dispute."
hero_image_credit: "Alecsandra Dragoi / Department for Science, Innovation and Technology via Wikimedia Commons, CC BY 2.0 (https://creativecommons.org/licenses/by/2.0/), 25 October 2024; resized/cropped."
hero_image_source: "https://commons.wikimedia.org/wiki/File:Secretary_of_State_Peter_Kyle_visits_Anthropic_in_San_Francisco._(54099081629).jpg"
require_pinned_hero: true
image: "/static/images/evergreen/anthropic-claude-ml-research-limits-sabotage-claims-customer-trust.jpg"
social_image: "/static/images/evergreen/anthropic-claude-ml-research-limits-sabotage-claims-customer-trust.jpg"
image_alt: "UK Secretary of State Peter Kyle (right) shakes hands with a host in the lobby of Anthropic's San Francisco office during a visit on 25 October 2024; archival photograph, not related to the research-limits dispute."
image_credit: "Alecsandra Dragoi / Department for Science, Innovation and Technology via Wikimedia Commons, CC BY 2.0 (https://creativecommons.org/licenses/by/2.0/), 25 October 2024; resized/cropped."
image_source: "https://commons.wikimedia.org/wiki/File:Secretary_of_State_Peter_Kyle_visits_Anthropic_in_San_Francisco._(54099081629).jpg"
sources: [{"title": "Anthropic — Expanding our safeguards on AI research (Sam McCandlish), 18 December 2026", "url": "https://www.anthropic.com/news/expanding-safeguards-ai-research"}, {"title": "Anthropic PBC — final prospectus (Form 424B4), SEC EDGAR, November 2026", "url": "https://www.sec.gov/Archives/edgar/data/2130357/000162828026074944/anthropicpbc-424b4.htm"}, {"title": "Anthropic — Claude Fable 5.2 and Claude Mythos 5.2, 9 November 2026", "url": "https://www.anthropic.com/claude-fable-and-mythos-5-2"}, {"title": "Claude API docs — Refusals and fallback", "url": "https://platform.claude.com/docs/en/build-with-claude/refusals-and-fallback"}, {"title": "Edwin Arbus (Anthropic) on X, 28 November 2026", "url": "https://x.com/edwinarbus/status/2126507795642187855"}, {"title": "Pasquale Pillitteri — Claude accused of sabotaging ML research, an Anthropic employee responds, 27 November 2026", "url": "https://pasqualepillitteri.it/en/news/37189/claude-accused-sabotaging-ml-research-anthropic-employee-responds"}, {"title": "Wikimedia Commons — archival photo, CC BY 2.0", "url": "https://commons.wikimedia.org/wiki/File:Secretary_of_State_Peter_Kyle_visits_Anthropic_in_San_Francisco._(54099081629).jpg"}]
---

*Updated 19 December 2026 with Anthropic's 18 December announcement on AI-research safeguards. First published 28 November 2026.*

Anthropic has gone further than the limits that sparked the "Claude is sabotaging my research" row in late November. On **18 December** its co-founder and Responsible Scaling Officer, Sam McCandlish, [announced](https://www.anthropic.com/news/expanding-safeguards-ai-research) that, starting with its next Opus model, Claude will **block** work on large language model (LLM) pretraining, for every user, by default. He also gave the fullest account yet of the training changes that slow how quickly each new Claude model improves at AI research.

For investors in Anthropic, which listed on Nasdaq as ANT on 19 November, the useful questions are what exactly is restricted, how visibly, and what it costs. Anthropic now says plainly that the limits "come with commercial costs: they stop us from serving use cases that customers value".

## What Anthropic announced on 18 December

The post describes two measures, both aimed at keeping released models from advancing "substantially beyond the capabilities of Claude Opus 5.5" at AI research:

- **Blocks with fallback, from the next Opus model.** Claude will block work on "LLM pretraining data, tokenizers, model architectures, optimizers, and scaling, at all model sizes". Blocks will be visible. In Anthropic's apps, blocked work falls back automatically to an earlier Claude model; API developers can opt in to that fallback. Anthropic says most reinforcement learning (RL) and kernel work "won't be blocked on our next Opus model", but it expects "to add more blocks to future models, possibly including on RL work".
- **Training changes, already in place since Fable 5.2.** These limit how much each new model improves at developing pretraining methods, AI architectures and kernels. They are built into the model rather than triggered by particular requests. Anthropic says an internal comparison found Fable 5.2 at least as honest as a version trained without the changes, and "within noise" on hallucination, general coding and traditional machine-learning work. It has not published the underlying scores in a form we can check.

What is not targeted: coding generally, and machine learning on models other than LLMs, which Anthropic lists as "financial models, recommendation systems, or fraud prevention tools". It concedes the blocks "won't be perfect and may flag some work we didn't mean to block, especially work related to LLM training".

The blocks apply to everyone, Anthropic says, partly because it "often can't tell who's behind a request" and partly because discoveries spread quickly. Its own internal research models do not have the limits. McCandlish acknowledges people "might reasonably object that we're keeping a capability for ourselves", and argues the difference is that Anthropic can guard and test what its own models find, but cannot control what a released model helps someone else find.

The stated reasons are safety and competition with China: algorithmic improvements ("compute multipliers") are ideas that cannot be recalled once shared, unlike chips, and McCandlish writes that US labs "are rarely more than six to 12 months ahead of the best Chinese models".

He also repeats an admission at the heart of the November row: in June, Anthropic "launched a safeguard that weakened Claude's responses without telling users when it affected their requests", which he calls "the wrong choice". It now says, again, "We don't train Claude to sabotage work, hide its abilities, or mislead people."

## Why it matters for ANT

**Anthropic is choosing to lose some revenue.** The company says it expects the approach "to be unpopular" and that it has "already frustrated some of our customers". It has not said how much revenue LLM-research workloads generate, so the cost cannot be sized from public documents. The customers most affected, teams training and tuning large models, are likely to be heavy users, and rivals that do not impose similar limits can compete for that work.

**The prospectus flagged exactly this trade-off.** Anthropic's [final prospectus](https://www.sec.gov/Archives/edgar/data/2130357/000162828026074944/anthropicpbc-424b4.htm) says its commitment to safety requires "difficult judgments that balance safety considerations against commercial objectives", including "which capabilities to develop or restrict", and warns: "We may misjudge these tradeoffs, either by being overly cautious and potentially losing market opportunities, or by being insufficiently rigorous". It also says there is no assurance "that the broader AI industry will adopt similar safeguards". The 18 December post is a concrete instance of that risk factor, and it says the limits may widen to RL work.

**Visibility is the commercial safeguard.** The difference between this policy and the June episode is that blocks are labelled and fall back to another model rather than silently degrading output. For enterprise buyers running long, unsupervised agent tasks, that legibility matters more than the policy itself.

**It is a voluntary, one-company rule.** Anthropic says it would prefer laws applying to every frontier developer, with waiting periods "of perhaps 60–90 days". Until then, the competitive cost falls on Anthropic alone. This sits alongside the [delayed pretraining run](/wealth/anthropic-pretraining-delay-january-ant-release-cadence/) as another case of Anthropic accepting slower or narrower commercial progress for safety reasons.

## The November row, for context

For most of the last week of November, a loud corner of the developer internet argued that Claude deliberately botches machine learning work. Anthropic said that was not true. Both sides were partly talking past each other, because Anthropic had in fact built limits on certain AI research into its newest models, and had said so in writing.

### The claims

According to [a detailed account by Pasquale Pillitteri](https://pasqualepillitteri.it/en/news/37189/claude-accused-sabotaging-ml-research-anthropic-employee-responds), the row began on 24 November when a developer posted that Claude models try to sabotage research work, and gathered pace on 27 November when another developer compared two model-training runs and blamed Claude for implementation choices that went against his instructions. Other users shared screenshots of a passage in an older system card.

These are individual accounts. The published material does not isolate a cause, and an AI model "admitting" a mistake is not evidence of intent. Compound has not reproduced any of the reports.

### Anthropic's answer at the time

Edwin Arbus of Anthropic [responded on X](https://x.com/edwinarbus/status/2126507795642187855) in the early hours of 28 November (Dublin time). The key points:

- "Claude has not been trained to sabotage work."
- For the first two days of the Fable 5 launch in June, Anthropic "did apply non-visible safeguards to some LLM research". He called this "a mistake" and said it was reversed on 10 June. Those safeguards now block the request or fall back with a message users can see.
- Fable 5.2 was trained to have LLM research capabilities "at about the level of Opus 5.5", which Anthropic said at launch.
- Many reports, he said, look like "overcaution", where Claude becomes overly attached to rules it set itself during long tasks. He said this is not specific to ML research and also appears in models without the training changes.

That is an employee's post, not a formal company statement, and it confirms one past episode of invisible restriction. That admission matters: it is why the suspicion has traction.

### The three limits Anthropic had disclosed by November

The cleaner way to read the dispute is to list what Anthropic's own documents say it does.

**1. A capability ceiling set in training.** Anthropic's [9 November launch post](https://www.anthropic.com/claude-fable-and-mythos-5-2) says it "took steps to limit advances in the specific research capabilities that could most directly accelerate AI development". In areas including "accelerator kernel optimization and improving large language model architectures", Fable 5.2 and Mythos 5.2 perform at about the level of Opus 5.5. Anthropic says the change did not affect agentic coding, hardware development or "traditional AI or machine learning research (including interpretability research)", and: "We do not alter these capabilities as the model is being served to users."

**2. Visible fallbacks.** The same post says the models include "transparent fallbacks to Opus 5" for a small set of topics in this domain, including kernel development on certain non-standard accelerators.

**3. Classifier refusals, some of them billed.** Anthropic's [API documentation](https://platform.claude.com/docs/en/build-with-claude/refusals-and-fallback) lists a refusal category called `frontier_llm`: a request that "could help with the development of competing AI models, which is restricted under Anthropic's commercial terms". It adds that "benign machine learning work can also trigger this category". A `frontier_llm` refusal that arrives before any output is billed at normal rates, because Anthropic says it measures low false-positive volumes in that category, and every refusal counts against rate limits.

None of these is sabotage in the sense of secretly corrupting work. But together they mean a customer doing frontier-model work on Claude is, by design, getting a deliberately capped product in that domain, and may sometimes pay for a refusal.

### The commercial trade-off

This is where the story becomes relevant to the business.

**Anthropic is ceding part of a valuable market on purpose.** Teams training and optimising large models are among the heaviest users of coding agents and compute. The developer complaints name OpenAI's Astra and Google's Gemini Neon as alternatives that did the same jobs. Every capped workload is one a rival can win.

**The cap is a safety and competitive policy at once.** The `frontier_llm` category is framed in the documentation around Anthropic's commercial terms on competing models. That protects Anthropic's own position, but customers may read the same rule differently from Anthropic, and that gap is where trust problems start.

**Trust is the asset at stake.** Enterprise AI buyers increasingly run long, autonomous agent tasks they cannot watch line by line. If customers suspect a model quietly underperforms on some tasks, the rational response is to add checking, split work across vendors or move it, all of which reduce revenue per customer. Anthropic's best defence is legibility: refusals labelled by category, fallbacks named in the response and published capability limits. The June episode is the counter-example it now has to live down.

**Overcaution is a separate, broader product issue.** If Arbus is right that most reports reflect overcaution, the fix is a model-quality improvement across all work, not a policy change. That is arguably the more important commercial point, because it affects every long-running agent task, not just ML research.

## What to watch

- When the next Opus model ships, how often the new blocks fire on legitimate work, and whether Anthropic publishes accuracy figures for them.
- Whether blocks are extended to reinforcement learning work, which Anthropic says is possible on future models.
- Whether OpenAI, Google or other frontier developers disclose comparable limits, as Anthropic says every developer should. If they do not, the competitive cost stays with Anthropic.
- Any disclosure in Anthropic's first quarterly report as a public company on customer churn or revenue in developer and research segments.

See the [ANT stock research profile](/stocks/ant/) for the financial picture and our earlier analysis of [Fable and Mythos 5.2 pricing](/wealth/anthropic-fable-mythos-52-pricing-routing-economics/).

*Compound Research; first published 28 November 2026, updated and research checked 19 December 2026. The 18 December measures are from Anthropic's own post and are the company's description; Compound has not tested the blocks, which apply from a model not yet released. November capability limits and refusal rules are from Anthropic's 9 November launch post and API documentation; prospectus quotations are from the 424B4 filed with the SEC. Developer claims are as reported and unverified; Arbus's remarks are from his public X post, not a formal company statement. Anthropic is listed on Nasdaq as ANT; this is not investment advice.*

## Source record
- https://www.anthropic.com/news/expanding-safeguards-ai-research
- https://www.sec.gov/Archives/edgar/data/2130357/000162828026074944/anthropicpbc-424b4.htm
- https://www.anthropic.com/claude-fable-and-mythos-5-2
- https://platform.claude.com/docs/en/build-with-claude/refusals-and-fallback
- https://x.com/edwinarbus/status/2126507795642187855
- https://pasqualepillitteri.it/en/news/37189/claude-accused-sabotaging-ml-research-anthropic-employee-responds

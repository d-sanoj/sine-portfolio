---
title: "Gemini doubled its flagship API price yesterday — I priced three real jobs to see what it actually costs"
slug: gemini-price-doubled-real-cost
date: 2026-12-02
description: "Google doubled Gemini 4 Carbon and Argon API prices on December 1, so I counted the tokens on three real jobs and priced them on every tier, before and after."
tags: [Gemini, pricing, API, measurement, Google]
cover: img/cover.png
coverAlt: "Title card reading 'Gemini doubled its flagship API price yesterday.' Below it: Carbon and Argon, $2/$10 to $4/$20 per million tokens on December 1 — and every tier doubled with them."
---

![Title card reading "Gemini doubled its flagship API price yesterday." Below it: Carbon and Argon, $2/$10 to $4/$20 per million tokens on December 1 — and every tier doubled with them.](img/cover.png)

On December 1, Google doubled the API price of its two flagship Gemini 4 models, Carbon and Argon: $2 to $4 per million input tokens, $10 to $20 per million output tokens. The introductory rates that applied since launch ended on November 30. The headline is "2x" — but a doubled rate is not a doubled bill until you know what your work is made of. A bill is input plus thinking plus output, and thinking is billed at the output rate. So I took three real jobs — files from this blog's own repo, counted token by token — and priced them on every tier, before and after. The doubling is real, it lands on every meter, and the escape hatches are real too, just smaller than they looked on Monday.

## What changed

Every meter doubled, not just the headline rate:

| Meter, Carbon and Argon, per 1M tokens | Through Nov 30 | From Dec 1 |
| --- | --- | --- |
| Standard input | $2.00 | $4.00 |
| Standard output (incl. thinking) | $10.00 | $20.00 |
| Batch input / output | $1.00 / $5.00 | $2.00 / $10.00 |
| Flex input / output | $1.00 / $5.00 | $2.00 / $10.00 |
| Priority input / output | $3.60 / $18.00 | $7.20 / $36.00 |
| Cached input | $0.10 | $0.20 |

![Rate table for Carbon and Argon per million tokens, old beside new: Standard in $2.00 to $4.00, out $10.00 to $20.00; Batch in $1.00 to $2.00, out $5.00 to $10.00; Flex the same as Batch; Priority in $3.60 to $7.20, out $18.00 to $36.00; cached input $0.10 to $0.20. Every row is marked times two.](img/rates.png)

:::describe
Five rows, one per meter. Standard: input $2.00 to $4.00, output $10.00 to $20.00. Batch: input $1.00 to $2.00, output $5.00 to $10.00. Flex: the same as Batch. Priority: input $3.60 to $7.20, output $18.00 to $36.00. Cached input: $0.10 to $0.20. Each row carries a times-two mark.
:::

Two corrections to the version of this story that circulated on Monday. First, Batch and Flex did not "keep the old price". They doubled too — what they kept is their 50% discount against Standard, which is a different thing, and the next section prices it exactly. Second, this is a change to the Gemini Developer API's price list. It is not a change to the Gemini app or to Google AI subscriptions, which are sold by the month, not by the token.

Carbon is Google's most capable reasoning model, built for complex software engineering and long multi-step agent work; Argon is the efficient frontier reasoning model in the same family, announced September 30 and on the paid API since October 13, with an output limit of a million tokens in a single answer, up from 64,000. Both are paid-tier only — neither is on the free tier — and both carry the same price list.

## How I priced it

No API key, no model calls. I counted the tokens of three real inputs with OpenAI's cl100k_base tokenizer as a stand-in, because Google publishes no offline Gemini tokenizer and its own `countTokens` endpoint needs an API key. The counts are therefore estimates — Google's counter is authoritative and will differ somewhat — but every ratio in this post is exact, because the ratios come from the published rates, not from the counts. All dollar figures are rounded to the nearest cent.

Output tokens are the one thing I cannot measure, because a reasoning model's thinking cannot be known before it thinks. So the output side is shown as scenarios, labelled as such: the visible answer the job needs, plus 0, 5,000, or 20,000 thinking tokens. The input side is measured; the output side is a menu. The calculator that produced every number here is attached as a download, with the full results file, so you can re-price your own jobs the same way.

## Job 1: review yesterday's pull request

Yesterday's post went out as PR #54, and its three text files are now on main. A reviewer pasting them into Carbon would send 10,414 tokens — 5,114 for the post itself, 5,300 for the checker script — or 22,687 if they include the 12,273-token results JSON as well. Feeding the two files a reviewer actually reads costs $0.04 at the new Standard rate, $0.02 at the old one. That is the whole input story: four cents.

The rest of the bill is thinking, and thinking is billed at $20 a million:

| Review of PR #54 (10,414 in, 1,500 visible out) | Old Standard | New Standard | New Batch |
| --- | --- | --- | --- |
| No thinking | $0.04 | $0.07 | $0.04 |
| + 5,000 thinking tokens | $0.09 | $0.17 | $0.09 |
| + 20,000 thinking tokens | $0.24 | $0.47 | $0.24 |

The visible review — 1,500 tokens — costs $0.03 at the new rate. Five thousand thinking tokens cost $0.10, more than three times the answer itself. At 20,000 thinking tokens, $0.40 of the $0.47 total is thinking. The doubling doubles the thinking bill too, and thinking is the part you never see, cannot predict, and cannot skim past. If your agent work is reasoning-heavy, your bill was never 2x the input price — it was 2x everything, and the everything was mostly thinking already.

![Stacked cost bars for the PR review at the new Standard rate: the input slice stays at $0.04 while the output slice grows as thinking goes from 0 to 5,000 to 20,000 tokens. With no thinking the total is $0.07; with 5,000 thinking tokens it is $0.17; with 20,000 it is $0.47 — and the thinking slice is $0.40 of that $0.47.](img/thinking.gif){poster=img/thinking-poster.png}

*The same review, three thinking budgets. The input slice never moves — $0.04. Everything that grows is output, and almost all of it is thinking.*

## Job 2: summarise the whole blog

The second job is input-heavy, which makes it the cleanest read on the doubling: all 30 posts on this blog, 145,258 tokens, 594,016 characters. Feeding the whole archive to Carbon costs $0.58 at the new Standard rate, $0.29 at the old one. Add a 2,000-token summary on top and the totals are $0.62 with no thinking, $0.72 with 5,000 thinking tokens, $1.02 with 20,000.

Two things matter here more than the doubling. The first is the cache. The same 145,258 tokens, re-read from the implicit cache, cost $0.03 — a 95% discount on Gemini 4, for any matching prefix of 4,096 tokens or more, with no setup and no storage fee. The second is that this job does not need to be interactive. On Batch it costs $0.31, exactly the old Standard price, and the summary is the same summary a day later. Input-heavy work has two levers, cache and Batch, and both are bigger than the price change itself.

![Grouped bars for the three jobs' input-only cost at Standard: the PR review $0.02 to $0.04, the whole-blog summary $0.29 to $0.58, the million-token repo $2.00 to $4.00 — each exactly double, old to new.](img/jobs.png)

:::describe
Grouped bar chart, one group per job, old Standard rate beside new Standard rate, input tokens only. Reviewing yesterday's PR: 10,414 tokens, $0.02 old, $0.04 new. Summarising the whole blog: 145,258 tokens, $0.29 old, $0.58 new. Opening a million-token repo: 1,000,000 tokens, $2.00 old, $4.00 new. Every bar doubles exactly.
:::

## Job 3: open a million-token repo

The third job needs no tokenizer at all: a million input tokens is a million input tokens by definition. Opening that repo in Carbon costs $4.00 before the model writes a word, $2.00 before December. Re-reading it from cache costs $0.20. Ask it something ten times in a month and the arithmetic is $40.00 fresh against $2.00 cached — a 20x gap that has nothing to do with the price rise and everything to do with whether the prefix repeats.

The output side has one number worth knowing at this scale. A full million-token answer — the most Argon or Carbon can write in one run — costs $20.00 in output tokens alone. A million-token prompt plus a million-token answer is $24.00 now, $12.00 before — as a sum of two halves; in one run the two share a single 1,048,576-token window, so that exact combination can't occur, but the per-half prices are the point.

One qualification on the cache figures above: they assume a fresh request that repeats the whole prefix. A short follow-up in the same conversation recomputes a trailing 2,050-token window at the standard input rate, so the same re-read costs about $0.04 for the blog and about $0.21 for the repo instead of $0.03 and $0.20.

## The escape hatch, corrected

Here is the correction in full. Batch and Flex are 50% off Standard — and Standard doubled. So Batch today costs exactly what Standard cost in November, for any workload: the PR review with 5,000 thinking tokens is $0.09 on Batch now, $0.09 on Standard then; the whole-blog summary is $0.31 on Batch now, $0.31 on Standard then; the million-token repo, input only, is $2.00 on Batch now, $2.00 on Standard then. The escape hatch is real, but it is a refund of the increase, not an escape from it. You pay November's price for the inconvenience of waiting up to 24 hours, asynchronously, with your requests in a JSONL file.

Flex is the more interesting of the two for agent work, because it charges the Batch price through a normal synchronous call: 50% off, a 1-to-15-minute latency target, and the catch that requests are sheddable — preempted if standard traffic spikes. Google's own guidance points it at multi-step agentic workflows, where call N+1 depends on call N's answer and Batch's fire-and-forget shape does not fit. Priority is the other direction: $7.20 in and $36 out, about 80% over Standard, non-sheddable, for the calls that must not wait.

![Cost of the whole-blog summary, input plus a 2,000-token summary with no thinking, across tiers: old Standard $0.31, new Standard $0.62, new Batch $0.31, new Flex $0.31, new Priority $1.12. Batch and Flex today land exactly on November's Standard price.](img/tiers.gif){poster=img/tiers-poster.png}

*The same summary on five price tags. Batch and Flex today are November's Standard price, to the cent. Priority is the only tier that costs more than the new Standard rate.*

## The models that didn't move

Not everything doubled. Neon stayed at $3.00 in and $15.00 out, Hydrogen at $1.50 and $7.50, both with Batch and Flex at half those rates. For the whole-blog summary, input-only, the three models cost:

| Model, Standard input only, 145,258 tokens | Price |
| --- | --- |
| Carbon | $0.58 |
| Neon | $0.44 |
| Hydrogen | $0.22 |

![Bar chart of the whole-blog summary input cost at the Standard rate: Carbon $0.58, Neon $0.44, Hydrogen $0.22. Carbon doubled on December 1, from $0.29 in November; Neon and Hydrogen are unchanged.](img/models.png)

:::describe
Three bars, one per model, for the 145,258-token blog summary at the Standard input rate. Carbon: $0.58, doubled on December 1 from $0.29 in November. Neon: $0.44 at $3 per million input tokens, unchanged. Hydrogen: $0.22 at $1.50 per million input tokens, unchanged.
:::

Carbon costs a third more than Neon and more than twice Hydrogen on input, and the same ratios hold on output. The question the doubling forces is per-job, not per-month: is this the job where a wrong answer is expensive? A summary of my own blog is not. A root-cause debug across a large codebase, or a synthesis of a stack of PDFs where the answer goes into a decision, might be. The downgrade that saves the most money is not a tier — it is a model, and it was available before December at exactly the price it costs now.

## What else changed on December 1

The price rise shared the day with a quieter change. Google retired Gemini 2.5 Pro and 2.5 Flash on December 1, and requests naming them are now answered by newer models and billed at the newer models' rates: `gemini-2.5-pro` goes to `gemini-3.8-flash`, `gemini-2.5-flash` to `gemini-3.5-flash-lite`. For a 100,000-token prompt with a 10,000-token answer, a 2.5 Pro user paid $0.23 under the old 2.5 Pro rates; the same call answered by 3.8 Flash costs $0.11 in December — a price cut — and $0.23 again from January 1, when Flash doubles. A reroute is quieter than a shutdown: the code keeps running, the model string still says 2.5, and a different model answers. The breaking changes are in the details — `thinking_level` replaces `thinking_budget`, some sampling parameters are gone, prefilled turns are gone — so a call that worked on November 30 can fail or behave differently on December 1 without anything in your code changing.

And January 1 is already on the price list. Gemini 3.8 Flash and 3.6 Flash go from $0.75 in and $3.75 out to $1.50 and $7.50 — another doubling, printed on the same page. December is the month to check which of your calls still name a 2.5 model, and which of your bills will double again in thirty days.

## What a month of this costs

A daily habit at this scale is still cheap. One PR review every working day — 22 a month — with 5,000 thinking tokens, plus one whole-blog summary a week: $6.26 a month at the new Standard rate, $3.13 before, $3.13 on Batch today. The doubling matters when the habit scales. A team running a hundred of those reviews every working day pays $377.64 a month now, $188.82 before — and thinking is the largest share of that $188.82 increase, about $110 of it; the input adds about $46 and the visible answer about $33.

What to do about it, in order:

1. **Price your own jobs.** Count your tokens — the attached calculator does the arithmetic — and find out whether your bill is input, thinking, or output. Most teams have never looked.
2. **Move what can wait to Batch.** Evals, backfills, nightly jobs: November's price, 24-hour turnaround.
3. **Use Flex for sequential agent work that can wait minutes.** Same discount as Batch, through a normal synchronous call, as long as you can tolerate a shed request.
4. **Keep repeated prefixes cached.** Re-reading the same million tokens costs $0.20, not $4.00. On Gemini 4 the cache is implicit — same prefix, 4,096 tokens or more, no setup.
5. **Pick the model per job.** Neon and Hydrogen didn't move. Carbon is for the jobs where a wrong answer is expensive, not the default.
6. **Diary January 1.** Flash doubles then. And grep your code for `gemini-2.5-pro` and `gemini-2.5-flash` — a different model is answering those calls now.

## The catch

Four limits, stated plainly. First, the token counts are a stand-in tokenizer's counts, not Google's — treat the dollar figures as estimates and the ratios as exact. Second, the thinking numbers are scenarios, not measurements; your model's thinking budget is yours to set and to watch. Third, these are the December 2 list prices, and the page already prints the next change, on January 1 — re-check before you budget. Fourth, this is the Developer API. The Gemini app and Google AI subscriptions are separate products with their own prices, and none of this touches them.

The doubling is not the story. The story is that the price of a token was never the price of a job, and December 1 made the difference visible: thinking bills at the output rate, the cache is worth 20x, the tier you pick is worth 2x, and the model you pick is worth 2.7x. The rate doubled. Your bill is a choice.

## Downloads

- [gemini-cost.py](gemini-cost.py) — the calculator behind this post: the price table, the three jobs, and a one-line pricer for any token counts, model, and tier. Standard library only.
- [gemini-cost-results.json](gemini-cost-results.json) — every number in this post, as computed.

## Sources

- Google, "Gemini Developer API pricing" — [ai.google.dev/gemini-api/docs/pricing](https://ai.google.dev/gemini-api/docs/pricing) (read December 2, 2026; all current Carbon, Argon, Neon, Hydrogen, and Flash rates, tiers, and the January 1 Flash change).
- Google, "Gemini API optimization and inference" — [aistudio.google.com/docs/optimization](https://aistudio.google.com/docs/optimization) (read December 2, 2026; Flex and Batch terms, implicit caching at 95% off on Gemini 4, Priority at 75–100% over Standard).
- Google, "Context caching" — [aistudio.google.com/docs/caching](https://aistudio.google.com/docs/caching) (read December 2, 2026; the trailing 2,050-token window recomputed at the standard input rate on Gemini 4 follow-ups; 95% off cached input on Gemini 4).
- Google Cloud, "Gemini 4 Carbon" — [docs.cloud.google.com/gemini-enterprise-agent-platform/models/gemini/4-carbon](https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/gemini/4-carbon) (unified 1,048,576-token limit shared by input and output; long decodes extend output up to the window minus the input).
- Google, "Batch API" — [aistudio.google.com/docs/batch-api](https://aistudio.google.com/docs/batch-api) (50% of standard cost, target turnaround 24 hours).
- Google, "Introducing Gemini 4 Argon" (September 30, 2026), via Evermx — [evermx.com/case/gemini-4-argon-trusted-cyber-defenders](https://evermx.com/case/gemini-4-argon-trusted-cyber-defenders) (Fairwind Program first access, 1M-token output limit up from 64K, the footnote that $4/$20 would apply after the introductory period) and Convly — [convly.ai/gemini-4-argon/](https://convly.ai/gemini-4-argon/) (general availability on the paid API October 13, 2026).
- Maximem, "Gemini API Pricing 2026" — [maximem.ai/blog/gemini-api-pricing-2026](https://www.maximem.ai/blog/gemini-api-pricing-2026) (old $2/$10 rates through November 30, read from Google's pricing page December 1, 2026; Batch/Flex $1/$5).
- Agent Intelligence, "Google doubled Gemini 4 Argon and Carbon prices today" — [agent-intelligence.net/gemini-4-argon-carbon-price-doubles/](https://www.agent-intelligence.net/gemini-4-argon-carbon-price-doubles/) (old rates marked "through November 30, 2026", new rates "starting December 1, 2026").
- AI Vault, "AI API Changes December 2026" — [aivaultblog.com/blog/ai-api-price-increases-december-2026](https://www.aivaultblog.com/blog/ai-api-price-increases-december-2026) (every tier doubled, including Priority $3.60/$18 to $7.20/$36 and cached input $0.10 to $0.20).
- Foloya, "Gemini API Price Increase Dec 2026" — [foloya.com/gemini-api-price-increase-december-2026/](https://foloya.com/gemini-api-price-increase-december-2026/) (API-only scope; Batch/Flex $2/$10 from December 1).
- PromptWises, "Gemini 2.5 Pro and Flash Deprecated" — [promptwises.com/news/gemini-2-5-pro-flash-deprecated](https://promptwises.com/news/gemini-2-5-pro-flash-deprecated) (December 1 reroutes and the old 2.5 Pro price of $1.25/$10 for prompts up to 200,000 tokens) and "Which Gemini 4 Model to Use" — [promptwises.com/guides/gemini-4-models-compared](https://promptwises.com/guides/gemini-4-models-compared) (Neon and Hydrogen prices, Carbon in the app on AI Ultra only).
- Dev.to, "Your gemini-2.5-pro calls are answered by a different model now" — [dev.to/imveersolanki/your-gemini-25-pro-calls-are-answered-by-a-different-model-now-a-10-minute-check-43p9](https://dev.to/imveersolanki/your-gemini-25-pro-calls-are-answered-by-a-different-model-now-a-10-minute-check-43p9) (December 1 reroute table and the breaking API changes).
- The token counts and cost arithmetic behind this post — the counting script, the price table, and the full results — are attached as downloads: [gemini-cost.py](gemini-cost.py), [gemini-cost-results.json](gemini-cost-results.json).

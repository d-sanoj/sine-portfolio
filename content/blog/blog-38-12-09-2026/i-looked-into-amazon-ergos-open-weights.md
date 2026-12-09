---
title: "I looked into Amazon Ergo's 'open weights'. The smallest download is 626 GB."
slug: i-looked-into-amazon-ergos-open-weights
date: 2026-12-09
description: "Amazon's Ergo is open-weight, so I checked what it actually takes to download and run it. The smallest weights are 626 GB; this machine has 131 GiB free and no GPU."
tags: [research, open-weights, aws, llm]
cover: img/cover.png
coverAlt: "Title card reading 'I looked into Amazon Ergo's open weights. The smallest download is 626 GB.' Below it: 65 weight shards, 626 GB smallest download, 140 GB free disk (131 GiB), no GPU."
---

![Title card reading "I looked into Amazon Ergo's 'open weights'. The smallest download is 626 GB." Below it: 65 weight shards, 626 GB smallest download, 140 GB free disk (131 GiB), no GPU.](img/cover.png)

A LinkedIn post this morning listed six AWS re:Invent updates for AI engineers, and the first item was Amazon Ergo: "an open-weight model built for coding and agentic workflows." I took the word "open-weight" literally. A week ago I ran a downloadable model on this machine — a 4-billion-parameter agent, CPU-only, no GPU — and wrote about what it actually did. So the natural question was whether Ergo, also downloadable, would run here too.

It will not. Not because the weights are locked away — they are free, on Hugging Face, under a license anyone can read — but because the smallest download is 626 GB and this machine has 131 GiB of free disk and no GPU at all. This post is the check, not a run: what the weights are, what they weigh, what hardware they need, what the license actually says, and what the paid route would cost. I did not run Ergo. Nobody with a machine like this one can.

## What Ergo is

Amazon released Ergo on December 1, 2026, at re:Invent, from its Amazon Frontier Model Research team. The model card on Hugging Face describes it as a frontier open-weights model for software engineering and agentic workflows: a mixture-of-experts transformer with 1.1 trillion parameters in total, 55 billion active per token, 256 routed experts with 8 active per token plus one shared expert, a 1-million-token context window, and up to 128K tokens of output. It is text-only — Amazon's card says it cannot read images, screenshots, or diagrams — and it always reasons, which the card lists as a limitation for simple tasks because it spends output tokens on reasoning every time.

Amazon's own benchmark table on the card reports 74.2% on DeepSWE, 31.5% on FrontierSWE v2, 46.2% on Terminal-Bench 4.0, and 65.4% on its internal FMR-Bench AI SWE. The same table is worth reading in full, because it does not flatter Ergo everywhere: on DeepSWE, Kimi K3.1 Pro scores 77.9 against Ergo's 74.2, and on Terminal-Bench 4.0 Kimi scores 63.3 against Ergo's 46.2. Amazon's headline claim is that Ergo leads U.S. open-weights models on seven coding benchmarks; the table itself shows the lead is not on every row. One small discrepancy between Amazon's own sources: the Hugging Face card gives a June 2026 knowledge cutoff, while the Bedrock model card says May 2026.

None of those numbers is mine. I am reporting what Amazon's card says, because the point of this post is not to re-score the model. The point is what happens between "the weights are open" and "I ran it."

## The weights

The weights are on Hugging Face under the `Amazon-FMR` organisation, in three precisions. The model card's own table gives the download sizes:

| Precision | Repository | Download size |
| --- | --- | --- |
| MXFP4 | `Amazon-FMR/Ergo` | 626 GB |
| MXFP8 | `Amazon-FMR/Ergo-mxfp8` | 1.17 TB |
| BF16 | `Amazon-FMR/Ergo-bf16` | 2.22 TB |

There is also a fourth repository, `Amazon-FMR/Ergo-dspark`, a 6.48 GB draft model for speculative decoding. It is 3.24 billion parameters and five layers, and it exists to propose tokens that the real model then checks. It is not Ergo. Downloading and running it alone would not be running Ergo, and this post does not pretend otherwise.

The download itself is free of charge and needs no approval I could find: the card says the weights are available under the Amazon Ergo Open-Weights License, and the usual route is the Hugging Face CLI, `hf download Amazon-FMR/Ergo`. The repository lists 80 files, of which 65 are weight shards named `model-00001-of-00065.safetensors` through `model-00065-of-00065.safetensors`, alongside `config.json` and the license. I verified that file list against the Hugging Face API on December 8, 2026 — 80 files, 65 shards — and the script that did it is attached to this post as [check-ergo.py](check-ergo.py).

So the weights are open in the most literal sense: anyone can fetch them, free, with no account gate in front of the repository. The question is only what "anyone" needs to own next.

## The check I ran

I ran the script against this machine, the same virtual machine the Tulu run used last week: 4 CPU threads, 7.7 GB of RAM, no GPU. Here is its full output:

```
repo: Amazon-FMR/Ergo
files listed: 80
weight shards: 65
first shard: model-00001-of-00065.safetensors
last shard: model-00065-of-00065.safetensors
config.json present: True
LICENSE.md present: True
free disk on this machine: 140 GB
MXFP4 download (626 GB): DOES NOT FIT (4.5x free disk)
MXFP8 download (1170 GB): DOES NOT FIT (8.3x free disk)
BF16 download (2220 GB): DOES NOT FIT (15.8x free disk)
verdict: smallest download is 626 GB, free disk is 140 GB, this machine has no GPU. Cannot download it, cannot run it.
```

![Animation of check-ergo.py running: it lists 80 files and 65 weight shards, measures 140 GB of free disk, finds all three downloads do not fit, and concludes it cannot download or run Ergo.](img/check-run.gif){poster=img/check-run-poster.png}

Two notes on the numbers. First, the script reports free disk in decimal gigabytes — 140 GB — while `df` reports 131 GiB; they are the same space in different units. Second, the comparison is generous to Ergo: the 626 GB is only the download. Running it would need that much GPU memory plus room for the key-value cache and serving overhead, which is why the serving recipes ask for far more than 626 GB of GPU memory in total.

For scale, the model I ran last week was a 2.6 GB quantized file. Ergo's smallest download is about 241 times that size. The Tulu run fitted on this machine with room to spare; Ergo's weights do not fit on its disk at all, before any question of compute arises.

![Bar chart of download sizes on a log scale: DR Tulu 2 at 2.6 GB, Ergo MXFP4 at 626 GB, Ergo MXFP8 at 1,170 GB, Ergo BF16 at 2,220 GB. Ergo's smallest download is about 241 times the Tulu file.](img/download-sizes.png)

![Two bars: this machine has 140 GB of free disk (131 GiB), and Ergo's smallest download needs 626 GB — about 4.5 times the free space. The download does not fit.](img/disk-fit.png)

## What it actually takes to run

The SGLang cookbook, which Amazon links from the model card as a day-one serving option, publishes a table of minimum GPU footprints for each checkpoint. The smallest entry in that table is the one that matters:

| Checkpoint | Download size | Minimum GPU footprint |
| --- | --- | --- |
| MXFP4 | 626 GB | 4× GB300, 8× Vera Rubin / B300 / B200 / GB200, or 2× DGX Station (host-backed) |
| MXFP8 | 1.17 TB | 8× GB300 / B300 / GB200 / B200 |
| BF16 | 2.22 TB | 16× GB300 / B300 / GB200 / B200 |

The cookbook's single-node starting point is one node with four GB300 GPUs, holding about 147 GiB of weights per GPU. The one concession to smaller setups is two DGX Stations with host-backed experts — still two workstation-class machines linked over 400G RDMA, and capped at a 32K-token context instead of the full 1M. There is no laptop option, no single-GPU option, and no CPU option in the cookbook at all.

That is the honest shape of "open weights" for a frontier model in 2026: the weights are public, and the hardware floor is a datacenter node. An individual with a laptop or a small cloud VM can read the license, download nothing, and run nothing. The openness is real — it is not openwashing, the files are genuinely there — but it is openness for organisations that already own the hardware, not for a single developer.

![The minimum GPU footprint for each Ergo checkpoint, from the SGLang cookbook: MXFP4 needs 4x GB300 or 8x B200-class GPUs, MXFP8 needs 8x, BF16 needs 16x. The smallest non-datacenter option is 2x DGX Station, capped at 32K context.](img/hardware-ladder.png)

## The license's sharp edge

The license is free of charge and broad: use, run, deploy, copy, fine-tune, modify, distribute, sublicense, and sell copies of the model, subject to its conditions and an acceptable use policy. It is also a custom Amazon license, not an open-source license, and two of its conditions are worth reading rather than summarising from memory.

Section 3 says that if a licensee — or any of its affiliates — operates a Model as a Service business and the aggregate gross revenue of the licensee and its affiliates exceeds US$20,000,000 during any consecutive 12-month period, the licensee must enter into a separate written agreement with Amazon before offering the model, or any customised version of it, as part of that business. "Model as a Service business" means giving third parties access to models for inference or fine-tuning via an API or hosted endpoint, where the third parties control the inputs and receive the outputs. The same section exempts internal use, research, and using the model as a component inside the licensee's own product — the clause bites resellers of hosted access, not someone running Ergo inside their own product.

Section 4 forbids using Ergo to attempt to reverse-engineer or reconstruct the data used to train it. The acceptable use policy attached as Exhibit A adds the usual prohibitions — illegal activity, disinformation, harassment, infringing intellectual property, circumventing safety measures — and says Ergo is not intended for people under 18 or for high-risk uses under the EU AI Act.

None of this affects a hobbyist who downloads the weights. It matters to anyone planning a business on top of them, and it is the part of "open weights" that a download size alone does not capture: the weights are free, but the permission to sell access to them at scale is conditional.

## The paid door

There is a way to use Ergo without owning the hardware: Amazon Bedrock. The model card lists it at $1 per million input tokens, $0.03 per million cached input tokens, and $3 per million output tokens, at over 400 output tokens per second, with zero data retention — Amazon does not store prompts or outputs, and never uses them to train models.

I did not use it. I am not paying for API access for this post, so there is no run to report and no Bedrock bill to show. What I can say, as an estimate from the published rates rather than a measurement, is what a small evaluation would cost: five coding tasks at roughly 20,000 input tokens and 10,000 output tokens each would be about 100,000 input tokens ($0.10) and 50,000 output tokens ($0.15) — around $0.25 in total. That is arithmetic from the price list, not a charge I incurred, and the real cost would move with how much the model reasons, since Ergo always reasons and reasoning consumes output tokens.

The price is not the obstacle for a post like this. The obstacle is the principle this blog has held since the Gemini post: do not present a run that did not happen. A Bedrock run I did not do cannot anchor a post about running Ergo, however cheap it would have been.

## What "open weights" means here

Put the two models from my last two weeks side by side. DR Tulu 2: 4 billion parameters, a 2.6 GB file, runs on a CPU-only VM with 7.7 GB of RAM. Amazon Ergo: 1.1 trillion parameters, a 626 GB download at its smallest, needs four datacenter GPUs as a starting point. Both are "open weights." The phrase covers both, and that is exactly why it needs unpacking every time it appears.

Ergo's openness is genuine in the ways that matter for research and for large organisations: the weights are downloadable, the license permits fine-tuning and redistribution, and the serving recipes are published on day one. It is not openness in the sense of "you can try this at home." For a single developer, the practical effect of Ergo's release is the Bedrock API and the benchmark table — both useful, neither a local run.

That is also why the LinkedIn post that started this is worth reading carefully rather than resharing. "An open-weight model built for coding and agentic workflows" is true. It is also the kind of true that invites the wrong inference — that the model is now in reach — unless someone checks what the weights weigh. I checked. They weigh 626 GB, and my machine has 131 GiB free.

## Method and sources

Everything in this post was checked on December 8, 2026, from primary sources, except where labelled as an estimate:

- The starting point was Harika Satti's LinkedIn post "6 AWS re:Invent AI updates for AI engineers," published December 8, 2026, whose first item is Amazon Ergo.
- Model facts, benchmark table, download sizes, and Bedrock pricing are from the model card at [Amazon-FMR/Ergo on Hugging Face](https://huggingface.co/Amazon-FMR/Ergo), read December 8, 2026.
- The file list — 80 files, 65 weight shards — was counted from the Hugging Face API the same day, by the attached [check-ergo.py](check-ergo.py). The download sizes in the tables are the card's own figures; the API does not return file sizes, so the 626 GB figure is the card's, cross-checked against the SGLang cookbook, which lists the same number.
- Minimum GPU footprints are from the [SGLang cookbook for Ergo](https://docs.sglang.io/cookbook/autoregressive/Amazon/Ergo), read December 8, 2026.
- The license clauses are quoted from [LICENSE.md in Amazon-FMR/Ergo](https://huggingface.co/Amazon-FMR/Ergo/blob/main/LICENSE.md), read December 8, 2026.
- Free disk and the absence of a GPU are measurements of this machine, taken the same day.
- The Bedrock cost for five tasks is an estimate from the published rates, not a measurement; no Bedrock call was made.
- The knowledge-cutoff discrepancy — June 2026 on the Hugging Face card, May 2026 on the Bedrock card — is between two Amazon sources; I am reporting both rather than picking one.

What would change the conclusion: a smaller official checkpoint, which does not exist today, or a local run on hardware I do not have. If either appears, the post to write is the run. Until then, the honest post is the check.

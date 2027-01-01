---
title: "16 of 1,536 experts wake for each word"
slug: 16-of-1536-experts-wake-for-each-word
date: 2027-01-01
description: "River-1-Base, released December 31, holds 2.66 trillion parameters but uses 52.8 billion per token, and a team of four says it built the whole project in about 60 days."
tags: [river, open-weights, mixture-of-experts, ai]
cover: img/cover.png
coverAlt: "Title card reading: 16 of 1,536 experts wake for each word. River-1-Base holds 2.66 trillion parameters, but only 52.8 billion work on any one token. Four people built it in about 60 days, and the weights are open. Released December 31, 2026. Beside the text, a grid of 1,536 small dots with 16 lit in yellow."
---

![Title card reading: 16 of 1,536 experts wake for each word. River-1-Base holds 2.66 trillion parameters, but only 52.8 billion work on any one token. Four people built it in about 60 days, and the weights are open. Released December 31, 2026. Beside the text, a grid of 1,536 small dots with 16 lit in yellow.](img/cover.png)
:::describe
The cover grid has 1,536 dots, one for each expert in a single layer of River-1-Base. Sixteen dots are lit yellow: the experts one token actually uses in that layer. The rest stay dark for that token.
:::

On the last day of 2026, a company called River AI put a very large AI model on the internet for anyone to download. The model is called [River-1-Base](https://river.ai/river-1-base), and its size is the first thing to get straight, because it has two sizes at once.

A parameter is one learned number inside a model, a bit like one dial setting. River-1-Base holds 2.66 trillion of those numbers. That is the size of the whole library. But when the model reads or writes one token — a token is a chunk of text, often part of a word — only 52.8 billion parameters do the main work, by River's standard count — about 54 billion counting every small part that runs. The rest sit idle for that token. River calls the ratio between the two numbers 50.4 times, and says it is the highest of any public model of this kind.

The second fact is who built it. River says a team of four people built the entire project in roughly 60 days: the design experiments, the training software written from scratch, the training data plan, and the training run itself on 2,304 NVIDIA GB300 graphics processors. A graphics processor, or GPU, is the chip that does the heavy maths for AI. River estimates the training run cost about 7.5 million dollars at an example rental price it chose itself. That is the company's own estimate, not an audited bill, but the arithmetic checks out: 1.38 million GPU-hours at 5.45 dollars an hour is 7.52 million dollars.

I did not run this model. Almost nobody can, for reasons that become clear below. What I did do is count the download, read the licence, and check the numbers River published against each other. The counting script and its results are at the end of this post.

# A library where only sixteen specialists answer

The design has a name: mixture of experts. Instead of one big network that handles every word, the model is split into many small specialist networks called experts. A small choosing program, the router, looks at each token and picks which experts should handle it.

River-1-Base has 62 layers. A layer is one stage of processing; a token passes through all 62 in turn, and its meaning gets refined at each stage. Every layer holds 1,536 experts, and for each token the router wakes 16 of them. Two extra shared experts in each layer see every token.

Multiply it out and the scale of the choosing becomes clear. Across 62 layers there are 95,232 routed experts in total. For one token, the routers make 992 expert picks — 16 per layer, 62 times — and each pick is a different set, because each layer has its own router and its own experts. In any one layer, about 1 percent of the experts are awake for a given token.

![Animation of one token passing through six layers. In each layer, a panel of dots stands for that layer's experts, and 16 dots light up in yellow, a different 16 in each layer.](img/routing.gif){poster=img/routing-poster.png}
:::describe
Six panels stand for six of the 62 layers. As the token moves from layer to layer, 16 dots light up in each panel, and the lit dots are in different places every time, because each layer chooses its own experts. The dots in the animation are a sketch, not a record of real routing decisions.
:::
*Still frame: the token in layer 6, with its 16 lit experts.*

Why build a model this way? The idea is that capacity and cost can grow separately. Capacity is how much the model can know and how many patterns it can store. Cost is how much computing each token needs. In an ordinary dense model, every parameter works on every token, so a bigger library always means a slower, more expensive answer. In a mixture-of-experts model, the library can grow while the work per token stays closer to the size of the team that wakes up. River's bet is to push that split further than any public model of this kind, in River's account: a 2.66-trillion-parameter library where the working team is 52.8 billion, about 2 percent of the whole.

There is a second memory system worth one paragraph. Two of the layers carry lookup tables holding 235 billion parameters between them, which River calls Engram conditional memory, following an idea from DeepSeek. A lookup table here works like an index in a reference book: instead of computing an answer from scratch, the model looks up stored patterns for short word sequences. River says these tables sit in ordinary computer memory rather than on the graphics processors, and only a few rows are read per token.

![Bar chart comparing total parameters divided by active parameters for eight released models, from Nemotron 3 Ultra at 10 times to River-1-Base at 50.4 times, using the figures in River's own comparison table.](img/sparsity.png)
:::describe
Eight bars show the ratio of total to active parameters. River-1-Base is highest at 50.4 times, then DeepSeek-V4.1 Flash at 46.8, Inkling-2-Small at 34.9, DeepSeek-V4 Pro at 32.7, Kimi K3.1 Pro at 26.9, Qwen3.8-Max at 25.3, DeepSeek-V3 at 18.1, and Nemotron 3 Ultra at 10. The figures come from River's comparison table, which River says is built from released configuration files and technical reports.
:::

# What four people in sixty days actually means

The team size is the part of this story that matters beyond one model. Training a frontier model — frontier meaning among the most capable available — used to be described as something only a large lab with hundreds of engineers could do. River says four people did the whole project in about 60 days, including writing the training engine and the communication library from scratch in Rust and CUDA. CUDA is NVIDIA's language for programming its graphics processors. The company also says the training run kept the 2,304 processors busy at 57.3 percent of their theoretical peak during the main training stage, a measure called MFU, and that the median useful-work share over rolling 24-hour windows in steady state was 97.7 percent. Both figures are River's own measurements of its own run.

Two cautions belong next to that story. First, four people is the team River names for this project; it is not a claim that the company has four employees, and the announcement does not say what the wider company provided. Second, the model was trained on 15.42 trillion tokens. River compares that with 33 trillion tokens for DeepSeek-V4-Pro-Base and says it reached lower error on held-out code and science text that neither model had trained on. Held-out means set aside for testing and kept out of training. Those comparisons are River's tests, run by River, published the same day as the model. No independent team had reproduced them when I checked on January 1.

River also publishes where the model is weaker, which is worth noting because launch posts often skip it. About a quarter of the small units in the first twenty layers stayed dormant during training, meaning they rarely switched on. And because the training budget went to code, science, and long documents, the model trails the larger-token rival on closed-book trivia and broad non-English recall, by River's own account.

# I counted the download

Open weights means the model's learned numbers are published for download, rather than kept behind a company's service. River-1-Base is open in that sense: the complete weights are on [Hugging Face](https://huggingface.co/riverai-org/River-1-Base), a public library for models, with no application form in the way. The repository was created on December 31, 2026.

So I counted what is actually there, using the file listing rather than downloading anything. The listing shows 267 files. Of those, 254 are weight files, and together they come to 5.32 terabytes. A terabyte is a thousand gigabytes; a typical laptop drive holds one or two. Two files, the lookup tables, are 234.7 gigabytes each. Most of the others are about 25.8 gigabytes each.

![Bar chart of download time for the 5.32-terabyte River-1-Base weights: about 4.9 days on a 100 megabit home line, 1.6 days at 300 megabits, and 11.8 hours on a 1 gigabit fibre line.](img/download.png)
:::describe
Three bars show how long the full download would take at steady speed. At 100 megabits per second it is about 118 hours, or 4.9 days. At 300 megabits it is about 39 hours, or 1.6 days. At 1 gigabit it is about 11.8 hours. These are simple divisions of file size by line speed, before any slowdown.
:::

At a steady 100 megabits per second, a common home speed, the download alone would take about 4.9 days. On a 1-gigabit fibre line, about 11.8 hours. And downloading is the easy part. The model card — the instruction sheet published with the weights — describes serving the model across racks of graphics processors, with about 1.88 terabytes of graphics memory for the weights in their compressed serving form and another 469 gigabytes of ordinary memory for the lookup tables. This is a model for organisations with a server room, released in a form any of them can inspect, copy, and build on.

It is also a base model, which is a specific and important limit. A base model has been trained to continue text and code; it has not been trained to follow instructions or hold a conversation. The model card says so plainly and tells users to prompt it with raw documents or code. Turning it into an assistant takes a further stage of training, called post-training, which River offers as a paid service on its own platform. Anyone downloading the weights gets the library, not a finished chatbot.

# The licence has one string

The weights are released under River's own licence, the River Open Model License Agreement, effective December 31, 2026. River's announcement describes it as allowing unrestricted commercial use, research, fine-tuning, and redistribution for organisations of any size. Fine-tuning means training a model further on your own material. The one condition the announcement names is naming: a distributed derivative must clearly carry "River" in its name.

I read the licence file itself, and clause 10 is a little wider than the announcement's summary. It says that if you used the model or a derivative of it to create, train, fine-tune, or otherwise improve an AI model that you release publicly, that model's name must include "River". So the rule reaches models trained with River's help, not only copies of River's weights. The licence also includes an acceptable-use policy. None of this makes the release closed, but it is a custom licence built on the standard Apache 2.0 text with River's clauses added, not a standard open-source licence as a whole, and anyone building on it should read the file rather than the summary.

# What to take from this

Three things are established. The weights are public and complete enough to count: 254 files, 5.32 terabytes, created December 31. The architecture numbers are internally consistent: 2,661.5 billion total parameters divided by 52.8 billion active gives the claimed 50.4 ratio. And the licence terms are written down where anyone can read them.

The performance claims are River's, from River's tests, and they are now checkable by anyone with the hardware to serve five terabytes of model. That checkability is the real change an open release makes, whatever the eventual scores are. A claim behind a service has to be taken on trust. A claim attached to public weights can be tested, argued with, and built on.

And the team size, if River's account holds up, says something about where the bottleneck in frontier AI now sits. The expensive part of this project was not hundreds of engineers. It was 2,304 graphics processors for the training run, and the skill of four people who could write the software to keep them busy. Whether that pattern repeats is the thing to watch in 2027.

The counting script is [river_inventory.py](river_inventory.py) and its output is [results.json](results.json). It reads the public file listing and does the arithmetic in this post. It downloads no weights and does not run the model.

# Sources

- River AI, [Introducing River-1-Base](https://river.ai/river-1-base), published December 31, 2026. Architecture, training, team size, cost estimate, comparisons, and limitations are River's claims from this post.
- River AI, [River-1-Base model card](https://huggingface.co/riverai-org/River-1-Base) on Hugging Face. Base-model notice, checkpoint size, and serving notes.
- River Open Model License Agreement, the LICENSE file in the same Hugging Face repository, effective December 31, 2026. Clause 10 is the naming rule quoted above.
- File counts and sizes counted by me from the Hugging Face listing for riverai-org/River-1-Base on January 1, 2027, using the script linked above.

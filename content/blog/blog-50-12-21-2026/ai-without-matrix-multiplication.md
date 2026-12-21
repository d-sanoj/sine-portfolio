---
title: "An AI that answers without the giant grid of multiplications, on nightlight power: I counted what changes"
slug: ai-without-matrix-multiplication
date: 2026-12-21
description: "A peer-reviewed language model with only -1, 0 and +1 weights wrote about 100 tokens a second on 2.5 watts, and I rebuilt one layer both ways to count every operation, byte and millijoule."
tags: [language-models, energy, neuromorphic, ternary-weights, before-after]
cover: img/cover.png
coverAlt: "Title card reading: An AI that answers without the giant grid of multiplications. On nightlight power: 2.5 watts, about 100 tokens a second. A grid of multiplication signs on the left becomes three switches labelled subtract, skip and add on the right, with a small glowing bulb in the top corner."
---

![Title card reading: An AI that answers without the giant grid of multiplications. On nightlight power: 2.5 watts, about 100 tokens a second. A grid of multiplication signs on the left becomes three switches labelled subtract, skip and add on the right, with a small glowing bulb in the top corner.](img/cover.png)

A nightlight uses about 2.5 watts. So, according to a study published on December 16 in *Nature Computational Science*, does a language model writing about 100 tokens a second — a token being a chunk of text, often part of a word; the university release equates that rate to roughly 100 words a second. The release does not say which of the model's sizes that 2.5-watt figure belongs to, so do not assume it is the largest one.

The trick is not a smaller version of the usual machine. The team, led by Jason Eshraghian at the University of California, Santa Cruz and working with Intel, removed the operation modern AI is built on: matrix multiplication, the giant grid of multiplications a model performs for every token it writes. Their [paper](https://www.nature.com/articles/s43588-026-01089-4) and the university's [December 18 release](https://news.ucsc.edu/2026/12/worlds-most-energy-efficient-llm-uses-brain-inspired-chips/) describe models of 370 million, 1.3 billion and 2.7 billion parameters — parameters being the learned numbers, called weights, that decide how strongly each part of the model influences the next.

I did not run their model, and this post is not a model run. Instead I rebuilt one layer of a model two ways — the normal way, and their way — and counted exactly what changes: operations, storage, energy per token, and what happens on an ordinary computer chip that was built to multiply. The script is attached, [ternary_count.py](ternary_count.py) with [results.json](results.json), so every number below can be checked.

# Before: billions of multiplications per word

Inside a language model, most of the work happens in layers. A layer takes a list of numbers in, multiplies each one by a weight, adds the results up, and passes a new list on. Do that with a grid of weights and you have matrix multiplication.

The scale is the problem. The UC Santa Cruz release puts it plainly: a conventional 2.7-billion-parameter model performs roughly 2.7 billion multiplications just to generate the next token, then does it all again for the token after that. That is why these models normally live on GPUs — graphics processing units, chips built to do enormous numbers of multiplications in parallel — and why running them costs what it costs.

So the question the team asked is a good one: what if the weights were not allowed to be just any number?

# After: every weight is -1, 0 or +1

Their answer restricts every weight to one of three values: -1, 0 or +1. That single restriction changes what the arithmetic even is. Multiplying by +1 means "add this number". Multiplying by -1 means "subtract it". Multiplying by 0 means "skip it entirely". In those layers, there is nothing left to multiply. Small one-to-one multiplications still remain inside the recurrent unit described below — what is gone is the giant grid, which is where nearly all the work was.

![Before and after diagram. Before: a weight of 0.37 times an input needs a multiplication. After: weights of minus one, zero and plus one turn the same step into subtract, skip or add, with no multiplication anywhere.](img/switches.png)

:::describe
The left panel shows a normal weight, 0.37, meeting an input number, with the label "multiply, then add". The right panel shows the same step with three possible weights: -1 labelled subtract, 0 labelled skip, and +1 labelled add. A caption underneath reads: three switches instead of a calculator.
:::

Two more changes complete the design, and both matter. First, the usual attention mechanism — the part that lets a model look back over everything it has read so far — also relies on matrix multiplication, so they replaced it with a recurrent unit (called MLGRU in the paper) that keeps a running summary of what it has seen and updates that summary token by token. The release notes this uses the same amount of memory whether the passage is short or long. Second, the model runs on Intel's Loihi 2, a neuromorphic chip — brain-inspired hardware that only wakes up the parts of the chip that have work to do, instead of running everything on a fixed clock.

That second point is not a footnote. It is half the result, as my own timing test below shows.

# I counted one layer, both ways

My toy layer takes 4,096 numbers in and produces 4,096 numbers out. That is 4,096 × 4,096 = 16,777,216 weights — about 16.8 million. For one token, the normal version of that layer performs 16,777,216 multiplications and about the same number of additions.

The ternary version — ternary just means "three values" — performs zero multiplications. How the remaining work splits depends on how many weights are zero, which I cannot know for their trained model, so I counted two stated mixes. If the three values are equally common, the layer does about 5.59 million adds, 5.59 million subtracts and 5.59 million skips. If 90% of the connections are removed — the mix the team itself used, for reasons below — it does about 0.84 million adds, 0.84 million subtracts and 15.10 million skips. A skip is the cheapest operation there is: on hardware that can actually skip, it costs almost nothing.

![Bar chart of operations in one 4,096 by 4,096 layer. Normal layer: 16.8 million multiplications. Ternary layer with even thirds: zero multiplications, about 5.6 million each of adds, subtracts and skips. Ternary layer with 90 percent removed: zero multiplications and 15.1 million skips.](img/counts.png)

:::describe
Three rows of horizontal bars. The normal layer row is one long bar labelled 16.8 million multiplications. The even-thirds ternary row has three shorter bars of about 5.6 million each for adds, subtracts and skips, and no multiplication bar. The 90-percent-removed row is mostly one long skip bar of 15.1 million, with small add and subtract bars of 0.84 million each.
:::

Storage shrinks the same way. A normal weight stored in 16-bit floating point — the compact number format models commonly use — takes 2 bytes, so my layer takes 33,554,432 bytes, about 33.6 megabytes. A ternary weight needs only 2 bits to say which of the three values it is, so packed tightly the same layer takes 4,194,304 bytes, about 4.2 megabytes: exactly eight times smaller. Scaled to their largest model, that arithmetic gives 5.4 gigabytes of weights the normal way against 0.675 gigabytes packed ternary. That is my packing arithmetic, not their measurement; the paper's own GPU result is different in setup, reporting up to 61% less memory during training and 11.5 times less during inference — inference meaning answering questions, as opposed to training — at 14 billion parameters.

# What 2.5 watts actually buys

The paper's abstract reports that on a multi-chip Loihi 2 system, the model achieved 5 times higher generation throughput and used 28 times less energy than Transformer baselines on edge GPUs — small GPUs meant for devices rather than data centres. Twenty-eight times less is where the "over 96% less energy" line in the release comes from: 1 − 1/28 is about 96.4%.

The headline figures also let me do the per-token arithmetic myself. At 2.5 watts writing 100 tokens a second, each token costs 2.5 ÷ 100 = 0.025 joules, or 25 millijoules — a millijoule being a thousandth of a joule, the standard unit of energy. Run that for a kilowatt-hour — the unit on an electricity bill — and you get 144 million tokens. A 10 watt-hour battery, roughly a phone battery, would hold 4 hours of writing at that draw. That last figure is arithmetic on the reported draw, not a product claim: the 2.5 watts is the model on research chips, not a phone doing everything else a phone does.

![Animation of tokens appearing one by one under a small bulb, with a counter showing millijoules adding up at 25 millijoules per token, reaching 250 millijoules after ten tokens.](img/tokens.gif){poster=img/tokens-poster.png}

*Still frame: ten tokens written, counter at 250 millijoules — 25 millijoules each, from 2.5 watts at 100 tokens a second.*

Does removing the grid wreck the answers? At 2.7 billion parameters, the paper reports an average of 49.9% across six standard zero-shot tasks — questions the model answers without worked examples — against 50.7% for a comparable conventional Transformer — the usual design behind today's chatbots. That is a gap of 0.8 percentage points, and the matrix-multiplication-free model scored higher on two of the six tasks, ARC-Challenge and OpenBookQA. Close, not equal, and at a size far below today's biggest chatbots.

![Bar chart comparing average accuracy across six tasks: matrix-multiplication-free model 49.9 percent, conventional Transformer 50.7 percent, both at 2.7 billion parameters, a gap of 0.8 percentage points.](img/accuracy.png)

:::describe
Two bars of almost equal height. The matrix-multiplication-free bar reaches 49.9 percent and the conventional Transformer bar reaches 50.7 percent. A line of text underneath reads: gap of 0.8 points, and higher on two of the six tasks.
:::

# The part that surprised me: my computer got slower

If adds and skips are so much cheaper than multiplications, my own machine should love this. It did not. Timing the same 4,096 × 4,096 layer on this computer's CPU — the ordinary processor — the normal float version took a median of 17.9 milliseconds per token-step, and the ternary version took 35.5 milliseconds, about twice as slow.

That is not a flaw in their idea; it is the idea. My ternary code first converts the -1/0/+1 weights back into ordinary decimal numbers, because a CPU has no "skip" instruction worth using here — it was built, over decades, to multiply extremely well. The full energy savings only exist on hardware that can genuinely skip the zeros and add instead of multiply, which is what Loihi 2 is for; on ordinary GPUs the paper still reports memory savings, which is a different and smaller win. Software trick and special chip are one result, not two. Anyone quoting the 96% figure without the chip is quoting half a result.

# You cannot just round a finished model

The obvious shortcut — take a model that already exists and round every weight to -1, 0 or +1 — is not what they did, and my toy shows why it is not the same thing. I took a random, untrained layer, scaled the ternary values to the layer's average weight size, and rounded: 31.0% of weights became zero. Over 200 random inputs, the rounded layer's answers pointed in roughly the same direction as the original (a cosine similarity of 0.887, where 1 would be identical), but the size of the answers was off by about half — a mean relative error of 51.3%.

A random layer is not a trained model, so treat that as an illustration, not a measurement of their system. The point stands on its own: they trained their models with the three-value restriction from the start, so the model learned around it. Rounding afterwards throws information away that the model was counting on.

# Removing 90% of the connections

The last piece is the one I find most practical. As the model grew, the team found the biggest energy cost was not computing — it was keeping powered all the chips needed just to store the weights. So they removed about 90% of the connections, in a pattern the chips could store efficiently, and fit the 1.3-billion-parameter model on roughly one-tenth as many chips. Performance dipped slightly, the release says, but the pruned models still generated coherent text. In my counting bench, that 90%-removed mix is the row where 15.10 million of 16.78 million weights are skips.

![Animation of a grid of connection dots thinning out until about one in ten remains, showing 90 percent of connections removed so the model fits on roughly one-tenth as many chips.](img/prune.gif){poster=img/prune-poster.png}

*Still frame: the grid after pruning, with about one dot in ten left — the pattern that let the 1.3-billion-parameter model fit on roughly one-tenth as many chips.*

# The catch, stated plainly

Three limits keep this honest. First, size: 2.7 billion parameters is a small model by current standards, suited to subtasks and to working alongside bigger models, as Eshraghian himself says — not a replacement for a frontier chatbot. Second, hardware: Loihi 2 is a research chip, not something in phones or laptops you can buy, so the phone-and-wearable future in the release is a direction, not a product. Third, the measurements come from the team itself, including Intel co-authors measuring Intel's chip; the paper is peer-reviewed, which helps, but independent replication on the hardware is still ahead.

One more number I am leaving out on purpose: the release says the model is "more than 2,000 times more efficient than a model like ChatGPT", without giving the basis for that comparison. The 2.5 watts, the 100 tokens a second and the 28-times figure all have stated conditions. That one does not, so it does not go in.

What does hold up is the shape of the idea. For years the answer to AI's energy bill has been bigger chips doing the same multiplications faster. This work asks whether the multiplications were ever necessary, trains a model that never uses that grid, and shows it writing at nightlight power on hardware built for adding and skipping. If that path scales, the interesting question stops being how big a data centre you can build, and becomes how much intelligence fits in a battery.

If you want to poke at it: the team's code is public at [github.com/ridgerchu/matmulfreellm](https://github.com/ridgerchu/matmulfreellm), and my counting bench is attached above as [ternary_count.py](ternary_count.py).

# Sources

- Zhu, Zhang, Abreu et al., "Scalable MatMul-free language modeling on neuromorphic hardware", *Nature Computational Science*, December 16, 2026: [nature.com/articles/s43588-026-01089-4](https://www.nature.com/articles/s43588-026-01089-4)
- University of California, Santa Cruz, "World's most energy-efficient billion-parameter large language model uses brain-inspired chips", December 18, 2026: [news.ucsc.edu](https://news.ucsc.edu/2026/12/worlds-most-energy-efficient-llm-uses-brain-inspired-chips/)
- Earlier preprint of the same work, with the benchmark table: [arXiv:2406.02528](https://arxiv.org/abs/2406.02528)
- Team's code: [github.com/ridgerchu/matmulfreellm](https://github.com/ridgerchu/matmulfreellm)
- My counts, timings and rounding check: [ternary_count.py](ternary_count.py) and [results.json](results.json), attached to this post.

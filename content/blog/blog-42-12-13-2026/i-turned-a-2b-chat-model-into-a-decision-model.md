---
title: "I turned a 2B chat model into a decision model for 90 questions"
slug: i-turned-a-2b-chat-model-into-a-decision-model
date: 2026-12-13
description: "I built the decision-model readout on Qwen3.5-2B and measured 90 labeled software-engineering decisions on a CPU."
tags: [llm, agents, measurement, cpu]
cover: img/cover.png
coverAlt: "Title card reading “I turned a 2B chat model into a decision model for 90 questions.” Below it: 32% accuracy for a single-pass readout on 90 labeled software-engineering decisions; 10.4 seconds median per decision on four CPU threads with no GPU; 23 seconds median for the same model answering in chat on 12 questions."
---

![Title card reading “I turned a 2B chat model into a decision model for 90 questions.” Below it: 32% accuracy for a single-pass readout on 90 labeled software-engineering decisions; 10.4 seconds median per decision on four CPU threads with no GPU; 23 seconds median for the same model answering in chat on 12 questions.](img/cover.png)

In the space of two days, "decision model" went from a niche category to something shipping in the tools developers already use. On December 11, Cloudflare released Clef 2 on Workers AI, an open-weight model that "reads text, JSON, and images, and answers all of your questions about them in a single pass," [per its changelog](https://developers.cloudflare.com/changelog/post/2026-12-11-clef-2-workers-ai/). That week, aiXcoder open-sourced aiXdecision-4B, a 4B model for the recurring judgments inside coding agents — which tool to call, what context to keep, whether a change follows the rules — [per its model page](https://www.aixcoder.com/en/models/aixdecision-4b). On December 12, GitHub put decision models into public preview across the Copilot SDK and all Copilot clients, [per the GitHub Changelog](https://blog.github.com/changelog/2026-12-12-decision-models-in-github-copilot-cli-and-sdk/).

The idea is simple enough to state in one sentence. Instead of asking a model to write a reply and then parsing the answer out of the text, you give it evidence plus a typed question with a fixed set of allowed answers, and it returns a probability for each answer from a single forward pass. GitHub's framing is that agents and automation "often need fast classification or routing calls without spending a full chat turn," and that decision models "answer structured yes-no, multiple-choice, and scoring questions with probabilities for each answer in a single pass," [in the same changelog entry](https://blog.github.com/changelog/2026-12-12-decision-models-in-github-copilot-cli-and-sdk/).

I could not run the trained models on this machine, and the post is honest about that below. What I could do is build the readout myself — the part that turns a language model into a decision model at inference time — on a small model I can run, and measure it against labeled questions from aiXcoder's own public benchmark. That is what this post does: 90 software-engineering decisions, one forward pass each, on four CPU threads with no GPU.

## What shipped, in two days

Three releases, three different shapes of the same idea.

GitHub's version is an API surface. In the Copilot SDK, a `decisions.ask` RPC takes up to 32 structured questions over shared context in one request, and `models.list` shows which decision models an account can reach — GitHub names `gpt-6-luna-decisions` and `microsoft-decision-1-1`. From any Copilot client, `copilot -p` with a `--decision` option runs them headlessly with piped input as shared context. They are in public preview on all Copilot plans, for programmatic and headless use only, and they do not appear in interactive model pickers, [per GitHub](https://blog.github.com/changelog/2026-12-12-decision-models-in-github-copilot-cli-and-sdk/). GitHub published no pricing, latency, or accuracy figures for the preview, so anything about how well they work inside Copilot is currently unmeasured in public.

Cloudflare's version is a hosted model with open weights. Clef 2 is built on a mixture-of-experts Qwen4 backbone, reads text, JSON, and up to 32 images per request, responds in about 100 ms on a typical request by Cloudflare's account, and costs $0.24 per million input tokens with no charge for output tokens, [per the changelog](https://developers.cloudflare.com/changelog/post/2026-12-11-clef-2-workers-ai/). The weights are on Hugging Face under Apache 2.0. Cloudflare's benchmark table reports Clef 2 ahead of Jev 1.14 on every benchmark in its shortlist; those are Cloudflare's measurements on public test sets, with other models' scores taken from publicly reported results, as the changelog states.

aiXcoder's version is the one aimed directly at coding agents, and it is fully open: weights and inference code under Apache 2.0, with six Claude Code skills alongside, per secondary coverage of the release. The model, aiXdecision-261115, is built on Qwen3.5-4B and supports three decision types — `predicate` (does a condition hold), `choice` (pick an option), and `score` (rate on a supplied scale) — [per its model card](https://huggingface.co/aiXcoder/aiXdecision-261115). On aiXcoder's own SWE Decision Bench, 4,000 labeled questions across 20 software-engineering tasks, it answered 3,700 correctly for 92.50% accuracy in a November 19 evaluation, with a negative log-likelihood of 0.2181, expected calibration error of 2.03%, and Brier score of 0.1173, [per the model card](https://huggingface.co/aiXcoder/aiXdecision-261115). Those numbers are the vendor's, on the vendor's benchmark, and the card says so plainly enough that I can repeat them as reported rather than established.

## Why I did not run the trained model

The aiXdecision weights are a single `model.safetensors` of 9,078,620,536 bytes in BF16, [per the repository file listing](https://huggingface.co/aiXcoder/aiXdecision-261115/tree/main). The model card's reference setup is one NVIDIA A100 40 GB GPU, and it warns not to run causal generation with stock `transformers.generate()` or an unpatched `vllm serve`: the model uses bidirectional prompt attention on its full-attention layers and a calibrated single-token candidate readout, served through aiXcoder's own PyTorch or vLLM backend, [per the model card](https://huggingface.co/aiXcoder/aiXdecision-261115). This machine has four CPU threads, no GPU, and about 8 GB of RAM. A 9.08 GB BF16 checkpoint does not fit, and quantizing it myself would change the very probabilities I would be trying to measure.

So the experiment splits in two. The trained models above are reported, attributed, and not reproduced. The mechanism — one pass, candidate probabilities, no generated text — is something I can build and measure exactly.

## The readout, mechanically

A decoder language model already computes a probability distribution over its whole vocabulary at every position. A chat answer spends that distribution on writing sentences. A decision readout spends it once, on the answer.

My version works like this. The prompt contains the evidence, the question, the criteria, and the allowed answers labeled A, B, C, and so on. It ends with `Answer:` and the model generates exactly one token. I read the log-probabilities llama.cpp reports for that position, take the values for the candidate letters, divide by a temperature, and softmax over just the candidates. The temperatures are the ones aiXcoder reports for its own readout: 1.5 for predicate, 1.3 for choice, 1.3 for score, [per the model card](https://huggingface.co/aiXcoder/aiXdecision-261115). Temperature above 1 flattens the distribution, which is a cheap calibration knob: raw next-token probabilities from a chat model are usually far more confident than the model's actual accuracy.

![Diagram comparing a chat answer, which generates token after token and then needs the answer parsed out of text, against a decision readout, which runs one forward pass and returns a probability for each allowed answer. The probability values shown are illustrative.](img/mechanism.png)

:::describe
Mechanism diagram. Top row: a chat answer takes evidence and a question, generates a sequence of tokens, and the caller parses the answer out of the generated text. Bottom row: a decision readout takes the same evidence and question, runs one forward pass, and returns a probability for each allowed answer, shown as two bars for false and true. The trained models are trained for these judgments and read the prompt bidirectionally; this experiment only changes how the answer is read out. The probability values in the diagram are illustrative.
:::

Two honest differences from the real thing. First, the trained models are trained for this — aiXcoder's card lists Qwen3.5-4B as the base model, and secondary coverage describes supervised fine-tuning plus decision distribution distillation — and aiXcoder's bidirectional prompt attention means every evidence token can attend to the question, which a causal chat model cannot do. My readout is causal and untrained. Second, hosted decision models answer many questions over shared context in one pass — up to 32 in GitHub's SDK, up to 64 questions per request in Cloudflare's API, [per Cloudflare](https://developers.cloudflare.com/changelog/post/2026-12-11-clef-2-workers-ai/). Mine answers one question per pass, re-reading the evidence each time. What is shared is the core trade: no generated text, a probability per allowed answer, and a caller that can route on the number instead of parsing prose.

## What I ran

The questions come from SWE Decision Bench 261105, the same benchmark aiXcoder reports on. The test split is public under Apache 2.0: 4,000 labeled questions across 20 task types, [per the dataset card](https://huggingface.co/datasets/aiXcoder/SWE-DecisionBench-261105). The forms are `noul` (a true/false predicate; 2,845 of the 4,000), `choice` (888), and `score` (267). Task types include checking whether a test assertion could actually fail, whether retrieved evidence is relevant, which tool to call next, and whether a completion claim is supported by the evidence.

I sampled 90 questions with a fixed seed — 40 predicate, 30 choice, 20 score — from the 3,274 of 4,000 whose evidence plus question fit in 7,000 characters and that offer at most eight candidate answers, so the sample skews toward shorter evidence than the full bench. The model is Qwen3.5-2B in its Q4_K_M GGUF build, 1,280,835,840 bytes, served by llama.cpp on four threads with an 8,192-token context and no GPU. Qwen3.5 is the family aiXdecision was fine-tuned from, at half the size and without the decision training. The attached runner, [run-decision.py](run-decision.py), samples the questions, starts the server, runs the readout, then asks the same model for a short chat answer on 12 of the same questions, and writes [run-decision.json](run-decision.json) with every probability, label, and timing.

## Results

The readout got **29 of 90 right, 32.2%**. By type: predicate 19 of 40 (47.5%), choice 6 of 30 (20.0%), score 4 of 20 (20.0%). For scale, always picking the most common label for each question type in my sample would have scored 54 of 90 — far better than the model did. These are hard judgments, many of them about policy rather than facts: how much reasoning effort a turn deserves, whether a strategy is novel, whether evidence refutes an assumption. An untrained 2B model reading the evidence once, with no chance to reason, is mostly guessing, and the numbers say so.

That is the point of the comparison, not a failure of the experiment. The readout mechanism costs nothing to build and the probabilities come out clean and structured every time — all 90 questions returned a full distribution over the allowed answers, with nothing to parse. What is missing is the judgment, and judgment is exactly what the trained models are selling. aiXcoder reports 92.50% for its trained 4B on the full 4,000-question bench, [per its model card](https://huggingface.co/aiXcoder/aiXdecision-261115). My 32.2% on a 90-question sample of the same bench is what the same interface gives you without the training, at half the size, quantized, and reading causally instead of bidirectionally.

![Bar chart of readout accuracy by question type: predicate, choice, score, and all 90 questions, with a reference line at aiXdecision-4B's vendor-reported 92.50 percent on the full 4,000-question bench. Different model, different sample size.](img/accuracy.png)

:::describe
Accuracy chart. Horizontal bars show the untrained 2B readout's accuracy on predicate, choice, and score questions and on all 90 sampled questions, each labeled with its count. A vertical reference line marks 92.50 percent, aiXcoder's reported accuracy for the trained aiXdecision-4B on the full 4,000-question bench. The two are not directly comparable: different model, different sample size, and the vendor number is self-reported.
:::

Calibration is worse than accuracy. The readout's expected calibration error over 10 bins was 37.3%, against the 2.03% aiXcoder reports for the trained model (over 15 bins). The sharpest version: on the 34 questions where the readout assigned at least 0.90 probability to its top answer, it was right 13 times — 38%. A caller routing on "only escalate when the model is 90% sure" would be routing on a number that means roughly 40%. Temperature scaling with aiXcoder's own constants was already applied; it flattens the distribution, but it cannot fix a model that is confidently wrong about the underlying judgment.

![Calibration chart plotting mean confidence against the fraction of correct answers in confidence bins over the 90 readout answers, with a diagonal line for perfect calibration and each bin labeled with its count.](img/calibration.png)

:::describe
Calibration chart. Each dot is a confidence group (all answers below 0.6 confidence merged into one group of 41, then 0.1-wide bins): the horizontal axis is the readout's mean confidence in the bin, the vertical axis is how often the top answer was actually correct, and the diagonal is perfect calibration. Dots below the diagonal mean the model is overconfident in that bin. Bin sizes are labeled.
:::

Latency is where the readout earns its keep even here. The median decision took 10.4 seconds wall time, almost all of it prompt processing over a median 444-token prompt; the answer itself is one token. The same model answering 12 of the same questions in chat — brief visible reasoning, then an `Answer: X` line, thinking block disabled, 192-token cap — took a median 23.5 seconds and generated a median 98.5 tokens per answer. It got 3 of 12 right, the same 3 of 12 the readout got on those questions, and 6 of the 12 chat answers never produced a parseable `Answer:` line within the cap at all. Half the chat baseline failed at the parsing step that decision models exist to delete.

![Bar chart comparing median wall time per question for the decision readout across 90 questions against chat answers across 12 questions, on four CPU threads with no GPU.](img/latency.png)

:::describe
Latency chart. Two horizontal bars compare median wall time per question: the single-pass decision readout over 90 questions, and the same model generating a short chat answer over 12 questions, both on four CPU threads with no GPU. Prompt processing dominates both; the readout generates one token while chat generates a paragraph.
:::

## What this does and does not show

The readout works as a mechanism. It returns a structured probability distribution for every question, in about half the median wall time of a chat answer on this CPU, with no parsing step to fail. The animation below shows one real item from the run: an effort-policy choice where the readout put 0.58 on the labeled answer and 0.42 on the next option — a genuinely uncertain judgment, expressed as a number a caller could act on.

![Animated diagram of one decision from the run, in four steps: evidence and question go in once, the model runs one forward pass, candidate answers receive probabilities (effort-0 at 0.00, effort-1 at 0.58, effort-2 at 0.42), and the caller routes on the top number. The labeled answer is effort-1.](img/readout.gif){poster=img/readout-poster.png}

*Still frame: the final step of the animation, showing the three candidate probabilities for one effort-policy item from the 90-question run.*

But the accuracy and calibration numbers are the real result.

It does not show that a 2B chat model is a decision model. The accuracy gap to the trained 4B bundles several differences — decision-specific training, twice the parameters, BF16 instead of 4-bit quantization, bidirectional attention, and a 90-question length-filtered sample instead of the full bench — with training plausibly the largest of them. It also does not measure the hosted products. The hosted products answer many questions over shared context in one request, which this CPU setup does not do; Cloudflare quotes about 100 ms for a typical request, [per its changelog](https://developers.cloudflare.com/changelog/post/2026-12-11-clef-2-workers-ai/), against seconds here. And 90 questions is a sample, not a benchmark: the confidence interval on an accuracy measured over 90 items is roughly ±10 percentage points, and my length filter excludes the longest evidence in the bench.

The practical version for a working engineer is narrower and, I think, more useful. If your agent makes the same small judgment hundreds of times — escalate or not, which tool, keep this context or drop it — the chat-turn version of that judgment is the expensive and fragile way to get it. The decision-model releases this week give that judgment a typed API with probabilities, from three directions at once: inside Copilot, hosted at input-token prices with free output, and as open weights you can run yourself if you have the GPU. And if you have none of those, the readout itself is about forty lines of code on top of any model that exposes log-probabilities, which is what the attached runner does.

What to watch is calibration. A probability you route on is only as good as its calibration, and that is exactly the part the vendors train for and the part my untrained version is worst at. GitHub published no calibration figures for its preview. aiXcoder reports an ECE of 2.03% on its own bench. When these APIs land in agent frameworks, the number to ask for is not accuracy — it is whether 0.9 means 0.9.

## Sources

- GitHub Changelog, "Decision models in GitHub Copilot," December 12, 2026: https://blog.github.com/changelog/2026-12-12-decision-models-in-github-copilot-cli-and-sdk/
- Cloudflare changelog, "Introducing Clef 2: our most accurate decision model, now on Workers AI," December 11, 2026: https://developers.cloudflare.com/changelog/post/2026-12-11-clef-2-workers-ai/
- aiXcoder, aiXdecision-4B model page: https://www.aixcoder.com/en/models/aixdecision-4b
- aiXcoder, aiXdecision-261115 model card: https://huggingface.co/aiXcoder/aiXdecision-261115
- aiXcoder, SWE Decision Bench 261105 dataset: https://huggingface.co/datasets/aiXcoder/SWE-DecisionBench-261105

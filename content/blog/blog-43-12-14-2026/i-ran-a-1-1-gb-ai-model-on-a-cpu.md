---
title: "I ran a 1.1 GB AI model on a CPU with no GPU"
slug: i-ran-a-1-1-gb-ai-model-on-a-cpu
date: 2026-12-14
description: "Minico M2 is a small AI model you download once and run on your own computer. I ran it on a plain CPU and gave it six everyday tasks."
tags: [llm, local-ai, cpu, measurement]
cover: img/cover.png
coverAlt: "Title card reading “I ran a 1.1 GB AI model on a CPU with no GPU.” Below it: 1.1 GB download, smaller than many phone games; 6 of 6 tasks right — summary, email, sums, code; runs offline, your words stay on your machine."
---

![Title card reading “I ran a 1.1 GB AI model on a CPU with no GPU.” Below it: 1.1 GB download, smaller than many phone games; 6 of 6 tasks right — summary, email, sums, code; runs offline, your words stay on your machine.](img/cover.png)

Most AI chatbots live in a data center. You type, your words travel to a big computer somewhere else, and the answer travels back. That is why they need the internet, why companies charge for them, and why you have to trust the company with what you typed.

There is another way. Some AI models are small enough to download once and run on your own computer, like a normal app. No internet after the download. No monthly bill. Your words never leave the machine.

A few days ago a new one appeared: Minico M2. It is a small model with one unusual feature — a dial for how long it thinks before it answers. I downloaded it, ran it on a plain CPU with no graphics card, and gave it six everyday tasks. This post is what happened, in plain words.

## What Minico M2 is

A model is the file that holds everything an AI learned in training. Big models are hundreds of gigabytes. Minico M2 is small: the version I downloaded is 1.1 GB, about the size of a long phone video.

The maker, Mincofficial, posted the download files on December 12, 2026, and describes the model [on its model page](https://huggingface.co/Mincofficial/Minico-M2-1.7B). It is not built from scratch. It starts from a small model by Liquid AI called LFM3-1.7B, then gets extra training. The "1.7B" means 1.7 billion parameters. A parameter is one small number inside the model; more of them usually means a smarter model and a bigger file.

Two things make M2 worth a look.

First, it thinks before it answers. Many new models do this: they write out their reasoning to themselves, then give you the final answer. M2 lets you pick how long that thinking lasts: `low`, `high`, or `max`. Think of it as a dial. Low is quick. Max is slow and careful.

Second, almost all of its training ran on a laptop. The maker says all the training that ended up in the model ran on a 32 GB MacBook Air, [per the model page](https://huggingface.co/Mincofficial/Minico-M2-1.7B). Training is normally the expensive part, done on racks of graphics cards. A useful model trained almost entirely on one laptop is a sign of how fast the tools are getting cheaper.

One limit to know: the license is free for most people, but companies with $10 million or more in yearly revenue cannot use it commercially, [per the model page](https://huggingface.co/Mincofficial/Minico-M2-1.7B).

## What I did

I downloaded the 1.1 GB version from [the official download page](https://huggingface.co/Mincofficial/Minico-M2-1.7B-GGUF) and checked the file was exactly the one the maker published, not a changed copy. Then I ran it with llama.cpp, a free program for running models like this, using only part of the chip (four CPU threads) and no GPU. A CPU is the main chip in every computer. A GPU is the graphics card, the extra chip gamers and AI labs use to go faster. This machine has no such card, which makes it a fair test of "will this run on an ordinary computer?"

Then I gave it six tasks a normal person might actually ask:

1. Summarize a short news paragraph in two sentences.
2. Write a short email asking to move a meeting.
3. How many minutes are in 2.5 hours?
4. Write a small program that checks if a word reads the same backwards.
5. The bat-and-ball puzzle, a classic trick question.
6. Split a restaurant bill four ways with a 20% tip.

I asked each task twice: once with the thinking dial on low, once on high. The script I used and the full answers are attached: [run-minico.py](run-minico.py) and [run-minico.json](run-minico.json).

## What happened

It got all six right, both ways.

The summary kept the key facts: the library branch closing, the budget shortfall, the residents fighting to save it. The email was short and polite, with a subject line. The minutes answer was just "150", as asked. The program was correct — I ran it, and it handled "Race car" and "madam" properly. The bat-and-ball puzzle goes like this: a bat and ball cost $1.10 together, and the bat costs $1 more than the ball. Most people blurt out "10 cents" for the ball. The right answer is 5 cents, and M2 got 5 cents. The bill split came to $25.92 each, which is correct.

The difference between the dial settings was time, not quality. On low, the six answers took 130 seconds in total. On high, the same six took 212 seconds. Same score, about 40% less waiting on low.

![Bar chart titled “Equally right. Less waiting on low.” Six everyday tasks, each with a green bar for low thinking and a grey bar for high thinking, in seconds. Low is shorter every time: summary 30 against 50 seconds, email 22 against 46, minutes 7 against 18, program 18 against 24, puzzle 24 against 35, bill 29 against 39.](img/dial.png)

That matches what the maker reports from bigger tests: low uses far fewer words of thinking and scores lower on hard exam questions, but for everyday tasks like these, I could not see a difference. The maker's own test scores are on [the model page](https://huggingface.co/Mincofficial/Minico-M2-1.7B), with honest warnings about what they do and do not prove. I did not repeat those tests; six tasks of my own is a quick check, not a proper exam.

## What it costs your computer

![Four boxes titled “What it costs your computer.” 1.1 GB download size. 1.5 GB of memory while running. 13 seconds to load and be ready. 9 to 10 tokens a second. A note below: a token is a piece of a word, and nine a second is about seven words a second.](img/cost.png)

The download is 1.1 GB. While running, it used about 1.5 GB of memory. Memory is the computer's short-term workspace, separate from the storage the download sits on. It was ready to answer 13 seconds after I started it.

Speed is the honest weak point on this machine. It wrote about 9 to 10 tokens a second. A token is a piece of a word, so that is roughly seven words a second. You can read faster than that. Answers took 7 to 50 seconds depending on the task and the dial setting. Usable, but you feel the wait.

On a modern laptop it should be much faster. The maker measured about 99 tokens a second on a fanless MacBook Air, [per the download page](https://huggingface.co/Mincofficial/Minico-M2-1.7B-GGUF). I did not test that machine, so treat that number as their claim, not mine. That test also used the laptop's graphics chip, which this machine does not have, so it is not a like-for-like comparison. Newer laptop chips are also built for this kind of work, and this test machine is not.

## Why this matters

Three reasons, all practical.

**Privacy.** If the model runs on your computer, your words stay on your computer. Summarizing a private document or drafting a personal email does not send anything to a company.

**Cost.** You download it once. After that, every answer is free. There is no per-question charge and no subscription.

**It works anywhere.** No internet means it works on a plane, in a village with bad signal, or when the big services are down.

The trade-off is brains. A 1.7-billion-parameter model is small. The maker says plainly that it makes factual mistakes and can be confidently wrong, [per the model page](https://huggingface.co/Mincofficial/Minico-M2-1.7B). For hard questions, long documents, or anything where being wrong is costly, the big models in data centers are still better. For everyday writing, sums, summaries, and small programs, this was enough — at least on the six tasks I tried, once each.

## The short version

A useful AI model now fits in 1.1 GB, runs offline on an ordinary computer, and lets you choose between fast answers and careful ones. On my test machine it was slow but right, every time. On a newer laptop, the maker says it is about ten times faster.

If you want to try it, the download page has the files and simple instructions, and there is even a version that runs in a web browser, linked from [the model page](https://huggingface.co/Mincofficial/Minico-M2-1.7B). Start with the dial on low. For everyday tasks, you will not miss the extra thinking.

## Sources

- Minico M2 model page: https://huggingface.co/Mincofficial/Minico-M2-1.7B
- Official downloads (the 1.1 GB file I ran): https://huggingface.co/Mincofficial/Minico-M2-1.7B-GGUF
- My run: [run-minico.py](run-minico.py) and [run-minico.json](run-minico.json) — four CPU threads, no graphics card, December 14, 2026. Six tasks, one try each, low and high thinking.

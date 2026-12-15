---
title: "I gave a small AI a checklist that checks its own answers"
slug: i-gave-a-small-ai-a-checklist-that-checks-its-own-answers
date: 2026-12-15
description: "IBM showed a small AI follows fiddly instructions better when a program checks its answer and retries the failed part. I built a tiny version on a CPU and measured it on 16 tasks."
tags: [llm, agents, measurement, cpu]
cover: img/cover.png
coverAlt: "Title card reading “I gave a small AI a checklist that checks its own answers.” Below it: direct answers passed 11 of 16 fiddly tasks; with check-and-retry, 13 of 16; when the model wrote the checklist itself, only 2 of 16 checklists were fully right."
---

![Title card reading “I gave a small AI a checklist that checks its own answers.” Below it: direct answers passed 11 of 16 fiddly tasks; with check-and-retry, 13 of 16; when the model wrote the checklist itself, only 2 of 16 checklists were fully right.](img/cover.png)

Ask an AI for a table with three rows, each row under 20 words. It will usually give you a good table. Then you count the words in row two: 24. The answer looks right and still breaks the rule you set.

This is one of the most common ways AI answers go wrong in real work. Not wild errors — small broken rules. Four bullet points instead of five. A total that does not match the numbers above it. The word you said not to use, used.

On December 14, 2026, IBM Research [announced](https://huggingface.co/blog/ibm-research/programmatic-inference) a fix with a long name: Programmatic Inference, or ProgInf. The plain version: before answering, the AI writes a small program — a checklist — that can test its own answer. If a check fails, only that part gets retried, with the failure explained. IBM reports this lifted a small model's score on instruction-following tests by about 5 points, enough for its 3-billion-parameter model with checks to match the bigger 8-billion model answering directly ([IBM's announcement](https://huggingface.co/blog/ibm-research/programmatic-inference)).

IBM's trained add-on is not downloadable yet — they say they plan to share it soon ([IBM's announcement](https://huggingface.co/blog/ibm-research/programmatic-inference)). So I built the smallest honest version of the idea myself, ran it on a plain CPU, and measured what the checklist actually buys you. Short version: it fixed 2 of the 5 answers that were broken, cost about half as much again in writing and 60% more time, and the hard part is exactly where IBM said it would be — writing a good checklist.

## The idea, in plain words

A model is the file that holds what an AI learned in training. Its size is often given in parameters, the small numbers inside it: 3B means 3 billion of them.

Normally you ask a model a question and it answers in one pass. Nothing checks the answer. If it breaks a rule, you find out, and you ask again.

ProgInf splits the job in two, using the same model twice:

1. **The program writer.** A specially trained version of the model reads your request and writes a small Python program for it. Python is a common programming language. The program holds the rules from your request as checks a computer can test exactly: three rows, each explanation under 20 words, total equals the sum.
2. **The answerer.** The plain model, with no special training, answers the questions inside that program.

The program runs the checks. If one fails, it sends that one answer back with the failure spelled out — "explanation in row 2 has 24 words, exceeds 20" — and tries again, up to a fixed number of attempts. Work that already passed is kept.

Two details matter. First, only the program writer is trained; the answerer is the ordinary model. IBM trained the writer with tens of thousands of example programs, because an untrained model writes programs that fail to run most of the time — IBM reports 74% of untrained programs failed to run at the 3B size when the model was given no examples to copy ([IBM's announcement](https://huggingface.co/blog/ibm-research/programmatic-inference)). Second, some rules cannot be checked by counting. "Each explanation must actually explain why the moon is visible" needs a judgment, so the program can also ask the model itself to judge. Counting checks are exact; judgment checks are only as good as the judge.

IBM's reported gains, on seven instruction-following tests, are 4.7 points at 3B (37.4 to 42.1) and 5.3 points at 8B (41.0 to 46.3), with the 3B-plus-checks model edging past the direct 8B model, 42.1 against 41.0. These are IBM's own measurements on IBM's Granite 4.1 models, not an independent re-run. The biggest gains were on exactly the fiddly stuff: counting and length rules gained about 11 to 12 points. There is a [hosted demo](https://huggingface.co/spaces/ibm-granite/prompt2program) if you want to watch a program get written and retried.

## What I built

I cannot run IBM's version: the trained program writer is not out yet. What I can run is the loop itself — answer, check with a program, send failures back, retry — with the checks written by me instead of by a trained model. That difference is the whole point of the last test below, so keep it in mind: my version tests whether checking helps, not whether a model can write the checks.

The model is Qwen3.5-2B, a 2-billion-parameter model, in a compressed 1.2 GB file, run with llama.cpp (a free program for running models) on four CPU threads (four of the chip's parallel work lanes) and no GPU. A CPU is the main chip in every computer; a GPU is the graphics card that makes AI run faster. This machine has no graphics card, so every answer is slow enough to feel — a few seconds each.

I wrote 16 everyday tasks, each with rules a program can check exactly:

- A three-row table about the daytime moon, each explanation under 20 words (IBM's own example).
- An email in exactly 3 sentences, including "Thursday", never using "please".
- A packing list: exactly 5 bullets, each at most 4 words, one mentioning an umbrella.
- A book record as JSON — a strict data format programs read — with exact keys, a year in range, pages under 400.
- A price table where the total must equal the sum.
- A password of exactly 12 characters with a digit and a capital letter.
- Plus a haiku with rules, an agenda, a headline in all caps, a CSV file (rows of comma-separated values, the format spreadsheets use), an apology note of 20 to 30 words using "sorry" exactly twice, and a few more in that style.

Every task got the same treatment. First, one direct answer. Then the checklist: my Python checks tested every rule, and any failure went back to the model with the broken rule spelled out, up to 3 attempts in total. Same model, same settings both ways. The script and every answer are attached: [run-checks.py](run-checks.py) and [run-checks.json](run-checks.json).

![Animation of the check-and-retry loop. Step 1: the request arrives with its rules. Step 2: the model answers. Step 3: a Python checklist tests every rule. Step 4: a failed rule goes back with the failure spelled out, and the model retries. Step 5: the answer passes every check, or the attempts run out.](img/loop.gif){poster=img/loop-poster.png}

*Still frame: the check-and-retry loop — request, answer, checklist, retry the failed part, pass.*

## What happened

Direct answers passed every rule on 11 of 16 tasks. With check-and-retry, 13 of 16.

The two fixes show the loop working as advertised. The email kept ending with "Please let me know your availability" — the one banned word. The checklist caught it, sent it back twice, and the third attempt dropped the sentence and passed. The haiku forgot the word "wind" in its middle line; one retry fixed it.

The three tasks that never passed are more interesting. All three are counting tasks:

- **The password.** Asked for exactly 12 characters, the model answered `A7b9xK2` — 7 characters. Told it broke the length rule, it answered `A9b7Kx2`. Then the same again. It never got close to 12.
- **The apology note.** It had to be 20 to 30 words with "sorry" exactly twice. Every attempt came back around 15 words with "sorry" once. The feedback named both failures; the answer barely changed.
- **The two paragraphs.** Each paragraph had to stay under 30 words. The first paragraph ran long, and the retry produced the identical text, word for word.

That last one is the honest limit of the loop: a retry is a new roll of the same dice, not a repair tool. When the model cannot count to 12, telling it the count is wrong does not teach it to count. IBM's version has the same boundary — if the attempts run out, the answer can still fail a check, and their trace shows which checks remained unsatisfied.

![Bar chart titled “The checklist fixed 2 of 5 broken answers.” Direct answers passed 11 of 16 tasks; with check-and-retry, 13 of 16. Below: the cost — 579 tokens of writing directly against 871 with retries, and 97 seconds against 156 seconds on this CPU.](img/results.png)

The cost was real but modest. Retries only happen on failure, so total writing grew from 579 tokens to 871 — a token is a piece of a word — about 50% more. Time grew from 97 seconds to 156 seconds across all 16 tasks, about 60% more, on this slow CPU. Eleven tasks needed no retry at all and cost nothing extra. You pay only where the first answer was broken, which is the right shape for a cost.

## The hard part: writing the checklist

In my version, I wrote the checks. In IBM's, the model writes them — that is the part they trained. So I ran one more test: for each of the 16 tasks, I asked the same small model to write the Python checklist itself, then ran its checklist against two sample answers I wrote by hand: one that obeys every rule, and one that breaks them. A good checklist passes the first and catches the second.

The model's checklists were fully right on 2 of 16 tasks.

Eleven of the 16 ran cleanly on both sample answers; two more crashed when called, and three never ran at all. But only 5 passed the good answer, and only 7 caught the bad one. The rest were too strict, too loose, or checking the wrong thing — a checklist that rejects correct answers is worse than none, because the loop then retries good work until the attempts run out.

This lines up with IBM's own finding from the other direction. Untrained, their models wrote programs that mostly failed to run, and scored far below direct answers; the training is what makes the programs usable. My small model could usually write code that runs. Writing code that checks the right rules is the skill that needed training.

![Scorecard titled “Can the model write its own checklist?” Of 16 checklists the model wrote: 11 ran cleanly on both sample answers, 5 passed a correct answer, 7 caught a broken answer, and only 2 did both. A note below: a checklist that rejects good answers is worse than none.](img/checks.png)

## What this means for you

If you use AI for anything with rules — a fixed format, a word limit, a total that must add up, words that must or must not appear — the lesson is not "wait for IBM's release". The loop is simple, and you can use a plain version today:

- **State rules so they can be checked.** "Short" cannot be checked. "Under 20 words" can. Numbers, counts, formats, and banned words are checkable; taste is not.
- **Check the answer with a program where you can.** A word count, a sum, a format test — these are a few lines of code, and they never get tired or skim.
- **Send back the specific failure, not "try again".** "Row 2 has 24 words, limit 20" gives the model something to fix. A vague retry is just another roll.
- **Cap the attempts and keep the trace.** If it still fails after a few tries, you want to know which rule failed — that record of what was checked is the trace, not a confident wrong answer. My three failures would have shipped silently without the checklist; with it, they shipped labelled.
- **Do not trust the model to write its own checks untrained.** 2 of 16 is the measured reason. If a model writes the checklist, test the checklist against answers you know are good and bad before trusting it.

Where does this not help? Rules about meaning — is the explanation true, is the tone right — still need a human or a judgment call from another model, and that judge can be wrong. And a checklist only catches the rules someone remembered to write down. IBM says the same about ProgInf: the trace cannot reveal a requirement the program left out.

The bigger point is the direction. For years the fix for a bigger, more reliable model was a bigger model. IBM's numbers say a 3B model with a checklist matches an 8B model without one on following instructions, and my small run shows the mechanism working — and failing — in miniature. Checking is cheaper than size. That is a trade worth knowing about, whichever model you use.

## Sources

- IBM Research, Programmatic Inference announcement (December 14, 2026): https://huggingface.co/blog/ibm-research/programmatic-inference — gains of 4.7 points at 3B and 5.3 at 8B, untrained-program failure rates, moon-table example, adapter planned for release. IBM's own measurements.
- Programmatic Inference preprint (arXiv, submitted December 4, 2026): https://arxiv.org/html/2612.08326v1
- ProgInf hosted demo: https://huggingface.co/spaces/ibm-granite/prompt2program
- Mellea, the open-source library the programs are written in: https://github.com/generative-computing/mellea
- Granite 4.1 3B model page: https://huggingface.co/ibm-granite/granite-4.1-3b
- My run: [run-checks.py](run-checks.py) and [run-checks.json](run-checks.json) — Qwen3.5-2B, four CPU threads, no graphics card, December 15, 2026. Sixteen tasks, one direct answer each, up to 3 attempts with checks. My checks were written by me, not by a trained model; this tests the loop, not IBM's ProgInf itself.

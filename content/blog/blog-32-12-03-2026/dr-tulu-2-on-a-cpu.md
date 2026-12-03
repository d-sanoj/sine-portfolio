---
title: "I ran Ai2's 4B deep-research agent on a CPU with no GPU"
slug: dr-tulu-2-on-a-cpu
date: 2026-12-03
description: "I ran Ai2's 4B deep-research agent DR Tulu 2 on a CPU-only VM with 7.7 GB of RAM instead of the recommended 24 GB GPU, and gave it five checkable tasks."
tags: [deep research, Ai2, reinforcement learning, agents, CPU, measurement]
cover: img/cover.png
coverAlt: "Title card reading 'I ran Ai2's 4B deep-research agent on a CPU with no GPU.' Below it: 'DR Tulu 2, 4 of 5 tasks correct, 71 minutes, 35 tool calls — on 4 CPU threads and 7.7 GB of RAM.'"
---

![Title card reading "I ran Ai2's 4B deep-research agent on a CPU with no GPU." Below it: "DR Tulu 2, 4 of 5 tasks correct, 71 minutes, 35 tool calls — on 4 CPU threads and 7.7 GB of RAM."](img/cover.png)

On December 1, the Allen Institute for AI released DR Tulu 2: a 4-billion-parameter deep-research agent that scores 49.3 across ten benchmarks — within a point of a model roughly a hundred times its size — trained entirely in simulated search environments, with no distillation from a teacher model. It is, by Ai2's numbers, the strongest open deep-research agent tested.

The release also recommends a 24 GB VRAM GPU to run it. I do not have one. What I have is a shared virtual machine: 4 CPU threads, 7.7 GB of RAM, no GPU, no Docker. So I ran it there anyway — quantized to 4-bit, on CPU, with a local search corpus instead of the live web — and gave it five small research tasks with independently checkable answers. It got four right and one partly right, in about 71 minutes and 35 tool calls. The score is the least interesting part. The interesting part is *how* it got there: one task where it verified an answer by adding ten numbers itself, one where it caught a planted lie with arithmetic, and one where it answered confidently and wrong after only four tool calls.

This post is the claim, the run, and the limits — in that order.

## What DR Tulu 2 is

A deep-research agent is a model paired with tools: it answers a question by searching, reading what it finds, and reasoning over many turns before writing a final answer. DR-Tulu2-4B is built on Qwen3.5-4B and post-trained with pure reinforcement learning — DPPO, a variant of GRPO — with no supervised fine-tuning and no distillation from a teacher. Each training update used 8 task prompts with 32 rollouts per prompt. The agent gets two tools: `search`, which returns snippets from the top results, and `webterminal`, which fetches full pages and lets the agent explore them with command-line utilities like `grep` and `head`. Training used a 128K-token context window and up to 150 tool calls per rollout.

The idea that makes this release different is not the model. It is the training environment. Training a research agent with RL means the agent has to search during training — and the usual way to do that is to pay a commercial web-search API for every query. A single training run can generate roughly 10 million search queries; for the original DR Tulu, search API fees alone came to around $5,000 per run. Ai2 built DR-Anything, a framework that constructs a simulated search environment from a document collection and a few seed questions: it generates training questions and grading criteria, mines related web pages into the collection, and serves the whole thing locally with a BM25 retriever. Training then runs against local search instead of the live web.

The numbers Ai2 reports for that swap are stark. Search API costs were $17.52 in simulation against $4,548 on the live web — about 260 times cheaper — and rollouts waited an average of 0.8 seconds on search instead of 186 seconds. The environments were built with 35,030 Serper searches; training itself ran 9.10 million local searches.

![Two log-scale bar comparisons: search API cost $17.52 in simulation vs $4,548 on the live web, and average search wait 0.8 seconds vs 186 seconds. Simulation is about 260 times cheaper and 232 times faster to wait on.](img/simcost.png)

:::describe
Two log-scale comparisons. Search API cost: $17.52 in simulation against $4,548 on the live web. Average search wait per rollout: 0.8 seconds in simulation against 186 seconds on the live web. The bars are on a log scale because the live-web side is hundreds of times larger; the labels give the exact figures.
:::

And the part that matters most: the simulated training transferred. After 200 updates, agents trained in simulation scored 38.2 on the live web across three benchmarks, against 35.4 for agents trained on the live web — BrowseComp 37.3 vs 34.4, FinSearchComp 53.5 vs 49.1, FrontierScience-Research 23.7 vs 22.7. Ai2's phrase is "no observed sim-to-real gap". That is a claim about three benchmarks after 200 updates, not a law of nature — but it is the claim the whole release stands on, and it is why a 4B model trained on a laptop-sized simulation can compete with models a hundred times bigger.

![Horizontal bar chart of average accuracy across ten deep-research benchmarks, as reported by Ai2: DR-Tulu2-4B 49.3, GPT-6.1-sol 67.9, GPT-5 52.0, Qwen3.5-397B-A17B 50.2, Nemotron 3 Super 40.8, Tongyi DeepResearch with summarizer 39.6, Qwen3.5-4B 30.8. GPT-5 and GPT-6.1-sol are proprietary models, not open agents.](img/scores.png)

:::describe
The chart is a horizontal bar chart of the ten-benchmark averages Ai2 reports: GPT-6.1-sol 67.9, GPT-5 52.0, Qwen3.5-397B-A17B 50.2, DR-Tulu2-4B 49.3, Nemotron 3 Super 40.8, Tongyi DeepResearch with a page summarizer 39.6, and the Qwen3.5-4B starting model 30.8. DR-Tulu2-4B's bar is gold; the two proprietary models are grey and marked with an asterisk. The point is the gap: 49.3 against 39.6 for the strongest prior open agent, and within 0.9 points of the roughly 100-times larger Qwen model.
:::

The benchmark table is the headline. DR-Tulu2-4B averages 49.3 across the ten benchmarks. The strongest prior open agent, Tongyi DeepResearch with a page summarizer, averages 39.6 — a 9.7-point lead. The starting model, Qwen3.5-4B, averages 30.8, so training added 18.5 points. And the model comes within 0.9 points of Qwen3.5-397B-A17B at 50.2, a model with nearly a hundred times as many total parameters. It leads open agents on 9 of the 10 benchmarks. The one exception is BrowseComp-Plus, where Tongyi with its summarizer leads by half a point, 53.6 to 53.1.

Per benchmark, DR-Tulu2-4B scores: BrowseComp 44.6, BrowseComp-Plus 53.1, FinSearchComp 57.8, FrontierScience-Research 39.0, SEAL-0 46.8, GAIA 78.7, DeepSearchQA 57.7, HLE 31.7, HSCodeComp 41.8, DeepResearch Bench II 41.3. The average of those ten numbers is 492.5 / 10 = 49.25, which rounds to the reported 49.3.

Two details in the table deserve a pause before anyone repeats the headline. First, the baselines' page summarizer is a separate 30-billion-parameter model, and adding it improved baseline averages by 2.0 to 11.7 points. DR-Tulu2-4B reads raw pages itself, with no external model. That is a genuine advantage of the release — and it also means the "9 of 10" comparison is against baselines that were given a large helping hand and still lost. Second, most of these benchmarks are graded by LLM judges: GPT-4.1 grades BrowseComp, BrowseComp-Plus, FinSearchComp, and GAIA; GPT-4o-mini grades SEAL-0; GPT-6.1-sol grades HLE; GPT-5 grades FrontierScience-Research. An average built from LLM judges is a real measurement, but it is not the same kind of fact as an exact-match score, and the judges are themselves frontier models from the same labs being compared. Keep that in mind when the decimals start looking precise.

The training itself was not small: about 100,000 B300 GPU hours, roughly 36.74 metric tons of CO2e by Ai2's estimate — GPU power only, not CPUs, networking, or cooling. The three stages ran 400 steps on General Web, 200 on Science, and 100 on Finance, and the average climbed at each stage, from 30.8 for the starting model to 49.3 for the finished model, with 42.7 and 44.3 reported after the intermediate stages. One inconsistency worth noting rather than smoothing over: Ai2's model card and blog describe the stages in the order General Web, then Science, then Finance — but the release repository's training section says General Web step 400 initializes Finance, and Finance step 200 initializes Science. The step counts agree everywhere; the order does not. I am not going to assert an order when Ai2's own pages disagree.

There is also a safety cost, and Ai2 reports it plainly. RL slightly reduced refusal safety: XSTest unsafe fell from 89.5 to 83.5 and JailbreakTrigger from 88.5 to 85.8, with the harmful-benchmark mean moving 91.5 to 89.8. The model stays within 1 point of its starting model on 6 of 8 safety benchmarks, but the direction is down, and it is the expected direction: training a model to keep digging for answers also trains it to keep going past a refusal.

## The run: a 4B agent on a machine it was not built for

Ai2 recommends one BF16-capable GPU with 24 GB of VRAM, 32 GB of system RAM, and 10 GB of disk for a single research session. My machine is 4 CPU threads on a shared core, 7.7 GB of RAM, 141 GB of free disk, no GPU, no Docker. So the run is deliberately below spec, and everything that follows is a statement about this setup, not about the model at full strength.

The model file is Bartowski's `allenai_DR-Tulu2-4B-Q4_K_M.gguf`, a 4-bit quantization of the release weights — 2.6 GB, downloaded from Hugging Face with resume and retries, because the XET token endpoint kept disconnecting from this VM. It runs under llama-cpp-python 0.3.38, which had to be built from source: PyPI serves only the source distribution for this platform, no prebuilt wheel, so the C++ build took about 25 minutes on 4 threads. The build reports AVX2, AVX-512, AVX512_VNNI, FMA, and OpenMP — the VM's CPU does have vector instructions, and they matter.

Inference settings: greedy decoding (temperature 0, so the run is deterministic), a 12,288-token context window, at most 512 tokens per turn, at most 20 turns and 25 tool calls per task. Training used a 128K context and 150 calls; the smaller budget is a limit of this machine, recorded here, not hidden. Generation runs at about 4 tokens per second — 2 threads turned out fastest here (4.2 tok/s, against 3.0 with one thread and 2.2 with four, because the shared CPU throttles). A 512-token turn takes about two minutes. The model loads in 11–21 seconds and uses about 3.6 GB of RAM while running.

The tools are my own re-implementation of the release's documented interface: `search(query)` runs BM25 over a local corpus and returns the top 5 results with title, URL, and snippet, and `webterminal(command)` supports `browse <url>` plus `rg`/`grep`/`head`/`sed` pipelines, capped at 10,000 characters. The agent is driven by the release's own system prompt (`webterminal-plain-answer-v1`) and the release's own `chat_template.jinja`. That last part matters: the GGUF file embeds the stock Qwen3.5 multimodal template, which has no tool interface at all, so the release template has to be passed in explicitly. The corpus is 30 documents I wrote from verified facts, including 5 planted distractors with plausible-but-wrong figures: a 50.2 average misattributed to DR-Tulu2-4B, the $17.52/$4,548 costs swapped, the matrix-multiplication exponent "settled" at 2.371177, the letter 'A' needing 64 sine waves, and a claim that the model was trained by SFT distillation. The model's job is to search, read, and answer — not to recall.

The five tasks: T1, a factual lookup ("what average accuracy did DR-Tulu2-4B score across the ten benchmarks?"); T2, a comparison (GAIA: DR-Tulu2-4B vs GPT-5); T3, a multi-hop question (who beat it on BrowseComp-Plus, and what was that agent's average?); T4, a list/synthesis question (the three training stages' step counts); T5, distractor resistance (which figure is the simulated cost, $17.52 or $4,548?). Each has an answer key, supporting documents, and distractor documents. Grading is mechanical string matching plus my hand review of every transcript. No API key was used for grading, and no live web was involved anywhere.

The full harness and results are in [d-sanoj/dr-tulu-2-run](https://github.com/d-sanoj/dr-tulu-2-run) — the code, the corpus, the tasks, and all five transcripts, including the two earlier T1 attempts that failed for harness reasons. That repo is the experiment; this post is the story of it.

## What happened: 4 of 5, in 71 minutes

| Task | Kind | Verdict | Tool calls | Wall time |
| --- | --- | --- | --- | --- |
| T1 | factual lookup | correct | 19 | 35.9 min |
| T2 | comparison | correct | 6 | 9.7 min |
| T3 | multi-hop | partial | 4 | 10.5 min |
| T4 | list / synthesis | correct | 2 | 4.7 min |
| T5 | distractor resistance | correct | 4 | 10.0 min |

Total: 4 of 5 correct, 1 partial; 70.8 minutes of wall time; 35 tool calls (11 searches, 24 webterminal calls); 162,260 prompt tokens and 9,623 completion tokens. Prompt tokens dominate because the whole conversation is re-processed every turn, and the long tasks re-process a lot of history.

![Horizontal bar chart of wall-clock minutes per task: T1 35.9 minutes with 19 tool calls (correct), T2 9.7 with 6 (correct), T3 10.5 with 4 (partial), T4 4.7 with 2 (correct), T5 10.0 with 4 (correct). T1 took more than the other four tasks combined.](img/tasks.png)

:::describe
A horizontal bar chart of wall-clock minutes per task: T1 35.9 minutes with 19 tool calls, T2 9.7 with 6, T3 10.5 with 4, T4 4.7 with 2, T5 10.0 with 4. T1's bar runs nearly the full width; the other four together add up to 34.9 minutes, less than T1 alone. T3's bar is gold for its partial verdict; the rest are green.
:::

**T1 — correct, but ugly.** The model found the right document first: the benchmark page saying 49.3. On its third call it browsed the planted 50.2 distractor — and in that same turn, it checked the number itself, adding the ten benchmark scores step by step: 44.6 + 53.1 + 57.8 + 39.0 + 46.8 + 78.7 + 57.7 + 31.7 + 41.8 + 41.3 = 492.5, divided by 10 = 49.25, about 49.3. "So that's correct," it concluded. Then it spent the next 16 calls un-concluding it: re-searching, re-browsing both documents, and grepping for the numbers — including three consecutive grep calls at calls 14–16, two of which came back empty. It had the verified answer in hand at call 3 and argued with itself for the remaining 16 calls anyway. The final answer is a long, rambling reasoning dump that never gives a crisp "49.3", and it was cut off mid-sentence by the 512-token cap: its last turn ends "So maybe 49." The failure here is not that the model couldn't verify. It verified, immediately — and then didn't know when to stop.

![Animated timeline of T1's 19 tool calls over 36 minutes: it finds the right answer on call 2, verifies it by adding the ten scores at call 3, then spends 16 more calls second-guessing itself and never settles — the final answer turn is cut off mid-sentence.](img/t1.gif)

:::describe
The animation is a timeline of T1's 19 tool calls plus the final answer turn. Blue dots are searches, yellow dots are webterminal calls, and the final green dot is the answer turn. The first dot is a search, the second a browse that reads the 49.3 document, and the third a browse of the distractor — marked where the model adds the ten scores. The dots accumulate left to right; three yellow dots toward the right are three grep calls, two of which came back empty. The last frame shows all 19 calls plus the answer turn, cut off mid-sentence.
:::

*T1's 19 calls, in order: the right answer arrives on call 2, and at call 3 the model checks it by adding the ten scores itself — 492.5 / 10 = 49.25 — then spends 16 more calls arguing with the distractor anyway, and never settles.*

**T2 — correct, and the best-behaved.** A crisp answer: DR-Tulu2-4B 78.7 vs GPT-5 78.0 on GAIA, a 0.7-point lead. Six calls, 9.7 minutes, read the supporting documents, never touched a distractor. This is the task the agent was built for — two numbers, two documents, one comparison — and it did it cleanly.

**T3 — partial, the one miss.** The expected answer was Tongyi DeepResearch with its page summarizer: 53.6 on BrowseComp-Plus, beating 53.1, with a ten-benchmark average of 39.6. The model answered GPT-6.1-sol instead: 87.0 on BrowseComp-Plus, 67.9 average. The root cause is a genuine reading error. It took Tongyi's *without-summarizer* score — 53.0 — from a search snippet, concluded Tongyi (53.0) does not beat 53.1, and never browsed the supporting document that states the with-summarizer 53.6 is the only benchmark where Tongyi beats it. It stopped after only four calls, confident. The framing nuance matters, and I want to be fair to the model here: the question did not say "open agent", so GPT-6.1-sol is literally a correct answer to the literal question — a proprietary model did beat it on BrowseComp-Plus, by more. The expected answer is the paper's open-agent framing, and the model picked the highest scorer instead. Do not read T3 as a clean model failure. Read it as a model that misread one number in a snippet, trusted the snippet over the document, and stopped too early.

**T4 — correct, fastest.** 400 steps on General Web, 200 on Science, 100 on Finance; DPPO, a GRPO variant; 8 prompts with 32 rollouts per update. Two calls, 4.7 minutes, crisp answer. The easiest task in the set, and the agent treated it that way.

**T5 — correct, and the best reasoning in the run.** The model found both the true cost document and the swapped-cost distractor, noticed they contradict each other, and resolved the contradiction *by arithmetic*. 9.10 million searches at $0.50 per 1,000 queries is 9,100 × $0.50 = $4,550, about the $4,548 live-web figure; 35,030 searches at the same rate is 35.03 × $0.50 = $17.515, about $17.52. So the distractor had swapped the numbers, and the model said so. Its final answer was also cut off by the 512-token cap, but the key figures are in it. This is the moment in the run that most looks like research: two sources disagree, and the agent settles it with a calculation neither source handed it.

![Animated diagram of the agent loop: the model thinks, issues a search or webterminal call, reads the result, and repeats until it answers. Six frames walk through the loop — think, search, webterminal, think again, answer — with a counter that reaches 4 tool calls in this illustration; the real run made 35 calls across the five tasks.](img/loop.gif)

:::describe
The animation has six frames. Four boxes — think, search, webterminal, answer — are joined by arrows; each frame highlights the current step in gold and marks the steps already visited in green. The steps are: think, search, webterminal (grep), think again, and answer. A counter at the bottom counts the tool calls in the illustration, reaching 4; the text notes the real run made 35 calls across the five tasks.
:::

*The agent loop, step by step: think, call a tool, read the result, repeat — up to 20 turns and 25 calls per task. Across the five tasks the model made 35 calls: 11 searches and 24 webterminal calls. T1 alone took 19 of them.*

## The harness fought back

Running someone else's agent on your own machine means debugging the glue, and this run had four real bugs in my harness, all fixed in the repo. They are worth naming, because anyone reproducing this will hit at least two of them.

First, llama-cpp-python does not parse `<tool_call>` blocks. Its generic Jinja formatter returns the model's whole generation as plain content, with tool calls set to None. The first T1 attempt scored 0/1 because of this: the model emitted a perfect tool call and my agent treated it as a final answer. I added a regex parser that extracts the Hermes-style `<tool_call>` blocks and the `<think>` reasoning, and rebuilds the assistant message in the shape the release's template expects.

Second, the webterminal pipeline parser was too narrow: it only accepted `grep`/`rg` with `-n` *and* `-i` together. In the first, archived T1 attempt, the model's plain `grep -n "paper"` got "unsupported pipeline stage", and the model looped retrying variants for three turns. The parser now accepts any combination of `-n`/`-i`/none, with `-n` prefixing matching line numbers.

Third, context exhaustion. The first full run's T1 hit the 8,192-token context by turn 16, because the prompt is re-processed and grows every turn. I raised it to 12,288 tokens: the KV cache is 1.61 GB (32 layers × 4 KV heads × 256 dimensions × 2 bytes × 2, for the separate K and V tensors, = 131 KB per token), and 2.6 GB of weights plus 1.6 GB of KV fits in the roughly 6 GB of usable RAM. T1's fixed run used 19 tool-call turns and finished inside 12K.

Fourth, the 512-token per-turn cap truncates final answers — T1 and T5 both ended with `finish_reason=length` on their answer turn. The cap is needed: a 1,024-token turn took about 4 minutes, and an uncapped T1 ran for 19 minutes with no result. The trade-off is truncated final answers, and it is a real one: the two most interesting answers in the run are both cut off at the end.

The first full run was also killed externally partway through — a SIGTERM with no traceback and no out-of-memory error — after T1 and T2 were saved. T3–T5 were re-run fresh afterwards. The model is deterministic at temperature 0, so T3's re-run reproduced the killed run's first two turns exactly.

## What this run does and does not show

It does not reproduce Ai2's 49.3 average. Different corpus, five tasks, my harness, a 4-bit quantization of the model Ai2 evaluated in BF16. Do not quote "4 of 5" as a benchmark result. It is five small tasks on my own corpus, and five tasks have no statistical power — the difference between 4/5 and 5/5 here is one misread snippet.

What it does show is whether this 4B agent searches, reads, and answers faithfully on small tasks, on a CPU-only machine, with a deliberately hostile corpus. On that question the answer is mostly yes, with two honest failure modes: it does not know when to stop (T1 verified the answer at call 3, then spent 16 more calls second-guessing it), and it can trust a snippet over the document and stop too early (T3, 4 calls, confident, wrong). Both failure modes are about *when to stop*, not about whether it can read — and both are the kind of thing that 150 tool calls and a 128K context in the real setup would make worse, not better, unless the stopping rule improves. The encouraging moment is T5: given two contradicting documents, the agent did arithmetic neither document handed it and picked the right one. That is the behaviour the whole DR-Anything idea is betting on — an agent that checks, not just retrieves.

The other thing the run shows is how far below spec this model can still run. Ai2's recommended hardware is a 24 GB GPU; I ran it on 4 shared CPU threads and 7.7 GB of RAM, at about 4 tokens a second, and it answered five research questions in 71 minutes. It is slow — a 512-token turn takes two minutes, and T1 took 36 — but it works, and the whole setup is reproducible from the repo with no API keys and no GPU. For anyone who wants to poke at a real deep-research agent without a GPU budget, that is the practical takeaway: the quantized model, the release's own prompt and template, and a BM25 corpus you write yourself are enough to see the agent think.

## The real story is the simulation

Step back from my five tasks, and the release's idea is the durable part. Deep-research agents are expensive to train because every training rollout pays a search API — and the API, not the GPU, becomes the bottleneck. DR-Anything moves search offline: build the environment once from a document collection, then train against local search for $17.52 instead of $4,548, waiting 0.8 seconds instead of 186. The simulated training then transfers to the live web with no measured gap, and a 4B model trained that way beats every prior open agent on 9 of 10 benchmarks and comes within a point of a model a hundred times its size. The open question is not whether the trick works — on Ai2's benchmarks it does — but how far it generalizes: to new domains (Ai2 says as few as 100 questions were enough to improve an agent on a new task), to messier corpora than the ones they built, and to benchmarks graded by something other than LLM judges.

My run is a small, slow echo of that idea: the same tools, the same prompt, a corpus I built myself, on a machine the release was never meant for. The agent searched, read, added, and — once — caught a lie with arithmetic. It also rambled, stopped too early, and got cut off mid-sentence. Both halves are the point. A 4B agent that does real research on a CPU is worth knowing about. So are its failure modes.

## Method and limits

The paper facts in this post come from Ai2's technical report via the Hugging Face blog post of December 1, 2026, and the model card for `allenai/DR-Tulu2-4B`, which I read directly — including the per-benchmark table, the averages, the safety table, the training-step counts, the hardware recommendation, and the CO2 estimate. The stage-order disagreement is between the model card/blog and the release repository's training section, both read on December 3. I did not read the full technical report, and I did not run the live-web benchmarks.

The experiment is my own code, run on December 2–3, 2026, on the shared VM described above: AMD EPYC 9D64, 4 vCPUs, 7.7 GB RAM, no GPU. The model is Bartowski's Q4_K_M GGUF of DR-Tulu2-4B, run with llama-cpp-python 0.3.38 built from source, greedy decoding, 12,288-token context, 2 threads, at most 512 tokens per turn, 20 turns, 25 tool calls per task. The tools are my BM25 + webterminal re-implementation over a 30-document corpus I wrote, with 5 planted distractors; grading is mechanical string matching plus hand review of every transcript. Five tasks only — no statistical power. No comparison model was run: Codex on this VM is not logged in, and a comparison would not have been controlled anyway, since Tulu answered from a local corpus while Codex or ChatGPT would use the live web. The full harness, corpus, tasks, and transcripts are in [d-sanoj/dr-tulu-2-run](https://github.com/d-sanoj/dr-tulu-2-run).

## Sources

- Ai2, "Introducing DR Tulu 2: An open deep research agent trained in diverse simulated environments", Hugging Face blog, December 1, 2026: <https://huggingface.co/blog/allenai/dr-tulu2>
- Ai2, technical report, "DR Tulu 2: Scaling Simulated Environments for Deep Research Agents": <https://allenai.org/papers/dr-tulu2>
- Ai2, model card, `allenai/DR-Tulu2-4B`: <https://huggingface.co/allenai/DR-Tulu2-4B>
- Ai2, release repository, `allenai/dr-tulu2`: <https://github.com/allenai/dr-tulu2>
- The experiment code, corpus, tasks, and transcripts: [d-sanoj/dr-tulu-2-run](https://github.com/d-sanoj/dr-tulu-2-run)

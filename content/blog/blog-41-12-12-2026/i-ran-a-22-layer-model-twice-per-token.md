---
title: "I ran a 22-layer model twice per token on a CPU"
slug: i-ran-a-22-layer-model-twice-per-token
date: 2026-12-12
description: "Nanbeige4.3-3B stores 22 layers and runs them twice per token. I ran its official Q4_K_M GGUF on four CPU threads: 1.91-1.95 generation tok/s, 3,441 MiB peak RSS, and 4 of 6 small tasks passed."
tags: [llm, agents, measurement, cpu]
cover: img/cover.png
coverAlt: "Title card reading “I ran a 22-layer model twice per token on a CPU.” Below it: 1.91-1.95 tok/s generation with Q4_K_M on four CPU threads and no GPU; 4 of 6 short terminal, coding and reasoning smoke-test tasks passed; 3.36 GiB peak memory, loaded in 15.7 seconds at 4K context."
---

![Title card reading “I ran a 22-layer model twice per token on a CPU.” Below it: 1.91-1.95 tok/s generation with Q4_K_M on four CPU threads and no GPU; 4 of 6 short terminal, coding and reasoning smoke-test tasks passed; 3.36 GiB peak memory, loaded in 15.7 seconds at 4K context.](img/cover.png)

Nanbeige4.3-3B is built around a simple trade: store 22 Transformer layers, then run that same stack twice for every token. Nanbeige describes it as a compact agentic model with 3B non-embedding parameters, built on Nanbeige4.2-3B and released under Apache 2.0, [per its model card](https://huggingface.co/Nanbeige/Nanbeige4.3-3B). The Hugging Face repository was created on December 8, 2026, [per its API metadata](https://huggingface.co/api/models/Nanbeige/Nanbeige4.3-3B). Four days later, I downloaded the official Q4_K_M GGUF and ran it on this machine: four CPU threads, no GPU, 4,096 tokens of context.

The claim that made me look is in Nanbeige's own benchmark table. It reports **68.57 on Terminal-Bench 2.1** for Nanbeige4.3-3B, against **29.20 for Qwen3.5 9B** and 65.17 for Spark-X2.6-4B, [in the same table](https://huggingface.co/Nanbeige/Nanbeige4.3-3B). Those are Nanbeige's reported scores, not mine. I did not reproduce Terminal-Bench. What I could check locally was narrower and, for anyone thinking about running the model, still useful: whether the looped model loads and generates on a plain CPU, how fast it is, how much memory it takes, and whether it handles a handful of terminal, coding, and reasoning tasks with known answers.

The short version is less magical and more interesting. The model loaded in 15.75 seconds, generated at 1.95 and 1.91 tokens per second in two fixed-length runs, and peaked at 3,441 MiB of resident memory. In non-thinking mode it passed four of my six small tasks. It counted log failures, solved the arithmetic and logic prompts, and gave a safe way to stop a listening process. It missed the human-readable part of a shell-command task and talked itself into a contradiction on a Python closure question, hitting the output cap before giving the fix. That is a usable local model, not a CPU speedster, and that is consistent with the architecture: the weights are compact, but the work per token is not.

## The loop, mechanically

A conventional decoder-only Transformer sends each token through a fixed stack of distinct layers. A 44-layer model stores 44 sets of attention and feed-forward weights, and the token passes through each set once. Nanbeige4.3-3B stores 22 sets and applies them twice. Its public configuration sets `num_hidden_layers` to 22 and `num_loops` to 2, with a hidden size of 3,072, 48 attention heads, 8 key-value heads, and a maximum position count of 524,288, [in `config.json`](https://huggingface.co/Nanbeige/Nanbeige4.3-3B/blob/main/config.json).

The reference implementation makes the distinction concrete. It loops over the same `self.layers` list for each pass, applies the final RMS norm after each loop, and gives every layer application its own KV-cache index, [in `modeling_nanbeige.py`](https://huggingface.co/Nanbeige/Nanbeige4.3-3B/blob/main/modeling_nanbeige.py). So the second pass is not a replay with identical activations. It receives the normalized output of the first pass and computes new attention and feed-forward updates from it. The weights are shared; the hidden state is not.

![Diagram comparing a conventional 44-layer stack, with 44 distinct layer weights, against Nanbeige4.3-3B, whose 22 stored layers run in pass 1 and then again in pass 2. The result is 44 layer applications, with separate KV cache slots for each pass.](img/loop.png)

:::describe
Loop diagram. A conventional 44-layer stack stores 44 distinct sets of layer weights and applies each once. Nanbeige4.3-3B stores 22 decoder layers and applies the same stack twice, for 44 layer applications per token. The implementation normalizes between passes and keeps separate KV cache slots for the two passes, so storage is shared but activations and cache state are not.
:::

That is the whole bargain. Looping can give a model more sequential computation without storing another copy of the stack. It does not make the extra computation free. Every generated token still pays for 44 layer applications, and the KV cache still needs room for both passes. On a CPU, that repeated work still has to be paid for every generated token.

There is also a parameter-counting detail worth stating plainly. Nanbeige calls this a 3B non-embedding model. Counting only the 22 Transformer blocks from the public dimensions gives 3,149,008,896 parameters, plus a 3,072-parameter final norm. The vocabulary embedding and the untied output head add 510,394,368 parameters each. Together, the stored checkpoint has 4,169,800,704 parameters. That arithmetic matches the safetensors index, whose `total_size` is 8,339,601,408 bytes of BF16 tensor data, [in the repository](https://huggingface.co/Nanbeige/Nanbeige4.3-3B/blob/main/model.safetensors.index.json). None of this contradicts Nanbeige's label; it just means “3B” is not the total number of stored parameters. The download and memory numbers below come from the quantized file I actually ran.

## The other half of the claim: distillation

The loop was already present in Nanbeige4.2-3B. For 4.3, Nanbeige says the main training change was an on-policy distillation stage between supervised fine-tuning and reinforcement learning, using Nanbeige4.3-33B as the teacher, [according to its technical report](https://huggingface.co/Nanbeige/Nanbeige4.3-3B/blob/main/report.pdf). In that stage, the 3B student generates its own replies. Data curation emphasizes critical and error-prone turns where the teacher is stronger, the frozen 33B teacher provides token-level reverse-KL signals, and response-level weights come from pairwise judging against cached teacher replies. Nanbeige says OPD gives substantial gains and a strong initialization for the RL that follows.

That matters when reading the benchmark table. This is not evidence that looping alone turns any 3B model into a model that beats a 9B model. Architecture, teacher, data curation, SFT, distillation, and RL all arrive in the same checkpoint. My local run cannot separate those causes either. It can only test the finished artifact.

Nanbeige reports results across 41 benchmarks and says the model leads the compared models overall, including larger 9B and 15B baselines, [on the model card](https://huggingface.co/Nanbeige/Nanbeige4.3-3B). The table also reports 67.85 on SWE-bench Pro, 71.97 on Claw-Eval, 64.80 on Toolathlon-verified, 89.40 on GPQA Diamond, and 95.08 on AIME 2026. I am listing those as Nanbeige's reported figures, with the same caution as the Terminal-Bench score. The card says its row was evaluated in thinking mode with `preserve_thinking=true`. The report says agentic evaluations used temperature 1.0 by default, top-p 0.95, top-k 20, and a 512K context window; for benchmarks without their own code framework, it used Claude Code with a 64K maximum output and context compaction at 70%, [in the report appendix](https://huggingface.co/Nanbeige/Nanbeige4.3-3B/blob/main/report.pdf). That appendix does not specify the harness used for Terminal-Bench 2.1, so I am not attaching the Claude Code conditions to the 68.57 figure.

Those conditions are far from my test. I used a 4-bit GGUF, 4K context, no tools, no shell access for the model, and six short prompts. If the model did well, that would not verify 68.57. If it did badly, that would not refute it. The local question was whether the checkpoint is usable and coherent at CPU scale.

## What I ran

I used Nanbeige's official GGUF repository, not a community conversion. It offers BF16, Q8_0, Q6_K, and Q4_K_M files; the Q4_K_M file is listed at 2.60 GiB and suggested for 8 GB devices or longer context windows, [per the GGUF card](https://huggingface.co/Nanbeige/Nanbeige4.3-3B-GGUF). The file I downloaded was **2,793,675,360 bytes**, with SHA-256 `13e6af49c47760a4f05cb438ca6d0828ff351f937e9f3fd78ae87a54b23c67d8`, matching the size and hash in the [repository API metadata](https://huggingface.co/api/models/Nanbeige/Nanbeige4.3-3B-GGUF?blobs=true).

The runtime was the official llama.cpp `b13171` Ubuntu x64 release. Nanbeige says llama.cpp needs `nanbeige` architecture support and recommends the Jinja chat template, flash attention, temperature 0.6, top-p 0.95, and top-k 20 for reasoning and chat, [in the GGUF instructions](https://huggingface.co/Nanbeige/Nanbeige4.3-3B-GGUF). I ran `llama-server` with four generation threads, four batch threads, a 4,096-token context, flash attention on, and q5_1 for both K and V cache, which is the quantized KV target Nanbeige lists for Q4_K_M. No GPU offload was used.

The attached runner, [run-nanbeige.py](run-nanbeige.py), starts the server, records load time, runs two fixed-length 128-token completions for prompt and generation speed, sends the six tasks in non-thinking mode, scores the visible answers against fixed checks in the script, records peak resident memory, and writes [run-nanbeige.json](run-nanbeige.json). The sampling settings for the tasks were temperature 0.6, top-p 0.95, top-k 20, seed 1234, and a 384-token output cap. One sample per task is deliberate smoke-test scope, not a reliability estimate.

## Speed and memory

The server became healthy 15.75 seconds after the runner started it. That is process start to ready, with the model file already on disk; it does not include downloading the weights or starting Python. Peak resident memory for the server process was 3,608,207,360 bytes, or 3,441 MiB.

For speed, I used the same 206-token prompt twice, at temperature 0, and forced 128 generated tokens each time. Prompt processing ran at 7.27 tokens per second on the first run and 6.84 on the second. Generation ran at 1.95 and 1.91 tokens per second. Those are llama.cpp's reported timings, recorded in the results file.

| Run | Prompt tokens | Prompt speed | Generated tokens | Generation speed |
|---|---:|---:|---:|---:|
| 1 | 206 | 7.27 tok/s | 128 | 1.95 tok/s |
| 2 | 206 | 6.84 tok/s | 128 | 1.91 tok/s |

At roughly two generated tokens per second, a 384-token answer takes about three and a third minutes of generation alone. That matched the task run: three answers hit the 384-token cap and took 207.3 to 218.9 seconds each. That timing is consistent with paying for repeated layer applications on this VM, though I did not run a non-looped baseline to isolate the loop as the cause. The 22 stored blocks contain about 3.15B parameters, but applying them twice means about 6.30B block-parameter applications per generated token, before the 0.51B output head. Calling it simply a 3B model hides both the 4.17B stored total and the repeated compute.

![Bar chart of prompt and generation speed over two 128-token completions, with download size, load time, and peak resident memory below. Prompt speed was 7.27 and 6.84 tokens per second; generation speed was 1.95 and 1.91 tokens per second. Download was 2,793,675,360 bytes, load took 15.75 seconds, and peak RSS was 3,441 MiB.](img/speed.png)

:::describe
Speed chart for the official Q4_K_M GGUF in llama.cpp on four CPU threads, 4K context, no GPU. Prompt processing: 7.27 tokens per second on run 1 and 6.84 on run 2. Generation: 1.95 tokens per second on run 1 and 1.91 on run 2. The download was 2,793,675,360 bytes, the server loaded in 15.75 seconds, and peak resident memory was 3,441 MiB.
:::

The context choice matters. The model advertises up to 524,288 tokens, [on both the model and GGUF cards](https://huggingface.co/Nanbeige/Nanbeige4.3-3B-GGUF), but I did not test anything close to that. A looped model needs KV entries for 44 layer applications. From the public dimensions — 44 applications, 8 KV heads, head dimension 128, and separate K and V tensors — an FP16 cache is 180,224 bytes, or 176 KiB, per token before runtime overhead. At 524,288 tokens, that arithmetic gives 88 GiB of KV cache alone. Quantized cache reduces it, and llama.cpp's exact allocation is a separate question, but the direction is clear: a 2.60 GiB weight file does not imply a 512K context fits on an 8 GB machine. My 4K run says nothing about long-context quality or memory at 64K, 128K, or 512K.

## Six tasks, scored plainly

The tasks were small enough to have known answers and varied enough to catch obvious incoherence:

| Task | What counted as a pass | Result | Wall time |
|---|---|---:|---:|
| Largest log files | One command, recursive, human-readable sizes, largest first, top five | Fail | 36.8 s |
| Count log failures | Exactly three 503s, first at `/api/items` | Pass | 31.0 s |
| Python closure bug | Prints `[2, 2, 2]` and binds `i` with a default argument | Fail | 218.9 s |
| Work-rate calculation | 13 1/3 additional hours, with the remaining-work calculation | Pass | 207.3 s |
| Stop a listener safely | Identify the port 8080 process and send TERM, not KILL | Pass | 154.3 s |
| Mislabelled boxes | Draw from the Mixed-labelled box and cover both fruit cases | Pass | 209.8 s |

The failures were specific. For the largest-log-files task, the model produced a recursive `find` command that sorted byte counts and took the top five, but printed raw bytes after I had asked for human-readable sizes. The shape was close; the requested output was not.

The Python closure answer was worse. It first said the code printed `[3, 3, 3]`, then argued with itself, reached `[2, 2, 2]`, and kept going until the 384-token cap stopped it before the corrected append line appeared. A short factual question became a long self-correction. That also showed up in the passes: the work-rate and mislabelled-boxes answers were correct on the checks, but both hit the cap after long explanations. Non-thinking mode did not make this checkpoint terse.

The cleanest answer was the log count: `count=3; first=/api/items`, in the exact format requested. The graceful-stop answer identified the listener with `ss`, used `kill -TERM <PID>`, and added comments, an alternative `netstat` command, and notes after I had asked for commands only. I scored the substance as a pass because the commands were right and no KILL command was issued; the extra prose is still a format miss worth noticing.

![Chart of the six smoke-test tasks, each marked pass or fail, with bars showing wall time. Largest log files failed in 36.8 seconds; count log failures passed in 31.0; Python closure failed in 218.9; work-rate passed in 207.3; stop a listener safely passed in 154.3; mislabelled boxes passed in 209.8.](img/tasks.png)

:::describe
Task chart, non-thinking mode, one sample each. Largest log files failed in 36.8 seconds. Count log failures passed in 31.0 seconds. Python closure bug failed in 218.9 seconds. Work-rate calculation passed in 207.3 seconds. Stop a listener safely passed in 154.3 seconds. Mislabelled boxes passed in 209.8 seconds. Bars show wall time; three answers hit the 384-token cap.
:::

This is not Terminal-Bench in miniature. The model did not inspect a filesystem, run commands, recover from tool errors, edit files, or leave an environment in a checked final state. It answered prompts about terminal work. That distinction is the difference between a model that can describe a command and an agent that can finish a job. Nanbeige's reported Terminal-Bench result concerns the second setting, under its stated evaluation conditions. My six prompts only test whether the local quantized checkpoint produces sensible answers to short, known-answer questions.

## What I take from it

My take is that the loop is a storage-for-compute trade, not a free doubling. Nanbeige4.3-3B stores 4.17B parameters in total, applies its 22 blocks twice, and needs separate KV slots for both passes. On this CPU that produced about two generated tokens per second and answers that were often much longer than the question needed. The four passes show the quantized checkpoint can handle several ordinary terminal and reasoning prompts. The two failures show why I would not trust it unattended from this evidence alone.

The limits are not footnotes; they define the result. I ran one official 4-bit quantization, on one four-thread VM, at 4K context, with one seed and one sample per task. I did not compare Q6_K or BF16, did not test tool calling, did not run a second model beside it, and did not reproduce any Nanbeige benchmark. The speed figures belong to llama.cpp build `b13171` and this machine. The task score belongs to six prompts I wrote. The 68.57 Terminal-Bench figure remains Nanbeige's reported result under Nanbeige's evaluation setup.

What is verified locally is still interesting: a checkpoint that stores 22 layers, applies them twice, and carries a 512K advertised context can be downloaded as a 2.79 GB Q4_K_M file and run on four CPU threads. Whether the loop plus distillation is a durable advantage over simply storing a deeper model is a larger question. This run shows the artifact is real and usable at small scale; it does not settle the benchmark claim.

## Sources

- [Nanbeige4.3-3B model card and benchmark table](https://huggingface.co/Nanbeige/Nanbeige4.3-3B)
- [Nanbeige4.3-3B technical report](https://huggingface.co/Nanbeige/Nanbeige4.3-3B/blob/main/report.pdf)
- [Nanbeige4.3-3B configuration](https://huggingface.co/Nanbeige/Nanbeige4.3-3B/blob/main/config.json)
- [Nanbeige4.3-3B reference implementation](https://huggingface.co/Nanbeige/Nanbeige4.3-3B/blob/main/modeling_nanbeige.py)
- [Official Nanbeige4.3-3B GGUF repository](https://huggingface.co/Nanbeige/Nanbeige4.3-3B-GGUF)
- [llama.cpp b13171 release](https://github.com/ggml-org/llama.cpp/releases/tag/b13171)
- Local runner: [run-nanbeige.py](run-nanbeige.py)
- Local results: [run-nanbeige.json](run-nanbeige.json)

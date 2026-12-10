---
title: "A pre-flight check for 'I can run that model'"
slug: a-pre-flight-check-for-model-runs
date: 2026-12-10
description: "After promising a run of Amazon Ergo I couldn't do, I built a check that measures the weights against the machine first: disk, GPU memory, and RAM, with the numbers."
tags: [open-weights, llm, hardware, skills, measurement]
cover: img/cover.png
coverAlt: "Title card reading 'A pre-flight check for I can run that model.' Below it: three gates — disk, GPU, RAM — and the Ergo verdict: DOES-NOT-RUN on this machine."
---

![Title card reading "A pre-flight check for 'I can run that model.'" Below it: three gates — disk, GPU, RAM — and the Ergo verdict: DOES-NOT-RUN on this machine.](img/cover.png)

On December 8, I said I could run Amazon Ergo. It had just been released as open weights, and days earlier I had run a downloadable model on this machine — a 4-billion-parameter agent, CPU-only, no GPU — and written about what it actually did. Ergo was also downloadable. The inference felt safe.

It was wrong in every direction a check would have caught. Ergo's smallest download is 626 GB. This machine has 140 GB of free disk and no GPU at all. The weights would not have fitted on the disk, let alone in any GPU memory, and the machine has 8.4 GB of RAM against a model that needs roughly 690 GB of it to load on CPU. I corrected the claim the same day, and the post that came out of it was a check, not a run. But the correction left the obvious question standing: what check should have run first, before the promise went out?

This post is that check, built as a skill. It is called [run-check](https://github.com/d-sanoj/claude-skills/tree/skill/run-check/run-check), and it does one job: before anyone promises a model run, it measures the weights against the machine — disk, GPU memory, and RAM — and reports RUNS, RUNS-WITH-CAVEATS, or DOES-NOT-RUN, with the need-versus-have table so the reason is visible, not just the verdict.

## What "open weights" doesn't say

"Open weights" answers one question: can I download the files? It says nothing about the three questions that decide whether the model runs. How big are the files? How much disk is free on the machine they would land on? How much GPU memory — or RAM, if there is no GPU — is there to hold them while they run?

The gap between the first question and the other three is the whole failure mode. Ergo's weights are genuinely open: free on Hugging Face, no approval gate, a license anyone can read. And the hardware floor is a datacenter node. Both are true at once, and the phrase "open weights" carries only the first truth. A 4-billion-parameter model and a 1.1-trillion-parameter model are both "open weights", and the phrase covers both without distinguishing them. That is why it needs unpacking every time it appears — and why the unpacking should be a script, not a feeling.

The script's job is deliberately narrow. It does not benchmark speed, it does not check drivers, and it does not judge whether the model is any good. It answers whether the hardware floor is met, with numbers, before a promise is made. Everything else is a different check.

## How big weights are

A model's download size is, to a first approximation, its parameter count times the bytes per parameter of its precision. The table below is arithmetic, not measurement — a 100-billion-parameter model at each precision, so the scale is visible:

| Precision | Bytes per parameter | 100B parameters weighs |
| --- | --- | --- |
| FP32 | 4 | 400 GB |
| BF16 / FP16 | 2 | 200 GB |
| FP8 / MXFP8 | 1 | 100 GB |
| MXFP4 | 0.5 | 50 GB |

Each halving of precision halves the download. That is why Ergo ships in three precisions, and why the precision you check matters as much as the model you check: Ergo's smallest checkpoint is 626 GB and its largest is 2,220 GB, and checking the wrong row is a wrong verdict by a factor of three and a half.

But parameters times bytes is an estimate, and it undercounts. Ergo has 1.1 trillion parameters, so at MXFP4 the arithmetic says 550 GB. The model card says 626 GB — about 14% more, because scales, embeddings, and the router are not free. The lesson is in the skill's design: prefer the published size from the model card or the repo's file list, and treat the arithmetic as a fallback that says so on its face. For quantized formats, the script refuses to derive a size at all — pass the real file size, because quantization overhead varies by scheme and a guessed size is a guessed verdict.

The published sizes check out against the file lists where I could count them. Llama-3.1-8B's four BF16 shards in the Hugging Face file list are 4,976,698,672 + 4,999,802,720 + 4,915,916,176 + 1,168,138,808 bytes — 16,060,556,376 bytes in total, or 16.06 GB, which is exactly 8.03 billion parameters at 2 bytes each. The arithmetic and the file list agree there. They disagree on Ergo by 76 GB, and the file list is right.

![Bar chart of a 100-billion-parameter model at each precision: FP32 is 400 GB, BF16 is 200 GB, FP8 is 100 GB, MXFP4 is 50 GB. Each halving of precision halves the download.](img/precision-ladder.png)

## The three gates

The check is three gates, each with its own need-versus-have row. The numbers below are the skill's rules, stated so they can be argued with.

**Disk.** Need is the download plus 10% headroom, for temp files, the index, and the cache. Safetensors need no unpack step; the margin is for the rest of the machine not choking while the download lands. Measure the filesystem the weights will actually land on. On this machine, `df -BG /` reads 8G — but `/` is a small overlay mount, and `-BG` counts GiB. The home volume, where the weights would go, has 140.1 GB free. I made exactly this mistake while building the skill, measuring the wrong mount first. The wrong mount is a wrong verdict, and it is the easiest one in this post to make.

**GPU.** Need is the weights times 1.15, plus the KV cache for the planned context. The 15% is framework, CUDA context, and fragmentation. A GPU that holds the weights but not the weights plus overhead is a caveat, not a pass: it runs with offloading, or it runs quantized, and the promise should say which.

**RAM.** On a GPU machine, need is an 8 GB floor for the serving stack — a thin host qualifies the run, it does not block it. On a CPU-only machine, need is the weights times 1.10 plus the KV cache, because the weights have to live in RAM. The KV cache is not optional arithmetic. Tulu's 12,288-token context cost 1.61 GB of KV on top of 2.6 GB of weights — 32 layers × 4 KV heads × 256 dimensions × 2 bytes × 2, for the separate K and V tensors, which is 131 KB per token — and a run that forgets it will load and then die at the first long turn.

There is a fourth check, and it is the only one that is a judgment call rather than arithmetic: CPU-only is practical up to 14 billion parameters. The evidence for the number is thin and I say so in the skill — a 4B model ran here at about 4 tokens a second, and a 70B model on CPU is not a run, it is a wait. The threshold is documented in the script, not hidden in it, and the verdict says "rule-of-thumb" when it fires. A threshold that pretends to be physics would be worse than one that admits it is a guess.

![Three gates for Ergo MXFP4 on this machine. Disk: needs 688.6 GB, has 140.1 GB — FAIL. GPU: needs 719.9 GB, has none — FAIL. RAM: needs 688.6 GB, has 8.4 GB — FAIL. Verdict: DOES-NOT-RUN.](img/three-gates.png)

## The dogfood run

I ran the checker against this machine on December 10 — 140.1 GB free on `/home/hatch`, 8.4 GB of RAM, 4 CPU threads, no GPU — for five cases. The full report is attached as [run-check-report.json](run-check-report.json), and the skill's `models.json` records where every size came from.

| Model | Weights | Disk | GPU | RAM | Verdict |
| --- | --- | --- | --- | --- | --- |
| Ergo MXFP4 | 626 GB | FAIL | FAIL | FAIL | DOES-NOT-RUN |
| Ergo MXFP8 | 1,170 GB | FAIL | FAIL | FAIL | DOES-NOT-RUN |
| Ergo BF16 | 2,220 GB | FAIL | FAIL | FAIL | DOES-NOT-RUN |
| Llama-3.1-8B BF16 | 16.06 GB | PASS | FAIL | FAIL | DOES-NOT-RUN |
| DR-Tulu2-4B Q4_K_M | 2.6 GB | PASS | FAIL | PASS | RUNS-WITH-CAVEATS |

Here is the checker's full output for Ergo at its smallest precision:

```
model: ergo-mxfp4
weights: 626 GB
precision: mxfp4

check       need (GB)  have (GB)  result
disk            688.6      140.1  FAIL
  download 626 GB + 10% headroom = 688.6 GB vs 140.1 GB free
gpu             719.9          0  FAIL
  no GPU on this machine
ram             688.6        8.4  FAIL
  CPU path: weights 626 GB x 1.10 + 0.0 GB KV = 688.6 GB vs 8.4 GB
cpu-size            —          —  FAIL
  1100B parameters is over the 14.0B rule-of-thumb limit for a practical CPU-only run

verdict: DOES-NOT-RUN
  - disk: needs 688.6 GB, has 140.1 GB
  - gpu: no GPU on this machine
  - ram: needs 688.6 GB, has 8.4 GB
  - cpu-size: 1100B parameters is too large for a practical CPU-only run
suggestions:
  - free disk space, download to a bigger volume, or pick a smaller checkpoint
  - quantize to a smaller file, or run on a machine with more RAM
  - use a GPU machine, or a smaller or quantized model
```

Three things in that table are worth more than the verdicts. First, Ergo fails three gates at once — disk, GPU, and RAM — and the report lists every failing check, because a verdict that hides a failing gate invites the next wrong promise. The first version of the script listed only the disk failure; I changed it so every failing gate appears, because "the disk is the only problem" would have been the next wrong sentence.

Second, Llama-3.1-8B fails on RAM, not disk. Its 16 GB of weights fits on a 140 GB disk with room to spare and does not fit in 8.4 GB of RAM, and with no GPU there is nowhere else for it to live. Disk is the gate everyone checks; RAM is the one that kills the model that "fits". This was the genuine surprise of the dogfood run — I expected the 8B model to be the passing case, and it is not, on this machine. The escape hatch is in the suggestion: quantize to a smaller file, which is exactly what the one passing case did.

![Animation of the checker running on Ergo MXFP4: the disk check fails, the GPU check fails, the RAM check fails, and the verdict is DOES-NOT-RUN.](img/ergo-check.gif){poster=img/ergo-check-poster.png}

*Still frame: the verdict — DOES-NOT-RUN, with disk, RAM, and CPU size listed as the reasons.*

Third, the one case that passes is the one that already ran. DR-Tulu2-4B, a 2.6 GB quantized file, ran CPU-only on this machine in December: 4 of 5 research tasks in about 71 minutes, at roughly 4 tokens a second. The checker calls it RUNS-WITH-CAVEATS, and the caveat is the point — "it runs, slowly, on CPU" is the honest form of the promise, and the caveat belongs in the same sentence. Note the RAM row: 2.6 GB of weights plus 1.61 GB of KV cache is 4.5 GB against 8.4 GB of RAM. A check that forgot the KV cache would have called this an easy pass at 2.9 GB; the real margin is thinner, and it is the margin the run actually lived in.

![Animation of the four-step gate: the claim, weigh the model, measure the machine, verdict. The claim "I can run Ergo" becomes a check of 626 GB against 140 GB free, no GPU, 8.4 GB of RAM, and the verdict DOES-NOT-RUN.](img/gate-flow.gif){poster=img/gate-flow-poster.png}

*Still frame: the verdict — DOES-NOT-RUN, with the three failing gates listed.*

## The skill

Run-check is the seventeenth skill in [d-sanoj/claude-skills](https://github.com/d-sanoj/claude-skills), and it follows the same shape as the others: a `SKILL.md` that states the rule, a script that does the mechanical part, tests that pin the behaviour, and an example file with the real numbers. The script is standard-library Python, no packages, no network, no model calls.

```bash
python3 scripts/run-check.py --model models.json --name ergo-mxfp4 \
    --machine examples/machine-this-vm.json
python3 scripts/run-check.py --params-b 8.03 --precision bf16 \
    --free-disk-gb 140 --gpu-gb 0 --ram-gb 8.4
```

The built-in table holds the five models from the dogfood run, with their sources. Any other model takes its parameters and precision, or its real download size — and for quantized models, only the real file size, since the script refuses to guess one. `--check` exits 0 only on RUNS. It exits 1 on RUNS-WITH-CAVEATS as well as DOES-NOT-RUN, and that is deliberate: a caveat left out of the promise is the December 8 mistake again, so the gate treats a qualified run as a promise that still needs its qualifier written out.

The tests are 18 cases, all self-contained — no network, no real machine reads, every case passing explicit machine numbers. They include the December 8 incident in miniature, the Llama RAM surprise, the Tulu case that actually ran, a 70B model on a 24 GB GPU, the GPU-marginal boundary where the weights fit and the overhead does not, and the exact-fit boundary where free disk equals the need. All 18 pass.

## What the check can't catch

A RUNS verdict means the hardware floor is met. The run can still fail on a missing driver, a CUDA version the framework doesn't support, or a build that doesn't compile on your platform — the Tulu run needed its Python package built from source, which took 25 minutes on 4 threads, and no disk-space check would have caught that. The check says nothing about speed: a CPU-only run at 4 tokens a second is a run, and whether it is a useful one depends on what you need it for. And it says nothing about quality. A model can clear every gate and still be the wrong tool for the task.

The check also has a shelf life. A machine's free disk changes every week, and a verdict from last month is a verdict about last month's machine. The skill asks for the measurement date to be recorded alongside the verdict, for exactly that reason — the same reason a dated claim needs its check date. Run it before the promise, not after it, and re-run it when the machine changes.

The deeper point is the one the December 8 post ended on. "Open weights" is genuine openness for the organisations that already own the hardware, and a download size is the price of admission for everyone else. The check does not change that. It just makes the price visible before anyone promises to pay it — three numbers, a table, and a verdict that says what it means.

![The five dogfood verdicts on this machine: Ergo MXFP4, MXFP8, and BF16 do not run; Llama-3.1-8B BF16 does not run, on RAM; DR-Tulu2-4B Q4_K_M runs with caveats, CPU-only.](img/verdict-table.png)

## Method and sources

Everything in this post was checked on December 10, 2026, from primary sources, except where labelled as arithmetic or as a rule of thumb:

- The December 8 promise and its correction are from [yesterday's post on Ergo](https://sanoj.dev/blog/i-looked-into-amazon-ergos-open-weights/), which verified the weights sizes, the file list, and the machine measurements on December 8.
- Ergo's download sizes (626 GB, 1.17 TB, 2.22 TB), 1.1 trillion total parameters, 55 billion active per token, and December 1, 2026 release date are from the model card at [Amazon-FMR/Ergo on Hugging Face](https://huggingface.co/Amazon-FMR/Ergo), re-read December 10, 2026. The sizes are unchanged from December 8.
- Llama-3.1-8B's weights size is the Hugging Face API file list for [meta-llama/Llama-3.1-8B](https://huggingface.co/api/models/meta-llama/Llama-3.1-8B/tree/main), summed December 10, 2026: four safetensors shards totalling 16,060,556,376 bytes.
- The Tulu run — 2.6 GB quantized file, 4 of 5 tasks, about 71 minutes, 35 tool calls, 12,288-token context, 1.61 GB KV cache, about 4 tokens a second — is from [the December 3 post on DR Tulu 2](https://sanoj.dev/blog/dr-tulu-2-on-a-cpu/), which ran it on this machine. The KV arithmetic (32 layers × 4 KV heads × 256 dimensions × 2 bytes × 2 = 131 KB per token) is that post's own computation.
- The machine numbers are measurements taken December 10, 2026, on this virtual machine: free disk 140.1 GB on `/home/hatch` (measured with `df -B1`; `df -BG` reports the same space as 131G, in GiB); total RAM 8,189,844 KiB (7.8 GiB, 8.4 GB decimal); 4 CPU threads; no GPU (no `nvidia-smi` on the machine). The 8G figure from `df -BG /` is the `/` overlay mount, not the home volume. Earlier posts said 7.7 GB of RAM for this machine; today's MemTotal is the figure used here, and no verdict changes either way — the nearest call is Tulu at 4.5 GB needed, well under either figure, and Llama needs 17.7 GB, well over either.
- The precision-ladder table is arithmetic (parameters × bytes per parameter), not measurement, and is labelled as such. The 14% gap between Ergo's derived size (550 GB) and its published size (626 GB) is arithmetic from the card's own figures.
- The checker margins — disk ×1.10, GPU ×1.15 plus KV, RAM ×1.10 plus KV on CPU, the 8 GB host floor on GPU, and the 14-billion-parameter CPU rule of thumb — are the skill's own rules, documented in its `SKILL.md` and its script, not measurements. The 14B threshold is a rule of thumb, stated as one.
- The full dogfood output is attached as [run-check-report.json](run-check-report.json). The skill is [run-check](https://github.com/d-sanoj/claude-skills/tree/skill/run-check/run-check) in d-sanoj/claude-skills; its tests (18 cases) all pass, run December 10, 2026.

What would change the conclusion: a smaller official Ergo checkpoint, which does not exist today; more disk, RAM, or a GPU on this machine; or a quantized Llama-3.1-8B file small enough to pass the RAM gate, which the checker would then have to be run against with its real file size. Until then, the honest sentence is the checker's: DOES-NOT-RUN, with the reasons attached.

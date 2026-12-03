---
title: "OpenAI claims the matrix multiplication exponent is exactly 2.25"
slug: openai-matrix-exponent-nine-fourths
date: 2026-12-02
description: "OpenAI's November 24 preprint claims the matrix multiplication exponent is exactly 9/4, a proof the maths community has not yet verified — the claim, the 57-year history, and my own timings of the old algorithms."
tags: [matrix multiplication, OpenAI, complexity theory, measurement, C]
cover: img/cover.png
coverAlt: "Title card reading 'OpenAI claims the matrix multiplication exponent is exactly 2.25.' Below it: omega = 9/4, and the line '57 years of shaving decimals off the exponent — and a proof the maths community has not yet verified.' It also reads 'I timed the old algorithms myself to see what an exponent feels like.'"
---

![Title card reading "OpenAI claims the matrix multiplication exponent is exactly 2.25." Below it: omega = 9/4, and the line "57 years of shaving decimals off the exponent — and a proof the maths community has not yet verified." It also reads "I timed the old algorithms myself to see what an exponent feels like."](img/cover.png)

On November 24, 2026, OpenAI posted a preprint with a claim that would end a 57-year race — if it holds up. "The matrix multiplication exponent is nine fourths" says the exponent of square matrix multiplication is exactly 9/4, or 2.25. Its abstract, verbatim:

> "We prove that the exponent of square matrix multiplication is 9/4 over every field. The upper bound was known. For each n ≥ 2, a formal arithmetic circuit multiplying two n × n matrices needs at least n^{9/4}/2 multiplication or division gates."

That is a big claim, and it is also an unverified one. As *Scientific American* put it on December 1, OpenAI's proof "is yet to be fully understood and verified by mathematicians". This post is about the claim, not a verdict on it: what the exponent is, why 2.25 is such a surprising number, how it fell from 3 to 2.25, what the proof idea is, what has actually been checked — and what I measured myself, timing the old algorithms to see what an exponent feels like on real hardware.

## What the exponent is

Take two n × n matrices — square grids of numbers, n rows and n columns each — and multiply them. The schoolbook method computes each of the n² entries of the answer as a dot product of a row and a column, doing n multiplications per entry. That is n³ multiplications in total, so the running time grows like n³. We say the exponent ω (omega) is at most 3.

But ω is not the exponent of one algorithm. It is the best exponent any algorithm can achieve: the smallest number such that multiplying two n × n matrices can be done in roughly n^ω steps. Every new algorithm that beats the old one pushes the upper bound on ω down. And there is a floor nobody can go below.

![Two n by n grids multiply to give an n by n grid of answers. One answer cell is highlighted. Each answer is a dot product of a row and a column, and there are n squared of them, so no algorithm can run in less than n squared steps.](img/floor.png)

The answer itself has n² entries. Whatever you do, you have to write all of them down, so no algorithm can possibly run in fewer than n² steps. That means ω ≥ 2, always, for every algorithm anyone will ever invent. The whole 57-year race has been fought in the gap between 2 and 3 — and the gap kept shrinking in smaller and smaller steps, until OpenAI's claim closed it at 2.25, exactly one quarter above the floor.

Why does anyone care? Matrix multiplication is the beating heart of numerical computing — climate models, astrophysics, quantum chemistry — and, these days, AI itself. Every time you consult a chatbot, your prompt triggers a slew of matrix multiplications, and the model's response time depends on how fast the underlying hardware can compute them. The theoretical motivation is simpler: ω is one of the most basic quantities in all of computer science, and for 57 years nobody knew its value.

## Fifty-seven years of shaving decimals

The timeline is a story of long plateaus broken by sudden jumps. The schoolbook method gave ω ≤ 3, and that stood until 1969, when Volker Strassen showed you can multiply two 2 × 2 matrices using seven multiplications instead of eight. Applied recursively to larger matrices, that drops the exponent to log₂7 ≈ 2.807. It was the first proof that the obvious way to multiply matrices is not the best way, and it opened the race.

![A line chart of the matrix multiplication exponent from 1969 to 2026. It falls from 3.0 (schoolbook) to 2.807 (Strassen, 1969), 2.479 (laser method, 1986), 2.3755 (Coppersmith-Winograd, 1990), then creeps from 2.371866 down to 2.371177 across 2023-2026, before dropping to 2.25 in October 2026, with a claimed lower bound of 2.25 added on November 24, 2026. A green line at 2.0 marks the old floor.](img/timeline.png)

From there the exponent fell in ever smaller increments. The laser method brought it to 2.479 in 1986. Coppersmith and Winograd pushed it to 2.3755 in 1990 — note the year, 1990; *Scientific American*'s December 1 piece says 1987, which is wrong, and it is worth saying so because the date keeps getting copied. Then came three and a half decades of grinding: 2.371866 (Duan, 2023), 2.371552 (Williams, 2024), 2.371339 (Alman, 2025), 2.371301 (Townsend — a record that lasted nine days), and 2.371177 (DeepMind's AlphaEvolve, August 17, 2026). Each step shaved a few points off the fourth or fifth decimal place, and each one took serious new mathematics.

Then, in about two months, the exponent fell off a cliff. On September 24, 2026, a manuscript pushed the upper bound below 2.258 — over fields of characteristic zero, with a finite-exception caveat in positive characteristic. (A separate September 24 manuscript gave ω < 2.371054886006746 over every fixed field.) On October 2, an upper-bound manuscript put ω at 2.25 — O(n^{9/4+ε}) for each ε > 0 — over the complex numbers, later extended to every field by Amanov, van den Berg, and Zuiddam, following Lü. That manuscript was released on October 6 as part of OpenAI's openai/math batch: 722 manuscripts in 372 families on launch day; the repository's README now says 730 in 375 — the count has grown since.

The second part came on November 24 at 4:18 p.m. PT, when OpenAI added the lower bound. An upper bound says "here is an algorithm this fast". A lower bound says "no algorithm can ever be faster than this". Until November 24, the only lower bound anyone had was the trivial one, ω ≥ 2. Alex Townsend of Cornell, who held the record for nine days in 2026, told *Scientific American*: "The only lower bound [for omega] that we ever had was a very trivial lower bound" — meaning 2. If the new lower bound holds, the upper and lower bounds meet at 2.25, and the race is over: ω = 9/4, exactly.

![Animated bar chart of the matrix multiplication exponent falling from the schoolbook 3.0 to a claimed 2.25 in November 2026, one bar per record.](img/exponent.gif)

## Why 2.25 is such a strange answer

The shock is not just that the race might be over. It is that the answer is a clean fraction. For decades the record exponents were ugly, irrational numbers — 2.371177, 2.371301 — numbers with no reason to be anything in particular. Nobody expected the true value to be a tidy rational number, let alone one quarter above the floor. Townsend told *Scientific American*: "the exponents we were dealing with were disgusting numbers... no reason to expect it would just come out to be 9⁄4". He added: "I'm very shocked."

Pravesh Kothari of Princeton agreed: "It's kind of insane… Even more insane to me is that we can prove it." And there is a second surprise hiding inside the first: the lower bound was proved by an unnamed internal OpenAI model, as part of the openai/math project. Scott Aaronson wrote on his blog on November 25 that the bigger shock was "the AI was able to prove any lower bound of the form ω > 2" — lower bounds are the hard direction, and nobody expected a machine to produce one.

That framing matters for reading the preprint correctly. The openai/math README describes its contents as "mathematical manuscripts and supporting proof artifacts produced by an unnamed internal OpenAI model", warns that the results are "at different stages of verification" and that "not all have accompanying Lean formalizations", and says the collection is "best understood as a form of raw research data". It also says "We defer to the math community completely on matters of credit, precedence, and concurrent work", and that roughly 42% of the top-line results are formalized. The repository was created on October 6, 2026. OpenAI itself presents this as a claim to be checked, not a settled result.

## What the preprint actually claims

Precision matters here, because the claim is narrower — and stronger — than the headline version. Theorem 1.1 of the preprint states:

> "Over every field F, the exponent of square matrix multiplication is ω_F = 9/4"

— in the model of formal arithmetic circuits, where the inputs are independent variables, constants come from the field, and gates add, subtract, multiply, or divide by a nonzero rational function. Corollary 1.2 makes the per-size version concrete:

> "⌈n^{9/4}/2⌉ nonscalar multiplication or division gates", "even if linear operations are free".

Keep the word "nonscalar": additions and multiplications by constants are free in this model; what is counted is multiplications and divisions of things that depend on the inputs. And keep the shape of the claim straight: ω = 9/4 is an exponent — an infimum over algorithms — not a claim that multiplying two n × n matrices takes exactly Θ(n^2.25) operations. The upper bound is O(n^{9/4+ε}) for each ε > 0. The preprint runs to 111 pages (the page count is from secondary sources; I have not counted it myself).

## The proof idea, in plain words

Lower bounds are hard because they are universal statements: to prove one, you have to rule out every algorithm anyone could ever invent, including ones nobody has thought of yet. The preprint's strategy, as described in its abstract and in *Scientific American*'s coverage, is a proof by contradiction that goes through a different problem entirely.

Step one: prove a lower bound for element distinctness — testing whether the entries in each of several independent lists are all distinct. That is Theorem 2.2 of the preprint, and by the account of Ryan Williams of MIT, it is a result that could stand on its own: the element-distinctness bound is "really a major advance". Step two: show that if the matrix multiplication exponent were below 2.25, you could compress tensor networks enough to solve element distinctness faster than that lower bound allows. That is impossible, so the exponent cannot be below 2.25. The abstract puts it this way: "a smaller exponent would compress tensor networks enough to violate a lower bound for testing whether the entries in each of several independent lists are distinct." Williams called the contradiction argument "really mind-blowing". The shape of the argument is what makes it both elegant and fragile: everything hangs on the first step, so if the element-distinctness lower bound has a hole, the whole contradiction collapses.

## What has actually been checked

This is the part most coverage glosses over, so I want to state it plainly and in one place. As of December 2, the proof is not yet fully verified. Here is what has happened, separating checks of the proof from reactions to it.

The first independent check came from an outside reader, axrisi, who posted a detailed review on dev.to on November 25, working through the preprint between 20:51 and 21:23 GMT+7. At that time, axrisi found "no named expert review of the lower-bound proof and no OpenAI reply to the Word RAM question", and gave the verdict "NEEDS REVIEW". One point from that check matters for everything that follows: the Lean formalization covers division-free programs, while the paper's model allows division.

Carlos Toledo posted an open audit on November 25 (verdict declared 06:05 UTC): three independent proof checkers accept the Lean theorem for circuits without division. That is a machine check of the formalized statement, not a review of the proof — it says the Lean code is internally consistent, which is a real but narrow fact. It does not say the paper's argument is right, and it does not cover the division the paper allows — although the release's files do prove the square exponent with division allowed (MatrixExponent.omega_eq, Lean kernel only).

The Lean formalization itself covers a narrower model than the paper: it proves 9/4 for division-free circuits computing formal polynomial identities, over every field, while the paper allows division. Carlos Toledo's audit did build and machine-check the Lean development on a clean second machine, but no outside group has independently re-derived the formalization or reviewed the mathematics — the audit itself says 'No person checks the mathematics here' — and the explicit per-n bound of ⌈n^{9/4}/2⌉ nonscalar gates is not formalized at all. There is a mismatch in the other direction too: the Lean development states the dual exponent α = 1/2 exactly, while the paper only proves 1/2 ≤ α ≤ 2/3 (Corollary 1.3). The repository's notes reportedly say division does not change the exponent — but "reportedly" is doing work in that sentence, and the gap between the formalized statement and the paper's statement is exactly the kind of thing verification is supposed to close.

Everything else so far is reaction, not review. Omri Weinstein of Columbia reacted on X on November 25 at 7:30 p.m. PT: "truly surreal". Ryan Williams told *Nature* on November 26 that he was "blown away". Aaronson blogged on November 25. These are serious mathematicians saying they are impressed — and none of them, in those reactions, is saying they have checked the proof. A reaction tells you the claim is surprising and the people who understand it best find it plausible. It is not a check.

So the honest status, as of today: a 111-page preprint claims ω = 9/4 over every field; a Lean formalization covers a narrower, division-free version of the statement and has been machine-checked; no named expert has publicly reviewed the lower-bound proof; and the question of whether the result extends to the Word RAM model — the model closest to what a real computer does — has not been answered by OpenAI. That is a long way from "proved", and it is also a long way from "wrong". It is the normal, early state of a big claimed result, and it deserves to be reported as such.

## What it does not mean

Even if the proof holds up completely, it changes nothing you can run. The constants hidden inside these algorithms are "galactic", as *Scientific American* puts it: the matrices would have to be "astronomically, impractically large" before these algorithms beat the naive method, let alone Strassen's. Trefethen's line is worth quoting in full: "It's a weird example of mathematics being rigorous and yet failing to fully touch what we really care about." *Scientific American* concludes the results are "unlikely to have an immediate practical impact", and no Word RAM lower bound is claimed — the result is about formal arithmetic circuits, not about the machine on your desk. Your GPU is not getting faster because of this.

Trefethen has a personal stake in the story, too. He has a running $100 bet, renewed every ten years, with Peter Alfeld of the University of Utah, on how fast a matrix can be inverted — a problem whose exponent has long been known to match matrix multiplication's. Trefethen had bet the exponent would reach 2: "But now, of course, [the bet] has come to an end, assuming that the proof is valid, because I have comprehensively lost it." Note the qualifier. Even the loser of the bet is waiting on verification.

The hopeful version comes from Townsend: "I really hope that, over the next few years, we can squeeze down the constants that are implicit in this discussion and get this to be an algorithm we could actually use." That is a hope about the future, not a property of the present result.

## What an exponent feels like: I timed the old algorithms

All of the above is about ω, an asymptotic quantity — what happens as n grows without bound. I wanted to feel what an exponent means on a real machine, so I ran the two algorithms whose exponents everyone knows: the naive triple loop, exponent 3, and Strassen's algorithm, exponent log₂7 ≈ 2.807. The full C program is in the [matmul-exponent repo](https://github.com/d-sanoj/matmul-exponent) — the code is currently in [pull request #1](https://github.com/d-sanoj/matmul-exponent/pull/1), which is open and mergeable and waiting for me to merge it, so the repo itself still shows only a stub README until then.

The setup: C, gcc 13.3.0, `-O3 -march=native`, single-threaded. The naive version is my own i-k-j triple loop; the Strassen version is my own recursive implementation, falling back to the naive loop for n ≤ 128. Timing uses `clock_gettime(CLOCK_MONOTONIC)`, and every number below is the median of 3–7 runs. Correctness first: Strassen against naive at n = 256 agrees to a maximum absolute error of 3.7e-14, which is floating-point noise, not a bug. The machine is a shared VM: AMD EPYC 9D64 88-Core, 4 vCPUs, L1d 64 KiB, L2 2 MiB, L3 16 MiB, AVX2 and AVX-512F, 7.7 GiB RAM, Linux 7.0.0-44-generic.

| n | Naive (s) | Strassen (s) |
| --- | --- | --- |
| 64 | 0.000056 | 0.000056 |
| 128 | 0.000376 | 0.000383 |
| 256 | 0.002686 | 0.003541 |
| 512 | 0.032638 | 0.025761 |
| 1024 | 0.277441 | 0.265631 |
| 2048 | 4.701203 | 2.132938 |

Two things jump out. First, Strassen loses at small sizes: slower than naive at n = 256, indistinguishable at n = 64 and 128 — the constant factor at work, since Strassen does more additions per step. Second, at n = 2048 Strassen is 2.2× faster than naive (4.70 s against 2.13 s). The exponent wins eventually; "eventually" is doing real work in that sentence.

![Log-log chart of median seconds against matrix size n for the naive triple loop and Strassen's algorithm. Both lines are nearly straight on the log-log axes; the fitted slopes are 3.26 for naive and 3.07 for Strassen. An annotation notes both slopes sit above their operation-count exponents because the matrices outgrow the 16 MiB L3 cache, and that Strassen is 2.2 times faster than naive at n = 2048.](img/loglog.png)

The chart plots the same numbers on log-log axes, where a power law becomes a straight line and the slope of the line is the exponent. A least-squares fit over all six sizes gives a slope of 3.26 for naive (R² 0.9956) and 3.07 for Strassen (R² 0.9994); restricted to n ≥ 256, the fits are 3.54 and 3.11. Compare those with the operation-count exponents: 3.0 for naive, 2.807 for Strassen. My measured slopes are *higher* than the theory in both cases — and the naive slope for n ≥ 256, 3.54, is higher than the all-sizes slope, not lower. That is not a mistake in the theory. It is the cache.

A 2048 × 2048 matrix of doubles is 32 MiB; the machine's L3 cache is 16 MiB. Once the matrices stop fitting in cache, every step costs more per operation, because the CPU waits on memory instead of multiplying. You can see it in a single number: the naive time grows by a factor of 4.70 / 0.277 ≈ 16.9 from n = 1024 to n = 2048, and log₂(16.9) ≈ 4.08. Doubling n should multiply the work by 2³ = 8 if the exponent were 3; it multiplied the time by almost 17, because the 2048 case spills out of cache and the 1024 case mostly does not. These are effective hardware exponents for these implementations on this machine — not ω, and not even the algorithms' operation counts.

There is also noise to be honest about. Run-to-run variation on this shared VM is around 15%: the naive n = 1024 time was 0.328 s in run 1 and 0.277 s in run 2. The third decimal place of my fitted exponents is noise. The slopes are 3.3 and 3.1, roughly — enough to show the shape of the story, not enough to quibble over hundredths. (And a note on provenance: these are my numbers. Another blogger's post reported a "measured 2.99" for a similar exercise; that is not my measurement, and I am not using it.)

The honest story of the experiment is the gap between the two kinds of exponent. The theory counts operations and says naive is 3.0 and Strassen is 2.807. The hardware counts everything — operations, cache misses, memory traffic — and says 3.26 and 3.07 on this machine, getting worse as the matrices outgrow the cache. ω is the first kind of number: a statement about operation counts in a formal model, with the constants stripped out. That is why a proof that ω = 9/4 can be rigorous, momentous, and completely useless for speeding up your GPU at the same time. The exponent governs the asymptote; the constants govern everything you will ever actually run.

## Where this leaves the race

If the proof holds, the answer to a 57-year-old question is 9/4 — a clean fraction, one quarter above the floor, reached by an argument that goes through element distinctness and a proof by contradiction, produced in part by a machine. The upper bound was the easy direction; the lower bound is the shock, and it is also the part nobody outside OpenAI has yet verified. The Lean formalization covers a narrower model, the per-n bound is unformalized, and the Word RAM question is open.

That is not a reason to dismiss the claim. It is a reason to watch what happens next: named experts reading the 111 pages, an independent re-derivation or review of the mathematics by someone outside OpenAI, and an answer to the division and Word RAM questions. Townsend's reaction is probably the right one — "I'm very shocked" — held alongside Trefethen's qualifier: assuming that the proof is valid. The race may be over. We do not know yet.

## Method and limits

The preprint facts in this post come from the preprint's abstract, Theorem 1.1, and Corollary 1.2 as quoted, and from *Scientific American*'s December 1 coverage for the expert quotes and the timeline of reactions. The history of the exponent is cross-checked against the *Scientific American* piece, which agrees on every date except Coppersmith–Winograd, where the magazine says 1987 and the correct year is 1990. The verification-status facts come from the dev.to independent check of November 25, the Toledo open audit of November 25, and the openai/math README as read on December 2. I did not read all 111 pages of the preprint, and I did not rerun the Lean development — Toledo's audit did build and machine-check it on a clean machine, but nobody outside OpenAI has re-derived it or reviewed the mathematics, and this post does not claim otherwise.

The experiment is my own code, run on December 2 on the shared VM described above, with the numbers in the table as the median of 3–7 runs from run 2. The fitted slopes are log-log least-squares fits over the six measured sizes; the n ≥ 256 fits use the four largest sizes. The third decimal of every fitted exponent is within run-to-run noise (~15%), so treat the slopes as 3.3 and 3.1, not as precise constants. The experiment measures wall-clock time of my implementations — a statement about this hardware and this code, not about ω.

## Sources

- OpenAI, "The matrix multiplication exponent is nine fourths", preprint, November 24, 2026: <https://www.alphaxiv.org/abs/2611.matrix-multiplication-exponent-lower-bound.pdf>
- *Scientific American*, "OpenAI's new math breakthrough might yield better AI—someday", December 1, 2026: <https://www.scientificamerican.com/article/openais-new-math-breakthrough-might-yield-better-ai-someday/>
- axrisi, independent check of the claim, dev.to, November 25, 2026: <https://dev.to/axrisi/openais-claim-that-the-matrix-multiplication-exponent-is-exactly-94-and-what-has-been-checked-398j>
- DeepMind AlphaEvolve upper bound, August 17, 2026: <https://www.alphaxiv.org/abs/2608.16884>
- Quantum Research Center, "The matrix multiplication exponent is nine fourths": <https://quantumresearch.center/news/articles/matrix-multiplication-exponent-nine-fourths/index.html>
- VibeMathLab, "Is the matrix multiplication exponent known?": <https://www.vibemathlab.com/guide/is-the-matrix-multiplication-exponent-known>
- OpenAI, openai/math repository: <https://github.com/openai/math>
- The experiment code: [matmul-exponent](https://github.com/d-sanoj/matmul-exponent) (code in [pull request #1](https://github.com/d-sanoj/matmul-exponent/pull/1), open and mergeable)

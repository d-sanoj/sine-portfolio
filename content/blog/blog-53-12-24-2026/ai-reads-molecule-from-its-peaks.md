---
title: "Google says an AI team read a molecule from its peaks 19 times out of 20: I built a peak-matching puzzle to see why the checker matters"
slug: ai-reads-molecule-from-its-peaks
date: 2026-12-24
description: "Google says an AI team checked by a peak simulator named the exact molecule in 19 of 20 hard cases, and my peak-matching puzzle measures what that checker is worth."
tags: [chemistry, agents, nmr, visual-explainer, google-research]
cover: img/cover.png
coverAlt: "Title card reading: Google says an AI team read a molecule from its peaks, 19 times out of 20, with no database lookup. I built a peak-matching puzzle to see why the checker matters. A row of yellow peaks on the left points to a chain of eight labelled beads, C C N C O C C N, on the right."
---

A chemist makes a new molecule — a possible medicine, say — and then faces an awkward question: did I actually make the thing I meant to make?

The atoms can all be present in the right numbers and the molecule can still be wrong. Same atoms, connected in a different order, is a different substance. It may do nothing in the body, or something you did not want. So before anyone tests it, someone has to work out the exact arrangement, not just the shopping list of atoms.

One standard way to do that is NMR, short for nuclear magnetic resonance. In plain words: put the sample in a strong magnet, ping it with radio waves, and record where the atoms answer back. The answer comes out as a chart of peaks. Where each peak sits depends on what that atom is and what its neighbours are, so the pattern of peaks is a fingerprint of the arrangement.

Reading that fingerprint backwards — peaks in, exact molecule out — is the hard direction. On December 23, [Google Research said](https://research.google/blog/transforming-raw-nmr-spectra-into-precise-molecular-structures/) its AI system did it in 19 of 20 hard test cases, with no database lookup. The interesting part is not that an AI guessed well. It is *how* the guesses were kept honest, and Google's own numbers let us pull that apart.

# Why the formula is not enough

A molecular formula is the shopping list: so many carbons, so many nitrogens, so many oxygens. Google's post puts the problem in one line: [a single molecular formula can map to millions of possible structures](https://research.google/blog/transforming-raw-nmr-spectra-into-precise-molecular-structures/). Molecules that share a formula but differ in arrangement are called isomers, and telling isomers apart is most of the job.

That is why the peaks matter. Two isomers weigh the same and contain the same atoms, but their atoms sit in different neighbourhoods, so their peaks land in different places. If you could predict, for any candidate molecule, exactly where its peaks would land, you could test candidates one by one against the measured chart and keep only the ones that match. That prediction step — running the experiment forwards in software — is the checker at the centre of Google's system.

# Guess, simulate, compare, repair

Google's system, described in [its technical report](https://arxiv.org/abs/2612.28288v2) (posted December 17, revised December 18), works as a loop rather than a single guess:

1. **Propose.** A team of AI agents — Google used its Gemini 4 Argon model in several specialist roles — suggests candidate molecules that fit the formula. An agent here just means a model given a job, tools, and permission to take several steps.
2. **Check the basics.** Ordinary chemistry software rejects candidates that break basic rules, like an atom with too many bonds. The report describes 25 such hard gates.
3. **Simulate.** For each surviving candidate, a simulator predicts the peaks it would produce, using physics rules and an openly released neural model called NMRNet. A neural model is software that learned patterns from examples; this one learned to predict peaks from a molecule's 3D shape.
4. **Compare and repair.** Predicted peaks are scored against the measured peaks. Critic agents look for the mismatch, propose a targeted fix to the structure, and send it back around the loop.
5. **Rank.** What comes out is a ranked shortlist with the evidence for each candidate, which a chemist can inspect in a workbench tool.

![Animation of the four-step loop: propose candidate molecules that fit the formula, simulate the peaks each candidate would make, compare predicted peaks against measured peaks, and repair the candidate when critics flag a mismatch. Two peak charts at the bottom, measured and predicted, come to match at the compare step.](img/loop.gif){poster=img/loop-poster.png}

*Still frame: step 3, compare, with the predicted peaks matching the measured peaks. The animation highlights propose, simulate, compare and repair in turn.*

Notice what the AI is *not* doing. It is not looking the answer up: Google says the system gets the formula, the solvent the sample was dissolved in, and the measured peak lists, with no web or database access. And it is not trusted on its own word. Every candidate has to survive a simulator that does not care how confident the agent sounded.

# The numbers, and the piece that does the work

The test was 20 compounds with real, published NMR data. Half were picked because a single agent had found them difficult; the other half were sampled from the rest. That selection matters, and I will come back to it.

Google reports the agent team plus checker ranked the exact structure first in 19 of 20 cases, and the right answer was in its top three every time. Standalone frontier models, answering without the checker, scored between 50% and 80% on the same 20. The one miss was still a close relative of the right molecule: 0.66 on a similarity scale where 1.0 means identical fingerprints and 0 means nothing shared, against an average of 0.98 across all 20.

The most useful numbers in the report are the ones where Google removed a piece:

![Bar chart titled: take away one piece and the score falls. Agent team with no checker, 35 percent, 7 of 20. One agent with checker, 65 percent, 13 of 20. Agent team with checker, 95 percent, 19 of 20. A note adds that standalone frontier models with no checker scored 50 to 80 percent on the same 20.](img/ablation.png)

:::describe
Google's reported exact-match rates on its 20-compound test, exact structure ranked first: agent team without the checker 35% (7 of 20), one agent with the checker 65% (13 of 20), agent team with the checker 95% (19 of 20). Standalone frontier models without the checker scored 50% to 80%.
:::

Read that chart slowly, because it says something general. The team *without* the checker did worse than a single model on its own — 35% against a 50% to 80% range for standalone models. More agents arguing, with nothing to settle the argument, made things worse. Add the checker to one agent and you get 65%. Add it to the team and you get 95%. The team supplies good candidates; the checker decides which candidate is real. Neither half earns the headline alone.

# My puzzle: the same idea, small enough to count

I cannot rerun Google's system — it needs their model and their benchmark — so I built a labelled puzzle that keeps the one idea I wanted to measure: what is a checker worth when many arrangements fit the same formula? This is not NMR and not a copy of their system. It is a bead chain.

The hidden chain has 8 beads: 5 carbon-like (C), 2 nitrogen-like (N), 1 oxygen-like (O). That formula allows 168 different chains. Each bead makes one peak, and where the peak sits depends on the bead and its two neighbours — the same neighbourhood idea as real NMR, with made-up numbers. You get the 8 peak positions as a sorted list, with no labels. A chain and its mirror image make identical peaks, so either reading counts as correct.

Then three ways to answer, over 400 random hidden chains:

- **Guess** a chain that fits the formula and never look at the peaks.
- **Check a pool:** a proposer suggests 20 or 100 chains at random, and the checker simulates each one's peaks and keeps the closest match.
- **Check everything:** simulate all 168 candidates and keep the closest.

![Animation of the peak-matching puzzle in four steps: 168 chains fit the formula, each chain predicts its own peaks, only the matching peaks survive, and the checker ranks what is left, with the right chain first in 322 of 400 and in the top three in 399 of 400. Four example bead chains are shown; the two whose peaks differ are crossed out, leaving the winner and its mirror image.](img/puzzle.gif){poster=img/puzzle-poster.png}

*Still frame: the final step, two of four example chains crossed out, the winner and its mirror image left standing, ranked first. The animation steps through the formula, the predicted peaks, the survivors and the ranking.*

![Bar chart titled: my peak-matching puzzle, checking beats guessing. Guess from the formula only, 4 of 400. Check a pool of 20 guesses, 76 of 400. Check a pool of 100 guesses, 263 of 400. Check all 168 candidates, 322 of 400. A note adds that the right chain was in the checker's top 3 in 399 of 400.](img/puzzle-results.png)

:::describe
Measured by peak_puzzle.py over 400 random hidden chains with 168 candidates each, exact chain or its mirror ranked first: guess from the formula only 4 of 400, check a random pool of 20 guesses 76 of 400, check a pool of 100 guesses 263 of 400, check all 168 candidates 322 of 400, with the right chain in the top 3 in 399 of 400.
:::

Guessing from the formula got 4 of 400 — about what chance promises when 168 chains fit. Checking a random pool of 20 got 76; a pool of 100 got 263; checking all 168 got 322 first, and the right chain was in the top three in 399 of 400.

Two honest notes on those numbers. First, my proposer is random, while Google's agents are trained chemists by comparison — that is why their system only needs dozens to hundreds of candidates for a far bigger search space. The puzzle isolates the checker's contribution and the value of a bigger pool; it does not measure agent quality. Second, checking everything did not reach 400 of 400, because some different chains genuinely produce identical peak lists — a median of 2 chains shared the exact peaks, up to 8 in the worst case. When the evidence itself ties, no checker can break the tie; you need another measurement. Real chemists hit the same wall, which is why Google's system also predicts which extra experiment would separate close candidates.

I also added noise to the measured peaks — random wobble on each position — and the checker barely noticed: with the largest wobble I tried, checking all 168 still ranked the right chain first in 317 of 400 and in the top three in 388. The full numbers are in the download.

The script is one small file, so it sits in this post's folder rather than its own repo: [peak_puzzle.py](peak_puzzle.py) and its measured [results.json](results.json). Run it and you get the same numbers; the seed is fixed.

# What to believe, and what to hold back

This is Google's own test of Google's own system, reported in a preprint — a paper posted publicly before formal peer review. Twenty compounds is a small test: 19 of 20 is 95%, but with only 20 cases the true rate could plausibly sit anywhere from about 76% to 99% (a standard 95% Wilson interval, which I computed from their counts). The selection also cuts both ways: half the cases were chosen because a single agent struggled with them, which makes the test harder than average, but it also means comparisons against other models on this set are not a neutral race.

Two more limits from the report itself. The exact-match score grades which atoms connect to which; it does not grade the 3D handedness of the molecule, which the system proposes but the headline number does not measure. And because the test spectra come from published papers, Google notes it cannot rule out that a model saw some of them during training, even though the system itself had no lookup access during the test.

What survives those caveats is the shape of the result, and it matches my puzzle: a proposer plus a checker beats either alone, and a team with no checker can be worse than one model. That is a design lesson that travels well beyond chemistry. If your AI workflow has several agents debating but nothing that can simulate, run, or measure the answer, Google's chart is a warning about what that debate is worth. Give the agents a checker that cannot be talked out of its answer, and the same team starts earning its keep.

# Sources

- Google Research, [Transforming raw NMR spectra into precise molecular structures](https://research.google/blog/transforming-raw-nmr-spectra-into-precise-molecular-structures/), December 23, 2026 — the system description, the five pillars, the 20-compound benchmark and its selection, 19 of 20 top-1, 20 of 20 top-3, 0.98 mean similarity and the 0.66 miss.
- Tavassol et al., [Chemically Grounded Agentic Molecular Structure Elucidation from Experimental NMR Data](https://arxiv.org/abs/2612.28288v2), arXiv, submitted December 17, 2026, revised December 18 — the ablation numbers (35%, 65%, 95%), standalone models at 50% to 80%, the 25 chemistry gates, connectivity-only grading, and the training-exposure caveat.
- My measurements: [peak_puzzle.py](peak_puzzle.py) and [results.json](results.json) in this post's folder — 400 trials, seed 20261224, run December 24, 2026.

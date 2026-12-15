---
title: "An enzyme freed 16% of the fluorine in a forever chemical in a day. I checked the gap to drinking water."
slug: an-enzyme-freed-16-percent-of-the-fluorine-in-a-forever-chemical
date: 2026-12-15
description: "Scientists found an enzyme in contaminated lake mud that breaks PFOA, a forever chemical, freeing 15.98% of its fluorine in 24 hours. I did the maths on what that means for drinking water."
tags: [science, health, water, enzymes]
cover: img/cover.png
coverAlt: "Title card reading: An enzyme freed 16% of the fluorine in a forever chemical. Below, a PFOA molecule drawn as 8 carbon circles with red fluorine dots, two of them green and drifting away, drawn schematically. Stats: 15.98% of the fluorine freed in 24 hours; the lab dose was 1.25 million times the drinking-water limit; the enzyme came from lake mud."
---

![Title card reading: An enzyme freed 16% of the fluorine in a forever chemical. Below, a PFOA molecule drawn as 8 carbon circles with red fluorine dots, two of them green and drifting away, drawn schematically. Stats: 15.98% of the fluorine freed in 24 hours; the lab dose was 1.25 million times the drinking-water limit; the enzyme came from lake mud.](img/cover.png)

Some chemicals are called "forever chemicals" because almost nothing breaks them down. They were made to repel water, grease and heat, so they ended up in non-stick pans, waterproof jackets, food wrappers and firefighting foam. Then they leaked into soil and water, and stayed there.

Today, December 15, 2026, a team at the New Jersey Institute of Technology published a paper in *Nature Communications* about an enzyme that can break one of the most famous of these chemicals. An enzyme is a protein that speeds up one specific chemical job, like a tiny machine built for a single task. This one was found in a bacterium living in contaminated lake mud.

I read the paper, then did my own maths on the question that matters for normal people: what would this mean for drinking water? The answer is mixed, and the numbers are below, with a small script you can run yourself: [pfoa_gap.py](pfoa_gap.py) and its [results.json](results.json).

## First, the chemical

The chemical is PFOA, short for perfluorooctanoic acid. You do not need to remember the name. Picture a chain of 8 carbon atoms, which is the backbone, covered in 15 fluorine atoms, like a caterpillar covered in armour. The bond between carbon and fluorine is one of the strongest in chemistry. That armour is why PFOA repels everything, and why nature has almost no way to take it apart.

PFOA belongs to a large family called PFAS. The United States Environmental Protection Agency, the EPA, set its first federal enforceable drinking-water limit for PFOA in 2024: 4 parts per trillion. A part per trillion is hard to picture, so here is a way: 4 drops of water in about 20 Olympic swimming pools would be roughly 4 parts per trillion. The limit is that low because the EPA concluded there is no known safe level in drinking water, and set its health goal at zero.

So the problem is real, it is in water, and the usual ways to deal with PFAS take a lot of energy: very high heat, strong chemicals, or filtering the chemical out and then dealing with the concentrated waste. A mild enzyme that works under mild lab conditions, would be a different kind of tool entirely.

## What the scientists found

The team, led by Omowunmi Sadik's group, went looking where the chemical already is: sediment from a PFAS-contaminated lake in New Jersey. Sediment is the mud at the bottom. In that mud they found a bacterium called *Achromobacter mucicolens*, and inside it, an enzyme with the short name HAD-II.

They copied the enzyme's gene, made the enzyme in lab bacteria, purified it, and tested it on its own in a tube with PFOA. No living cells in the test, just the enzyme and the chemical. That detail matters: the enzyme can already be manufactured in a lab, and if it alone does the work, it could one day be used like a cleaning ingredient, without releasing bacteria anywhere.

In 24 hours, the enzyme freed 15.98% of the fluorine from PFOA. Freed means the fluorine atoms were cut off the chain and released as fluoride, the same simple charged particle as the fluoride in toothpaste. The authors also report the enzyme was 2.6 times as active as a similar enzyme known from another bacterium, and that it works by shortening the chain step by step, one piece at a time, rather than smashing it all at once.

One more detail from the paper matters. This enzyme's recipe, its amino-acid sequence, is only about 25% the same as the known similar enzyme. In plain words, evolution built a mostly different machine that does a similar job, in a place soaked with the chemical. The authors present this as a new branch of this enzyme family, and as a possible sign of life adapting to our pollution. That is their interpretation, and it is attributed to them here.

## What 16% really means

![Where the fluorine went in 24 hours: a stacked bar showing 15.98% freed as fluoride, under 5% in shorter chains, and more than 79% still in long chains. Caption: 16% of the fluorine was freed, which is not the same as 16% of the PFOA destroyed; most fluorine was still in long chains.](img/mass-balance.png)

This is the part headlines usually skip, so I worked it through carefully.

15.98% is the share of *fluorine* freed, not the share of PFOA molecules destroyed. Each PFOA molecule carries 15 fluorines. If the freeing were spread evenly, 15.98% would mean about 2.4 fluorines cut from every molecule. But the authors' own accounting says shorter chain pieces held under 5% of the fluorine, which means, by subtraction, more than 79% of the fluorine was still in long chains. The honest picture is: most of the fluorine was still in long chains after one day, consistent with most PFOA molecules being untouched while some were shortened step by step, and about a sixth of all the fluorine ended up free.

That is still a real result. Cutting any carbon–fluorine bonds in PFOA with a mild enzyme, in water, with no cells, is the hard part, and they measured the freed fluoride directly. But "16% in a day" is the start of a process, not a cleanup.

## The gap to your tap

![The lab dose vs drinking water: dots on a log scale where each tick is 10 times more, from 1 to 10,000,000 parts per trillion. The US drinking-water limit dot sits at 4, ten times the limit at 40, and the lab test dot at 5,000,000 parts per trillion, which is 5 parts per million.](img/gap.png)

Here is my main calculation. The lab test used 5 parts per million of PFOA. Parts per million and parts per trillion differ by a factor of a million, so 5 parts per million is 5,000,000 parts per trillion. Against the EPA limit of 4, the lab dose was **1.25 million times stronger** than the most PFOA allowed in US drinking water.

That does not make the experiment wrong. Scientists use strong doses so they can measure what is happening. But it leaves the biggest question unanswered: does this enzyme still work when the chemical is almost not there? At the drinking-water limit, one litre of water holds about 5.8 trillion PFOA molecules, which sounds like a lot, until you compare it with the lab tube, which held about 7.3 million trillion per litre. An enzyme has to physically meet a PFOA molecule to cut it. In tap water, the meetings are rare, and other things in real water, like minerals and natural organic matter, compete for the enzyme's attention. The paper does not test that, and I am not claiming it fails there. I am saying nobody knows yet.

For scale, imagine water at 40 parts per trillion, ten times the limit. Getting it legal needs 90% of the PFOA gone, not 16% of its fluorine freed. Those are different finish lines.

## If the pace held

![If the same pace held every day: a curve of fluorine freed over 30 days, starting at the measured day 1 point of 15.98%, reaching half freed at about 4 days, 90% at about 13 days and 99% at about 26 days. Labelled as my extrapolation from one 24-hour result, which the paper does not show.](img/pace.png)

I also ran the optimistic version. If the enzyme freed the same fraction of the remaining fluorine every day, the maths gives: half freed in about 4 days, 90% in about 13 days, 99% in about 26 days. That curve is my extrapolation from a single 24-hour measurement. The paper does not show it, and real enzymes tire, break down, and slow down as their food runs low. Treat the curve as "what would have to stay true", not as a promise.

Even in that optimistic world, notice the timescale: days to weeks of contact between enzyme and water. Drinking water moves through treatment plants in hours. So the likely first uses, if this develops, are probably not your tap. They are the places where PFOA is strong and time is available: contaminated soil and groundwater at old factory and military sites, the concentrated waste left after filters pull PFAS out of water, and industrial wastewater. Those are exactly the places where a 5-parts-per-million test is realistic. That is my reading of the numbers, not the authors' claim.

## Why this still matters

It would be easy to end at "not ready for drinking water" and miss the point. For decades, the carbon–fluorine bond in PFOA looked almost untouchable by biology. Now there is a purified enzyme, found in contaminated mud, that cuts it in a lab solution, step by step, and a second, mostly different design for the same job. Two designs mean scientists can compare them, learn which parts matter, and engineer faster versions. That is how a lab result becomes a technology.

The honest summary is both halves. A bacterium in polluted lake mud evolved a machine that breaks a forever chemical, and in a day it freed about a sixth of the fluorine. And the distance from that tube to your tap is about a million-fold in concentration, plus days of contact time, plus everything real water throws at an enzyme. The first half is why today is a good day for this problem. The second half is the work that remains.

## Sources and my working

- Torabfam, Celebi Torabfam, Kurilla, Dias and Sadik, "Enzymatic defluorination of perfluorooctanoic acid by an evolutionarily distinct haloacid dehalogenase", *Nature Communications*, published December 15, 2026. https://www.nature.com/articles/s41467-026-80785-1
- US EPA, PFAS National Primary Drinking Water Regulation, final rule, April 2024: PFOA limit 4.0 parts per trillion, health goal zero. https://www.govinfo.gov/content/pkg/FR-2024-04-26/html/2024-07773.htm
- My calculations: [pfoa_gap.py](pfoa_gap.py), output in [results.json](results.json). Inputs are only the paper's reported 5 ppm dose, 15.98% fluoride yield, under-5% intermediates, and the EPA limit. The pace curve assumes the same fraction freed daily, which the paper does not demonstrate.

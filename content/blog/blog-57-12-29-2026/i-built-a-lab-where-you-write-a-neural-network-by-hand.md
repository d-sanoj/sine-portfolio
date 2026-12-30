---
title: "I built a lab where you write a neural network by hand"
slug: i-built-a-lab-where-you-write-a-neural-network-by-hand
date: 2026-12-29
description: "Weight Writer Lab is a static page where you set nine neural network weights yourself, break them, fix them, and watch a signal wave solve mazes with no training."
tags: [ai, neural-networks, mazes, build-story, open-source]
cover: img/cover.png
coverAlt: "Title card reading: I built a lab where you write a neural network by hand. Nine weights. No training. Break the east weight and 100 mazes fail. Fix it and every maze solves. Beside the text, a maze filled with a blue signal wave and a yellow path from S to G."
---

![Title card reading: I built a lab where you write a neural network by hand. Nine weights. No training. Break the east weight and 100 mazes fail. Fix it and every maze solves. Beside the text, a maze filled with a blue signal wave and a yellow path from S to G.](img/cover.png)

Set the "from east" weight to zero and a hundred mazes become unsolvable. Set it back and every one of them solves. That is the whole idea of [Weight Writer Lab](https://d-sanoj.github.io/weight-writer-lab/), a page I built today where you write a neural network's weights yourself — nine numbers, typed by hand — and watch what they do. No training run, no server, no account. The code is in the [weight-writer-lab repository](https://github.com/d-sanoj/weight-writer-lab/tree/main), and everything runs in your browser.

A weight is one of the internal numbers a neural network is made of. Normally nobody writes those numbers. They start random, and training nudges them, millions of times, toward answers that score better. Yesterday's post covered research from MBZUAI, [Looped Weight-Space Programming](https://arxiv.org/abs/2612.41432), where the team reports asking Claude to write a network's weights directly instead of training them, and the written network then solved their test mazes. That post explained their design. This one is the build that followed from it: what does writing weights actually feel like, at a size a person can hold in their head?

One honest label first, because it matters. The lab is our own small hand-written network, built for this page. It is inspired by that research, but it does not run their model, copy it, or reproduce their results. Their network had 19,936 weights written by a model. This one has nine, written by you.

# Nine weights and a wave

Every free cell of the maze is one unit — one small piece of the network. The goal cell starts with a full signal. Every other cell starts silent. Walls carry nothing. Then the same rule repeats, loop after loop: each cell adds up its neighbours' signals, multiplied by the nine weights, and keeps the strongest signal it has seen.

The nine weights sit in a 3×3 grid, and each one answers a plain question: how much signal does a cell accept *from that neighbour*? The centre weight is how much a cell listens to itself. The four side weights are the ones that matter most. In the correct preset they are all 0.6, the corners are zero, and the wave spreads one cell per loop in every direction, like ripples from a stone dropped at the goal.

![Animation of a blue signal wave spreading from the goal cell through a maze, loop by loop, until it reaches the start and a yellow path appears.](img/wave.gif){poster=img/wave-poster.png}
:::describe
The wave starts at the goal, marked G in the bottom right, and spreads through the corridors. Cells turn blue as the signal reaches them. When the wave reaches the start, marked S in the top left, the lab walks back through ever-earlier cells and draws the path in yellow.
:::
*Still frame: the wave part-way through the maze, 24 loops in.*

The path is not found by a separate search. The lab remembers the loop when the wave first reached each cell. Cells near the goal were reached early; cells far away, late. Walking from the start to whichever neighbour was reached earliest, again and again, traces a route home. Arrival time is the map.

Around the nine weights sit four more controls, each labelled in plain words on the page. Gain is an amplifier: how much each loop boosts the signal. Threshold is how strong a signal must be before a cell counts as reached. Bias is signal from nowhere — raise it far enough and cells light up with no wave at all, a network inventing a map. Retention is memory of the last loop. You can also paint individual cells: boost a corridor, or mute one cell completely and see whether the wave finds another way.

![Screenshot of Weight Writer Lab on desktop: the headline "Write the weights. Watch the wave find the way out", measured stats, the honest label.](img/lab-desktop.png)
:::describe
The top of the live page. Three measured numbers sit under the headline: 50 of 50 mazes solved by the correct hand-written weights at 21×21, nine weights to write, and zero servers, accounts, API keys or training runs. Below that, the honest label states the lab does not run the MBZUAI model.
:::

# Break it on purpose

The lab ships six presets. Correct hand-written weights. An uneven set, lopsided the way imperfect training might leave weights — a preset, not a trained model, and labelled that way. A diagonal-leak set, where corner weights let signal slip around wall corners. Two broken sets. And a blank slate, every weight zero, for writing from scratch.

I measured all six on the same 100 seeded mazes at 21×21, using the lab's own batch code (seed base "batch", standard difficulty). The results are as clean as a switch:

![Bar chart of preset results on 100 mazes: hand-written correct 100 of 100, uneven preset 100 of 100, diagonal leak 100 of 100, deaf from the east 0 of 100, negative from the south 0 of 100, blank slate 0 of 100.](img/results.png)
:::describe
Three presets solve every maze and three solve none. The broken presets differ from the correct one by a single weight each: one set to zero, one given the wrong sign.
:::

The correct weights solved 100 of 100, in an average of 51.0 loops, with an average path of 51.0 steps — equal to the shortest possible path, because the wave arrives one cell per loop in every direction equally. The uneven preset also solved 100 of 100, in fewer loops, 45.9 on average — its small corner weights leak signal diagonally, the same trick as the diagonal preset, just weaker. The diagonal leak solved 100 of 100 in 40.5 loops: corner weights let the signal cut across geometry the maze does not actually allow, so it arrives early. Fewer loops in both cases is not better solving. It is the wave cheating the walls.

Then the broken sets. "Deaf from the east" is the correct preset with one weight set to zero, so no signal ever arrives from the east neighbour and the wave can never travel westward. Almost every maze needs a westward leg somewhere, so it solved 0 of 100. "Negative from the south" flips one weight's sign, so signal from the south subtracts instead of adding, and the wave stalls wherever it must travel northward: 0 of 100. The blank slate, all zeros, spreads nothing: 0 of 100.

That cliff — 100 to 0 from one number — is the thing training normally hides from you. A trained network's weights are a landscape nobody reads. Here there are nine numbers and every one of them has a job you can name. When the wave dies, you can point at the exact weight that killed it.

Size does not change the story. The correct preset solved 50 of 50 mazes at every size the lab offers, from 11×11 up to 41×41, with average loops growing from 21.3 to 106.7 as the mazes got bigger. The same nine weights work at every size because the rule is local: each cell only ever listens to its neighbours.

# Challenges and a scoreboard

Reading about broken weights is one thing. Fixing them is the lab's main game. Three challenges load a broken set and ask you to repair it, then prove the fix on a fixed set of fresh seeded mazes you have not seen: the deaf ear on 10 mazes, the subtracting wire on 10, and the blank page — write a working set from nothing — on 20. Progress is remembered in your browser. There is no single right answer to type in; any weights that solve the fresh batch pass, which is the honest test. Weights that only solve the maze on screen have memorised, not learned, and the fresh batch catches that.

The scoreboard runs the same comparison at scale. Your current weights, the uneven preset, and plain breadth-first search — the exact non-neural method, which checks cells in widening rings from the start and always finds a shortest path — race on identical seeded batches of 20 to 200 mazes. Breadth-first search is there as the yardstick. It will never lose on path length, and the page says so. What the scoreboard shows is how close hand-written weights get, and what your edits cost or buy in loops.

Mazes are seeded, which means the same seed always makes the same maze, and the share link carries the seed, size, difficulty and your weights in the address itself. Send someone a link and they open your exact maze with your exact broken weights (painted cells are the one thing the link does not carry). Weights also export and import as a small JSON file. The maze is keyboard friendly too: arrow keys move an inspection cursor, Enter paints, Space plays and pauses, and the page respects reduced-motion settings.

![Screenshot of Weight Writer Lab on a phone: the headline, the explanation that every maze cell is one unit, and the measured 50 of 50 stat.](img/lab-mobile.png)
:::describe
The same page on a narrow screen, showing the headline and explanation stacked vertically. Nothing needs a server; the phone does all the work.
:::

# How it is built, and its limits

The project is a plain static site: HTML, CSS and JavaScript, no build step, no dependencies, no external requests — even the font is bundled. The code follows a small model-view-controller split. The model holds maze generation, the network, presets, challenges and batch measurement. The view draws the maze on a canvas. The controller wires the controls, playback, painting, scoreboard and share links. Ten tests run on Node's built-in test runner — seed determinism, maze solvability at every size, preset behaviour, path validity, painted-cell muting, and share-link round-tripping — and continuous integration runs them on every push. Deploying it is connecting the repository to any static host with no build command; the live copy runs on GitHub Pages.

The limits are worth stating plainly. This network solves mazes because mazes are the kind of problem a spreading wave is naturally shaped for; it says nothing about writing weights for language or vision. Nine weights is a teaching size, not a research result, and the correct preset was designed knowing the answer — equal weights in four directions is the obvious wave, found by reasoning, not by search. The uneven preset is only labelled "trained-style"; nothing in the repository is trained, and the scoreboard's breadth-first search remains the exact method the wave is measured against. What the lab does show, with numbers you can rerun, is the mechanical heart of the idea from yesterday's paper: a network's behaviour lives in its weights, and when the weights are few enough to read, a person can write them, break them, and understand exactly why.

Try it in this order. Open the [live lab](https://d-sanoj.github.io/weight-writer-lab/), load "Broken: deaf from the east", and press play. Watch the wave die in the corner by the goal, reaching only 9 of the maze's 207 free cells. Then find the zero in the grid, give it back its signal, and run the challenge. The code and tests are in the [repository](https://github.com/d-sanoj/weight-writer-lab/tree/main) under the MIT licence.

# Sources

- Weight Writer Lab, live page: https://d-sanoj.github.io/weight-writer-lab/
- Weight Writer Lab repository, main branch: https://github.com/d-sanoj/weight-writer-lab/tree/main
- Elsayed et al., Looped Weight-Space Programming, arXiv:2612.41432: https://arxiv.org/abs/2612.41432
- Yesterday's post on that paper: https://sanoj.dev/blog/an-ai-wrote-a-maze-solver-inside-a-neural-network/

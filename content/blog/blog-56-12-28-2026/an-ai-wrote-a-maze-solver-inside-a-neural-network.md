---
title: "An AI wrote a maze solver inside a neural network"
slug: an-ai-wrote-a-maze-solver-inside-a-neural-network
date: 2026-12-28
description: "MBZUAI researchers asked Claude Opus 5.5 to write the weights of a small repeating neural network instead of solving mazes in text, and report that it solved every test maze with no training."
tags: [ai, research, transformers, mazes, interpretability]
cover: img/cover.png
coverAlt: "Title card reading: An AI wrote a maze solver inside a neural network. Claude set 19,936 weights by hand; the same small block repeats, one search step per loop, and solves every test maze. 39 minutes, about 19 dollars, no training. Beside the text, a maze with a blue search wave and an orange shortest path from S to G."
---

![Title card reading: An AI wrote a maze solver inside a neural network. Claude set 19,936 weights by hand; the same small block repeats, one search step per loop, and solves every test maze. 39 minutes, about 19 dollars, no training. Beside the text, a maze with a blue search wave and an orange shortest path from S to G.](img/cover.png)

Picture a maze printed as a grid of squares, 30 across and 30 down. Walls block most routes. The shortest way through takes more than 110 steps, and one wrong turn early makes the whole answer wrong. Asked to find that path in text, Claude Opus 5.5 solved 26% of the first 50 test mazes in a study posted on December 24. Then the researchers changed the request. Do not solve the maze, they said. Build a small neural network that solves mazes, and set its internal numbers yourself.

Thirty-nine minutes later, according to the team, Claude had set all 19,936 of those numbers. The network it wrote solved 100% of the 1,000 test mazes. It was never trained.

The paper is [Looped Weight-Space Programming](https://arxiv.org/abs/2612.41432), by Abdelrahman Elsayed, Ahmed Heakl, Abdelrahman Shaker, Fahad Khan and Salman Khan at Mohamed bin Zayed University of Artificial Intelligence (MBZUAI) in Abu Dhabi. The weights, the prompts Claude received and an in-browser demo are public in the [LoopedWSP repository](https://github.com/mbzuai-oryx/LoopedWSP) under the MIT licence. This post follows one maze through the design, because the design is the interesting part: one small step, written once, repeated as many times as the maze needs.

A note on words before we start. A neural network is a program made of numbers called weights. Normally those numbers start random and training nudges them, millions of times, toward answers that score better. That nudging process is called gradient descent. A transformer is the kind of network behind today's chatbots; it reads a list of items, called tokens, and updates what each item knows by looking at the others. Here, each token is one cell of the maze.

# One step, repeated

Most transformers stack many different layers and run each layer once. This one has a single block — one set of weights — and runs that same block over and over. Each run is a loop. The authors call this looped weight-space programming: an AI writes the weights, and the loop repeats them.

That one choice changes what size means. A bigger maze does not need a bigger network. It needs more loops. The block only has to know how to take one step of the search, correctly, every time. Claude's job was to write that step into the weights using formulas, with no training and no gradient updates. The team says the session cost about $19 in tokens — tokens here are the chunks of text a model reads and writes, which is how its use is billed.

The search itself is the oldest trick for mazes. Start at the goal and spread outward like a wave: first the cells one step from the goal, then two steps, then three. When the wave reaches the start, every cell knows which neighbour is one step closer to the goal. Follow those arrows and you walk a shortest path. Programmers call this breadth-first search. The animation below shows the same wave in plain code on a maze I generated; it is not the transformer, and the maze is mine, but the step being repeated is the same idea.

![Animation of a maze where a blue wave spreads from the goal G one step at a time until it reaches the start S, then an orange path grows from S back to G one cell per step.](img/wave.gif){poster=img/wave-poster.png}

:::describe
The animation shows a 31 by 31 maze with dark walls, a green S near the top left and an orange G near the bottom right. A blue wave spreads from G through the open cells, in sampled stages, until it reaches S after 104 steps in this maze. Then an orange path grows from S back to G in stages, finishing at 105 cells. The point is that the same small step — mark the next ring of cells, then follow the arrows — does all the work when it is repeated.
:::

*Still frame: the finished maze, blue wave everywhere and the orange path from S to G. The animation first spreads the wave from G, then walks the path back.*

In the transformer, each loop does exactly one ring of that wave. Every cell looks at its four neighbours — above, below, left, right — and updates what it knows. Once the wave reaches the start, the path grows one cell per loop, following the arrows. For the first test maze, the team reports the wave reached the start at loop 111 and the path finished at loop 222. Extra loops after that change nothing, which the authors check on purpose: the answer must be the same at the set loop count, double it and four times it, so it cannot depend on stopping at a lucky moment.

# Every cell carries 35 numbers

How does a cell remember where it is in the search? Claude gave each cell 35 numbers to carry from loop to loop, in three groups. Seven say which cell it is: a constant 1, its row, its column, row squared plus column squared, and three flags for wall, start and goal. Eight hold what it has learned: three flags for the remainder when its distance from the goal is divided by 3, four flags pointing to the neighbour closer to the goal, and one flag for being on the path. Twenty are a buffer: five flags copied from each of the four neighbours, so the cell can decide its next state.

![Diagram of three boxes: 7 numbers saying which cell this is, 8 numbers holding what the cell knows, and 20 numbers copied from its four neighbours, adding up to 35 numbers per cell.](img/cell.png)

:::describe
Three coloured boxes sit side by side. The blue box holds 7 numbers that identify the cell: a constant 1, row, column, row squared plus column squared, and wall, start or goal flags. The yellow box holds 8 numbers of search state: a distance remainder in 3 flags, a pointer in 4 flags, and an on-path flag. The green box holds 20 numbers copied from neighbours, 5 flags from each of the four neighbours. Underneath, the sum: 7 plus 8 plus 20 equals 35 numbers per cell.
:::

The remainder trick is worth a slow look, because it is the kind of detail a person designing this by hand would enjoy. A cell cannot store its full distance to the goal, because distances grow with the maze and each flag holds only 0 or 1. But it does not need the full distance. A neighbour is either one step closer or one step farther, and those two cases leave different remainders when divided by 3. So three flags are enough to tell which way is closer, in a maze of any size.

Two more constructions keep the numbers clean over hundreds of loops. Exact lookup makes each attention head — the part of a transformer that reads other tokens — read only its one target neighbour, so no cell gets a blurry mix of the whole maze. Snapping forces the key values back to exactly 0 or 1 on every loop, so small errors cannot pile up. The authors say an error smaller than 0.5 in the underlying value leaves the snapped result unchanged.

Because every number had a meaning assigned before any weight was set, the finished weights can be read back. The team gave the weights, plus a note on how the network runs them but not what task it solves, to three models — Claude Opus 5.5, GPT-6.2 Sol and Gemini 4 Carbon — without saying the network solves mazes, and each answered all 11 questions about the design correctly. They also report that changing 4 weights makes the search start from the start cell instead of the goal, and changing 6 lets the path pass through walls. Each edited version was, in their tests, 100% correct under its new rule.

# What the scores say, and what they rest on

Maze-Hard, the test used here, holds 1,000 training mazes and 1,000 test mazes, each 30 by 30, with shortest paths longer than 110 steps. A maze counts as solved when the answer marks one shortest path. The chart below collects the results the paper reports.

![Bar chart of Maze-Hard test mazes solved: the same block trained from random weights 0 percent, Claude Opus 5.5 answering in text 26 percent on 50 mazes, Claude with the best prompt help 50 percent on 50 mazes, GPT-6.2 Sol in text 94 percent on 50 mazes, the strongest trained transformer LDT 99.8 percent, and the written block 100 percent.](img/scores.png)

:::describe
Six horizontal bars show the share of Maze-Hard test mazes solved, as reported by the authors. The same block trained from random weights scores 0%. Claude Opus 5.5 answering in text scores 26% and GPT-6.2 Sol 94%, both on the first 50 test mazes; Claude with the best prompt help scores 50% on those 50. The strongest trained transformer, called LDT, scores 99.8% on the full 1,000. A trained energy model called CRAM reached 99.9%. The written block, with no training, scores 100% on the full 1,000.
:::

Three comparisons carry the story. First, Claude in text solved 26% of the first 50 test mazes. Describing the search in the prompt raised that to 48%; asking for one cell per token dropped it to 44%; then asking for just the path reached 50%, still on those 50 mazes. The authors' reading is that the problem is execution, not knowledge: a path is right only when every step is right, and even when told how to search, Claude's first wrong step came a third of the way along at the median — the middle value, half earlier and half later. Second, the strongest trained transformer they compare against, LDT, solved 99.8% with about 90 times as many weights; a trained energy model called CRAM, a different kind of model built for grid puzzles, reached 99.9%. Third, when the team trained Claude's architecture from random weights on the same 1,000 training mazes, every run solved 0% of the test mazes. Wider versions and training aids were tried in separate runs, including one 16 times wider trained with more computation than the strongest trained baselines they report.

That 0% needs its conditions attached. It is about this architecture, trained in the ways the team tried, on this task. The paper itself shows the gap is specific: when training was given the written attention weights — the part that decides which neighbours each cell reads — and was taught to copy the written transformer's cell updates loop by loop, using states recorded from 16 training mazes, it solved 97.7%, though it needed rounding after each loop. The authors' conclusion is narrower than the headline version: the architecture can hold a solution, and gradient descent, in their runs, did not find it. The written weights also sit on what they call a narrow peak: blending in a small share of random weights, at or above one part in 10,000, dropped accuracy to 0% in their test, while trained models tolerated a far larger share.

The same recipe was applied to eight more benchmark families — a benchmark is a standard test set with a score — with fresh sessions writing the transformers, several within some families. The team reports 100% on each test set they ran, at $1 to $37 in tokens per transformer. Two examples give the flavour. On Sudoku-Extreme, the written transformer guesses when it must and backtracks when a guess leads to a contradiction; it solved every one of the 141,040 test puzzles they ran, which was part of a larger test set. On Tower of Hanoi — the puzzle where disks move between pegs, one at a time, never placing a larger disk on a smaller one — one block with 3,686 nonzero weights — the rest of its entries are zero — loops over 2 million times to play all 1,048,575 moves of the 20-disk puzzle. Those are the authors' numbers, from their own runs; the paper is a preprint, posted December 24: a public draft that has not yet been through peer review, the check by other researchers before journal publication.

# Bigger mazes, same weights

The loop is also why the result travels to larger mazes. Claude checked its maze transformer only on mazes up to 45 by 45. The team reports the same block weights solve the mazes they generated at 60 by 60 and 100 by 100, and, with the position numbers extended by the same formula, 64-bit arithmetic for the larger numbers, and some shortcuts that do not change the answer, a maze 100,000 by 100,000 — 10 billion cells — whose shortest path has 119,395 steps. The released HRM, TRM and EBR checkpoints they tested, trained only on 30 by 30 mazes and looping a fixed number of times, solved 0% from 60 by 60 to 512 by 512, on small counts at the larger sizes.

![Animation showing one written block with a repeat arrow, beside maze sizes growing from 30 by 30 to 100,000 by 100,000, with the note that the block does not grow and the loop count does.](img/loop.gif){poster=img/loop-poster.png}

:::describe
The animation keeps one box on the left, labelled one written block, read neighbours, update this cell, with an orange repeat arrow underneath. On the right, the maze size grows frame by frame: 30 by 30 with 1,800 loops set for the test and a note that the builder checked only up to 45 by 45, then 60 by 60 and 100 by 100 with more loops and the same weights, and finally 100,000 by 100,000 with a 119,395-step path reported. The block never changes; only the number of repeats grows.
:::

*Still frame: the largest maze size, 100,000 by 100,000, beside the same single written block. The animation grows the maze while the block stays fixed.*

To feel why the loop count has to grow, I counted the wave in plain code. I generated perfect mazes — mazes with exactly one route between any two cells — at three sizes, spread the wave from the goal, and measured the shortest path. This is my own script and my own mazes, not the transformer and not Maze-Hard; the maze style is different, so the path lengths are not comparable to the paper's. What it shows is the shape of the growth.

![Bar chart of median shortest path in generated mazes: 180 steps for 31 by 31 mazes across 200 mazes, 612 steps for 61 by 61 across 100 mazes, and 1,398 steps for 101 by 101 across 50 mazes.](img/our-wave.png)

:::describe
Three blue bars show the median shortest path in mazes generated for this post. For 31 by 31 mazes, across 200 mazes, the median path is 180 steps. For 61 by 61, across 100 mazes, it is 612 steps. For 101 by 101, across 50 mazes, it is 1,398 steps. A note underneath gives the wave out plus the path back as twice the path: 360, 1,224 and 2,796 steps at the median. These are plain-code counts on generated mazes, not transformer results.
:::

At 31 by 31, the median shortest path in my mazes was 180 steps, so the wave out and the path back together take about 360 repeats. At 101 by 101, the median path was 1,398 steps and the round trip about 2,796 repeats. The step never changes; the count does. That is the whole design in one sentence, and it is why a network checked on small mazes can still be correct on a maze with 10 billion cells: correctness lives in the step, and the loop supplies the patience.

You can run the counting yourself with [maze_wave.py](maze_wave.py), and the numbers above are in [maze-wave-results.json](maze-wave-results.json). One small script plus its results file is the right size for this, so both sit in the post folder as downloads. The team's own weights and runner are in their repository, linked below; I did not run their transformer for this post, and the scores here are theirs.

# What this does and does not show

The authors are plain about the limits, and they are worth repeating in plain words. The approach needs a known algorithm — a step-by-step procedure someone can state in advance — so it does not suit open-ended work like writing text. Each written transformer has explicit limits set by its lookup tables, its loop rule and how precisely its numbers are stored. The ones that read questions as text depend on the wording of their benchmark. All the builds used a single model, Claude Opus 5.5, which may know these tasks from its training data. And combining many written modules into one transformer remains open work.

What it does show, on the evidence published, is a different way to get a reliable long computation out of a neural network. Instead of asking a model to carry out hundreds of steps in text, where one slip spoils the answer, or training a network and hoping it finds the procedure, the team asked the model to write the procedure into weights once, then let a loop repeat it. The build cost moves from every answer to a single build: about $19 once for the maze transformer, which the authors compare with $0.29 for one maze answered in text by Claude Opus 5.5.

For readers, the practical part is already public. The repository holds the weights for ten transformers, the exact prompts, and demos you can open in a browser. The paper gives researchers something they rarely have: a network whose every number has a known meaning, to test whether training methods and interpretability tools can find what is actually there. Whether written blocks become a standard tool, or stay a neat result on tasks with known procedures, is the part the next papers will decide.

# Sources

- Elsayed, Heakl, Shaker, Khan and Khan, [Looped Weight-Space Programming: LLM-Written Transformers for Long Algorithmic Reasoning](https://arxiv.org/abs/2612.41432), arXiv:2612.41432, submitted December 24, 2026. All scores, costs, loop counts and limits attributed to the authors come from this paper.
- [mbzuai-oryx/LoopedWSP](https://github.com/mbzuai-oryx/LoopedWSP) — the team's repository with the weights, prompts, runner and in-browser demos, MIT licence. The 39 minutes, about $19, 19,936 weights, 26% in text and 100% written figures are stated there as well.
- Takehi, Teoh, Zhang and Khattab, [Weight-Space Programming](https://rikiyat.github.io/blog/weight-space-programming/), MIT CSAIL, 2026 — the earlier work this builds on, covered on this blog in November.
- My own counts: [maze_wave.py](maze_wave.py) and [maze-wave-results.json](maze-wave-results.json), generated mazes and plain-code breadth-first search, run for this post.

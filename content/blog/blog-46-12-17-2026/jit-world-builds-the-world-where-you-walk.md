---
title: "JiT-World builds the world where you walk, one box at a time"
slug: jit-world-builds-the-world-where-you-walk
date: 2026-12-17
description: "JiT-World, a paper and open code release from December 14, grows a world as you explore it: an agent places simple boxes, and a video model paints them. I built a tiny box world of my own to feel how the idea works."
tags: [world-models, video, agents, visual-explainer]
cover: img/cover.png
coverAlt: "Title card reading: The world grows where you walk. JiT-World: an agent places boxes, a video model paints them. A stick figure walks past a painted tree and bench on the left; ahead of it are empty labelled outlines: tree, stall, house, duck, marked still just boxes."
---

![Title card reading: The world grows where you walk. JiT-World: an agent places boxes, a video model paints them. A stick figure walks past a painted tree and bench on the left; ahead of it are empty labelled outlines: tree, stall, house, duck, marked still just boxes.](img/cover.png)

In most games, the world exists before you do. Someone built the town, the forest, and the road between them, and you walk through what they made. Even the huge open worlds are finished maps. You are exploring a place that was authored in advance, all of it, including the corners nobody ever visits.

[JiT-World](https://arxiv.org/abs/2612.22951v1), a paper posted on December 14 by researchers at Zhejiang University, Tencent ARC Lab, and Nanjing University, tries the opposite. The world is not authored in advance. It grows wherever you go. Walk toward a hill that does not exist yet, and the system builds the hill, the path, and the people on it before you arrive. Look away, and the people keep moving. Look back, and they are where their walking took them, not where you left them.

That is a hard trick, and the way they pull it off is almost disappointingly simple: boxes. This post is a visual explainer of that idea, plus a tiny box world I built and ran myself so the moving parts are concrete. My simulation has no AI model in it. It is the skeleton of the idea, with the painting left out.

## Why this is hard

Two kinds of AI can each do half the job.

A video model (the kind that generates moving pictures from a description) can paint a beautiful forest. But it keeps no memory of the forest as a place. It generates frames, one clip after another, and nothing in it says "the gate is open" or "the duck is now by the far bank." Turn around and come back, and a pure video model may paint you a different gate.

A coding agent (an AI that writes and runs programs) is the opposite. It can build an explicit world: a list of objects, positions, and rules, and update that list exactly. The gate stays open because a variable says so. But an agent cannot practically describe every leaf, shadow, and waddle in real time. Asking it to model every surface is too slow and too much writing.

JiT-World's key insight, in the authors' framing, is that the agent only needs to specify where things are and roughly how big they are. The detailed look can be left to the video model. So the agent places boxes. A tree is a tall thin box labelled "tree." A duck is a small low box labelled "duck," moving along a path. The video model receives those boxes and paints bark, feathers, and light inside them.

![Diagram titled Two AI jobs, plus an engine. Three panels: the agent decides what exists and where, placing 3D boxes and writing small programs for the characters; the engine remembers the state of the world, projecting the boxes flat as the camera sees them, keeping changes, and ticking out of sight; the video model paints what it all looks like, turning flat boxes, text, the first frame, and past clips into video, 17 frames at a time.](img/division.png)

:::describe
The diagram has three panels with arrows between them. First, the agent decides what exists and where: it places 3D boxes, a tree here, a bench there, a duck moving this way, and writes small programs for the characters, called NPCs (non-player characters, the ones the computer controls). Second, the engine remembers the state of the world: it projects the boxes flat, as your camera sees them, keeps changes such as a gate you opened, and keeps ticking out of sight. Third, the video model paints what it all looks like: it turns the flat boxes, text, the first frame, and past clips into video, inventing the bark, the light, and the waddle, 17 frames at a time.
:::

## The hand-off: flat boxes

Here is the mechanism, step by step.

First, the agent builds in 3D. 3D just means the world has width, height, and depth, like a real place. The agent says: a bench at this spot, facing that way, this big. It also writes small programs for the characters, so a person can walk to the bench and sit, or carry a tray to someone else.

Second, a world engine runs that world. The engine is ordinary software, not an AI model. It keeps the list of boxes, moves the characters along their programs, and remembers every change. When you look at the world from somewhere, the engine projects the 3D boxes flat, into the 2D rectangles your camera would see. 2D means flat, like a drawing on paper: width and height, no depth. That flattening step is called projection, the same thing a shadow does.

Third, the video model paints each short clip from four things: the flat boxes, a text description, the very first frame (which fixes what the place looks like), and past clips it retrieves based on where your camera is. That last part matters when you return somewhere: the model is shown what that view looked like before, so it can paint it consistently.

One more piece makes training possible. Training means teaching the model from examples. To teach a video model to follow boxes, you need videos paired with boxes. Boxes are easy to get: software can track objects through ordinary videos and draw a tight rectangle around each one, no 3D scanning needed. The authors trained on roughly 100,000 clips from the Sekai, Sekai2, and OmniWorld datasets, with object tracks converted into boxes. The video model itself is built on MiniMax-H3, with adapter weights (a small trained add-on, called a LoRA) doing the box-following part. In the open release, the agent side uses DeepSeek, and the code is Apache-2.0 licensed (free to use and modify) on [GitHub](https://github.com/TencentARC/JiT-World).

## Why boxes, and not something more detailed?

The obvious objection: a box is a crude way to describe a tree. Why not a coarse mesh, a rough 3D shape made of flat triangles, closer to the real outline?

Because the agent has to write the description, live, while you walk. Writing takes time, and time is the one thing a growing world does not have. The paper measures this directly. For a scene with 96 objects, describing it as boxes took the agent (DeepSeek Flash, in its first response) an average of 981 output tokens. A token is a chunk of text, roughly a short word. The same scenes described as coarse meshes, written as Three.js code, took 11,214 tokens, which is 11.43 times as much writing. Both numbers are averages over 30 paired scenes with the same brief, measured by the authors.

The waiting time tells the same story. In their forest example, construction starts 16 metres ahead of the walker. With boxes, the new region is ready on arrival. With meshes, the walker waits another 7.69 seconds at the edge. Setting up a lift-and-carry interaction took 1.21 seconds with boxes and 4.53 with meshes. A tray hand-over took 1.03 against 6.56. These are the paper's own measurements, on its own setup, so treat them as the authors' numbers rather than independent results. But the direction is not subtle: boxes are cheap to say, and cheap is what "just in time" needs.

![Chart titled Boxes are cheap to say. Meshes are not. For one 96-object scene, the agent writes 981 tokens describing it as 3D boxes and 11,214 tokens as coarse meshes, 11.43 times as much. Below: a new forest region is ready on arrival with boxes and takes 7.69 seconds more with meshes; a lift-and-carry setup takes 1.21 seconds against 4.53; a tray hand-over takes 1.03 against 6.56. All figures from the JiT-World paper.](img/cost.png)

## I built a tiny box world

Reading about boxes is one thing. I wanted to feel the shape of the system, so I wrote a small simulation, [box_world.py](box_world.py), with the same three jobs and no AI at all. A rule-based stand-in for the agent invents boxes (trees, benches, lamps, stalls, ducks) only in regions near the walker. An engine keeps their state. There is no painter; the boxes are all you see. The results file is [results.json](results.json), and the script runs anywhere Python does.

The world is a grid of 12 by 12 regions, 144 in total, if you built all of it. The walker takes a 25-step path out, around, and back home. Each step, the agent builds the walker's region and its eight neighbours, and nothing else.

![Animation of a top-down grid world. A yellow dot labelled you walks a looping path, and coloured box outlines appear in the regions around it as it moves. A counter shows how many of the 144 regions have been built, ending at 59. Regions far from the path stay dark and empty.](img/grow.gif){poster=img/grow-poster.png}

*Still frame: step 1 of the walk, 9 of 144 regions built, the rest dark. The animation walks the full loop and ends back home.*

After the whole walk, 59 of the 144 regions exist. That is 41 percent built, 472 boxes placed, and 85 regions that were never built at all, because the walker never went near them. Even building a generous ring of neighbours around every step, most of the world simply never had to be made. That is the economic heart of the idea: in an authored world, you pay for every corner up front. In a just-in-time world, you pay only for where someone actually goes.

![Map of the finished walk: 59 of 144 regions built, shown as lit squares full of small coloured box outlines along the walker's looping path. The other 85 regions are dark. Text notes this is a toy simulation, not JiT-World, and points to the downloadable script.](img/sim-map.png)

The second thing I checked is the one that makes it feel alive: does the world keep going when you look away? In my simulation a duck moves every tick (one tick is one step of the engine's clock), whether the camera is home or not, and a gate opened on the way out stays open. The duck starts at position 1.2 and, 25 ticks later when the walker returns, it is at 3.95, well across the pond in the animation below. Nothing about that is clever. It is just state, kept by the engine, ticking whether anyone watches or not. But that boring state-keeping is exactly what a pure video model does not have, and exactly what the agent-and-engine half of JiT-World provides.

![Animation of a pond at home. A duck swims right across the pond over 25 ticks. In the middle ticks the camera is elsewhere and the duck is shown as a faint outline with the words you cannot see this, but it keeps moving. When the camera returns, the duck is near the far side and a gate opened earlier is still open.](img/look-away.gif){poster=img/look-away-poster.png}

*Still frame: the final tick, camera home, duck near the far side of the pond, gate still open. The animation shows the duck moving through the ticks when the camera is away.*

One more toy measurement, clearly labelled as mine: I described the same 96 objects two ways in my simulation, as boxes and as coarse meshes (eight corners and twelve triangles each), and counted bytes. The box description was 4,977 bytes. The mesh description was 27,154 bytes, about 5.46 times as much. My ratio is smaller than the paper's 11.43, because my mesh format is terse and theirs is code the agent writes. The point is only that the gap shows up even in a toy: a box is a name, a position, and a size. A mesh is all of that plus every corner.

## Does the painted world follow the boxes?

That is the paper's main experiment: give the video model boxes that move, and check whether the painted objects move with them. The authors used 30 scenes, all starting from the same first frame per scene. They measured IoU, which is overlap: how closely a detector's box around the painted object matches the target box, as a score from 0 to 1, with objects the detector could not find scored zero. JiT-World scored 0.691, the highest of the six systems compared; the next best was EdenLive at 0.512. It also got the highest ratings for action completion (3.80 of 4) and visual quality (3.53 of 4), though those ratings came from another AI model, GPT Astra, judging anonymised frames, so they are only as trustworthy as that judge. On a standard video-quality score, JiT-World was within 1.61 points of the best of the other systems rather than ahead of it. The authors also show the look-away test working in the real system: a character steps onto a bench, the camera leaves and returns, and the character is on the bench.

Speed is the honest catch. In the authors' benchmark, generating one 17-frame block at 832 by 480 resolution took 1.26 seconds, spread across four GPUs. A GPU is the graphics chip that does this kind of maths fast; four of them is a serious machine, not a laptop. The release README rounds it to about 1.3 seconds and is clear that the closed-loop mode, where you steer while video generates, wants those four GPUs. So this is not yet a game you run at home. It is a research system showing the shape of one.

The authors say the limits plainly too: limited compute constrained their training, and most training clips depict scene exploration, so visual detail and fine interaction quality have room to improve. A box also cannot say how fingers grip a tray. Fine interactions inherit the crudeness of the boxes that specify them.

## What this changes, if it holds up

The division of labour is the contribution, more than any single score. Agents are getting better at planning and writing programs. Video models are getting better at painting. JiT-World puts a cheap, exact interface between them, so each side can improve without waiting for the other. The authors point at AI-native gaming, and that is the obvious home: worlds that grow around each player, remember what happened, and never needed a team to author every valley.

The same shape fits anywhere a world must stay consistent while it is being invented: training environments for robots, rehearsal spaces, interactive stories. Those are my extrapolations, not the paper's claims. What the paper itself shows is narrower and, to me, more convincing for it: boxes are fast enough to build ahead of a walker, a video model can learn to paint inside them from ordinary videos, and state kept by an engine survives looking away.

My toy version makes the same point from the other end. Fifty-nine regions built, 85 never touched, one duck that kept swimming. Strip away the painting and the idea is just bookkeeping: decide what exists, remember it exactly, and only make what someone is about to see. The painting is the hard part, and it is the part improving fastest.

## Sources

- [Just-in-Time Worlds: An Agentic World Model That Grows Where You Go](https://arxiv.org/abs/2612.22951v1), arXiv:2612.22951, submitted December 14, 2026. All paper figures (981 and 11,214 tokens, 11.43x, 7.69 s, 1.21/4.53 s, 1.03/6.56 s, IoU 0.691, ratings, 1.26 s per 17-frame block, roughly 100,000 training clips) are from this paper and are the authors' own measurements.
- [TencentARC/JiT-World on GitHub](https://github.com/TencentARC/JiT-World), the open release: Apache-2.0 code, DeepSeek for world construction, MiniMax-H3 based renderer, four-GPU closed-loop mode, and the limitations note.
- My simulation: [box_world.py](box_world.py) and [results.json](results.json), run for this post. 59 of 144 regions, 472 boxes, duck from 1.2 to 3.95, box description 4,977 bytes against 27,154 for meshes. A toy, with no AI model in it.

---
title: "A robot that learned by practising"
slug: a-robot-that-learned-by-practising
date: 2026-12-27
description: "OpenMOSS published ETA-RL-27B on December 26, a robot agent it says learned manipulation jobs in simulation with no human demonstrations. I recomputed every published count to see what the scoreboard does and does not show."
tags: [robotics, reinforcement-learning, simulation, open-weights]
cover: img/cover.png
coverAlt: "Title card reading: A robot that learned by practising. OpenMOSS says ETA-RL-27B learned robot jobs in simulation, with no human demonstrations. 79.27% of 2,190 simulated episodes succeeded, the team's own numbers, recomputed in the post. A flat illustration of a robot arm carrying a plate toward a stack of plates."
---

![Title card reading: A robot that learned by practising. OpenMOSS says ETA-RL-27B learned robot jobs in simulation, with no human demonstrations. 79.27% of 2,190 simulated episodes succeeded, the team's own numbers, recomputed in the post. A flat illustration of a robot arm carrying a plate toward a stack of plates.](img/cover.png)

Most robot skills are taught the way you would teach a person, except slower and at far greater expense. A human operator moves a robot arm through the job — pick up the plate, stack it, clear the table — while cameras record every second. Do that thousands of times, for every job you want, and the robot learns by copying. The recordings are the bottleneck: each new kitchen, warehouse shelf or hospital tray needs fresh demonstrations from people.

On December 26, the OpenMOSS team published [ETA-RL-27B](https://huggingface.co/OpenMOSS-Team/ETA-RL-27B), a robot agent it says skipped that step entirely. According to the team, the model learned manipulation jobs — picking, placing, stacking, inserting — by practising inside simulated rooms, with, in its words, "zero human demonstrations". The training framework, [OpenETA-RL](https://github.com/OpenMOSS/OpenETA-RL), was released a day earlier, on December 25, so the recipe and the trained model arrived together. The weights are downloadable under the Apache 2.0 licence.

That is the claim. This post reads the scoreboard the team published, recomputes every percentage from the raw counts, and separates what the numbers show from what they cannot show yet. I did not run the model: at 27 billion parameters — the internal numbers a model adjusts while learning — in its unquantized BF16 form — a 16-bit number format — it is far beyond a laptop, and the interesting question here is not whether I can run it. It is whether practising in a pretend world, scored by an automatic checker, can replace watching humans. That question matters to anyone who wants robots that can learn a new job without a film crew.

# How practice replaces demonstrations

The method has a long name — reinforcement learning with verifiable rewards — and a simple idea underneath. Reinforcement learning means learning by trial and error: try something, get a score, adjust, try again. The "verifiable" part is the key detail. For each job, a small program can check the result automatically: is the plate on the stack, is the block in the basket, did the peg go into the slot? No human judge, no opinion. Pass or fail, computed from the simulated world's own measurements.

So the loop runs like this. The model looks at the scene through simulated cameras, including depth cameras that also report how far away each surface is, plus readings of the robot's own joint positions. It plans and moves the arm, sometimes writing and running small programs to control the motion, because it sits inside the same kind of coding tools that software agents use. The checker scores the attempt. The training process then nudges the model toward the behaviour that scored well, and the loop repeats across, the team says, 186 different simulated training tasks.

![Animation of a flat robot arm carrying a plate toward a stack, with four steps highlighted in turn: look at the scene, try a move, a checker scores it, learn then repeat](img/practice-loop.gif){poster=img/practice-loop-poster.png}

:::describe
The animation shows a two-joint robot arm on a table carrying a red plate toward a stack of teal plates. Four labelled boxes underneath light up in turn: look at the scene, try a move, a checker scores it, and learn, then repeat. The arm swings back and the loop starts again, which is the point: thousands of scored attempts, none of them demonstrated by a person.
:::

*Still frame: step 2 of the practice loop, the arm carrying a plate toward the stack; step 3 is where an automatic checker asks "plate on stack?" and returns pass or fail. The animation cycles through looking, moving, scoring and learning.*

Two design choices are worth naming because they shape how much trust the results deserve. First, the checker is deterministic — the same final scene always gets the same score — so the model cannot learn to charm a judge; it can only learn to actually finish the job, at least as the simulation defines finishing. Second, the team says it audits the training setup continuously, checking that the checkers themselves have not drifted from the real goal. That matters because a model trained against an automatic score will find the easiest way to raise the score, which is not always the job you meant. The team also reports a behaviour it reports emerging from this training: when a motion stalls against an obstacle, the agent writes small diagnostic programs, checks its own geometry against the camera depth readings, and switches to a different motion controller. That is the team's account of its own system, and it is the kind of detail an independent replication would want to see.

# The scoreboard, recomputed

The headline test is called Full-Bench: 438 simulated tasks drawn from six established robot test suites, each task attempted five times, for 2,190 episodes in total. Not all of these were new to it: the standard suite is in-domain, and three suites mix practised and unpractised tasks, so this scoreboard measures practised and unpractised jobs together. An episode is one attempt at one job, from start to pass or fail. The model card publishes successes and attempts for each suite, which means anyone can check the arithmetic. I did, with a small script you can download below. Every percentage matches the counts, the six suites add up to exactly 1,736 successes in 2,190 episodes, and 1,736 divided by 2,190 is 79.27%.

![Bar chart of simulated success rates by test set: LIBERO-Std 86.9 percent, 565 of 650; LIBERO-Pro 81.3 percent, 650 of 800; LIBERO-Pro2 86.0 percent, 172 of 200; RoboSuite 74.5 percent, 41 of 55; RoboTwin 2.0 66.0 percent, 165 of 250; RoboCasa 60.9 percent, 143 of 235](img/scoreboard.gif){poster=img/scoreboard-poster.png}

:::describe
Six horizontal bars show how often the model succeeded in each simulated test suite, from 86.9% on LIBERO-Std down to 60.9% on RoboCasa, a kitchen suite. The counts under each bar run from 41 of 55 episodes for the smallest suite to 650 of 800 for the largest. The pattern to notice is the spread: tabletop jobs score in the eighties, two-armed and kitchen jobs in the sixties.
:::

*Still frame: the finished chart. The animation grows each bar to its success rate, with the raw counts under every bar.*

Reading the counts instead of the headline changes the picture in a useful way. The overall 79.27% hides a spread from 86.92% on the standard tabletop suite down to 60.85% on RoboCasa, the kitchen suite, and 66.00% on RoboTwin 2.0, where two arms must coordinate. Put plainly: about two attempts in ten still fail overall — 454 failures in 2,190 episodes, which my script puts at 2.07 failures per ten attempts — and in a kitchen it is closer to four in ten. The team reports that the model it started from, Qwen3.8-27B before this training, scored 11.2% on the same suite, so the practice loop is credited with a gain of about 68 percentage points. That starting figure is reported without counts, so I could not recompute it; treat it as the team's number, like everything else here.

Two further results in the model card say something about *why* the score is high. When the team hid the checkers' written criteria from the model during testing, the score barely moved: 79.73%, slightly higher than the headline. When it instead used the original, unedited task instructions from the test suites, the score fell to 68.24%. In plain words, the wording of the instructions matters a lot — the raw-prompt run also removed the criteria, so the two changes are tangled together — and seeing the marking scheme on its own matters hardly at all — which is reassuring, because it suggests the model is doing the jobs rather than gaming the checker. Both figures are reported without counts, so they stand as the team's account.

# Jobs it had not practised, and one real arm

A robot that only succeeds at jobs it practised is a party trick. The more interesting test is VLABench, a separate suite the team describes as entirely out of distribution — tasks unlike the training set, which the model had not practised. There it succeeded in 190 of 250 episodes, 76.00%, against 59 of 247, 23.89%, for the starting model. That is a gap of 52.11 percentage points, and because both counts are published, the gap is checkable arithmetic rather than a slogan.

Then there is the physical world, where simulation scores go to be humbled: real friction, real lighting, a plate that is slightly heavier than the simulated one. The team reports deploying the model, with no further training on real robots, onto a Franka Research 3 arm — a standard research robot arm — for three jobs: clearing a table, stacking plates, and inserting into a slot, ten trials each. It reports 100% on the first two and 60% on slot insertion — 86.7% overall against 13.3% for the starting model, which works out to 26 successes in 30 trials against 4 in 30; those counts are derived from the published percentages, since the team published percentages for this test.

![Two pairs of bars with uncertainty whiskers. On unseen VLABench tasks, the starting model succeeded 23.9 percent, 59 of 247, and the trained model 76.0 percent, 190 of 250. On a real Franka arm, the starting model succeeded 13.3 percent, 4 of 30 trials, and the trained model 86.7 percent, 26 of 30. The real-arm whiskers are much wider because 30 trials is a small count.](img/unseen-and-real.png)

:::describe
The chart compares the starting model with the trained model in two places: unseen simulated tasks, where the count is about 250 episodes each, and a real robot arm, where the count is only 30 trials each. Dark whiskers on every bar show a 95% Wilson interval computed from the counts. The real-arm bars look just as decisive as the simulated ones, but their whiskers are far wider, which is the honest visual summary of 30 trials.
:::

The whiskers in that chart are my addition, and they are the most important part of it. A percentage from 30 trials is a shaky thing: 26 of 30 is 86.7%, but the 95% Wilson interval — a standard way of saying "the true rate plausibly sits in here, given this many trials" — runs from 70.3% to 94.7%. The starting model's 4 of 30 could plausibly be anything from 5.3% to 29.7%. The gap between the two is far larger than the uncertainty, so the direction of the result is not in doubt. The exact size of it is. Ten trials per job is a demonstration, not a measurement, and the team is plain about the limits: the model card states that the simulation results "do not guarantee equivalent performance on physical robots", that long, contact-heavy and tight-tolerance jobs remain challenging, and that anyone using it should validate in simulation first and keep a human supervising a real robot. Slot insertion, the tightest-tolerance job of the three, is exactly where it scored lowest.

# What would make this ordinary

Step back from the percentages and the shape of the thing is what matters. Robot learning has been held back by the cost of demonstrations: skilled humans, expensive arms, one job at a time. A recipe that replaces demonstrations with simulated practice and automatic checking changes the economics, if it holds up — new jobs become a matter of building a simulated room and writing a checker, both of which are software. The release is unusually complete for checking that claim: the weights are public, the training and evaluation framework is public, the test counts are published in enough detail to recompute, and the limits are stated by the team itself rather than discovered by critics.

What is missing is the second witness. Every number in this post is OpenMOSS's own, measured in its own evaluation setup, and no independent reproduction was published with the release. That does not make the numbers wrong — the arithmetic checks out, and the internal pattern, kitchen harder than tabletop, tight slots hardest of all, is the pattern you would expect from a real system. It does mean the size of the gain, and how much of it survives contact with other people's robots, kitchens and lighting, is still an open question that only other teams running the same tests can settle.

The download below is the script I used: it takes the published counts, recomputes every percentage, checks that the suites sum to the headline total, and computes the uncertainty intervals in the chart. If you want to check my arithmetic the way I checked theirs, that is the whole of it — which is rather the point of publishing counts in the first place.

[scoreboard_numbers.py](scoreboard_numbers.py) · [scoreboard-results.json](scoreboard-results.json)

# Sources

- [ETA-RL-27B model card, OpenMOSS-Team on Hugging Face](https://huggingface.co/OpenMOSS-Team/ETA-RL-27B) — Full-Bench and VLABench counts, ablation figures, limitations, licence.
- [OpenETA-RL repository, OpenMOSS on GitHub](https://github.com/OpenMOSS/OpenETA-RL) — training method, 186 training tasks, real-robot Franka results, release date December 25, 2026.
- [OpenETA repository, OpenMOSS on GitHub](https://github.com/OpenMOSS/OpenETA) — project context and the December 25 OpenETA-RL announcement.

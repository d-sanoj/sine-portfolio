---
title: "A robot that learns by rewriting its notebook: I built a tiny version of SIMON's loop"
slug: robot-learns-by-rewriting-its-notebook
date: 2026-12-22
description: "SIMON teaches a humanoid robot by writing motion as code and keeping lessons as text, and I built a tiny doorway robot with the same loop to measure what the notebook is worth."
tags: [robots, humanoid, agents, experiment-diary]
cover: img/cover.png
coverAlt: "Title card reading: A robot that learns by rewriting its notebook. SIMON writes motion as code and keeps the lessons as text. I built a tiny doorway version to feel the loop. A notebook lists two notes, turn side-on and aim 4 cm left, and a reminder to keep both, with an arrow to a narrow robot passing through a doorway."
---

![Title card reading: A robot that learns by rewriting its notebook. SIMON writes motion as code and keeps the lessons as text. I built a tiny doorway version to feel the loop. A notebook lists two notes, turn side-on and aim 4 cm left, and a reminder to keep both, with an arrow to a narrow robot passing through a doorway.](img/cover.png)

Most robot learning works like training a dog by rewiring its brain. You collect thousands of demonstrations — a human remote-controlling the robot, or wearing a motion-capture suit — and you adjust the model's weights, the billions of learned numbers inside it, until the movement comes out right. The knowledge ends up spread across those numbers. Nobody can open it up and read why the robot turns sideways at a narrow door.

A paper posted yesterday, December 21, tries the opposite arrangement. It is called [Do as SIMON Says](https://arxiv.org/abs/2612.35514), by Runpei Dong, Xialin He, Saurabh Gupta and C. Karen Liu, and the robot is a Unitree G1 humanoid robot. In SIMON, an AI coding agent writes the movement as an ordinary Python program, tries it, reads exactly how it failed, and writes the lesson into files of text and code. The model's weights never change. The learning lives in a notebook a person can read.

That claim is easy to nod at and hard to feel, so I built the smallest version of the loop I could: a toy robot, seen from above, that has to get through 240 doorways. This is a diary of that build, what the notebook turned out to be worth in my toy, and where the real paper's numbers are stronger and weaker than they first look. The script is attached, [notebook_robot.py](notebook_robot.py) with [results.json](results.json). It contains no neural network at all, which is rather the point.

# First, what SIMON actually does

A motion program in SIMON is not a video of a movement. It is code that computes the movement from the scene: where the box is, how wide the gap is, how deep to squat. The program outputs a reference — a target position for the robot's pelvis and angles for its joints — 50 times a second. The [project page](https://simon-agentic-humanoid.github.io/) puts that at 29 body joints and 14 hand joints, which gives you a sense of the size of the thing being written by an agent rather than recorded from a human.

Then the program is tried. A second, frozen piece of software called HERO-S acts as the body: it takes the reference and actually executes it, in a physics simulation or on the real G1, constantly correcting for where the robot really is versus where the reference says it should be. What comes back is not just pass or fail. It is a diagnosis: how far the hands and body were from their targets, what hit what and how hard, and when it fell.

Then the agent writes down what it learned. The project page shows the flavour of these notes. One skill reads, in effect: narrow passage under about 0.56 metres, sidestep through it. One lesson records that the robot falls on one side and needs a small sideways correction. There is a worked example I keep coming back to: walking face-forward through a half-open door, the G1's 0.48-metre shoulders hit the door leaf, a 651-newton impact — roughly the weight of a 66-kilogram mass — and the robot fell at 2.1 seconds. The queued fix was not "train more". It was a sentence: rotate the pelvis 90 degrees, go through side-on, and write a tool that keeps the body centred in the gap.

![Four boxes in a row labelled write a motion program, try it in physics or on the robot, read why it failed, and note it in the notebook, with an arrow looping back underneath.](img/loop.png)

:::describe
Four panels left to right: "1 Write — a motion program", "2 Try it — in physics, or on the robot", "3 Read why — it failed: how far, what hit", "4 Note it — lesson and skill in the notebook". Underneath, a curved arrow loops back with the caption: then the next scene starts from the notebook, not from zero.
:::

# My doorway robot

My toy keeps exactly three parts of that design and throws away everything else. The motion program is two numbers: whether to go through face-forward (0.48 metres wide, the G1's shoulder width) or side-on (0.30 metres), and how far left or right to aim. The physics check is a doorway of a random width between 0.38 and 0.72 metres, and a rule: you pass if you do not hit the frame and you finish within 3 centimetres of the centre line. And the body has a flaw the program does not know about: it always drifts 4 centimetres to the right, plus a small random wobble on every attempt. That drift is my stand-in for a real robot body that trails behind its reference — the thing HERO-S exists to correct.

The notebook holds two lessons, written only when a failure earns them. Hit the frame while face-forward, and it writes: turn side-on for any gap up to 10 centimetres wider than this one. And after every failed attempt, the diagnosis says how far off-centre it finished, so it adds that amount to a running correction: aim that far the other way. That correction includes the attempt's random wobble, so it is an estimate, not an exact measurement. Nothing else in the system learns. There are no weights to update.

![Animation of a robot approaching a doorway face-forward and hitting the frame, a notebook filling with two lessons, then the robot passing through side-on.](img/doorway.gif){poster=img/doorway-poster.png}

*Still frame: attempt two, the robot side-on and centred in a 0.43-metre gap, on its way through.*

One doorway shows the whole idea. Face-forward at a 0.43-metre gap, drifting right, my robot clips the frame — the same failure as the G1 at the half-open door, minus the falling over. The notebook gains its two notes. The next attempt goes through side-on, aimed about 4 centimetres left to cancel a drift it has never been told about, only measured. That second attempt is not smarter in any deep sense. It is just carrying a sentence from the first one.

# What the notebook was worth

I ran the same 240 doorways three ways. In the first, the notebook is wiped before every scene, so the robot relearns the same two lessons 240 times. In the second, the notebook carries across scenes. In the third, the notebook carries, but the body's drift is redrawn at random for every scene — a body that wanders, so yesterday's correction is stale. That third version exists because of a number in the paper I will come back to.

![Bar chart of first-try success over 240 doorways: notebook wiped 15.0 percent with 489 attempts, notebook kept 81.7 percent with 304 attempts, notebook kept but body drifts 42.9 percent with 411 attempts.](img/results.png)

:::describe
Three horizontal bars. Notebook wiped every scene: 15.0 percent first-try success, 489 attempts in total. Notebook kept across scenes: 81.7 percent, 304 attempts. Notebook kept but the body drifts: 42.9 percent, 411 attempts.
:::

With the notebook wiped, my robot passed 15.0% of doorways on the first try and needed 489 attempts in total — just over two per doorway, because almost every scene cost one failure to relearn the drift. With the notebook kept, first-try success rose to 81.7% and the total fell to 304 attempts. The remaining failures are mostly the random wobble: once the two lessons are known, there is nothing left to write down, and the robot is at the mercy of noise it cannot note its way out of.

The drifting-body version landed in between, at 42.9% first-try and 411 attempts. The notebook still helped — the side-on lesson is about doorways, and doorways do not change — but the drift correction, the lesson about its own body, kept expiring. A notebook is only as good as the stability of the thing it describes.

![Animation of three lines showing running first-try success over 240 scenes: notebook kept settling near 82 percent, body drifts near 43 percent, notebook wiped near 15 percent.](img/notebook.gif){poster=img/notebook-poster.png}

*Still frame: the final running rates after 240 scenes — notebook kept about 82%, body drifts about 43%, notebook wiped about 15%.*

Watching the lines settle is the part that stayed with me. The kept-notebook line does almost all of its learning in the first few scenes, because my toy only has two lessons in it. After that it is flat. Real skill libraries are not like that — there is always another doorway shape — but the shape of the curve is the argument: the expensive failures happen early, once, and then get carried.

# The paper's numbers, read slowly

Against that toy, the paper's headline is this: starting from language instructions, with no motion examples and no walking policy, SIMON solved 98.4% of 1,856 simulated scenes in one session, and 100% across eight sessions. Those are the authors' own scenes and the authors' own scoring, in a preprint that has not been peer-reviewed yet, so read them as a lab result, not a settled fact.

Two comparisons inside the paper matter more to me than the headline. The first is the notebook comparison, and it rhymes with my toy: carrying the written context across scenes lifted first-attempt success on manipulation tasks from 34.7% to 77.3%, against 20.7% for sessions kept isolated from each other. My toy's gap, 15.0% to 81.7%, is wider because my robot has only two simple lessons to learn. Theirs is the honest version of the same effect, across manipulation tasks where no single note fixes everything.

The second comparison is the body. When the authors swapped HERO-S for a more ordinary tracker — one that follows the reference relative to the robot's own pelvis instead of correcting against the world — success on the same 1,856 scenes fell from 98.4% to 56.6%. A coding agent given a learned walking policy reached 76.5%. That is my drifting-body condition at full scale: the notebook and the programs are only worth what the executing body can faithfully carry out. Writing better sentences does not help a body that cannot hold the line the sentence describes.

Beyond simulation, the authors compiled the learned skills into a generator — a plain program that produces practice episodes without the agent — which made about 600,000 of them, and trained a separate planner, a model that picks the next movement, on those episodes — that planner is a trained model, so "no retraining" describes the SIMON loop itself, not every downstream use — and report 53 of 60 trials succeeding on the real G1. Separately, running the loop directly on the hardware, learning at test time from the robot's own camera with no simulation, they report 60.0% success across six two-stage tasks at ten trials each, and 54.0% on five unseen tasks. On a public benchmark of 40 tasks, the figure is 48.3%. Those are the numbers to hold next to 98.4%: in the authors' own simulated scenes the loop nearly always gets there eventually; on the real robot and on unseen tasks, it is closer to a coin flip.

# Why I think this matters, and the catch

The reason to care is not the percentage. It is where the knowledge sits. A lesson written as text and code can be read before it is trusted, edited when it is wrong, deleted when the robot changes, and carried to a different robot in a file. A lesson baked into weights can do none of those things easily. If you have ever debugged an agent by reading its notes and fixing the wrong sentence, you already know the feeling this paper is industrialising for bodies.

The catch is the same one my toy exposed, twice. First, the notebook only helps when the world and the body hold still enough for yesterday's lesson to stay true — the drifting condition, and the tracker swap, are both that failure. Second, somebody still has to build the faithful body and the honest diagnosis. SIMON's agent is only as good as HERO-S's ability to execute a reference and report, precisely, how reality differed from it. Pass-or-fail feedback would starve the loop; the paper's diagnoses carry distances, forces and timestamps, and that richness is load-bearing.

If you want to try the shape of it yourself, the attached script is the whole toy: change the drift, widen the wobble, or wipe the notebook every ten scenes instead of every scene, and watch which lesson expires first. Then read the paper's doorway example again. Somewhere between my 240 cardboard doorways and a humanoid shelving snacks at 9 trials out of 10, the notebook stops being a metaphor.

# Sources

- Dong, He, Gupta and Liu, [Do as SIMON Says: Agentic Self-Improving Motion Synthesis for Humanoid Robots](https://arxiv.org/abs/2612.35514), arXiv, submitted December 21, 2026. The 98.4%, 76.5%, 56.6%, 34.7% to 77.3%, 48.3%, 60.0% and 54.0% figures, the 1,856 scenes and the 53 of 60 real trials are from this abstract.
- [SIMON project page](https://simon-agentic-humanoid.github.io/) — the loop diagram in words, the 0.48-metre shoulders and 651-newton doorway example, the sidestep skill, the tracker comparison and the snack-restocking result.
- My toy: [notebook_robot.py](notebook_robot.py) and [results.json](results.json), 240 seeded doorways, seed 51. Every toy percentage and attempt count above comes from that run.

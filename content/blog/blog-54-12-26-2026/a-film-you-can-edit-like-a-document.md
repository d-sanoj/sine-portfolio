---
title: "A film you can edit like a document"
slug: a-film-you-can-edit-like-a-document
date: 2026-12-26
description: "NVIDIA open-sourced nano-code2video, where AI agents build a film scene as editable code and render it, instead of generating pixels. I built my own code-drawn scene and re-rendered it at dusk by changing seven settings."
tags: [agents, video, code2video, nvidia, build-story]
cover: img/cover.png
coverAlt: "Title card reading: A film you can edit like a document. NVIDIA's agents build the scene as code, then render it. Below, a flat illustration of a sailboat with a red sail on a dark blue sea at dusk, green hills and an orange sun behind it. Caption: my own code-drawn scene, re-rendered at dusk by changing seven settings."
---

A rally car comes through the rain in one continuous 40-second shot. The interesting part is not the rain. It is that the car, the road and the cameras exist as a built scene, so a person who wants the shot two seconds longer, or the camera lower, can change the scene and render it again instead of asking a video model for a fresh roll of the dice.

That film, *Rally in the Rain*, is one of the showcase productions in [nano-code2video](https://github.com/NVlabs/nanolize/tree/main/nano-code2video), which NVIDIA's research lab open-sourced on December 24, 2026 inside its `nanolize` repository under the Apache-2.0 licence. There are two pieces. A **skill** — a folder of instructions an agent reads before starting — guides a single coding agent — an AI program that writes and runs code — to build a 3D scene, animate cameras and sync sound. A **harness** coordinates many agents on a cluster of computers to build, compare and render scenes in [Blender](https://www.blender.org/), the free 3D program film and game artists use. The harness is labelled a v0.1.0 research preview, and its own limitations page is unusually plain about what that means, which I will get to.

To feel the difference rather than just describe it, I built a small scene of my own the same way: a sailboat crossing a bay, drawn entirely by a Python program, with the time of day, the sail colour and the camera distance sitting in a settings block at the top of the file. Then I changed seven settings and rendered the same shot again at dusk. The boat follows the identical path. Only the look changed. That one property — the shot survives the edit — is the whole idea, and it is what a pixel-generating video model cannot promise.

![Animation of a flat illustrated sailboat with a white sail crossing a blue sea at dawn, green hills and a yellow sun behind it, white wave lines moving under the boat](img/dawn.gif){poster=img/dawn-poster.png}

*Still frame: the dawn version of my code-drawn scene, white sail, camera at zoom 1.0. The animation shows the boat sailing left to right across the bay.*

# Two ways to make a moving picture with AI

A video model works like a very good guesser. You describe a scene, and it predicts what each frame should look like, pixel by pixel. The result can be beautiful, but there is no car in it — only the appearance of a car. Ask for the same shot with a red car and you get a new guess: similar, but the road, the light and the timing all shift a little, because nothing underneath stayed fixed.

Code2video takes the older road, the one animation studios have used for decades, and hands the labour to agents. The scene is built as real objects with positions, materials and lights. A **renderer** — software that turns a 3D scene into pictures, the way a camera turns a real set into photographs — then produces every frame from that scene. Change the car's colour in the scene and every frame updates consistently, because the frames were never the product. The scene is the product; the film is one rendering of it.

The trade is just as clear. A video model needs one prompt and a few minutes. Building a scene needs the scene to actually be built, object by object, and NVIDIA's own numbers show what that costs when agents do the building.

# The crew

The harness is organised like a film crew, and the stage names in its [README](https://github.com/NVlabs/nanolize/tree/main/nano-code2video/harness) read like a call sheet. One lead session writes the story, fixes the cameras and writes a contract for each shot. Builder agents each take one package of work — a set, a vehicle, a stretch of road — while lighting and camera proposals run beside them. An integrator makes the packages load together, and a blind vote picks the lighting. Then each shot gets several candidates, another blind vote picks one, a fix session repairs what the review found, every frame is rendered, a quality check reads the rendered frames, and finally the sound is joined and the film is cut.

![Six boxes in a row labelled 1 Lead, story cameras shot contracts; 2 Build, one agent per package; 3 Look, lighting proposals blind vote; 4 Shots, candidates per shot blind vote; 5 Fix, repair what review found; 6 Render, every frame then sound](img/crew.png)

:::describe
The harness stages from its README. A lead session writes the story and shot contracts. Builder agents work in parallel on packages. Lighting and shot candidates are chosen by blind votes. A fix stage repairs review findings, then all frames render, a quality check reads them, and sound is joined before the final cut.
:::

Two details in that design are worth noticing. The votes are blind, so a candidate wins on the picture, not on which agent argued for it. And the lead session is a single point of failure the team names itself: it fixes the camera and the layout in about eight minutes, and no later stage can change them, so two runs of the same brief can plan two different workshops and drift apart from there.

# What the showcase films cost

The repository's front page carries a table most launches would bury: for each finished film, its length, how many agent sessions it took, how many tokens those sessions used — a token is roughly a word-piece, the unit AI models read and write in — what the model fees came to, and how many GPU hours were allocated. A GPU is the chip that does the heavy maths for both AI models and rendering. The team notes the model cost uses historical rates and excludes GPU charges, and that GPU hours count allocated capacity, including time between renders.

I divided each film's model cost by its length to get the price of one finished second:

![Bar chart of model cost per finished second for seven films: Rally in the Rain 113 dollars for 40 seconds, Apollo 11 63 dollars for 232 seconds, Space Elevator 43 dollars for 28 seconds, Relay Station 25 dollars for 15 seconds, The Watchmaker 24 dollars for 15 seconds, Nano Interstellar 23 dollars for 30 seconds, The Last Bowl 23 dollars for 30 seconds](img/cost-per-second.png)

:::describe
Model fees per finished second, computed from the production table in NVlabs/nanolize. Rally in the Rain is the most expensive at about $113 a second; the two 30-second films are the cheapest at about $23 a second. GPU time is not included in these figures.
:::

*Rally in the Rain* sits alone at the top: 40 seconds, 515 agent sessions, about 6.28 billion tokens, $4,518.60 in model fees and 731.30 allocated GPU hours. The *Apollo 11* film is the longest at 232 seconds and the biggest production — 14,271 sessions and $14,660.39 — but spread over its length it comes to about $63 a second. Four of the smaller films cluster near $23–25 a second; *Space Elevator* sits between them and *Apollo 11* at about $43. These are individual productions, not a price list, and the records also show human hands in the showcase work (front-page production totals; the run logs count sessions differently): the rally set was corrected outside the scheduler and a second cut was produced by hand, and the Apollo film's first cut of 208.4 seconds became a 232.4-second master after additional renders and editing. The team publishes those interventions rather than hiding them, which is exactly what makes the table usable. The showcase films also used external assets that are not in the repository, so they cannot be reproduced from the repository alone.

For scale at the small end, the harness's own starter example is a glass marble rolling across a desk and stopping against a book, one four-second shot at 960×540. Even that asks for one cluster node with four GPUs and paid model sessions, estimated at 80–105 minutes. A CPU smoke test with stand-in agents checks the pipeline first — about 11 minutes in a previous run — so you can find installation problems before spending model credits.

# My scene, edited

My version is deliberately at the other end of the scale: one Python file, no cluster, no model fees, a flat illustrated bay instead of a 3D set. But it keeps the property that matters. The boat's path is a function — a small piece of code that says where the boat is at each moment — and the look lives in a settings block:

```python
DAWN = dict(sky_top=(135, 190, 225), sky_low=(250, 225, 175), sun=(255, 205, 80),
            sun_y=120, sea=(45, 110, 150), sail=(245, 245, 240), zoom=1.0)
DUSK = dict(sky_top=(45, 45, 95), sky_low=(235, 120, 85), sun=(255, 140, 70),
            sun_y=285, sea=(35, 55, 95), sail=(220, 60, 55), zoom=1.35)
```

Rendering the dawn version took about 2.9 seconds for 48 frames. Then I swapped in the dusk settings — darker sky, lower and deeper-orange sun, darker sea, red sail, camera 35% closer — and rendered again in about 2.9 seconds. Comparing the same middle frame of both versions, 89.7% of the pixels changed colour, yet the boat is at the same point on the same path, the hills have not moved, and the wave pattern is the same drawing. Everything that changed is something I named. Nothing else drifted.

![Animation of the same sailboat scene at dusk: dark blue and orange sky, low orange sun, red sail, the boat larger in frame, sailing the same path across a darker sea](img/dusk.gif){poster=img/dusk-poster.png}

*Still frame: the dusk version, red sail, camera at zoom 1.35. The animation shows the boat sailing the same path as the dawn version, under a darker sky.*

![Two frames side by side of the same moment: left, dawn with white sail and zoom 1.0; right, dusk with red sail and zoom 1.35, the boat larger and the sky dark orange](img/before-after.png)

That is a small, flat illustration, not a Blender set, and I am not claiming it does what the harness does. What it demonstrates is the working property both share: when the scene is code, an edit is a diff — a short list of changed lines — and the re-render is deterministic, meaning the same code produces the same frames every time. A director's note like "same shot, but dusk, and get closer" becomes seven settings. In a pixel model, that note is a new prompt and a new gamble.

The full script is [editable_scene.py](editable_scene.py), and the numbers from my run are in [scene-results.json](scene-results.json). Change the sail colour, the sun height or the zoom and run it; the shot holds.

# What the team says does not work yet

The [limitations page](https://github.com/NVlabs/nanolize/blob/main/nano-code2video/harness/docs/LIMITATIONS.md) is the document I would read first. In its own words, the harness "is not a product: there is no installer, no support for another scheduler, and no promise that a film looks filmed." Of 126 frames from six earlier films, reviewers took none for a photograph at first sight. Run-to-run variance is larger than the effect of any switch the team measured: two runs of one brief with identical settings were preferred 85:15, 5:95 and 78:22 against each other in blind votes, so a single run proves little about picture quality. Of the 17 measured development runs, made on earlier builds of the harness, 15 went from brief to film with no human action, one failed and one needed an operator — all on one cluster with NVIDIA H100 GPUs, the only setup tested.

The practical gates are equally plain. The harness needs a Linux cluster running Slurm, the scheduler research clusters use to share machines; Blender 4.5 LTS; NVIDIA GPUs, with rendering on CUDA only — NVIDIA's system for running maths on its chips; and paid logins to two commercial model tools, Codex CLI and Claude Code. No open-weight model — one whose inner numbers anyone can download — has been tried. The harness caps how many sessions run at once but keeps no dollar budget, so the docs tell you to set spending limits on your model accounts before starting. The skill, by contrast, is a folder you copy into your agent's skills directory, and it covers five rendering stacks, from Blender to browser JavaScript to plain Python drawing, plus procedural audio — the same code-first approach at single-agent scale, which is the end of this release most readers can actually try this week.

# Why this direction matters

Video generation is splitting into two crafts. One predicts pictures; the other builds scenes. The first is faster to a pretty clip. The second produces an artefact a team can keep: version it, diff it, fix one shot without touching the others, re-render at a new size, hand it to the next person. Studios already work the second way with human artists; what is new here is agents doing the building, with a crew structure, blind votes and a published bill.

The bill is stated plainly. At roughly $23 to $113 of model fees per finished second, plus GPU time, this is research economics, not a consumer tool, and the picture is not yet photographic by the team's own measure. What the release establishes is narrower and still significant: a brief can become an editable scene and a rendered film through an open, inspectable pipeline, with the costs and the failures written down where anyone can check them. If the cost curve falls the way model costs usually fall, the editable film carries the property an editor needs when the note is "same shot, but dusk."

# Sources

- [NVlabs/nanolize repository](https://github.com/NVlabs/nanolize) — film table with lengths, agent sessions, tokens, model cost and GPU hours; skill and harness descriptions. Checked December 26, 2026.
- [nano-code2video harness README](https://github.com/NVlabs/nanolize/tree/main/nano-code2video/harness) — stages, marble example, smoke test, showcase production notes.
- [Harness limitations](https://github.com/NVlabs/nanolize/blob/main/nano-code2video/harness/docs/LIMITATIONS.md) — research-preview status, photographic-quality measure, run variance, cluster and model requirements.
- [Harness results](https://github.com/NVlabs/nanolize/blob/main/nano-code2video/harness/docs/RESULTS.md) — the 17 development runs and per-production records.
- My own scene: [editable_scene.py](editable_scene.py) and [scene-results.json](scene-results.json), rendered December 26, 2026.

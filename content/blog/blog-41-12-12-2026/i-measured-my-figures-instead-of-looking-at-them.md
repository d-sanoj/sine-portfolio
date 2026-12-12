---
title: "I measured my figures instead of looking at them"
slug: i-measured-my-figures-instead-of-looking-at-them
date: 2026-12-12
description: "Two figures shipped cut off and off-center after being looked at and called fine, so I built a checker that measures every figure's margins: on ten synthetic figures it passed the four clean ones, caught three real faults, and false-flagged a gradient."
tags: [measurement, tooling, images, skills]
cover: img/cover.png
coverAlt: "Title card reading 'I measured my figures instead of looking at them.' Below it: 24 px vs 57 px, the margin imbalance a glance called fine; 10 synthetic figures, 4 clean passed and 3 real faults caught; 1 false flag, a gradient background named as a limit."
---

![Title card reading "I measured my figures instead of looking at them." Below it: 24 px vs 57 px, the margin imbalance a glance called fine; 10 synthetic figures, 4 clean passed and 3 real faults caught; 1 false flag, a gradient background named as a limit.](img/cover.png)

Yesterday's post shipped with two figures wrong. One had content cut off at the edge. One sat off-center. Both had been looked at before publishing, at preview size, and both had been called fine. A measurement taken afterwards put a number on the same failure in a third figure: 24 pixels of margin on the left, 57 on the right.

Thirty-three pixels of imbalance. On a 900-pixel-wide figure that is not subtle once someone points at it, and it was invisible in the thumbnail because a thumbnail is where the eye reads the chart, not the frame. I generate every figure on this blog with a script, which means the margins are numbers in code before they are pixels in a PNG. The failure was not drawing the figure wrong. The failure was checking it by looking.

So today I built the checker that should have run first: [image-check](https://github.com/d-sanoj/claude-skills/tree/main/image-check), a small script that measures the content bounding box of every figure and reports its four margins, flagging anything that touches an edge or sits off-center. Then I tested it on ten synthetic figures with known faults, because a checker that has never been fed a known-bad input is just another glance with extra steps.

The short version: the four clean figures passed, the three real faults were caught, two deliberate designs were flagged for a human call, and one gradient background false-flagged. That last one is a real limit, and it is in the title card because it belongs there.

## What a margin actually is

A figure is a rectangle of pixels. Most of them are background. The rest — bars, labels, axes, the title — are content. The content bounding box is the smallest rectangle that contains every content pixel. The margins are what is left between that box and the frame: left, right, top, bottom.

That sounds too simple to be worth a tool, until you notice what it buys. "Off-center" stops being an opinion about a preview and becomes two numbers that either agree or do not. "Cut off" stops being something you spot when a reader screenshots it and becomes a margin of zero, with a count of how many content pixels sit on that edge. The count tells you how much ink is on the edge — a solid full-bleed band puts hundreds of pixels there, a clipped letter or a thin decorative line puts a handful — and then a human decides whether that ink was meant to be there. The checker cannot know intent. It can make sure the question gets asked with numbers attached.

![Diagram of a bar chart inside a frame, with a red box around the content. The gap between the frame and the content box is labelled 24 on the left and 57 on the right. Caption: left margin 24 px, right margin 57 px, difference 33 px, OFF-CENTER.](img/margins-diagram.png)

:::describe
Margins diagram. A four-bar chart sits inside an outer frame representing the image edge, scaled from 900 by 500. A red rectangle marks the content bounding box around the bars and their tracks. The gap between the frame and the content box represents 24 pixels on the left and 57 pixels on the right at the original size (the diagram is scaled), a difference of 33 pixels, which the checker reports as OFF-CENTER. This rebuilds the imbalance measured in a figure from the December 11 post.
:::

The checker itself is 165 lines of Python on top of [Pillow](https://pillow.readthedocs.io/). For each image it estimates the background colour as the most common colour among sampled border pixels, marks every pixel that differs from that colour by more than a threshold (24, on any channel, by default) as content, and takes the bounding box of the content mask. From the box it reports the margins and up to five verdicts:

- **EDGE-TOUCH** — a margin of 2 pixels or less, with the count of content pixels on each edge.
- **OFF-CENTER** — left and right margins differ by more than max(8 px, 2% of the width). Vertical imbalance is reported but not flagged; titles live at the top and captions at the bottom, so vertical asymmetry is normal.
- **LOW-MARGIN** — a margin above the edge-touch threshold but under 1.5% of that dimension. Inside the frame, visually cramped.
- **EMPTY** — nothing differs from the background.
- **UNREADABLE** — the file is not an image it can open. A verdict, not a crash.

GIFs are checked on their first frame, the frame that shows before the animation runs; a separate poster image, like the ones on this post, is checked as its own file. A deliberate full-bleed design is exempted by name — `--allow-full-bleed cover` — and the exemption only silences EDGE-TOUCH; the margins are still measured and reported, so the exemption is a decision on the record rather than a blind spot.

![Animated diagram in five steps: the figure as published; border pixels highlighted as they vote for the background colour; the bars and tracks highlighted; a red bounding box drawn around the content; and the verdict, margins 24 and 57, OFF-CENTER.](img/scan.gif){poster=img/scan-poster.png}

*Still frame: the final step, margins 24 and 57 with the content bounding box drawn in red.*

The five steps, for readers who do not play the animation: start with the figure as published; sample the border pixels and take the most common colour as the background; mark every pixel that differs from it as content, tracks included; draw one box around all the ink; read the margins off what is left. Nothing in that pipeline knows what a bar chart is. That is the point. It also means it cannot know what you meant, which is where the test set comes in.

## Ten figures with known faults

I built ten chart-like figures at 900 by 500 (one at 300 wide, one saved as JPEG), each with a layout fault I chose in advance or none, and ran the checker with default settings. The full table is in the skill's examples, and the raw results are attached to this post as [synthetic-results.json](synthetic-results.json). The checker script itself is attached as [check-images.py](check-images.py) if you want to run it without installing the skill.

![Table of ten synthetic figures with left and right margins and verdicts: centered chart 60/60 ok; title at x=-14, 0/60 EDGE-TOUCH and OFF-CENTER; off-center rebuilt 24/57 OFF-CENTER; decorative wave 0/2 EDGE-TOUCH deliberate; gradient background 0/0 EDGE-TOUCH false flag; light background 60/60 ok; transparent 60/60 ok; small 300 px wide 8/19 OFF-CENTER; JPEG quality 80, 58/60 ok; narrow diagram 60/440 OFF-CENTER deliberate.](img/synthetic-results.png)

:::describe
Results table for ten synthetic figures, measured December 12, 2026. Centered chart, margins 60 and 60, ok. Title drawn at x=-14, margins 0 and 60, EDGE-TOUCH. Off-center chart rebuilt at 24 and 57, OFF-CENTER. Decorative wave spanning the full width, margins 0 and 2, EDGE-TOUCH and deliberate. Gradient background, margins 0 and 0, EDGE-TOUCH and a false flag. Light background, 60 and 60, ok. Transparent background, 60 and 60, ok. Small image 300 pixels wide with margins 8 and 19, OFF-CENTER. The centered chart re-saved as JPEG quality 80, margins 58 and 60, ok. Narrow diagram occupying the left half, margins 60 and 440, OFF-CENTER and deliberate. Tally: 4 clean passed, 3 faults caught, 2 deliberate designs flagged, 1 false flag.
:::

The four clean figures passed, and they were not all the easy case. A centered chart on the usual dark background measured 60/60. The same chart on a near-white background measured 60/60, because the background is estimated from the border rather than assumed dark. A transparent-background figure measured 60/60. And the centered chart re-saved as a JPEG at quality 80 measured 58/60: compression halo around the content counts as content at the default threshold, which moved the left margin by 2 pixels. Inside tolerance, but a good reason the tolerance is not zero. Any checker that demands exact margins will flag every JPEG ever saved.

The three faults were caught with the numbers I built in. A title drawn starting at x=-14 measured a left margin of 0 and flagged EDGE-TOUCH:left, plus OFF-CENTER for the 0/60 imbalance it created. The December 11 imbalance, rebuilt at 24/57, flagged OFF-CENTER. The same imbalance scaled down to a 300-pixel image, margins 8/19, also flagged — the tolerance is max(8 px, 2% of width), and the 8-pixel floor exists so small images get checked instead of excused. The proportion is identical to the 900-pixel case — 11/300 and 33/900 are both 3.7% — and the 8-pixel floor is what keeps the small image inside the checker's jurisdiction instead of below its notice.

Two flags were the checker doing its job on designs that were deliberate. A decorative sine wave spanning the full width — the same kind of wave band that runs along the bottom of this post's cover — flagged EDGE-TOUCH on both sides, with a left margin of 0 and a right margin of 2: flagged on the right because 2 is within the edge threshold, not because ink literally reaches that edge. That is what the named exemption is for. A narrow diagram occupying roughly the left half of its frame, content ending at x=459 of 900, flagged OFF-CENTER at 60/440. There is no exemption flag for that, on purpose: a narrow diagram is a design decision, and the numbers are how it gets made explicitly instead of by default. If 60/440 is what you wanted, you write that down and move on. If it is not, you just learned something a thumbnail would not have told you.

And one false flag, the honest failure: a figure on a vertical gradient background, lightening from grey 19 at the top to grey 69 at the bottom, was reported as content touching three edges. The checker assumes one flat background colour, estimated from the border. On a gradient there is no such colour, so the background itself becomes content. Photographs have the same problem. The flag at least forces a human to open the figure at full size, which is the correct outcome for an image the tool cannot judge — but nobody should pretend it measured anything there.

## The chart that taught me the most was my own test

The first version of my centered test chart had bars ending at 90% of the layout width and no full-width track behind them. The checker reported margins of 60/137 and flagged it OFF-CENTER. My first reaction was that the checker was wrong: the layout code said the chart area ran from 60 to 840, symmetric by construction.

The checker was right about the ink. Without tracks or right-aligned value labels, the longest bar stops at 90% and the empty space really is all on the right, whatever the layout code intended. A reader does not see your layout variables. A reader sees ink and empty space, and the empty space was lopsided. That is the whole argument for measuring pixels instead of trusting the generator: the generator knows what it meant, the pixels know what it did, and only one of those is what ships.

It cuts the other way too. Faint tracks count as content if they differ from the background by more than the threshold, so a chart with full-width tracks measures as centered even when every bar is short. Whether that matches what a reader perceives depends on how faint the tracks are. The checker measures ink above a threshold; where you set the threshold is a judgement about what counts as visible, and the default of 24 is a starting point, not a law.

## Fixing is arithmetic, once it is measured

The other thing measurement buys is that the fix stops being nudging. If the margins are 24 and 57, the content shifts right by half the difference — 16.5 pixels, so 17 in whole pixels — and the margins become 41 and 40. No eyeballing, no regenerate-and-squint loop. The generating script changes one constant, the checker re-runs, and the new numbers either agree or they do not.

![Animated diagram showing an off-center chart with margins 24 and 57 shifting right in steps until the margins read 41 and 40, labelled centered.](img/fix.gif){poster=img/fix-poster.png}

*Still frame: after the shift, margins 41 and 40.*

That loop is the actual product here. Not the verdicts — the loop. Generate, measure, adjust by arithmetic, re-measure. It runs in under a second over a post's worth of images (0.28 seconds over this post's seven), it exits non-zero when anything flags, and it drops into CI next to the checks this site already runs. The skill version wraps the same script with the rules around it: name your full-bleed exemptions, never widen a tolerance to make one figure pass without writing down why, and still open every figure at full size once, because the checker catches the frame and only a human catches the content.

## What it does not do

It does not judge whether a figure is good, legible, or honest. It does not read the labels, check them against the data, or notice that the axis starts at 40. It does not know a wave was meant to bleed, which is why exemptions are named by a human. It assumes a flat background and will flag gradients and photographs until a human looks. And it measures the file you give it, so it has to run on the final export at final size — margins measured on a draft are margins of a different image.

There is a broader pattern here that I keep relearning on this blog. The dated claims got a checker after a wrong date nearly cost a real offer. Now the figures. In each case the failure was not carelessness; it was a check that depended on a human noticing, at the exact moment the human was most likely to skim. A glance is a fine way to decide whether a figure is beautiful. It is a bad way to decide whether it is centered, because centering is arithmetic and arithmetic has a tool for that.

## Try it

The skill is [image-check in the claude-skills repo](https://github.com/d-sanoj/claude-skills/tree/main/image-check): copy the folder into `~/.claude/skills/`, or just take the attached [check-images.py](check-images.py) and run it over your own figure folder.

```bash
python3 check-images.py img/*.png img/*.gif
python3 check-images.py img/*.png --allow-full-bleed cover --check
```

It needs Python 3.10+ and Pillow. Sixteen self-contained tests ship with it, including the 24-versus-57 case at full size and a GIF whose later frames touch every edge while its poster frame is clean. If it flags a figure you meant to be asymmetric, that is the tool working: now the asymmetry has numbers, and you get to decide whether they are the numbers you wanted.

This post's own seven images were run through it before publishing, cover exempted by name for its wave band. Six measured margins of 60/60. The cover measured 0/0, which is what a full-bleed wave is supposed to measure. For once, "the figures look fine" is a claim with a report behind it.

## Sources

- [image-check skill](https://github.com/d-sanoj/claude-skills/tree/main/image-check) — the checker, its tests, and the synthetic test set table.
- [Pillow documentation](https://pillow.readthedocs.io/) — the image library the checker is built on.
- [Yesterday's post](https://sanoj.dev/blog/i-ran-coheres-450m-speech-model-on-a-cpu/) — the post whose figures started this; measurements of its figures after publishing found the 24/57 imbalance.

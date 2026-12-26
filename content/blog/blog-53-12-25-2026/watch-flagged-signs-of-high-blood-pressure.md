---
title: "A watch that flagged signs of high blood pressure"
slug: watch-flagged-signs-of-high-blood-pressure
date: 2026-12-25
description: "Nature's December 23 clinical briefing summarised a study where AI reading a smartwatch's light and motion sensors performed comparably to an initial office cuff screen at finding high blood pressure. Here is how it works, and what the numbers mean person by person."
tags: [health, wearables, ai, sensors]
cover: img/cover.png
coverAlt: "Title card reading: A watch that flagged signs of high blood pressure. Light and motion sensors, read by AI, performed comparably to an initial office cuff screen in a 196-person study. A yellow pulse waveform inside a watch face, labelled 7 days. Nature, December 2026."
---

![Title card reading: A watch that flagged signs of high blood pressure. Light and motion sensors, read by AI, performed comparably to an initial office cuff screen in a 196-person study. A yellow pulse waveform inside a watch face, labelled 7 days. Nature, December 2026.](img/cover.png)

High blood pressure usually has no symptoms. You can feel completely fine while it quietly raises your risk of a stroke or heart failure, which is why doctors call it a silent killer. Google Research, summarising the background to its study, puts the scale at [over one billion people affected worldwide, more than half of them unaware](https://research.google/blog/detecting-signs-of-hypertension-using-wearable-sensors/). Most people find out by accident, when a cuff squeezes their arm during a visit for something else.

On December 23, *Nature* published a short clinical briefing — a plain summary for doctors — of a study with a simple idea behind it: the watch already on your wrist is recording pulse and motion signals, so could AI read those signals and notice who probably has high blood pressure, before any cuff is involved? The briefing's answer, in one line, is that [the system was as accurate at detecting hypertension as cuff-based measurements in the doctor's office](https://www.nature.com/articles/d41586-026-03871-w). Hypertension is the medical name for persistently high blood pressure.

The study itself, by Paolo Di Achille and colleagues at Google Research, Beth Israel Deaconess Medical Center, and Harvard Medical School, was published in *Nature* on November 5, with the final version of record dated December 16. This post follows one pulse from the heart to the flag the system raises, then turns the published percentages back into people, because percentages are easy to nod at and people are not.

# Two sensors you already wear

A smartwatch measures your pulse with light. The sensor on the underside shines light into your skin and measures how much bounces back. As each heartbeat pushes blood into your wrist, the amount of blood under the skin rises and falls, and the reflected light rises and falls with it. The technical name is photoplethysmography, or PPG. All you need from the name is this: it is a wavy line that traces the shape of each pulse, not just a beats-per-minute number.

The second sensor is the accelerometer, the motion sensor that counts your steps. It also picks up something much smaller: a tiny vibration of the wrist each time the heart ejects blood into the aorta, the body's main artery. That vibration pattern has its own name, the ballistocardiogram. Think of it as the difference between watching a river's surface and feeling the thump of the pump upstream. The light sensor sees the wave arrive at the wrist; the motion sensor feels the push that sent it.

Earlier cuffless wearables mostly needed regular calibration — you took a real cuff reading, and the device tracked changes from that starting point. This system, called AI-PPG-ACC-HTN, needs no cuff calibration at all. It also does not try to print a blood-pressure number like 128/82. The researchers say a single moment's reading is too easily pushed around by coffee, stairs, or a cold room, so the system instead estimates whether a person's underlying, persistent state looks like hypertension, by gathering evidence over days.

![Animation in five steps: the heart pushes blood out, light reads the pulse at the wrist, the motion sensor feels the tiny vibration, 15-second snippets add up over seven days, and a high score raises a flag meaning get a proper cuff check.](img/pulse-journey.gif){poster=img/pulse-journey-poster.png}

*Still frame: step 3, the motion sensor picking up the tiny wrist vibration from each beat.*

The animation walks the same path. First the heart pushes blood out and a pulse wave travels to the wrist. Second, the light sensor reads that wave's shape. Third, the motion sensor feels the small vibration from the push itself. Fourth, short snippets of both signals are collected and averaged over days. Fifth, if the combined evidence scores high, the output is a flag that means "get a proper cuff check" — not a diagnosis.

# How the AI learns what to look at

Nobody hand-wrote rules like "a narrow pulse means trouble." The team trained the system in two stages.

In the first stage, a neural network — a program that learns patterns from examples — studied 492,347 hours of watch sensor data from 2,109 consenting participants, with no medical labels attached. Its exercise was simple to state: two overlapping 15-second snippets from the same person should be mapped to nearby points in an internal summary space, and snippets from different people should land farther apart. To do that well, the network has to learn what is stable about a person's pulse shape and heartbeat vibration, because that stable signature is what makes two snippets recognisably from the same body. This style of training is called self-supervised learning: the data provides its own exercise, so no doctor had to label half a million hours of waveforms.

In the second stage, each person's snippet summaries are averaged across days of wear. Averaging is doing real work here. One snippet might catch you climbing stairs or gripping a cold railing; averaged over days, those moments wash out and the persistent pattern remains. The averaged summary is combined with the person's height — height stands in for the length of the artery path the pulse travels — and a standard statistical rule — a classifier, trained on labelled data from a separate development group — turns that into a probability score for hypertension.

![Animation showing thin grey noisy pulse lines being added one at a time while a thick teal average line stays smooth, labelled as an illustration of averaging, not study data.](img/days-average.gif){poster=img/days-average-poster.png}

*Still frame: 24 noisy snippets around one smooth shape. A metaphor for averaging snippet summaries, not study data and not the model's literal maths.*

That second animation is a metaphor, not study data and not the model's literal maths: the system averages learned summaries of snippets, not raw pulse lines. Each thin line is a made-up noisy snippet, and the thick line is the clean shape they average toward. The point it carries is the design choice. A clinic cuff screen is one visit, carefully taken. This system trades that careful moment for a very large number of ordinary moments, and lets the average do the cleaning.

The researchers also looked at what the model seems to respond to. Averaging the pulse waveforms of people with the highest and lowest scores, they report visible differences: higher scores came with a slightly narrower pulse, a slower initial surge, and distinct changes in the motion-sensor vibration pattern. They suggest a narrower pulse may reflect stiffer arteries that expand less with each beat. That is the authors' interpretation of patterns in their data, offered as a clue about mechanism, and it is the kind of detail that makes the result easier to take seriously than a bare score would be.

# The test that matters

A screening idea is only as good as its check against the real thing. The real thing here is 24-hour ambulatory blood pressure monitoring: a portable cuff that inflates automatically through a full day and night, which the field treats as the gold standard — the reference other methods are judged against.

The team ran a prospective, multi-centre study. Prospective means people were enrolled and then measured going forward, rather than old records being mined afterwards. It ran at five sites in the United States with 196 diverse participants, none with known cardiovascular disease and none taking blood-pressure medication. Participants wore the watch in everyday life for seven days, and the system's judgement was compared with their 24-hour monitoring result. In this group, 38.8 percent turned out to have hypertension by that reference test. The cohort was deliberately risk-enriched, which matters when we turn percentages into people below.

Three numbers describe a first screen. Sensitivity is the share of people who truly have the condition that the screen flags. Specificity is the share of people who truly do not have it that the screen correctly clears. Positive predictive value is, of all the flags raised, the share that were right.

![Bar chart titled first screen, checked against 24-hour monitoring, 196 adults. Found people with high blood pressure: smartwatch AI 65.8 percent, initial office-visit cuff screen 55.3 percent. Cleared people without it: both 90.0 percent. Flags that were right: smartwatch 80.6 percent, office 77.8 percent.](img/results.png)

:::describe
Three pairs of bars comparing the smartwatch AI with an initial office-visit cuff screen in 196 adults, judged against 24-hour monitoring. Sensitivity: watch 65.8 percent, office 55.3 percent. Specificity: both 90.0 percent. Positive predictive value: watch 80.6 percent, office 77.8 percent. Source: Di Achille and colleagues, Nature, 2026.
:::

As a first screen, the watch system flagged 65.8 percent of people with hypertension, cleared 90.0 percent of people without it, and 80.6 percent of its flags were right. An initial office-visit cuff screen in the same people — one visit, averaging two readings on the higher-reading arm — flagged 55.3 percent of cases, also cleared 90.0 percent, and 77.8 percent of its flags were right. The paper reports the difference in sensitivity was not statistically significant, meaning a study this size cannot rule out chance as an explanation for the gap. The uncertainty ranges around these percentages are wide, so the honest summary is the one *Nature*'s briefing uses: comparable to the office screen, not proven better than it, and not a formal proof of equivalence either.

# The same result, as people

Percentages hide the trade-off a screen makes, so I worked the published figures back into counts. The study had 196 participants and 38.8 percent had hypertension by 24-hour monitoring, which is 76 people, leaving 120 without it. A sensitivity of 65.8 percent of 76 is 50 people flagged and 26 missed. A specificity of 90.0 percent of 120 is 108 cleared and 12 flagged anyway. Those counts reproduce the published flag accuracy exactly: 50 right flags out of 62 raised is 80.6 percent. The office screen's counts work out to 42 of 76 found, the same 12 false flags, and 42 of 54 flags right, which is 77.8 percent. The small script attached to this post, [screening_numbers.py](screening_numbers.py), does this arithmetic and writes [screening-results.json](screening-results.json); it uses only the published percentages and is illustrative, not a re-analysis of anyone's medical data.

![Grid of 196 dots, one per participant. 50 teal dots had high blood pressure and the watch flagged it, 26 red dots had it and the watch missed it, 12 yellow dots did not have it and were flagged anyway, and 108 grey dots did not have it and were cleared.](img/people.png)

:::describe
Icon array of the 196 participants. 50 had high blood pressure and were flagged by the watch, 26 had it and were missed, 12 did not have it and were flagged anyway, and 108 did not have it and were cleared. Counts worked back from the published percentages; they reproduce them exactly.
:::

Read as people, the result has two faces at once. Fifty people who had a silent, treatable condition would have been pointed toward a cuff check by something already on their wrist, without booking anything. Twenty-six people with the same condition would have heard nothing, so silence from a watch could never be read as proof that blood pressure is fine. Both faces are the same 65.8 percent.

The share of flags that are right also depends on who is being screened. In this study group, where about 39 in 100 people had hypertension, roughly 4 of 5 watch flags were right. Run the same sensitivity and specificity over a lower-risk group where 10 in 100 have it, and the arithmetic in the attached script gives about 66 people rightly flagged, 34 missed, and 90 flagged wrongly per 1,000 screened — so only about 42 percent of flags would be right, and each right flag comes with more false alarms to sort out with a cuff. That is not a flaw unique to this system; it is how every screen behaves when the condition gets rarer in the group. It is also why the flag has to lead to a cheap, definitive cuff check rather than to treatment.

# The second job: confirming a raised reading

The study also tested a narrower job. When an office reading comes back raised, guidelines call for out-of-office confirmation before diagnosis, because some people's pressure is only high in the clinic. Among 48 participants with elevated initial office readings and enough home measurements for this exploratory analysis, the watch system reached 78.4 percent sensitivity, 90.9 percent specificity, and 96.7 percent of its flags were right. A return office measurement in that subgroup scored lower on all three reported percentages, at 67.6, 63.6, and 86.2 percent. Multi-day home cuff monitoring still caught the most cases, at 89.2 percent sensitivity, with 81.8 percent specificity and 94.3 percent of flags right.

The authors caution that this small subgroup does not establish diagnostic equivalence for confirmatory testing. That ordering is worth keeping straight. The watch did not beat the best cuff workflow; home monitoring over several days found more cases. What the watch offers is different: it asks for no cuff readings or calibration, though it does need a suitable watch worn for days and the wearer's height; the validation used a Pixel Watch 3 set up to record raw sensor data. For people who never get screened at all, a passive nudge could be the step that gets them to the cuff that settles the question — with the share of flags that are right depending on how common hypertension is in the group screened, as the arithmetic above shows.

# What is not known yet

The limits are plain in the sources themselves. The validation group analysed was 196 people, which is small — and 296 people were enrolled, so about a third did not complete or could not be analysed, mainly because of missing or incomplete 24-hour monitoring data; the confidence intervals — the ranges the true values plausibly sit in — are wide, and the watch's edge over the initial office screen was not statistically significant. People already on blood-pressure medication or with known cardiovascular disease were excluded, so this says nothing yet about monitoring treatment. Performance across every wrist, skin tone, watch fit, and activity pattern at population scale remains to be shown, and the study was run with a specific consumer smartwatch setup, not every watch on the market.

Google is explicit about the status: this is early feasibility research, not a diagnosis, not a replacement for arm cuffs, and, in its words, not indicative of any existing or upcoming commercial product feature. The findings helped inform the blood pressure trends Health Guardian feature in the Google Health app, which the company describes separately from this screening system. So this screening system is not a product feature to switch on today, and anyone who wants to know their blood pressure still needs a cuff.

What the study does establish is narrower and, to me, more interesting. The shape of a pulse and the tiny vibration of each heartbeat, gathered passively over days and read by an encoder trained without medical labels, followed by a classifier trained on labelled development data, carried enough information to perform comparably to a clinic's first screen in a head-to-head test against 24-hour monitoring. Whether that holds in larger, messier populations is the next question the field has to answer. If it does, the first blood-pressure screen many people ever get may be one they never noticed happening — followed, as it should be, by a cuff.

# Sources

- Nature clinical briefing, December 23, 2026: [AI can use smartwatch signals to detect high blood pressure](https://www.nature.com/articles/d41586-026-03871-w)
- Di Achille, P. et al., "Opportunistically detecting signs of hypertension on a consumer smartwatch," *Nature*, published November 5, 2026, version of record December 16, 2026: [doi.org/10.1038/s41586-026-11336-3](https://doi.org/10.1038/s41586-026-11336-3)
- PubMed abstract with the headline figures: [pubmed.ncbi.nlm.nih.gov/42988369](https://pubmed.ncbi.nlm.nih.gov/42988369/)
- Google Research summary of the system, training, and both screening scenarios: [Detecting signs of hypertension using wearable sensors](https://research.google/blog/detecting-signs-of-hypertension-using-wearable-sensors/)
- Attached arithmetic: [screening_numbers.py](screening_numbers.py) and [screening-results.json](screening-results.json), using only the published percentages. Illustrative, not medical advice.

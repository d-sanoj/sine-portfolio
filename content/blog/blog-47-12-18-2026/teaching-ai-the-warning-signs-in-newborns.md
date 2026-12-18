---
title: "A button on 11,000 newborns, teaching AI the warning signs"
slug: teaching-ai-the-warning-signs-in-newborns
date: 2026-12-18
description: "Project BEACON will put button-sized wireless sensors on about 11,000 newborns in 19 hospitals and record 1.6 million hours of vital signs, so AI can learn what deterioration looks like before it becomes an emergency. I looked at what the sensors watch, what an early warning would change, and simulated the trade-off that shapes whether nurses will trust it."
tags: [health, sensors, early-warning, investigation]
cover: img/cover.png
coverAlt: "Title card reading: A button that watches a newborn breathe. Project BEACON: 11,000 babies, wireless sensors, and an AI learning what trouble looks like before it arrives. A baby sleeps in a cot with a yellow sensor button on its blanket; beside it a pink trace stays quiet for hours, then climbs toward a dashed warning line."
---

![Title card reading: A button that watches a newborn breathe. Project BEACON: 11,000 babies, wireless sensors, and an AI learning what trouble looks like before it arrives. A baby sleeps in a cot with a yellow sensor button on its blanket; beside it a pink trace stays quiet for hours, then climbs toward a dashed warning line.](img/cover.png)

A newborn who is getting into trouble rarely announces it. There is no dramatic alarm moment. The heart rate drifts a little. Breathing changes a little. Temperature slides a little. Each change is small enough to look like noise, and in a ward where one nurse may be caring for 10 to 20 babies, checking each one's vital signs (the basic body measurements: heart rate, breathing, blood oxygen, temperature) by hand a few times a day, small changes are easy to miss until they are not small any more.

That gap — between "something is quietly changing" and "this baby is now an emergency" — is what [Project BEACON](https://news.northwestern.edu/stories/2026/12/northwestern-launches-37-million-ai-effort-aimed-to-save-newborn-babies-lives) is built to close. Northwestern University announced it on December 16: about 11,000 newborns across 19 hospitals in six countries will wear button-sized wireless sensors, recording 1.6 million hours of continuous body data over three years, funded by $37.4 million from the OpenAI Foundation. The data then trains AI models meant to assess the risk of death or serious deterioration (a baby's condition getting worse) within the next 24 to 72 hours, according to the team.

This post is an investigation, not a celebration. What do the sensors actually watch? Why is nobody already doing this? What would an early warning change in a real ward? And what has to be true for it to work — including the part nobody puts in a press release, which I simulated myself below.

## Why newborns, and why quietly

The scale first, because it explains the money. About 2.3 million babies died in their first 28 days of life in 2022, the [World Health Organization's](https://www.who.int/news-room/fact-sheets/detail/newborn-mortality) latest figure — nearly half of all deaths of children under five that year. Most of those deaths happen in the first week, and about a million in the first day. Premature birth, oxygen deprivation during delivery, and severe infections account for roughly three-quarters of them, Northwestern says.

Here is the part that makes this an AI-shaped problem. Those three causes often do not strike without warning. Infection, for example, usually builds. The body's measurements start shifting hours before the baby looks obviously sick. A human checking a chart a few times a day sees snapshots: fine, fine, fine, crisis. A sensor watching continuously sees the slope between the snapshots. And an AI model, given enough examples of slopes that ended badly and slopes that ended fine, might learn to tell them apart earlier than a snapshot ever could.

"Might" is doing real work in that sentence. Nobody has the dataset to prove it at this scale yet. That is, in a sense, the whole project: BEACON is first a data-collection effort, and only then a model.

## What the button watches

The sensors come from the lab of John A. Rogers at Northwestern, who leads the project. His team introduced soft wireless newborn sensors in 2019, replacing the tangle of wires conventional monitors use, and earlier generations have already received clearance from the U.S. Food and Drug Administration (FDA, the agency that approves medical devices). The new devices still need their own clearance, which the team says it will seek.

![Diagram titled What one button watches. Six panels: heart rate in beats per minute; beat-to-beat gap, heart-rate variability, the gap between beats; breathing in breaths per minute; blood oxygen, how much oxygen the blood carries; temperature, body heat rising or falling; movement, still, restless, or suddenly quiet. Caption: checked by a nurse a few times a day today, watched continuously in BEACON.](img/sensor.png)

:::describe
Six streams from one button-sized sensor, per Northwestern: heart rate; heart-rate variability, meaning how much the time gap between heartbeats changes; breathing rate; blood oxygen level; body temperature; and movement. The point of the diagram is the contrast in the caption: today a nurse checks these a few times a day by hand, while the sensor records them continuously.
:::

One of those six deserves a plain-words explanation, because it is the least obvious and possibly the most useful: heart-rate variability. A healthy heart does not beat like a metronome. The gap between beats constantly stretches and shrinks a little as the nervous system adjusts. When a baby is developing a serious infection, that flexibility often fades — the rhythm becomes too regular — before the heart rate itself looks alarming. This is not a new discovery. A monitoring score built on exactly this signal, called HeRO, was tested in a randomized trial of about 3,000 very-low-birthweight babies in nine U.S. intensive care units; displaying the score to clinicians was associated with a mortality reduction of more than 20% in that trial, as [a 2012 review of the trial](https://www.dovepress.com/article/download/10702) reports. That is evidence the signal is real. It is also evidence of the limit: HeRO works in well-equipped intensive care units with bedside monitors and staff to respond. BEACON's bet is that wireless buttons plus far more data can take the idea to wards that have neither.

The enrollment numbers tell you where the bet is placed: 9,000 of the 11,000 babies will be in India, Nigeria, and Brazil. The project focuses on low- and middle-income countries, where, as Northwestern puts it, the overwhelming majority of newborn deaths occur and continuous monitoring is often unavailable. Researchers and clinicians across seven countries are involved, including Sibel Health (a company Rogers founded — Northwestern discloses his financial interest in its own announcement), McGill University, Montreal Children's Hospital, and the University of Edinburgh's Global Surgery Network. The team also plans to link each baby's data to measurements from the mother during pregnancy and delivery, looking for warning signs even before birth. After identifying information is removed, the dataset is to be made available to qualified researchers, and the team also plans to release its computational tools and AI models.

Do the arithmetic on the headline numbers and the project gets concrete. 1.6 million hours across 11,000 babies is about 145 hours per baby — roughly six days of continuous watching each. That matches where the danger is: the first week. And $37.4 million across 11,000 babies is about $3,400 per baby monitored. That is research money, not the price of a sensor, but it frames the question the project has to answer: can what is learned from these 11,000 babies be turned into something cheap enough for the wards that need it most?

## What an early warning would actually change

Suppose it works. What does a nurse do with a warning that says "this baby has a rising risk over the next day or two"?

Northwestern's answer is deliberately unglamorous: relatively simple interventions, started earlier. Antibiotics for a suspected infection. Breathing support. Temperature management — warming a baby who is getting cold, which sounds trivial and is not. None of these need a futuristic hospital. They need time. An infection treated at hour six of its build-up is a different problem from the same infection treated when the baby is already crashing, and in a ward with one nurse for 15 babies, the scarce resource is not knowledge, it is attention. A good early-warning system is really an attention-allocation system: of these 15 babies, look at this one first.

That framing also exposes the failure mode. Attention is scarce, so every false alarm spends it. An alarm that cries wolf does not just waste a check; it teaches the ward to ignore the next alarm, including the real one. This trade-off — warn earlier and catch more, or warn later and be believed — is the engineering heart of every early-warning system, medical or otherwise. So I built a small simulation to feel its shape.

## The trade-off, simulated

To be clear about what this is: invented data, my own toy, no real babies and no BEACON data. I generated 2,000 synthetic newborns watched for 72 hours each. Each has an hourly risk score that wanders around its usual level. About 8 in 100 are set to deteriorate at hour 72, with their score starting a quiet climb some hours before, the way the real signal is described. An alarm fires the first hour the score crosses a warning line, and I swept that line from sensitive to strict. The script and results are attached as downloads ([early_warning_sim.py](early_warning_sim.py), [results.json](results.json)) so you can change the assumptions yourself.

![Animation of one synthetic baby's risk score over 72 hours. The pink trace wanders low for many hours, then climbs steadily, crossing a yellow warning line labelled 1.8 at hour 60, twelve hours before the event at hour 72.](img/trace.gif){poster=img/trace-poster.png}

*Still frame: the synthetic trace crosses the warning line at hour 60, twelve hours before the event. The animation shows the climb arriving hour by hour.*

![Bar chart titled Earlier warning, more false alarms. Six warning-line settings from 1.4 to 2.5. False alarms per 100 baby-days fall from 21.2 to 0.0 as the line rises, while cases caught fall from 99% to 44% and median warning time falls from 49 hours to 3 hours. Caption: my synthetic simulation, 2,000 invented babies, 72 hours each, not real patients.](img/tradeoff.png)

:::describe
The chart plots my simulation's six settings. At the most sensitive warning line, 1.4, the system catches 99% of deteriorating babies with a median 49 hours of warning, but raises 21.2 false alarms per 100 baby-days. At line 1.8 it catches 88% with 11 hours of warning and 4.1 false alarms per 100 baby-days. At line 2.0, 81% caught, 7 hours, 0.9 false alarms. At the strictest line, 2.5, false alarms vanish but only 44% of cases are caught, with 3 hours of warning.
:::

Translate the false alarms into a ward. Twenty-one false alarms per 100 baby-days means a 20-baby ward gets about four false alarms a day at the most sensitive setting — on top of the real ones — in exchange for catching nearly everything, very early. At the middle setting (line 1.8), the same ward gets a bit under one false alarm a day, catches 88% of cases, and still gets a median (middle-case) 11 hours of warning. At line 2.0, false alarms nearly disappear, but one case in five is missed entirely.

Two honest caveats about my toy. First, that 49-hour median warning at the sensitive setting is partly the noise crossing the line early by luck, not foresight — which is exactly why it comes with so many false alarms. Second, my synthetic signal is cleaner than a real baby. Real traces have feeding, handling, a sensor shifting, a crying spell. All of that is noise the real model must see through, and it is why BEACON needs 1.6 million hours rather than a clever equation. But the shape of the trade-off is not an artifact of my assumptions. It is the shape every threshold-based alarm has, and where a hospital sets the line is a decision about trust, not just accuracy.

## What has to be true, and what could go wrong

Reading the announcement against that trade-off, here is what I would watch over the project's three years.

The labels matter as much as the sensors. A model learns "this slope ended in sepsis (severe infection)" only if someone recorded, accurately and consistently across 19 hospitals in six countries, what actually happened to each baby. Northwestern says the data will carry detailed clinical labels and outcomes. Getting that right in busy, under-resourced wards is unglamorous, expensive, human work, and it is where datasets like this usually succeed or fail.

The warning has to survive contact with the ward. A model that is accurate in a paper but alarms four times a day per ward will be muted, then ignored, then removed. The team says it will also explore adapting the models for hospitals that cannot do continuous monitoring at all, using basic existing equipment. That sentence may matter more than the sensors: the end product has to work where the deaths are, not only where the study was run.

Consent and data governance are not footnotes here. The data comes mostly from babies in poorer countries; the models and dataset are to be shared with qualified researchers after identifying information is removed. Who qualifies, who decides, and what the participating hospitals and families get back are questions the announcement does not answer in detail. They are fair questions for any project of this shape, and the answers will shape whether the next study is welcomed.

And the obvious one: this is a plan, not a result. No baby has been saved by BEACON yet. The sensors exist, the signal has prior evidence behind it, and the funding is real — but the early-warning system itself is three years of work that has just started. Anyone telling you AI now predicts newborn deterioration 72 hours ahead is ahead of the evidence. The team's own framing is an aim: systems that *can* assess risk 24 to 72 hours out. Hold them to it as a target, not a claim.

## The bottom line

Strip away the press release and BEACON is a bet on a simple idea: the warning signs are already in the data, but nobody has recorded enough of the data, from the places where babies actually die, to teach a machine to read them. A button that watches six things continuously is not futuristic. What is new is the scale, the setting, and the intent to give the dataset away.

If it works, the visible change in a ward is small and profound: a nurse with 15 babies gets told which one to look at first, hours before that baby looks sick. If it fails, it will most likely fail the way my little simulation suggests — not because the signal was absent, but because the alarms cost more attention than the ward could spare. Either way, in three years there will be 1.6 million hours of evidence where today there is mostly hope. That is worth watching.

## Sources

- Northwestern University, [Northwestern launches $37 million AI effort aimed to save newborn babies' lives](https://news.northwestern.edu/stories/2026/12/northwestern-launches-37-million-ai-effort-aimed-to-save-newborn-babies-lives), December 16, 2026. All BEACON numbers, sensor streams, partners, and aims.
- World Health Organization, [Newborn mortality fact sheet](https://www.who.int/news-room/fact-sheets/detail/newborn-mortality). 2.3 million newborn deaths, share of under-five deaths, timing.
- Fairchild and Aschner, [HeRO monitoring to reduce mortality in NICU patients](https://www.dovepress.com/article/download/10702), Research and Reports in Neonatology, 2012. Prior evidence for heart-rate-characteristics monitoring.
- My simulation: [early_warning_sim.py](early_warning_sim.py) and [results.json](results.json), attached. Synthetic data, assumptions stated in the script.

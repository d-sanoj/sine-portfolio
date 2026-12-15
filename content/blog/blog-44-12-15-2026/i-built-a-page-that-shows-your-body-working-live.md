---
title: "I built a page that shows your body working, live"
slug: i-built-a-page-that-shows-your-body-working-live
date: 2026-12-15
description: "Alive is a living page that shows your heart, lungs, blood, skin, gut, kidneys and brain working in real time — and it is engineered to stay open for years without drifting."
tags: [project, human-body, open-source, longevity]
cover: img/cover.png
coverAlt: "Title card reading “Alive — What your body is doing right now.” Below it: 100,000 heartbeats a day, 330 billion new cells, built to stay open for years. A glowing heart inside a breathing ring."
---

![Title card reading “Alive — What your body is doing right now.” Below it: 100,000 heartbeats a day, 330 billion new cells, built to stay open for years. A glowing heart inside a breathing ring.](img/cover.png)

In the time it takes to read this short paragraph, your heart will beat about eight times. You will take about two breaths. Your body will make roughly thirty million new cells. None of this needs your permission, and none of it stops when you sleep.

I wanted to see that work happening. So I built [Alive](https://github.com/d-sanoj/alive/tree/main): a page that shows your body working, live. A heart that beats at your resting rate inside a ring that breathes. A body whose systems light up as their counters tick. Your exact age, to the second. And seventeen counters across your heart, lungs, blood, cells, brain, eyes, digestion, kidneys, skin, hair, nails, energy and sleep — each one sourced, each one explained in plain words.

It is also built for a strange requirement: leave it open. For 200 days. For years. On a spare screen, quietly counting. This post is what it shows, where the numbers come from, and how I tested that it will not drift, leak, or lose count.

## One day of you

![One day of you: 100,800 heartbeats, 20,160 breaths, 14,400 blinks, 7,056 litres of blood pumped, 142 litres filtered by kidneys, 330 billion new cells, 207 billion red blood cells, 500 million skin cells shed, 35 metres of hair grown across all strands, about 60 kilograms of ATP recycled.](img/one-day.png)

These are daily averages for a healthy adult, and every one has a published source behind it, linked on the page itself.

Your heart beats about 100,000 times a day. That is the American Heart Association's figure, from a resting rate of 60 to 100 beats a minute. Each beat pushes out about 70 millilitres of blood, a third of a cup, so across a day your heart pumps roughly 7,000 litres — the same blood, going round and round, about your whole blood volume every minute.

You breathe about 20,000 times, moving about half a litre of air each time. You blink about 15 times a minute while awake — the Cleveland Clinic puts it at 14 to 17 — which adds up to roughly 14,400 blinks a day, and far fewer at a screen, which is why your eyes feel dry after long sessions. Blinking stops while you sleep.

The biggest numbers are cells. In 2021, Ron Sender and Ron Milo published a full census of cell replacement in *Nature Medicine*: about 330 billion cells replaced every day, roughly 4 million a second, about 1% of all your cells, around 80 grams of new tissue daily. Most of it is blood and gut lining. Your bone marrow alone releases about 2.4 million new red blood cells every second, each one living about 120 days before being recycled for parts, iron included.

Your kidneys filter about 150 quarts of blood a day — about 142 litres — according to the National Institute of Diabetes and Digestive and Kidney Diseases. Almost everything useful is taken back; only a litre or two leaves as urine. Your liver makes about half a litre of bile a day, the detergent that breaks down fat, and recycles its salts ten to twelve times daily. Your brain makes about half a litre of the clear fluid that cushions it, replacing the whole supply several times a day.

And the slow, beautiful ones. Each growing hair adds about a third of a millimetre a day. That sounds like nothing until you add roughly 100,000 strands together: about 35 metres of hair a day, across your whole head. Your fingernails grow about 3.47 millimetres a month, measured in a 2010 study of healthy young adults. You shed roughly 500 million skin cells a day. And you recycle about your own body weight in ATP — the body's energy coin, spent and remade constantly from a standing pool of only a few tens of grams. For a 60-kilogram person, that is about 60 kilograms a day.

Every rate on the page says *about*, because bodies differ. The page is wonder, not medicine. It cannot diagnose anything.

## You are rebuilt on cycles

![You are rebuilt on cycles: gut lining every 3–5 days, generation about 2,800 by age 30; taste buds every 10–14 days, generation about 900; outer skin about every 4 weeks, generation about 400; red blood cells about every 120 days, generation about 90; your cell mass in new cells about every 1.5 years, generation about 20; skeleton about every 10 years, generation about 4. Brain neurons, heart muscle and eye lens are mostly kept for life.](img/renewal.png)

Aging is usually told as decline. The renewal view tells it differently: you are not one fixed object, you are layers of cycles turning at different speeds.

Your gut lining, facing food, acid, and bacteria, is rebuilt every three to five days. Your taste buds renew every ten to fourteen days, which is why taste recovers after a burn. Your outer skin turns over about every four weeks when you are young — and slower as you age, one visible part of getting older. Your red blood cells last about 120 days. At 80 grams of new cells a day, you rebuild roughly your whole cell mass — the part of you that is actually cells — in about a year and a half. Even your skeleton is living tissue, removed and relaid patch by patch; most of it is replaced about every ten years, according to the US Surgeon General's bone health report. A 30-year-old is on roughly their fourth skeleton, their 400th skin, and their 2,800th gut lining.

The page shows which generation of each part you are on, and how far through the current cycle you are. It also shows the honest other half: most brain neurons, heart muscle cells, the lens of your eye, and the sound sensors in your inner ear are mostly kept for life. Aging is partly cycles slowing down, and partly a few irreplaceable parts carrying the whole journey.

There are milestones too, the kind nobody notices: your billionth heartbeat, around age 27 at a resting pace. Your 10,000th day alive, also around 27. The day your heart has pumped an Olympic swimming pool of blood — about 2.5 million litres — which takes under a year. A thousand tonnes of ATP recycled. When one arrives while the page is open, it celebrates. Each fires exactly once, even if it happened while the tab was asleep, as long as your browser keeps the page's small saved record.

## The 200-day question

![Open for 200 days, still exact. Counting up tick by tick loses every missed tick to sleep, throttling and restarts, becoming permanent error. Computing from the clock — value equals rate times elapsed time — stores nothing and cannot drift. 288,000 simulated ticks, heap growth 0.03 MB, milestones fire exactly once.](img/longevity.png)

Here is the engineering heart of the project. A page that counts up tick by tick — add one heartbeat every second, forever — will be wrong within days. Browsers throttle timers in background tabs. Computers sleep. Tabs get killed and restored. Every missed tick becomes permanent error, and after 200 days the count is wrong by who knows how much. Memory grows too, if the page keeps any history.

Alive never accumulates. Every counter is computed from the clock at the moment you look: rate multiplied by elapsed time. No running total is stored, so there is nothing to drift. Sleep the computer for a year, wake it, and the first frame already shows the right numbers — exact arithmetic, on rates that are honestly labelled *about*. The page itself is fixed: the cards are built once, and each second only the numbers that changed are rewritten. One timer runs the whole page, aligned to the wall clock, and it stops completely while the tab is hidden. What the page remembers — your birthdate, your settings, which milestones you have seen, the day you first opened it — fits in one small object in your browser. Nothing leaves your machine. There is no account and no server.

I did not just claim this; I tested it with a fake clock. The test suite simulates 200 days and checks every counter against independent math: exact, zero drift. It simulates ten years: still correct, no overflow. It simulates a 60-year life, one tick a day, including a 200-day gap and a five-year gap where the tab was "asleep": every milestone fires exactly once, including the ones crossed during the gaps. It runs 288,000 ticks — 200 days at one tick a minute — through the rendering path and measures memory: memory growth was 0.03 megabytes — the heap is the memory the page's code uses, and it stayed flat, and the number of page elements never changed. It checks a daylight-saving day, where the calendar day is 23 hours, and a clock moved backwards, where values hold instead of counting down. Seventeen tests, all passing, in the repo for anyone to run.

The honest limit: no web page can stop a browser or operating system from sleeping, updating, or killing a tab over 200 days. The guarantee is narrower and real — the page never becomes wrong. However it was interrupted, reopening it shows instantly correct numbers. Ambient mode, a calm full-screen view with the beating heart, your exact age, and the clock, also asks the browser to keep the screen awake where that is supported, for a wall tablet or spare monitor. At night it eases into a slower rhythm, the way a sleeping body does.

## What is new here, honestly

Simple "your life in numbers" calculators already exist: enter a birthdate, see counters. I am not claiming that basic idea is new. What I built is the companion version: animated body systems that pulse as their counters tick, renewal generations, milestones, a night rhythm, a shareable card with your numbers, and longevity engineering with tests. The centerpiece is pluggable, too: drop a 3D body model file into the repo and the page loads it as a slowly rotating body with systems highlighted live; without one, the animated body is shown. Either way, it never breaks.

The code is open, MIT licensed, no build step and no dependencies: [github.com/d-sanoj/alive](https://github.com/d-sanoj/alive/tree/main). Serve the folder with anything static, or deploy it to any static host. Enter your birthdate and the lifetime numbers become yours: your exact age in years, days, and seconds; about how many times your heart has beaten; which generation of skin you are wearing.

Leave it open. It was built for that.

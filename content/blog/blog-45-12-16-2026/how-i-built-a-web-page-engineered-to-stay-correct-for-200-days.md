---
title: "How I built a web page engineered to stay correct for 200 days"
slug: how-i-built-a-web-page-engineered-to-stay-correct-for-200-days
date: 2026-12-16
description: "Alive shows your body working in real time, and it is engineered to stay correct across 200 days open, asleep or closed. Here is how it is implemented: no build step, counters computed from the clock, a 3D body you scroll into, and tests that simulate 10 years."
tags: [web, javascript, three-js, build-story, alive]
cover: img/cover.png
coverAlt: "Title card reading: How I built a web page engineered to stay correct for 200 days. Alive, at alive.sanoj.dev. A heartbeat line runs across the card above three stats: 0 installed dependencies, 34 tests, 200 days simulated, zero drift."
---

![Title card reading: How I built a web page engineered to stay correct for 200 days. Alive, at alive.sanoj.dev. A heartbeat line runs across the card above three stats: 0 installed dependencies, 34 tests, 200 days simulated, zero drift.](img/cover.png)

[Alive](https://alive.sanoj.dev) is a web page that shows your body working in real time. Your heartbeats counting up, your breaths, the new cells your body makes, how often your skin is rebuilt. You scroll and the page dives into a 3D body: under your skin, into your heart, inside an artery, down to one taste bud.

This post is not about the biology. It is about how the page is built, because the interesting problem was never the numbers. The interesting problem was this: what if someone leaves this page open for 200 days, on a spare monitor or a wall tablet, and expects it to still be right?

Most web pages are built to be opened, used and closed. A page that stays open for months fails in slow ways. Counters drift. Memory grows a little every second until the tab crawls. Timers get throttled when the tab sleeps, so the page wakes up wrong. Alive is engineered against all three. The code is open source at [github.com/d-sanoj/alive](https://github.com/d-sanoj/alive), and everything below can be checked in there.

## The stack: almost nothing

There is no build step and nothing to install. No framework, no bundler (the tool that packs code for the browser), no package dependencies. The one outside piece is the 3D library, loaded from a public CDN, a file-hosting network, only for the optional 3D body. The site is one HTML file, one stylesheet, and plain JavaScript modules that the browser loads directly. To run it locally you serve the folder with any static file server. To deploy it, you point a static host at the folder. It is hosted at [alive.sanoj.dev](https://alive.sanoj.dev).

The whole page code, HTML, CSS and JavaScript together, is about 210 KB before compression. The font adds about 119 KB. That is the entire download for the counters, the drawn body, the renewal cycles, the milestones and the share card.

The one heavy part is the 3D body, and it is treated as an extra, not a requirement. The 3D library, Three.js, and the two anatomy models (about 4.2 MB together) load only when the page decides your device can handle them. If you have data saver on, if you prefer reduced motion, if your browser has no WebGL 2 (the part of the browser that draws 3D), or if the download fails, the page keeps a drawn figure instead and the chapters become plain text. Nothing breaks. The page just gets lighter.

The code is organised as MVC, which is a standard way to split an app into three jobs. Models hold the data and the maths: the sourced body rates, the clock calculations, the camera route through the body. Views draw things: the counters, the 3D story, the share card. Controllers wire it together: one timer, storage, user input. That split matters when you want to test the maths without a browser. More on that below.

![Diagram of the architecture: models hold rates and clock maths, views draw counters and the 3D body, controllers run one timer and storage. The 3D body loads only if the device can handle it.](img/architecture.png)

## The core trick: never count, always compute

Here is the decision everything else hangs on. The page never counts up.

A normal counter works like a tally: every second, add the rate to a running total. That works until the tab sleeps. Browsers slow down or pause timers in background tabs to save battery, so a tally counter misses increments while you are not looking. Over 200 days of sleeping, waking, and the computer being off at night, the total is quietly wrong and there is no way to know by how much.

Alive does the opposite. Every counter is a formula: rate multiplied by elapsed time. Heartbeats are about 70 a minute, so heartbeats since you opened the page is 70 divided by 60, multiplied by the seconds since you opened it. The page reads the wall clock, does that multiplication, and shows the result. There is no running total. There is nothing to drift, and nothing to miss while the tab sleeps.

Sleep for a year, wake the tab, and the first frame is already correct, because the formula does not care how many ticks happened in between. It only cares what time it is now.

One honest gap: if you change a setting, like your resting heart rate, the new rate applies to the whole span, so the total jumps. The engine already has tested anchor functions that would prevent that, storing one time-and-value anchor per counter and continuing from there, but the live page does not use them yet. Same for a backwards clock: the anchor code holds values still, the shipped page simply recomputes from the new time. I would rather say that plainly than claim the design document is the product.

The calendar gets the same respect. "Today" is computed from local midnight using real calendar fields, so a daylight-saving day with 23 or 25 hours is handled correctly, and leap years just work because the platform calendar does them.

![Diagram of the counter trick: a tally counter adds up every second and drifts when the tab sleeps; Alive computes rate times elapsed time from the wall clock, so waking up after any sleep shows the right number instantly.](img/clock-trick.png)

## The picture cannot disagree with the numbers

The heart on screen squeezes each time the heartbeat count goes up. That sounds like a synchronisation problem: two things, an animation and a number, that must stay in step for months. Most implementations would run a separate animation clock and hope it stays aligned. It would not.

Alive has no second clock. The animation is posed from the fractional part of the counter itself. If your heartbeat count is 1,234.08, the fraction is 0.08, and the heart's squeeze is a mathematical function of that fraction: a strong squeeze just after the count, then a softer second one, the lub-dub. The lungs fill as a function of the breath counter's fraction, in for 40 percent of the breath, out for 60. The eyes blink in the first 4 percent of the blink interval.

So the picture and the numbers are the same value, read two ways. They cannot drift apart because there is only one of them. This is my favourite part of the whole build, and it is about twenty lines of code in `app/models/motion.js`.

## Scrolling into the body

The scroll story is a camera journey through one X-ray body. Scrolling moves the camera along a route: the body draws apart to show the organs, then dives into the beating heart, an artery full of blood cells, the open mouth, a single taste bud, and the lining of the gut. Each chapter has its own live counter running beside it.

The route is plain numbers in a file, `app/models/path.js`: camera positions and targets, interpolated as you scroll. The 19 body parts you can pick at the end, from brain to skin, live in `app/models/organs.js` with a source for every fact. Pick one and the camera goes to it while the rest of the body turns to glass.

The anatomy models come from BodyParts3D, an open anatomy dataset (CC Attribution 4.0), simplified and adapted; the close-up heart was made with Meshy; the lungs, spleen, eyes, tongue and microscopic scenes are our own drawings. A build script in the repo rebuilds the models, given the external source files. The flowing blood cells and drifting food in the close-ups are a fixed set of copies whose positions wrap around, so the set never grows and day 200 costs what day 1 costs.

I should be honest about who built what. The first version, the counters and the longevity engineering, was built in a day. Then I redesigned it myself: the living figure, and then the full 3D scroll journey, which is the version now live. The engineering rules survived both redesigns, which is the point of having rules.

## Cheap to run, for months

A page that stays open must be cheap, or the browser will kill it for you. Four rules keep it cheap.

One per-second timer drives the counters; animation runs separately. It aligns itself to the next whole second of the wall clock and re-derives its delay every tick, so timer throttling can never accumulate error. When the tab is hidden, the timer and animation stop, so the page does no periodic work at all. When you come back, it fires once and the page is instantly correct.

A fixed page structure. The DOM, the tree of elements the browser draws, is built once, and per-second counter updates change text only when the displayed string actually changed. Each digit sits in its own fixed-width cell so numbers do not jitter as they grow; a number gains an element only when it gains a digit. There are no history arrays, no logs, nothing that grows with time.

Bounded storage. Everything the page remembers, your birthdate and settings, when you first opened it, which milestones you have seen, is one small saved record in your browser's local storage, with the milestone list capped. Your birthdate and settings are never sent anywhere.

Capped animation. The drawn body animates at about 30 frames a second and pauses when hidden. The 3D story follows your display's frame rate while it is on screen, stops when scrolled away, and lowers its resolution if your device cannot keep up. If you prefer reduced motion, the body holds still and the counters stay live. Ambient mode, for a spare screen, dims from 22:00 to 06:00, drifts a few pixels each minute so nothing burns into the screen, and re-requests the screen wake lock after every return, because browsers drop it whenever the tab hides.

Milestones get one more trick. Once you have given your birthdate, when you cross one, say your billionth heartbeat, it is recorded exactly once, even if you crossed it while the tab was asleep for 200 days or the page was closed, as long as the browser storage survives. The page compares your previous and current lifetime values against a saved set of already-celebrated milestones. Crossed during sleep still counts, once, on wake.

## Proof, not promises

Claims about 200 days are easy to make and hard to check, so the maths is written as pure functions: give them a time, they return a value, no browser involved. That means tests can fake the clock and simulate years in milliseconds.

The repo has 34 tests, run with the test runner built into Node, the JavaScript runtime, with nothing to install. They simulate 200 days open and check key counters against independent maths at 1, 30, 100 and 200 days. Ten years: values stay finite and sane. A 60-year life of milestones, one tick a day, including a 200-day gap and a 5-year gap: every milestone fires exactly once. Sleep and wake: values after 200 tickless days equal values from ticking every day. A soak test runs about 288,000 update ticks, 200 days at one tick a minute, through stand-in text nodes; memory growth measured once on the build machine was 0.03 MB, and the test itself fails if growth reaches 20 MB. A daylight-saving spring-forward day in America/Chicago gives 11 elapsed hours at noon, as the calendar says.

![Diagram of the test proof: 200 days simulated with zero drift, 10 years correct, a 60-year milestone life firing exactly once, and 288,000 ticks growing memory by 0.03 MB.](img/proof.png)

## The honest limit

No web page can stop a browser or an operating system from sleeping, updating, or killing a tab over 200 days. Anyone who promises that is selling something. The guarantee here is narrower and real: the page never becomes wrong. However it was interrupted, reopening it shows instantly correct numbers, with your milestones and first-open date remembered.

Simple life-in-numbers calculators already exist, and Alive does not claim that idea is new. The difference is the companion: a body that moves in step with its own counters, a scroll journey into it, milestones, a night rhythm, and engineering that treats staying open for years as the main feature.

Try it at [alive.sanoj.dev](https://alive.sanoj.dev), leave it open, and check on it in a few months. The code is MIT licensed (the font and anatomy keep their own licences, credited in the repo) at [github.com/d-sanoj/alive](https://github.com/d-sanoj/alive) if you want to see how any of it works, or host your own copy. It is a static folder. That is the whole deployment.

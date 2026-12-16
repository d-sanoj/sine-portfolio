---
title: "How I built Alive: your body, working in real time"
slug: how-i-built-alive-your-body-working-in-real-time
date: 2026-12-16
description: "Alive is a living page that shows your body working in real time: 19 sourced counters, a 3D body you scroll into, 19 parts to explore, milestones and an ambient mode. Here is how it is implemented, from the code on main."
tags: [web, javascript, three-js, build-story, alive]
cover: img/cover.png
coverAlt: "Title card reading: How I built Alive: your body, working in real time. Alive, at alive.sanoj.dev. A heartbeat line runs across the card above three stats: 0 installed dependencies, 19 sourced counters, 19 body parts to explore."
---

![Title card reading: How I built Alive: your body, working in real time. Alive, at alive.sanoj.dev. A heartbeat line runs across the card above three stats: 0 installed dependencies, 19 sourced counters, 19 body parts to explore.](img/cover.png)

[Alive](https://alive.sanoj.dev) is a web page that shows your body working in real time. Heartbeats, breaths, blinks, new cells, litres of blood pumped, metres of hair grown: 19 counters, each with a published source, ticking up as you watch. You can count from when you opened the page, from midnight, or from the day you were born. Scroll and the page dives into a 3D body: under your skin, into your heart, inside an artery, down to one taste bud. At the end you can pick any of 19 body parts and read how it works, with a source for every fact.

This post is about how it is implemented, not the biology. The code is open source at [github.com/d-sanoj/alive](https://github.com/d-sanoj/alive), and everything below is from the current main branch, file by file.

## The stack: almost nothing

There is no build step and nothing to install. No framework, no bundler (the tool that packs code for the browser), no package dependencies. `package.json` contains exactly two scripts: run the tests, and serve the folder. The site is one HTML file, one stylesheet, and plain JavaScript modules the browser loads directly. Deploying it means pointing a static host (a server that just hands out files) at the folder; it runs at [alive.sanoj.dev](https://alive.sanoj.dev).

Measured from the repo, the page code (HTML, CSS and JavaScript together) is 213,029 bytes, about 210 KB before compression. The bundled font adds 118,588 bytes. That covers the counters, the drawn body, the renewal cycles, the milestones, the ambient mode and the share card.

The one heavy part is the 3D body, and it is treated as an extra, not a requirement. The two anatomy models are 4,249,376 bytes together, about 4.2 MB, and the 3D library, Three.js version 0.160, loads from a public CDN (a file-hosting network) through an import map in `index.html` (a small table telling the browser where to fetch that one library). Before any of that loads, `canShow3d()` in `app/views/journey.js` checks three things: data saver off, WebGL 2 available (the part of the browser that draws 3D), and, in the controller, no reduced-motion preference. If any check fails, or the download fails, or the graphics context is lost mid-session, the page keeps a drawn figure instead and the chapters become plain text. Nothing breaks. The page just gets lighter.

The code is organised as MVC (Model-View-Controller), a standard split into three jobs, inside `app/`. Models hold the data and the maths: the sourced rates, the clock calculations, the camera route, the body parts. Views draw: the counters, the 3D story, the drawn figure, the share card. Controllers wire it together: the main wiring, one timer, bounded storage. That split is what lets the maths be tested without a browser.

![Diagram of how Alive is put together. No build step, nothing to install, one HTML file and plain JavaScript modules. Models, the maths: body rates with sources, clock calculations, camera route, 19 body parts. Views, the drawing: counters with a fixed page structure, 3D scroll story with Three.js, drawn figure, share card. Controllers, the wiring: one per-second timer, bounded local storage, settings and input. The 3D body is an extra, not a requirement: models alone are about 4.2 MB, Three.js loads from a CDN only if the device can handle it, and with data saver, reduced motion, no WebGL 2, or a failed download, the drawn figure stays.](img/architecture.png)

## The data model: every number has a source

All 19 counters are defined in one file, `app/models/rates.js`. Each entry carries its label, a plain-words explanation, the published range, a source, and a small function returning its rate per second. The file's own rule: no number on the page exists without an entry in this file.

The rates are daily averages for a healthy adult, so they already include sleep and quiet hours. That choice is what makes the whole page possible, because a counter can then be computed from elapsed time alone. A few rates respond to your settings: heart rate drives heartbeats and blood pumped, weight drives ATP recycled, sleep hours drive the sleep counter. One detail I like: in the "This visit" view, blinking uses the waking rate and sleep counts zero, because nobody reads the page asleep. The other views use the daily average.

Your details (birthdate, resting heart rate, weight, sleep) are stored only in your browser's local storage, in one small record. Your details are never sent anywhere; there is no server to send them to. A shared link can carry a birthdate in the URL for a preview, and nothing from the link is saved, so someone else's link cannot overwrite your own details.

## The core trick: never count, always compute

Here is the decision everything else hangs on. The page never counts up.

A normal counter works like a tally: every second, add the rate to a running total. That works until the tab sleeps. Browsers slow down or pause timers in background tabs to save battery, so a tally counter misses increments while you are not looking, and the total ends up quietly wrong with no way to know by how much.

Alive does the opposite. Every counter is a formula in `app/models/engine.js`: rate multiplied by elapsed time. Heartbeats are about 70 a minute, so heartbeats since you opened the page is 70 divided by 60, multiplied by the seconds since you opened it. The page reads the wall clock, does that multiplication, and shows the result. There is no running total, nothing to drift, and nothing to miss while the tab sleeps. Wake the tab after any sleep and the first frame is already correct, because the formula only cares what time it is now.

The calendar gets the same respect. "Today" is computed from local midnight using real calendar fields, so a daylight-saving day with 23 or 25 hours is handled correctly, and leap years work because the platform calendar does them. Birthdates are validated properly too: 30 February is rejected instead of silently rolling into March.

One honest gap, found by reading the code rather than the docs: if you change a setting, like your resting heart rate, the new rate applies to the whole span, so lifetime totals jump. The engine already has tested anchor functions that would prevent that, storing one time-and-value anchor per counter and continuing from there, and they would also hold values still if the clock moves backwards. But the live page does not call them yet; they are exercised only by the tests. `docs/LONGEVITY.md` describes the design, and the README even promises a backwards clock holds values; the shipped page does neither yet, it recomputes from the new rate and the new time. I would rather say that plainly than claim the design document is the product.

![Diagram of the core trick: never count, always compute. A tally counter adds the rate to a total every second; when the tab sleeps the timer pauses, increments are missed, and the total ends up quietly wrong. Alive computes value equals rate times now minus start on every tick: no running total, nothing to drift, and after sleep the first frame is correct. The heart's squeeze is a function of the counter's fraction, so the picture and the numbers are one value read two ways and cannot drift apart.](img/clock-trick.png)

## The picture cannot disagree with the numbers

The heart on screen squeezes each time the heartbeat count goes up. That sounds like a synchronisation problem: an animation and a number that must stay in step. Most implementations would run a separate animation clock and hope it stays aligned. It would not.

Alive has no second clock. The animation is posed from the fractional part of the counter itself, in `app/models/motion.js`, about twenty lines. If your heartbeat count is 1,234.08, the fraction is 0.08, and the heart's squeeze is a mathematical function of that fraction: a strong squeeze just after the count, then a softer second one, the lub-dub. The lungs fill as a function of the breath counter's fraction, in for 40 percent of the breath, out for 60. The eyes blink in the first 4 percent of the blink interval. The blood cells in the drawn figure advance one gap per beat, from the same value.

So the picture and the numbers are the same value, read two ways. They cannot drift apart because there is only one of them. This is my favourite part of the whole build. The heart squeeze and breathing work this way in both the drawn figure (`app/views/body.js`) and the 3D body; blinking drives the drawn figure's eyes. Both views are handed the counter values each frame.

## Scrolling into the body

The scroll story is a camera journey through one X-ray body, drawn live with Three.js in `app/views/journey.js`. The route is plain numbers in `app/models/path.js`: eight steps, each with where the camera looks, how far away it is, its orbit angle, how far the chest and belly are drawn apart, whether the jaw is down. Scrolling blends between steps; each step holds still while its words are read, and the words fade before the body moves. Zoom is blended by ratio, so diving from the whole body to a taste bud feels even all the way in. Three chapters are microscopic close-ups built from code rather than scans, in `app/views/closeups.js`: inside an artery, the surface of the tongue, the lining of the gut. A wash of colour covers the change between the body and each close-up.

The body itself builds up on arrival with a scan effect, then draws apart: ribs, lungs, liver, stomach and intestines each move to a set offset at a set point in the scroll, all declared as numbers in the same path file. The head has working parts too, in `app/views/face.js`: eyes that look towards your pointer, a jaw on its hinge, a tongue that comes out for the mouth chapter.

The last chapter is an explorer. The 19 parts, from brain to skin, live in `app/models/organs.js` with sourced facts and a live counter for most of them. Pick one from the list, or click it on the body, and the camera goes to it while the rest turns to glass. A test checks that every fact names a known source and that every part exists in the body model or is drawn by the page (the heart and eyes are), so the words and the 3D shape cannot silently disagree.

The anatomy comes from BodyParts3D, an open anatomy dataset (CC Attribution 4.0), simplified and adapted by a build script in `tools/build-models.mjs`; the close-up heart was made with Meshy; the lungs, spleen, eyes, lower teeth, tongue and microscopic scenes are our own drawings. The flowing blood cells and drifting food in the close-ups are a fixed set of copies whose positions wrap around, so the set never grows.

I should be honest about who built what. The first version, the counters and the engineering rules, was built in a day. Then I redesigned it myself: the living figure, and then the full 3D scroll journey, which is the version now live. The rules survived both redesigns, which is the point of having rules.

## The rest of the page

Below the journey, the page is mostly data rendered once. "Every system, counted" groups all 19 counters by system. "How often you are rebuilt" shows seven renewal cycles, from gut lining (days) to skeleton (about ten years), and which generation of each part you are on, computed by dividing your age by the cycle length. "The parts you keep for life" is the honest other half. All of it comes from `app/models/renewal.js`, each cycle with its source.

Milestones are thresholds on lifetime counters: one billion heartbeats, 10,000 days alive, an Olympic pool of blood pumped, plus every thousand days up to 40,000. Each fires exactly once, as long as the browser storage survives. The page persists the set of already-celebrated milestone ids (capped at 64 in storage), compares previous and current values so one crossed during sleep fires on wake, and checks the last-visit time so one crossed while the page was closed is celebrated on return. Milestones already passed when you first arrive are marked seen silently, so a 40-year-old is not greeted by a decade of banners. Upcoming milestones show with their dates, computed by working the counter formula backwards.

Ambient mode turns the page into a spare-screen companion: the drawn figure, your age to seven decimal places in the life view (or simply "You are alive"), a line with your heartbeat count so far, and the clock. It dims from 22:00 to 06:00, drifts a few pixels each minute so nothing burns into the screen, and re-requests the screen wake lock after every return, because browsers drop it whenever the tab hides.

The share card is a 1200×630 image drawn on a canvas in your browser, figure and headline numbers, downloaded locally. No upload, no tracking, no account. Accessibility is built in rather than bolted on: reduced motion holds the body still while counters stay live, screen readers get a once-a-minute summary instead of per-second chatter, and meaning is never carried by colour alone.

## Cheap to run, for as long as it stays open

Alive can be left open, so it is engineered to stay correct and cheap over long stretches. That is one design goal among several, not the purpose of the page, but it shaped a lot of the code.

One per-second timer drives the counters (`app/controllers/ticker.js`). It aligns itself to the next whole second of the wall clock and re-derives its delay every tick, so timer throttling can never accumulate error. When the tab is hidden, the timer and animation stop, so the page does no periodic work at all. When you come back, it fires once and the page is instantly correct.

The page structure is fixed. The DOM, the tree of elements the browser draws, is built once in `app/views/render.js`, and counter updates change text only when the displayed string actually changed. Each character of a live number sits in its own fixed-width cell, so digits never jitter as they grow; a number gains an element only when it gains a digit. There are no history arrays, no logs, nothing that grows with time. Storage is the one bounded record already mentioned.

Animation is capped. The drawn figure runs at about 30 frames a second, numbers refresh on every third frame, and everything pauses when hidden. The 3D story follows your display's frame rate while on screen, and if frames keep arriving slowly it lowers its own resolution step by step, down to a floor, to help the device keep up.

## Checked, not just claimed

Because the maths is pure functions (give them a time, they return a value, no browser involved), the repo's 34 tests can fake the clock and simulate years in milliseconds. They run with the test runner built into Node, the JavaScript runtime, with nothing to install, and CI (the automated checks on GitHub) runs them on every push to main and every pull request.

The tests cover four areas. Engine tests check every counter against its published daily figure, waking-versus-daily blink rates, birthdate rejection, leap years, and a daylight-saving spring-forward day in America/Chicago giving 11 elapsed hours at noon. Longevity tests simulate long stretches open (the test horizon is 200 days, and separately 10 years), a 60-year life of milestones with long gaps, sleep-and-wake equality, and a soak test (a long run to check nothing degrades) of about 288,000 update ticks through stand-in text nodes; memory growth measured once on the build machine was 0.03 MB, and the test fails if it reaches 20 MB. Organ tests check sources and that parts exist in the model or are drawn by the page. Path tests check the camera rests on each step, never jumps, and that the words are gone before the body moves.

![Diagram titled Checked, not just claimed: 34 tests, fake clock, nothing to install, automated checks run them on every push to main and every pull request. Engine, 18 tests: every counter against its published daily figure, leap years, daylight saving, impossible birthdates rejected. Longevity, 6 tests: long stretches open, 10 years, a 60-year milestone life, sleep and wake, a 288,000-tick soak. Organs, 2 tests: every fact names a known source, every part is in the model or drawn by the page. Camera path, 8 tests: the camera rests on each step, never jumps, words fade before the body moves.](img/proof.png)

## The honest limits

Simple life-in-numbers calculators already exist, and Alive does not claim that idea is new. The difference is the companion: a body that moves in step with its own counters, a scroll journey into it, an explorer, milestones, a night rhythm, and a share card, all from a static folder with nothing sent anywhere.

The numbers are estimates from published averages for healthy adults, labelled *about*, and lifetime totals apply adult rates from the day you were born, which the page itself calls a good guess, not a record. It is wonder, not medicine, and the disclaimer on the page says so. And no web page can stop a browser or an operating system from sleeping, updating, or killing a tab. The guarantee here is narrower and real: however it was interrupted, reopening it shows instantly correct numbers, with your milestones and first-open date remembered.

Try it at [alive.sanoj.dev](https://alive.sanoj.dev). The code is MIT licensed (the font and anatomy keep their own licences, credited in the repo) at [github.com/d-sanoj/alive](https://github.com/d-sanoj/alive) if you want to see how any of it works, or host your own copy. It is a static folder. That is the whole deployment.

---
title: "How a page with no text animates"
slug: how-a-page-with-no-text-animates
date: 2026-12-02
description: "Except for one line, sanoj.dev has no body copy as text: every letter is a sum of sine waves, and the browser animates them from a circle into beads into letters."
tags: [sine-waves, animation, portfolio, canvas]
cover: img/cover.png
coverAlt: "Title card reading 'How a page with no text animates.' Below it, the word Sanoj drawn in yellow sine waves."
---

![Title card reading "How a page with no text animates." Below it, the word Sanoj drawn in yellow sine waves.](img/cover.png)

Open [sanoj.dev](https://sanoj.dev/) and the page greets you — "Good morning. I'm Sanoj." — and then the whole page arrives in pieces: a circle pops into beads, the beads fly to their places, and every letter grows out of its bead. What you are looking at is not text, in the usual sense. The body copy exists nowhere in the document as characters — except for one line, "(for accessible content click here)", which the page renders as real text. The rest is drawn, not typed: no font renders those words, and find-in-page cannot match them. Every letter is a sum of sine waves, drawn on a canvas. The home page, measured from a fresh build with this post on it, is 321 words, 1,622 letters, 58,145 sine terms — and this post is how that works, from the plain page to the animation, all of it read from the repository.

## A letter is a sum of sines

A letter on this site is a closed curve written as a complex Fourier series:

```
x(t) = sum a·cos(2πkt + p)
y(t) = sum a·sin(2πkt + p)
```

Each wave is one term, `[frequency, amplitude, phase]`, and nothing else about the shape is kept. The first term, `k = 0`, is the position — the centre the letter hangs from. Every other term is a wave bending that circle toward the letter. One wave is a circle; add the strongest waves one at a time and the circle becomes the letter.

The letters are hand-designed and stored in [`data/source/sine-glyphs.json`](https://github.com/d-sanoj/sine-portfolio/blob/main/data/source/sine-glyphs.json): 161 letters, 8,993 sine terms in total. Most also carry the gaps — the stretches of `t` where the pen only travels between strokes and nothing is drawn. Ten of the 161 have no travel stretches to record at all. The designer fits each letter by adding waves until the curve sits within 0.009 em of the hand-drawn path; that is why the counts differ so much. The letter 'o' stops at 12 waves. The letter 'A' goes all the way to 128.

How many waves a letter actually needs is its own question, and I measured it in a [previous post](/blog/how-many-sine-waves-does-a-letter-need/): the median letter meets the design tolerance at 16 waves, the worst needs 64. This post does not repeat that measurement. What it covers is what the site does with the letters once they exist: how the words become waves, and how the waves move.

## The words live once

The words live in exactly one place: [`apps/plain/index.html`](https://github.com/d-sanoj/sine-portfolio/blob/main/apps/plain/index.html), an ordinary HTML page of about 340 visible words — a greeting, a short introduction, two lists of things built and written, and links. That page is also the site's plain version, served at [/boring/](https://sanoj.dev/boring/), for anyone who needs real text. You only ever edit that page.

The build reads it as blocks — headings, bold, lists, links — and bakes the formatting in as sizes and line weights. The finished sine page contains no tags and almost no text. It contains the words as data: each word is a list of letters, each letter is its sine terms plus its gaps, and each letter's first term carries its position on the page. The one exception is the single line of real text, "(for accessible content click here)", stored as fragments alongside the words. The page's own note in the data file says it plainly: "lines > words > letters. A letter is one closed curve."

## The build measures a real browser

The obvious way to lay the words out would be to compute positions from the font metrics. The build does something more literal: it opens the plain page in a headless browser and records where the browser actually put every letter. That is the measure step, [`apps/measure`](https://github.com/d-sanoj/sine-portfolio/blob/main/apps/measure), and it saves two files, `data/generated/layout-wide.json` and `data/generated/layout-narrow.json` — one for computer-width screens, one for phones.

Measuring in a real browser means the sine page lines up exactly with the plain page: same line breaks, same spacing, same positions. It only re-runs when the page or the posts change — a hash in `data/generated/home-stamp.txt` decides — and if there is no measurement the build falls back to a flow layout of its own, which is only close. The greeting is measured too: "Good morning", "Good afternoon" and "Good evening" are three different strings by the visitor's clock, and each is measured per character.

From the measured layouts the build composes the finished sine pages, `data/generated/sine-page.json` and `sine-page-narrow.json` — the whole home page as wave data, 1,162,506 bytes for the wide one and 1,162,196 for the narrow one.

## Don't ship the page. Ship the recipe.

The finished pages are 2.32 MB between them. The site does not ship them. It ships the recipe and rebuilds the page in the browser:

![Four boxes in a row: plain page (apps/plain/index.html, the only place the words live), measure (a browser records where each letter sits, exactly), layouts + glyphs (71 letters, 3,691 terms, 210 KB shipped, not the 2.32 MB page), canvas (curves redrawn at load, in the browser, exactly).](img/pipeline.png)

:::describe
Four boxes in a row, left to right. Plain page: apps/plain/index.html, the only place the words live. Measure: a browser records where each letter sits, exactly. Layouts + glyphs: 71 letters, 3,691 terms, 210 KB shipped, not the 2.32 MB page. Canvas: curves redrawn at load, in the browser, exactly.
:::

The shipped files are the two measured layouts (68,356 and 68,429 bytes) plus `glyphs-used.json` — only the 71 letters the home page actually uses, 3,691 terms, 73,372 bytes. Total: 210,157 bytes, 9.0% of the finished pages. The figures in this post are from a fresh build of the site with this post on the home page — the same build the deploy runs — and the byte-for-byte check below was run on that build.

![Two horizontal bars: finished pages (wide + narrow), 2,324,702 bytes, a long red bar; shipped: layouts + 71 glyphs, 210,157 bytes — 9.0%, a short yellow bar.](img/sizes.png)

:::describe
Two horizontal bars. The first, finished pages (wide + narrow), is 2,324,702 bytes, a long red bar. The second, shipped: layouts + 71 glyphs, is 210,157 bytes — 9.0% — a short yellow bar.
:::

The rebuild is deterministic code, `Layout.fromLayout` in [`src/core/layout`](https://github.com/d-sanoj/sine-portfolio/blob/main/src/core/layout), and the repository proves it: [`scripts/check-compact.js`](https://github.com/d-sanoj/sine-portfolio/blob/main/scripts/check-compact.js) rebuilds the page from the layouts and the used glyphs and requires it to equal the finished page byte for byte. It is the same page, not a close one. The compact form is a download-size saving, not a quality trade — the waves are all there.

## What the browser gets

Here is the whole of the home page's HTML body, from [`apps/site/index.html`](https://github.com/d-sanoj/sine-portfolio/blob/main/apps/site/index.html):

```html
<div id="sine-loader" aria-hidden="true"></div>
<canvas id="c"></canvas>
<noscript><p style="color:#ebe8e1;font:20px sans-serif;padding:2rem"><a style="color:inherit" href="boring/">Open the plain version</a></p></noscript>
<!-- the code imports its parts as /core/... and /widgets/...; this makes those addresses relative to this page, so the site works
     wherever it is published (the root of a domain, or a folder like github.io/sine.portfolio/) -->
<script>
  /* remember that this visitor is on the sine version, so Home / Sanoj from the blog come back here */
  (function () {
    try { localStorage.setItem('sanoj-home', 'sine'); } catch (e) {}
  })();
</script>
<script type="importmap">{"imports":{"/core/":"./core/","/widgets/":"./widgets/"}}</script>
<script type="module" src="app/main.js"></script>
```

A loader div, a canvas, a noscript fallback, an inline script that remembers the visitor is on the sine version, an import map, and the module script. No body copy. The `<title>` and the meta description exist for the browser chrome and for search engines, and the noscript paragraph is the one piece of visible text in the file — it only shows when scripts are off, linking to the plain version. Everything you see with scripts on arrives as data and is drawn.

The drawing happens in three layers:

![Three boxes: canvas (moving) — the beads, and letters while they form; SVG (still) — a finished letter becomes a vector path; real text, faded in (opacity 0 → 1 once formed) — screen readers, keyboard, link anchors. Below: the page's own HTML holds no body copy — a loader div, a canvas, an import map, and scripts. The words arrive as wave data, not characters.](img/layers.png)

:::describe
Three boxes. Canvas (moving): the beads, and letters while they form. SVG (still): a finished letter becomes a vector path. Real text, faded in: opacity 0 → 1 once formed; screen readers, keyboard, link anchors. Below: the page's own HTML holds no body copy — a loader div, a canvas, an import map, and scripts. The words arrive as wave data, not characters.
:::

That third layer is the honest part of "no text". The page does carry real text in the DOM, and it is visible: the real-text layer starts transparent and fades in to full opacity once the sine letters around it have formed ([`RealTextView.show()`](https://github.com/d-sanoj/sine-portfolio/blob/main/apps/site/app/view/RealTextView.js), called unconditionally from `main.js`). It renders in Josefin Sans at the same size and colour as the sine letters, in the gaps the sine letters leave — so what you see reads as one page, not an overlay. The plain page marks the accessible pieces with `data-sine-real`; the measuring tool records where each piece sits; and `RealTextView` puts each piece at that place. There is exactly one such piece: the line "(for accessible content click here)". The plain page says it itself: "Fun fact: nothing you're reading is text except the line (for accessible content click here). Every letter, image, animation, line you see on this page is a sine wave." The links drawn in sine waves get anchors laid over them too, so the browser's own link behaviour works: right-click to open in a new tab, middle-click, keyboard focus. Those anchors carry no text of their own — only an `aria-label` with the link's words — so what you see is still only sine waves, plus that one line.

## The loader: a circle becomes a portrait, then a circle again

While the page data is still arriving, a loader covers the screen. It starts as a plain ring, and then it becomes a portrait — drawn from sine waves, colour fills included, each area forming from its own small circle — holds, dissolves, and does it again, until the page is ready. Then the portrait dissolves into a circle, and that circle is what the page divides into its letters.

The handover is literal: the loader resolves a promise with the circle, `{ x, y, r }` in page pixels, and the page's gather controller takes it from there. If there is nothing to load, or the visitor asked for no loader (`?noloader`), or prefers reduced motion, the loader removes itself at once and the page just starts.

## The gather: the circle pops into beads

This is the animation you actually see on arrival, and it changed recently: in [PR #53](https://github.com/d-sanoj/sine-portfolio/pull/53), merged December 1, the intro stopped fading and started breaking. The rule for the whole sequence is stated in the code itself: "Nothing fades: the ring becomes the beads, the beads are there from the start, and a letter appears at full strength the moment it starts forming."

![Animation: the word Sanoj forms. A circle squeezes, breaks into five beads, the beads fly along curved paths to their places, and each letter grows out of its bead. Still frame: the finished word Sanoj in yellow sine waves.](img/gather.gif){poster=img/gather-poster.png}

*Still frame: the finished word, Sanoj, in sine waves. The animation is a schematic of the real gather, rendered from the real glyph data with the site's own wave-adding rule, and timed to the site's constants: hold 0.14 s, beads set off over 0.8 s, each letter forms in 1.0 s after its bead lands.*

The sequence, from [`apps/site/app/model/Gather.js`](https://github.com/d-sanoj/sine-portfolio/blob/main/apps/site/app/model/Gather.js) and the numbers in [`apps/site/app/config.js`](https://github.com/d-sanoj/sine-portfolio/blob/main/apps/site/app/config.js):

1. **Hold, 0.14 s.** The circle draws in a little, to 93% of its radius — a breath before it pops.
2. **Break.** The ring does not fade away. It divides into arcs, one per bead, and each arc shortens and slides into its bead, so the ring *becomes* the ring of beads. One bead per letter, placed by direction around the ring so nothing tangles. Underlines, rules and headings are beads too — a line is born from a small circle that stretches out into the line once it lands.
3. **Fly.** Each bead sets off at its own random moment over 0.8 seconds, along its own curved path, and springs past its place and back — overshooting by 1.1 to 3.3 times its travel — so the beads pop into place one by one, like popcorn. A bead takes between 0.55 and 1.05 seconds to fly, swells as it goes, and a few beads are bolder in flight than at rest. The randomness is seeded, so the same page gathers the same way every time.
4. **Land and form.** The moment a bead lands, its letter starts forming from it, over 1.0 second. The page is finished when the last letter has formed.

Nothing in this sequence changes opacity. The arcs shrink instead of fading out, and the solid coloured discs the loader hands over shrink into the letters' rings instead of fading out. Every circle is fully opaque from the first frame. That is the whole point of the December change: the old intro burst out and faded, and the gather replaced it with no fading at all.

## A letter forms: waves arrive, strongest first

A letter forming is the same idea as the letter itself, played forward. The morph in [`src/core/animate/morph.js`](https://github.com/d-sanoj/sine-portfolio/blob/main/src/core/animate/morph.js) says it in its own comment: "the position plus the strongest waves, strongest first. One wave is a circle; each added wave bends it closer to the letter."

![Four panels of the capital letter S: at p = 0 it is a circle, the travel gap drawn faint; at p = 0.35 a bent stroke; at p = 0.7 nearly an S; at p = 1 the finished letter S.](img/forming.png)

:::describe
Four panels showing the capital letter S at increasing progress. At p = 0 it is a circle, the travel gap drawn faint. At p = 0.35 it is a bent stroke. At p = 0.7 it is nearly an S. At p = 1 it is the finished letter S.
:::

At progress `p` from 0 to 1, the number of waves on is `K = n^ease(p)` — one wave at the start, all of them at the end, with the next wave fading in instead of popping in. The letter starts as its own circle (its first wave), and the strongest waves arrive first. The stretches where the pen only travels are drawn faint while the letter forms, then fade away at the end — the one place fading is allowed, because it is a gap closing, not the letter disappearing. At `p = 1` the finished curve is traced once and cached, so a still letter is never re-added.

The same morph drives the portrait loader's curves, and the same rule drives the scroll animation: letters that come onto the screen form in 0.38 seconds, staggered over 0.1 seconds, flying in from 0.8 to 2.2 ems away. Press Space and the whole page plays again.

## After the gather: the canvas holds only what moves

Once a letter has formed and stopped, it leaves the canvas. It is shown instead as a vector path in an SVG laid over the page, in the same place, colour and line width — so it stays as sharp as real text at any zoom, pinch or screen. The canvas only ever holds what is moving: the beads, and letters while they form. A page standing still costs almost nothing to show.

The canvas itself is not as tall as the page — that would be tens of millions of pixels on a big screen, cleared and sent to the graphics card every frame. It is a band, the screen plus 360 pixels above and below, that follows the page as it scrolls, and it is never drawn sharper than 1.5 pixels per CSS pixel. The links work the way links should, even though they are drawn. Hovering one grows a word out of its underline — "click", or "boring text version" below the link to the plain page, or "click to copy" below the email address — in the same designed letters, forming over 0.65 seconds and going back in 0.3. The email address copies itself when clicked, and the word becomes "copied" until the pointer leaves. The hint words are precomputed by the build, like everything else.

## The catch

Four limits, stated plainly, because the no-text design has real costs.

First, find-in-page and text selection do not work on the body copy. The words are not in the document as text, so the browser cannot find them or select them. The only text find-in-page can match is the one real-text line, "(for accessible content click here)" — the link words exist only as `aria-label` attributes, which find-in-page does not match. That is what the plain version at [/boring/](https://sanoj.dev/boring/) is for — the same words, as real text, one click away — and it is why the accessible layer exists at all.

Second, the measurement is a build step with a precondition. Change the plain page and the layouts must be re-measured in a real browser before the sine page is rebuilt; the hash in `home-stamp.txt` enforces it, and the build refuses to continue if measuring fails. The site cannot be edited by hand in the generated data — there is nothing to edit there but numbers.

Third, the animation is optional by design, up to a point. Reduced motion skips the loader and the gather entirely, and the scroll-in animation too — but the letters still form once when the page loads. `?noloader` skips the loader. Space replays the page.

Fourth, the whole thing is deliberately small: no framework, no runtime dependencies, two dev dependencies — axe-core for the accessibility check and esbuild for minifying the scripts. The deploy is Cloudflare Pages from `main`: `npm ci && npm run build:dist`, output `dist`. The `dist` folder holds the sine site at the root, the plain site in `/boring/`, the blog in `/blog/`, and the shared code under `/core/` and `/widgets/`; the designer, the measuring tool and the dev server are never published. Every script gets a fingerprint of its contents in its address, so after an update a visitor never runs old code on new data.

The site is 17 stars on GitHub, and it is in two awesome lists of developer portfolios. None of that is the point of this post. The point is the mechanism: a page with no text is not a trick of hiding the text. The text was never there. The words live once, as plain HTML; the build measures where a real browser puts them; the letters are sums of sines; and the browser draws them — first as a circle, then as beads, then as letters, at full strength.

## Sources

- The site itself: [sanoj.dev](https://sanoj.dev/) (the sine page), and the plain version at [sanoj.dev/boring/](https://sanoj.dev/boring/).
- The repository: [`d-sanoj/sine-portfolio`](https://github.com/d-sanoj/sine-portfolio) — the files cited are all on `main`.
- The letters: [`data/source/sine-glyphs.json`](https://github.com/d-sanoj/sine-portfolio/blob/main/data/source/sine-glyphs.json) — 161 letters, 8,993 sine terms.
- The trace math: [`src/core/sine/series.js`](https://github.com/d-sanoj/sine-portfolio/blob/main/src/core/sine/series.js) — `trace()`, the sum of `[frequency, amplitude, phase]` terms.
- The morph: [`src/core/animate/morph.js`](https://github.com/d-sanoj/sine-portfolio/blob/main/src/core/animate/morph.js) — `shape()`, waves added strongest first.
- The gather: [`apps/site/app/model/Gather.js`](https://github.com/d-sanoj/sine-portfolio/blob/main/apps/site/app/model/Gather.js) and [`apps/site/app/controller/GatherController.js`](https://github.com/d-sanoj/sine-portfolio/blob/main/apps/site/app/controller/GatherController.js) — the circle breaking into beads, the no-fade rule.
- The drawing: [`apps/site/app/view/CanvasView.js`](https://github.com/d-sanoj/sine-portfolio/blob/main/apps/site/app/view/CanvasView.js) — the canvas band, the SVG stills, the gather rendering.
- The invisible text: [`apps/site/app/view/RealTextView.js`](https://github.com/d-sanoj/sine-portfolio/blob/main/apps/site/app/view/RealTextView.js) — the accessible pieces and the link anchors.
- The loader: [`src/widgets/loader/index.js`](https://github.com/d-sanoj/sine-portfolio/blob/main/src/widgets/loader/index.js) — the portrait, the dissolve into a circle, the handover.
- The build: [`scripts/build.js`](https://github.com/d-sanoj/sine-portfolio/blob/main/scripts/build.js) — measure, parse, compose, compact ship; [`scripts/check-compact.js`](https://github.com/d-sanoj/sine-portfolio/blob/main/scripts/check-compact.js) — the byte-for-byte proof; [`scripts/lib/dist.js`](https://github.com/d-sanoj/sine-portfolio/blob/main/scripts/lib/dist.js) — the `dist/` assembly and script fingerprinting.
- The origin story — the video about a game with no assets that started all of this — is [How I built a portfolio out of sine waves](/blog/how-i-built-a-portfolio-out-of-sine-waves/).
- The wave-count measurement this post builds on, not repeats: [How many sine waves does a letter need?](/blog/how-many-sine-waves-does-a-letter-need/) — the median letter needs 16 waves, the worst 64.
- The no-fade intro: [PR #53](https://github.com/d-sanoj/sine-portfolio/pull/53) — the loader's circle breaks into its beads instead of fading, merged December 1, 2026.

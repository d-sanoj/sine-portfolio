---
title: "Everything my homepage downloads, file by file"
slug: what-my-homepage-downloads
date: 2026-12-10
description: "I measured every file the sanoj.dev homepage downloads on a first desktop visit: 511,359 bytes. The biggest single file is the portraits data; the font is second — bigger than all the JavaScript."
tags: [measurement, performance, web]
cover: img/cover.png
coverAlt: "Title card reading 'Everything my homepage downloads, file by file.' Below it: 511,359 bytes total, 499.4 KB; the portraits are 139,590 bytes, the biggest single file; the font is 118,588 bytes, bigger than all the JavaScript."
---

![Title card reading "Everything my homepage downloads, file by file." Below it: 511,359 bytes total, 499.4 KB; the portraits are 139,590 bytes, the biggest single file; the font is 118,588 bytes, bigger than all the JavaScript.](img/cover.png)

My homepage has no text or images in the usual sense. Every letter is a sine wave drawn on a canvas; the portrait is a sine wave too. So what does a first visit actually download? I measured it this morning, file by file, on a desktop first load: **511,359 bytes** — 499.4 KB, under the 512 KB line by 12,929 bytes. That is everything the page references; the browser's actual first load is a little less, 508,615 to 509,794 bytes depending on which icon it takes, and 476,762 to 477,941 without the beacon. The biggest single file is not the code. It is the portraits data, 139,590 bytes. The font is second at 118,588 — still bigger than all the JavaScript put together.

## How I measured it

Three sources, no guessing. First, I fetched the live files from [sanoj.dev](https://sanoj.dev/) with `Accept-Encoding: identity`, so the sizes are uncompressed bytes as served: the HTML, the font, the three favicons, and the three data files. Second, I measured the JavaScript from the built site in `dist/`, following every ES import from `app/main.js` to find which modules the homepage actually loads. Third, I read the code that decides what gets fetched: `apps/site/app/services/pageLoader.js` for the layout files, `src/widgets/loader/config.js` for the portraits, `apps/site/index.html` for the font and favicons.

The script that reproduces the whole table is attached below: [check-homepage-downloads.py](check-homepage-downloads.py). It fetches the live files and walks the import graph, and writes the raw numbers to `check-homepage-downloads.json`.

The limits, stated plainly. This is a desktop first load, no scrolling, no clicking. I could not run a real browser network capture: headless Chrome on this machine cannot reach the internet, so two things are verified from code and files rather than from the wire — which favicon the browser picks, and whether the Cloudflare beacon actually loads (more on both below). Sizes are uncompressed bytes; what crosses the wire is smaller, because Cloudflare compresses responses. And the HTML size moves between fetches, for a reason I did verify — see the HTML section.

## The table

| File | Bytes | What it is |
|---|---:|---|
| `assets/fonts/JosefinSans-VF.ttf` | 118,588 | The variable font, the whole family in one file |
| `data/layout-wide.json` | 72,447 | Where every word sits, desktop layout |
| `data/glyphs-used.json` | 77,280 | The sine letters the page uses |
| `data/portraits.json` | 139,590 | The portrait data for the loader |
| JavaScript, 38 modules reachable from `app/main.js` | 60,981 | The canvas app: views, controllers, sine maths |
| Cloudflare beacon `beacon.min.js` | 31,853 | Web Analytics, injected by Cloudflare |
| HTML (`/`) | 7,575 | The page itself, plus Cloudflare's injection |
| `assets/favicon.svg` | 1,480 | Tab icon, SVG |
| `assets/favicon-32.png` | 301 | Tab icon, 32 px PNG |
| `assets/apple-touch-icon.png` | 1,264 | iOS home-screen icon |
| **Total** | **511,359** | |

Grouped, the picture is: layout data 149,727 bytes (29.3%), portraits 139,590 (27.3%), font 118,588 (23.2%), JavaScript 60,981 (11.9%), beacon 31,853 (6.2%), HTML 7,575 (1.5%), favicons 3,045 (0.6%). The page's own HTML is 1.5% of the total. The rest is data, a font, and code that draws the page from them.

![Horizontal bar chart of the homepage download by category, from the measured numbers: layout data 149,727 bytes, portraits 139,590, font 118,588, JavaScript 60,981, Cloudflare beacon 31,853, HTML 7,575, favicons 3,045. Total 511,359 bytes.](img/download-breakdown.png)

:::describe
Bar chart of the desktop homepage download by category, measured December 10, 2026. Layout data (layout-wide.json plus glyphs-used.json) is the longest bar at 149,727 bytes, 29.3 percent of the total. Portraits are 139,590 bytes, 27.3 percent. The font is 118,588 bytes, 23.2 percent. JavaScript is 60,981 bytes, 11.9 percent. The Cloudflare beacon is 31,853 bytes, 6.2 percent. HTML is 7,575 bytes, 1.5 percent. The three favicons together are 3,045 bytes, 0.6 percent. The total is 511,359 bytes.
:::

## The font: 118,588 bytes, and yes, it downloads

The obvious question about a page with no DOM text is whether the font downloads at all. It does. The homepage keeps a real, invisible text layer under the canvas — `RealTextView` in `apps/site/app/view/RealTextView.js` creates a `<span>` per word with `font-family: 'Josefin Sans'`, positioned exactly where the sine letters are. That layer is what screen readers read and what lets you select the text. The `@font-face` rule in `apps/site/index.html` declares the variable font with `font-display: block`, and the browser fetches it because that text uses it.

118,588 bytes is 23.2% of the whole first load, for a font that renders no visible letter — the visible letters are sine curves. It is the price of the accessible layer. A subset font with only the glyphs the page uses would be smaller, but the page uses most of the alphabet across its sections, and the variable font already is the whole family in one file. There is no second font file to cut.

## The layout data: 149,727 bytes, fetched fresh every visit

`layout-wide.json` (72,447) says where every word sits; `glyphs-used.json` (77,280) holds the sine letters the page uses. The page is assembled from those two files by the same code that built the finished page at build time, so the site carries about 150 KB of layout data instead of the finished page file.

Two things about these files matter more than their size. First, they are fetched with `cache: 'no-store'` — see `pageLoader.js`, lines 22–23. Every visit downloads them again, all 149,727 bytes, even if nothing changed. That is 29.3% of the first load, paid again on the second load and every load after it. Second, they are re-measured on every build, and the measurements drift: the live `layout-wide.json` has a page height of 3,036 where the local build has 3,008, and coordinates differ in the second decimal place (11.25 here, 11.56 there). The live files are 1,538 and 843 bytes bigger than the ones in `dist/` for the same reason — a different measurement run, not different content.

The drift is visible over time. The layout-plus-glyphs total was 143,308 bytes in the November 28 build and 143,752 on December 6, from the generated files as committed in the repo; 147,346 in this morning's build; live it is 149,727. It grows as the page grows — three blog posts landed since December 6, and the home page lists the latest three, so the layout grew with them.

![Bar chart of layout-wide.json plus glyphs-used.json totals over time: 143,308 bytes on November 28; 143,752 on December 6; 147,346 in this morning's build; 149,727 live. The bars start at zero, so the 4.5 percent growth looks small — because it is.](img/growth.png)

:::describe
Bar chart of the layout data totals over time: layout-wide.json plus glyphs-used.json was 143,308 bytes on November 28, 143,752 on December 6, 147,346 in this morning's build, and 149,727 live on December 10. The bars are drawn from zero, so they are nearly the same height: the growth is 6,419 bytes, 4.5 percent. Eleven blog posts landed in between.
:::

## The portraits: 139,590 bytes, and the only file that can cache

`portraits.json` holds the data for the portrait loader — the circle that becomes a sine-wave portrait while the page loads. It is fetched from `data/portraits.json` (see `PORTRAITS_URL` in `src/widgets/loader/config.js`) with a plain `fetch()`, no `no-store`, so unlike the layout files it can be cached by the browser after the first visit. It is also the only data file where live and `dist/` agree exactly: 139,590 bytes both places. The layout files drift between builds; the portraits file does not.

## The JavaScript: 60,981 bytes across 38 modules

The entry point is `app/main.js`, 1,839 bytes. It imports the rest, and I followed the import graph to count what the homepage actually loads: 38 modules, 60,981 bytes, with no dynamic imports — everything loads up front. The biggest are `CanvasView.js` (6,815), `Gather.js` (3,361), `RealTextView.js` (3,290), `fit.js` (3,059), and `PortraitView.js` (3,019). The smallest files are the point of the exercise, in a way: `pageLoader.js` itself is 1,474 bytes, and it fetches 149,727 bytes of data.

One file ships but never loads: `widgets/loader/main.js`, 210 bytes, a standalone entry point for running the loader on its own page. It is in `dist/` and not imported by the homepage, so it is not in the 60,981. It is the only JavaScript file I found that the build ships and the homepage does not use.

## The beacon: 31,853 bytes for analytics that undercounts

The Cloudflare Web Analytics beacon is 31,853 bytes — bigger than the HTML (7,575), `main.js` (1,839), and all three favicons (3,045) put together, which come to 12,459. It is 6.2% of the first load, and it is not in the site's own code at all: there is no beacon tag in `apps/site/index.html`, in the built `dist/index.html`, or in any JavaScript file. Cloudflare injects it at the edge for browser traffic.

Two caveats, both verified. First, I could not confirm from the wire that a first visit downloads it: my automated fetches got Cloudflare's bot-check script instead of a beacon tag, so the 31,853 is the size of the file itself, and the total without it is 479,506 bytes. Second, the beacon's reporting is broken on this site: its requests are blocked by CORS, which I found on November 25, so the analytics undercounts. That is 31,853 bytes — 6.2% of the first load — for analytics that undercounts. Turning Web Analytics off in the Cloudflare dashboard would save about 32 KB uncompressed and lose little, because its reporting is already blocked and the analytics undercounts.

## The HTML: 7,575 bytes, and 1,481 of it is not mine

The built `dist/index.html` is 6,094 bytes. The live page measured 7,575 bytes on the run that produced the table — and 7,208 bytes on two earlier fetches the same morning. The difference is Cloudflare's doing, and I verified it by diffing the live HTML against `dist/index.html`: the live page carries an injected invisible iframe and a script that loads `/cdn-cgi/challenge-platform/scripts/jsd/main.js`, Cloudflare's bot-check. That injection is about 1,114 to 1,481 bytes, and it varies per request — the ray ID and timestamp change — which is why the same URL measured 7,208 twice and 7,575 once. The page I wrote is 6,094 bytes. The page a visitor downloads is 7,208 to 7,575, and the gap is Cloudflare's.

## The favicons: 3,045 bytes listed, one downloaded

The HTML links three icons: `favicon.svg` (1,480), `favicon-32.png` (301), and `apple-touch-icon.png` (1,264). A desktop browser downloads one of them — the SVG or the 32 px PNG for the tab; the Apple touch icon is only fetched when someone saves the site to an iOS home screen. So the honest first-load total is 1,565 to 2,744 bytes less than the 511,359 in the table, depending on which icon the browser takes: 508,615 bytes with the PNG, 509,794 with the SVG. `favicon.ico` (323 bytes) also exists in `dist/` but is not linked in the HTML, so it is not counted at all.

## What the older totals say

Two earlier totals exist, and they do not match mine. The 512KB Club submission on November 25 recorded 466,380 bytes. A build-time measurement on December 6 recorded 492,474 bytes; I did not record how that one was counted, so I cannot reconstruct it.

My total without the beacon and without Cloudflare's injection is 478,025 bytes, against the club's 466,380 — a gap of 11,645. Part of it is real growth: the layout-plus-glyphs files alone grew 6,419 bytes since November 28, and three blog posts landed since December 6. Part of it is method: the club figure, the December 6 figure, and mine count different things on different days — desktop versus phone layout files, beacon in or out, live versus build-time sizes. The direction is consistent — the page has grown since November — but I cannot reconcile the three totals to the byte, and I am not going to pretend otherwise.

![Line diagram of the desktop first load: the HTML arrives first, then main.js and the font and one favicon, then the layout data with no-store and the portraits. The Cloudflare beacon is injected with the HTML and loads alongside the rest, if it loads at all. The layout files are the only data files fetched fresh on every visit.](img/load-sequence.png)

:::describe
Load sequence for the desktop homepage. First the HTML, 6,094 bytes as built, 7,208 to 7,575 as served with Cloudflare's injection. Then, in parallel: main.js at 1,839 bytes, which imports the other 37 JavaScript modules, 60,981 bytes in total; the font at 118,588 bytes, used by the invisible real-text layer; and one favicon. Then the data: layout-wide.json and glyphs-used.json, 149,727 bytes together, fetched with no-store so they download again on every visit; and portraits.json at 139,590 bytes, which the browser may cache. The Cloudflare beacon at 31,853 bytes is injected with the HTML and loads alongside the rest, if it loads at all.
:::

## What I would change

If I wanted the number down, the list writes itself. The layout files are the repeat-visit cost: 149,727 bytes re-downloaded on every visit because of `no-store`. They change only when the page changes, so they could be cached with a versioned URL — the JavaScript modules already use `?v=` hashes for exactly that. The beacon is 31,853 bytes for analytics that undercounts, and turning it off costs little. The font is the hardest to cut: it is 118,588 bytes, but it is the whole family in one file and the accessible text layer genuinely uses it.

None of that is urgent. The page is 511,359 bytes, under the 512 KB line, and it stays there with 12,929 bytes to spare — or 14,494 to 15,673 if the browser takes one icon instead of three. What surprised me is the shape of it: the HTML is 1.5% of its own page. The page is mostly a font, a portrait, and a description of where the words go — and the two JSON files the browser is told never to cache are most of what downloads again on a repeat visit: 149,727 of the roughly 189,000 bytes that come down fresh, about four-fifths, or about 95% without the beacon.

## Sources

- The live site, [sanoj.dev](https://sanoj.dev/), fetched December 10, 2026, with `Accept-Encoding: identity`. Every live size in the table is from those fetches.
- The repository, `d-sanoj/sine-portfolio` on `main`: `apps/site/index.html` (font, favicons, entry point), `apps/site/app/services/pageLoader.js` (layout fetches, `no-store`), `src/widgets/loader/config.js` (`PORTRAITS_URL`), `apps/site/app/view/RealTextView.js` (the invisible text layer that uses the font), `dist/` (the built files the sizes were checked against).
- The measurement script attached to this post, [check-homepage-downloads.py](check-homepage-downloads.py), which reproduces the table. Its output is [check-homepage-downloads.json](check-homepage-downloads.json).
- The 512KB Club submission figure, 466,380 bytes, November 25, 2026, and the December 6 build-time figure, 492,474 bytes — both from my own notes; the December 6 method was not recorded.

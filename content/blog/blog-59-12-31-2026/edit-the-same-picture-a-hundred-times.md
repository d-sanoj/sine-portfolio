---
title: "Edit the same picture a hundred times"
slug: edit-the-same-picture-a-hundred-times
date: 2026-12-31
description: "Alibaba's Qwen-Image-3.5, released December 30, is built to keep the parts of a picture you did not ask to change through more than a hundred edits, and to write transparent backgrounds directly."
tags: [image-editing, qwen, alibaba, transparency, ai]
cover: img/cover.png
coverAlt: "Title card reading: Edit the same picture a hundred times. Qwen-Image-3.5 says the parts you did not ask to change stay put, edit after edit. 500 wardrobe changes. Same smile, in Alibaba's own demo. Beside the text, five portrait frames labelled edit 0 to edit 500, the face identical and the outfit a different colour in each. Released December 30, 2026.."
---

![Title card reading: Edit the same picture a hundred times. Qwen-Image-3.5 says the parts you did not ask to change stay put, edit after edit. 500 wardrobe changes. Same smile, in Alibaba's own demo. Beside the text, five portrait frames labelled edit 0 to edit 500, the face identical and the outfit a different colour in each. Released December 30, 2026..](img/cover.png)
:::describe
The cover is an illustration, not a Qwen output. Five simple portrait frames show the same face with a different outfit colour in each, standing for a long chain of edits where only the clothes change.
:::

The Mona Lisa changes her clothes 500 times, and her smile stays where it was. That is one of the demo sequences in [Alibaba's launch post](https://www.alibabacloud.com/blog/qwen-image-3-5-from-generation-to-the-100th-edit_603950) for Qwen-Image-3.5, released on December 30. A handwritten letter grows one character at a time for 158 edits, and the opening words are still the opening words. A terrarium turns through every day of 2026, 365 edits, in the same fixed frame.

Anyone who has edited a picture with an AI tool knows why this is the headline. Ask for a small change — a different shirt, a cleaner background, one word fixed on a sign — and the tool often repaints the whole picture to do it. The face shifts a little. Lettering softens. A background detail you liked is quietly replaced by a similar one. Alibaba puts it plainly in the launch post: in the past, three to five edits could be enough for the face on a magazine cover to change or the lettering to blur.

Qwen-Image-3.5 is Alibaba's new model for making and editing images. A model here is the AI program itself, running on Alibaba's computers and reached over the internet, not something you download. The company says it can confine changes to the requested area and preserve what it calls pixel-level consistency elsewhere for more than a hundred rounds of editing. A pixel is one dot of colour in a picture. Alibaba calls this pixel-level consistency; the launch materials do not specify whether every untouched pixel value is guaranteed to remain identical.

That claim, if it holds in ordinary use, changes what an image editor is for. Editing stops being a fresh roll of the dice each time and starts behaving like editing a document, where changing one paragraph does not retype the rest of the page.

# The demo chains, and what they do not show

The launch post is built around chains: sequences where each edit starts from the result of the previous one. The labelled lengths are worth seeing together, because the variety is the point. Some chains test memory, some test whether it remembers where things are, and some test patience.

![Bar chart of the twelve demo chains Alibaba published, from 42 edits for a Sokoban game to 500 edits for dressing the Mona Lisa, with a note that these are vendor demos and the launch post publishes no drift measurement.](img/chains.png)
:::describe
Twelve horizontal bars show the length of each demo chain in Alibaba's launch post, from Sokoban at 42 edits through Baking with Dad at 100 and a handwritten letter at 158 to a year in a terrarium at 365 and dressing the Mona Lisa at 500.
:::

The Sokoban chain is the most interesting test of the twelve, and it is the shortest. Sokoban is a puzzle game where you push boxes onto marked squares. Each edit is a single arrow key, and whether the next move is possible depends on where every box ended up in the previous round. A model that repaints freely would lose track of the board within a few moves. Keeping a game board consistent for 42 moves is a different kind of evidence from keeping a smile consistent for 500 outfits, and in some ways a stronger one, because a wrong box position is easy to spot.

The letter chain tests something else: handwriting. Text is usually the first thing to dissolve when an image is repainted, because letter shapes have fine detail that a redraw approximates. Adding one character at a time for 158 edits while the first line stays put is exactly the failure mode the model is claiming to fix.

What the demos do not show is a number. Alibaba's launch post does not publish a measured drift figure — how much of the untouched area actually changes per round, on average, across many pictures. The chains are chosen by the vendor, so they show what the model can do on a good run, not what it does on yours. That gap is where a careful reader should hold judgement, and it is also measurable, which I will come back to below.

# Why repainting everything drifts

To see why confining an edit matters, it helps to measure the opposite. I made a small test picture — a house, hills, a sun, and two lines of text — and made 100 small edits inside one patch in the corner, one coloured dot at a time. I did it two ways.

In the first way, only the patch was touched. The rest of the picture was left exactly as it was, the way a careful human editor with a selection tool would work. In the second way, the same edits were made, but after every edit the whole picture was re-saved as a JPEG, the common photo file format that shrinks pictures by discarding some detail each time it saves. That second way stands in for any workflow where the whole image passes through a step that discards detail again and again. It is an illustration of the mechanism, not a measurement of Qwen-Image-3.5 or of any other AI editor, and I did not run Alibaba's model for this post.

![Animation of two copies of a test picture, a house by hills with the words Dear Maya, as 100 coloured dots accumulate in a marked patch in the corner. The left copy, where only the patch is touched, reports 0.0 percent of pixels outside the patch changed. The right copy, re-saved as a JPEG after every edit, reports 97.7 percent changed outside the patch.](img/drift.gif){poster=img/drift-poster.png}
:::describe
Two copies of the same test picture sit side by side while a counter runs from edit 0 to edit 100. Coloured dots fill a yellow-outlined patch in the lower right of each. Under the left copy the label reads only the patch touched, pixels outside the patch changed 0.0 percent. Under the right copy it reads whole image re-saved, pixels outside the patch changed 97.7 percent. The two pictures look almost identical; the difference is in the pixel values, not the appearance.
:::

*Still frame: edit 100 of 100 in both copies. The animation counts up through the edits while the dots fill the patch.*

The result is lopsided in an instructive way. Touching only the patch changed 0% of the pixels outside it, which is true by construction. Re-saving the whole picture changed 97.7% of the pixels outside the patch — and almost all of that happened on the very first save. After one round, 97.7% of the untouched area already held slightly different values. At the measured checkpoints from round 3 to round 100 the share stayed at about 97.7%; the change deepened instead, with the average difference outside the patch creeping from 1.00 to 1.05 on a 0-to-255 scale, and the largest single-channel difference measuring 79 after the first save and 78 at edit 100, near sharp edges like the text.

![Line chart showing the share of pixels outside the edited patch that changed across 100 edits. The whole-image JPEG re-save line sits at about 97.7 percent from the first edit onward. The only-the-patch-touched line sits at 0 percent throughout.](img/drift.png)
:::describe
A chart with edits from 0 to 100 along the bottom and percent of pixels changed outside the patch up the side. The red line for whole-image JPEG re-saving jumps to about 97.7 percent at the first edit and stays there. The green line for touching only the patch stays at 0 percent for all 100 edits.
:::

Two lessons carry over to AI editing. First, a workflow that rewrites the whole picture every round does not need many rounds to touch everything; one round is enough to change nearly every pixel, even when the picture still looks the same. Second, the damage that matters is not the average. A mean difference of about 1 in 255 is invisible. The largest differences sit on edges and lettering, which is exactly where a face changing or text blurring shows up first. When Alibaba says three to five edits used to be enough, this is the arithmetic underneath: each repaint is small, but it lands on the details you were trying to keep.

The measuring script is a download at the end of this post, [edit_drift.py](edit_drift.py), with its output in [results.json](results.json). It also works on your own pictures: give it the first and last frame of any edit chain and the rectangle you meant to edit, and it reports what changed outside that rectangle. That is the test I would run on Qwen-Image-3.5's output before building a workflow on the hundred-edit claim, and it is the test Alibaba's launch post does not report.

# The other half: pictures with no background

The second headline feature is transparency. Most AI image tools produce a rectangle of pixels, background included. If you want a product photo on your own page, a logo, or a game character, you then cut the subject out with another tool, and the cut-out edge often carries a fringe of the old background with it.

Qwen-Image-3.5, Alibaba says, writes RGBA images directly. RGBA means each pixel stores red, green, blue and alpha, where alpha records how opaque that pixel is, from fully transparent to fully solid. The model can generate a subject on a transparent background, extract a subject from a photograph, or edit an asset while keeping its background transparent. The launch post points at the hard cases: light through a glass teapot, fine hairs around a cat's ears, the glow around a game effect. Those are places where a simple cut-out fails, because the edge is partly see-through rather than a clean line.

![Three panels showing the same blue teapot illustration. On a checkerboard marking transparency it sits cleanly. On a white background it also looks clean. On a dark page the version with a white edge shows a bright white outline around the teapot body.](img/transparency.png)
:::describe
Three panels show one blue teapot. The first sits on a grey checkerboard, the usual sign of a transparent background, with no outline. The second sits on white, also clean. The third sits on a dark navy page and the teapot body carries a thick white edge, showing what a cut-out from a white background looks like when placed somewhere dark.
:::

There is a condition worth knowing before you plan around both features at once. Alibaba's [developer guide](https://www.alibabacloud.com/help/en/model-studio/qwen-image-edit-guide) describes two switches. For edit chains, you set `consistent_edit` to true, send the previous image with each new instruction, and leave the transparency switch off. For a transparent PNG, you set `force_rgba` to true and leave `consistent_edit` off. In other words, the guide treats long consistent chains and forced transparency as two modes rather than one combined mode. A practical workflow follows from that: finish the chain of edits on a normal image first, then ask for the transparent version at the end.

# Ten references, and text in dozens of languages

Two further capabilities round out the release. The model accepts up to 10 reference images in one request — a person, a coat, sunglasses, a staircase, each from a separate picture — and Alibaba says it preserves the distinctive features of each while bringing scale, perspective and lighting into alignment. One demo uses all ten slots on five dogs and five party hats. For product photography and advertising, where a shot is assembled from parts, that is the difference between describing a scene and supplying it.

The model also renders text in dozens of languages, including Chinese, English, Japanese, Korean, Spanish, Portuguese, German, French, Arabic and Hindi, according to the launch post, and can adapt one design across markets, adjusting layout when a language runs longer or reads in a different direction. Text inside images has been a weak point of image models for years, so this is a claim to test with your own words rather than take from a demo, but it is aimed at real work: posters, packaging, signs and menus.

# What it costs, and what is not known

Qwen-Image-3.5 is available through Alibaba Cloud Model Studio, the company's hosted service for running models, where you pay per image. Alibaba's [model page](https://www.alibabacloud.com/help/en/model-studio/qwen-image-3-5) lists, for Singapore under the International deployment scope, an input price of $0.008 per image and output prices of $0.012 per 1K image and $0.024 per 2K image. A hundred-edit chain at 1K therefore costs exactly $2.00 in image fees at those rates, counting one input and one output per round, before any other charges. That is cheap enough that the interesting question is not the price of a chain but whether the chain holds.

What is not known yet is the part the demos cannot answer. The launch post publishes no drift measurement, and I found no independent long-chain test in the launch materials checked for this post. Alibaba presents it as a hosted Model Studio service; the launch materials checked offer no downloadable version to run on your own computer. The consistency claim is Alibaba's, shown in Alibaba's sequences. The mechanism it describes — confine the change, preserve the rest — is the right mechanism, and the measurement above shows why it matters. Whether this model delivers it on your pictures is now a testable question, and the test is short: take a picture with a face and some lettering, make twenty small edits that should not touch either, and measure what changed outside the areas you asked about.

If the answer comes back near zero, image editing gains something it has mostly lacked: a memory. The picture you started with is still in there at edit a hundred, not just a good likeness of it.

# Downloads and sources

- [edit_drift.py](edit_drift.py) — the measuring script. Run it with no arguments to repeat the hundred-edit test, or give it the first and last image of your own edit chain with `--patch x0 y0 x1 y1` to measure drift outside the edited area. The two images must be the same size; the script compares red, green and blue values and does not measure changes in transparency. Needs the Python libraries Pillow and NumPy.
- [results.json](results.json) — the numbers from the run in this post.

Sources, checked December 31, 2026:

- Alibaba, [Qwen-Image-3.5: From Generation to the 100th Edit](https://www.alibabacloud.com/blog/qwen-image-3-5-from-generation-to-the-100th-edit_603950) — release, demo chains and their lengths, transparency, references and languages.
- Alibaba Cloud, [Generate and edit images with Qwen](https://www.alibabacloud.com/help/en/model-studio/qwen-image-edit-guide) — the `consistent_edit` and `force_rgba` switches and how each mode is used.
- Alibaba Cloud, [qwen-image-3.5 model page](https://www.alibabacloud.com/help/en/model-studio/qwen-image-3-5) — pricing and availability through Model Studio.

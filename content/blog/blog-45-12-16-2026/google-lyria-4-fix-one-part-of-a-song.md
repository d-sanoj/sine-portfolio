---
title: "Google's new music AI lets you fix one part of a song. I did the maths on editing it."
slug: google-lyria-4-fix-one-part-of-a-song
date: 2026-12-16
description: "Lyria 4, announced December 15, plans a song first and then lets you change just the chorus, one instrument, or one lyric line. I priced what that editing costs."
tags: [ai, music, google, creativity]
cover: img/cover.png
coverAlt: "Title card reading: Fix the chorus. Keep the rest of the song. Google's Lyria 4 plans a song first, then edits one part at a time. Six boxes show Intro, Verse, Chorus, Verse, Bridge, Outro, with Chorus highlighted and labelled edit only this. Stats: 45 seconds to 5 minutes, one song planned section by section; $0.10 per request, and every edit is another request; your hum in, it builds the track around your recording."
---

![Title card reading: Fix the chorus. Keep the rest of the song. Google's Lyria 4 plans a song first, then edits one part at a time. Six boxes show Intro, Verse, Chorus, Verse, Bridge, Outro, with Chorus highlighted and labelled edit only this. Stats: 45 seconds to 5 minutes, one song planned section by section; $0.10 per request, and every edit is another request; your hum in, it builds the track around your recording.](img/cover.png)

You know the frustration if you have ever made a song with AI. You type what you want, it gives you a track, and most of it is good. The verse is lovely. The singer sounds right. But the chorus falls flat, or one lyric line is silly. So you generate again, and this time the chorus works but the verse you loved is gone. You are not editing. You are rolling dice until every part happens to be good at the same time.

On December 15, 2026, Google announced [Lyria 4](https://blog.google/innovation-and-ai/models-and-research/google-deepmind/lyria-4/), its newest music model, built, in Google's words, to work like a collaborator in the studio. The change that matters is simple to say: it plans the song first, then lets you change one part at a time while keeping the rest. Fix the chorus. Keep the verse.

I did not pay to run it, so this post is an investigation, not a listening test. I read Google's two announcement posts and its pricing page, then did my own maths on the question the announcement does not answer: what does editing a song this way actually cost, and is it cheaper than starting over? The script and numbers are downloads at the end: [lyria_edit_maths.py](lyria_edit_maths.py) and [results.json](results.json).

## First a plan, then the music

Most AI music tools go straight from your words to sound. Lyria 4, Google says, first maps out a structured outline of the song: the sections from intro to outro, the tempo (BPM means beats per minute, how fast the song goes), which instruments play where, the style, and the lyrics, for tracks from 45 seconds up to five minutes. Only then does it generate the audio.

![Diagram titled First a plan. Then the music. Six rows show an example song plan: 0:00 Intro, soft piano, 92 BPM; 0:20 Verse 1, singer enters, drums stay low; 0:55 Chorus, full band, the hook line; 1:30 Verse 2, same tune, new words; 2:05 Bridge, strip it back, one guitar; 2:35 Outro, chorus fades out. Caption: Example plan, drawn by me. Times and words are made up to show the shape.](img/plan.png)

That plan is the whole trick. Because the song exists as a list of named, timed parts before it exists as sound, you can point at one part and say change this. Google says you can rework a specific section, rewrite a lyric line while keeping the melody, or reshape one instrumental passage, while the rest of the song stays unchanged. It is the difference between editing a document paragraph by paragraph and retyping the whole essay every time you spot a bad sentence.

Google also says the model understands songs the same way in reverse: given a track, it breaks it into timed sections and identifies the instruments, transitions, tempo, styling, and lyrics in each part. That is what makes editing your own recordings possible, which is the next part.

## Start from a hum, not a paragraph

Songs rarely start as a written description. They start as a sound in your head. Lyria 4 lets you upload your own recording, a drum beat, a guitar loop, a vocal take, or a hummed melody, and builds around it. Google says you can layer new instruments or vocals around a single uploaded layer one by one, generate a full track anchored to your clip, turn a hummed melody into an instrument, or start from a voice recording and generate an original song in that vocal style.

There is a catch in where you use it. In [Google Flow Music](https://blog.google/innovation-and-ai/models-and-research/google-labs/introducing-lyria-4/), Google's studio app for musicians, the full set works today, including uploading your singing. Through the Gemini API, which is the way developers connect their own software to Google's models, uploads are instrumental only for now, with vocal uploads coming soon, Google says. In the Gemini app it is an early preview for eligible Google AI Ultra subscribers, and editing arrives there later. It is also rolling out in YouTube's Dream Track for soundtracks. So the headline feature, editing, is in Flow Music, the API, and AI Studio first, not everywhere at once.

## Layers you can swap

Musicians call one layer of a song a stem: just the voice on its own, just the drums, just the guitar. In a normal recording studio, stems are separate tracks you can mute, replace, or redo without touching the others. AI songs usually arrive as one finished mix, with everything baked together.

![Diagram titled One song, separate layers. Four rows show Voice, Drums, Guitar, and Bass, each with its own waveform. Guitar is highlighted and labelled swap this one; the others are labelled keep. Caption: Swap the guitar. The voice you liked stays exactly as it was.](img/stems.png)

Google says Lyria 4 can extract, swap, or re-orchestrate individual stems, meaning replace one instrument around the vocals, or make a cover that keeps the singing and replaces the backing band. It can also flip a whole track into a new genre, and translate lyrics into English, Spanish, French, Italian, Portuguese, or Japanese while keeping the singer's voice, melody, and rhythm. Tracks render at 48 kHz, which is studio-quality audio resolution, roughly the detail level of professional recordings.

![Animation titled The old way vs the edit. Top row, labelled Start over: six section boxes, and after regenerating to fix the chorus, the intro and bridge have changed too. Bottom row, labelled Edit one part: only the chorus box is highlighted. Caption: Only the chorus changes. The rest stays.](img/edit.gif){poster=img/edit-poster.png}

*Still frame: two rows of song sections. In the top row the intro, chorus, and bridge all changed after regenerating. In the bottom row only the chorus is highlighted, because only it was edited.*

## The maths: editing is not cheaper, and that is fine

Here is the part worth pricing. On the Gemini API, Google's [pricing page](https://ai.google.dev/gemini-api/docs/pricing) lists Lyria 4 at $0.10 per request on the paid tier, with no free tier, and a footnote that matters: billed per request, including each editing turn. Blocked requests are not billed. So a song costs 10 cents, and fixing the chorus costs another 10 cents, exactly as much as generating a whole new song. My script prices a few sessions from that one number.

![Bar chart titled Every fix costs as much as a new song. One song with no edits: $0.10. Song plus one fix: $0.20. Song plus three fixes: $0.40. Song plus ten fixes: $1.10. A ten-song album with three fixes each: $4.00. Caption: A one-word lyric fix and a whole new song are both one request, 10 cents.](img/cost.png)

A song with three rounds of fixes is four requests, $0.40. A ten-song album with three fixes per song is 40 requests, $4.00. A hundred songs edited that way is $40. The previous model, Lyria 3.5, is $0.08 per song on the same page, so Lyria 4 is a 25 percent price rise per request. Length does not change the price: a five-minute song and a 45-second song are both one request, which works out to about 2 cents per minute of music at full length and about 13 cents per minute at the shortest.

Is editing cheaper than regenerating until everything is right at once? I ran a toy model to check, and I am labelling it a toy because the numbers in it are made up to show the shape of the problem. Imagine a song with six sections, and imagine each section has, say, an 80 percent chance of coming out the way you want in a one-shot generation. The chance all six are right at the same time is 0.8 multiplied by itself six times, about 26 percent, so you would expect to generate about 3.8 songs to get one where everything works, about $0.31 at the old model's price. Editing instead is one generation plus up to six section fixes, at most seven requests, $0.70, if each fix lands first time. On pure dollars, dice-rolling can be cheaper.

That sounds like an argument against editing, but it misses what you are buying. Regenerating does not keep the verse you loved; each new roll is a different song, and the toy model pretends sections are independent coin flips, which real songs are not. Editing buys control: the good parts stay fixed while you fix the bad part, the same reason writers edit drafts instead of rewriting from a blank page. Ten cents a fix is a fair price for that. The honest catch is the flat rate: a one-word lyric fix costs the same 10 cents as a brand-new five-minute song, so small tweaks are where the meter feels steepest.

## What to watch

Google is plain about the limits. Very short tweaks inside a dense mix, fine-grained mixing adjustments, complex changes of time signature (the pattern of beats in a bar), and lyric pronunciation in some languages are still improving, Google says. Every generated or edited track carries a SynthID watermark, an inaudible marker that anyone can check in the Gemini app or Google's detection portal, so the music can be identified as AI-made. Google says the model was trained on materials YouTube and Google have a right to use, and that naming an artist in a prompt is treated as broad inspiration, with filters checking outputs against existing content. Those are Google's claims; I found no independent listening test yet, and the announcement publishes no benchmark or artist payment terms, so how good the edits sound, and how musicians get paid, are still open questions.

The direction is the breakthrough, whichever way those answers land. AI music started as a slot machine: type, pull, hope. A model that plans the song, accepts your hum as the starting point, and lets you fix one section or swap one instrument is a studio tool instead. The price of a fix is the same as the price of a song, and after doing the maths, I think that is the right trade: you are not paying to save money, you are paying to keep the parts that already work.

Downloads: [lyria_edit_maths.py](lyria_edit_maths.py) (the maths in this post) and [results.json](results.json) (the numbers it produces).

Sources: Google DeepMind, "Lyria 4: AI music generation and co-production", December 15, 2026; Google Labs, "Introducing Lyria 4 in Google Flow Music", December 15, 2026; Gemini API pricing page, Lyria 4 section, checked December 16, 2026.

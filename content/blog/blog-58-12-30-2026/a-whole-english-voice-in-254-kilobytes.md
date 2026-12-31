---
title: "A whole English voice in 254 kilobytes"
slug: a-whole-english-voice-in-254-kilobytes
date: 2026-12-30
description: "Kanti Tiny is an open English text-to-speech voice that fits in 260,241 bytes, engine included, and runs on small chips with no cloud. Here is where the bytes go, and when a voice beats recordings."
tags: [speech, text-to-speech, embedded, esp32, open-source]
cover: img/cover.png
coverAlt: "Title card reading: A whole English voice in 254 kilobytes. Kanti Tiny: voice, engine, dictionary and rules, 260,241 bytes, no cloud, open under Apache-2.0. A yellow waveform sits inside a chip outline, beside the sentence: Ari's fig cuttings, minus three degrees."
---

![Title card reading: A whole English voice in 254 kilobytes. Kanti Tiny: voice, engine, dictionary and rules, 260,241 bytes, no cloud, open under Apache-2.0. A yellow waveform sits inside a chip outline, beside the sentence: Ari's fig cuttings, minus three degrees.](img/cover.png)

"Ari's fig cuttings, minus three degrees."

Nobody recorded that sentence. Nobody could have. The name was typed into a device after it left the factory, by someone the factory never met. A gadget that speaks usually handles this moment in one of two ways: it plays recordings it shipped with, which cannot contain a name it has never seen, or it asks a server in the cloud — someone else's computer, reached over the internet — to make the sound. A small chip in a greenhouse, a pump controller, a washing machine may have neither the storage for a library of recordings nor a network connection at all.

That is the gap [Kanti Tiny](https://kantiai.com/) is built for. It is an English text-to-speech voice — software that turns written words into spoken sound — that fits in 260,241 bytes, about 254 kilobytes, with the engine included. A byte is the basic unit of computer storage; a kilobyte here is 1,024 bytes, so the headline number is the same count in friendlier units. For scale, that is smaller than many single phone photos. The code and the voice are open under the Apache-2.0 licence, which means you may use them in a product you sell, shipping the project's notice and dictionary licence files with it, and the [repository](https://github.com/kantiai/kanti-tts) appeared on GitHub on December 27. You can type a sentence on the project's page and hear it made in your own browser, with the text staying on your device, according to the project.

This post follows the bytes. Where do 260,241 of them go? What does a voice this small buy that recordings do not? And what has actually been measured on real chips, as opposed to estimated? The figures below are Kanti's published numbers, checked against its repository and project page on December 30, plus arithmetic of my own that you can rerun from the downloads at the end.

# Where the bytes go

A speaking program needs three kinds of thing. It needs to know how words sound: a dictionary and rules that turn letters into the sounds of English. It needs a voice: the learned numbers, called weights, that shape those sounds into something a person recognises as speech. And it needs the engine: the program code that runs the other two. Most voices count only one of these when they advertise a size. Kanti counts all of them, which is what makes the number worth following.

![Stacked bar showing where Kanti Tiny's 260,241 bytes go: voice weights 189,893 bytes (73.0 percent), dictionary and rules data 35,440 (13.6 percent), word-rule code 19,791 (7.6 percent), engine code 12,700 (4.9 percent) and lookup tables 2,417 (0.9 percent).](img/bytes.png)

:::describe
One horizontal bar is split into five coloured parts. The yellow part, voice weights, takes almost three quarters of the bar at 189,893 bytes. Next is dictionary and rules data at 35,440 bytes, then word-rule code at 19,791, engine code at 12,700, and a thin white sliver of lookup tables at 2,417. The five parts add up to 260,241 bytes, the size Kanti reports for a build for the ESP32-S3 chip.
:::

The weights are 73.0% of the total. That is the neural part: a neural network is a program made of numbers that were adjusted during training until its output sounded like speech, and those numbers are what you ship. The dictionary and word rules together are about a fifth of the total — 35,440 bytes of data plus 19,791 bytes of code — and they matter more than their size suggests. A voice that only had weights would still need to know that "fig" and "degrees" are pronounced the way they are, and what to do with a name it has never seen. Kanti says its dictionary is built from the [CMU Pronouncing Dictionary](http://www.speech.cs.cmu.edu/cgi-bin/cmudict), a long-standing public list of how English words sound, with rules for words the dictionary does not contain. There is no separate pronunciation program to install; the words-to-sounds step is inside the 254 kilobytes.

The lookup tables, precomputed answers the engine reads instead of working out each time, are the smallest part at 2,417 bytes. The engine code itself is 12,700 bytes. The whole thing is written in plain C99 — C is the programming language most small chips speak, and C99 is a widely supported version of it — and it allocates no memory while it runs, meaning it does not ask the system for extra workspace mid-sentence. It needs about 0.5 megabytes of working memory, the short-term memory a chip uses while calculating, and its build for the ESP32-C3, a cheap Wi-Fi chip found in many smart-home gadgets, needs 287 kilobytes and no extra memory chip. The output is 24 kHz mono sound: 24,000 samples a second in one channel, a sample being one measurement of the sound wave. That is the same sample rate many voice assistants use, and well above old telephone quality.

![Animation of four steps: a sentence nobody recorded, words becoming sounds through a dictionary and rules, learned weights shaping the voice, and sound coming out at 24,000 samples a second.](img/pipeline.gif){poster=img/pipeline-poster.png}

:::describe
Four boxes light up in turn: text, sounds, weights, speech. The captions read: a sentence nobody recorded; words become sounds, dictionary first, then rules for new words; learned numbers shape the voice, 189,893 bytes of weights; sound comes out, 24,000 samples a second, mono. A yellow waveform appears under the boxes in the last step.
:::

*Still frame: all four boxes lit, with the waveform under them. The animation lights one step at a time, from text to speech.*

# Smaller than the alternatives, by their count

Kanti publishes a comparison against three other ways of making a device speak, counting selected speech files and tables for each, with program code, embedded word lists, browser text preparation, supporting libraries and working memory excluded for all four. That exclusion is worth stating plainly, because it is a different count from the headline: for Kanti it means 227,750 bytes of speech data, the weights, lookup tables and pronunciation data, without the 32,491 bytes of code. On that basis, eSpeak NG, a rule-based voice with no neural network, counts 827,481 bytes; Flite SLT, an older statistical voice, 3,509,139; and KittenTTS Nano, a small neural voice, about 24.69 million. Those are Kanti's counts, from its own comparison page, and a different counter could draw the lines differently. The arithmetic on them is mine: eSpeak NG's speech data is about 3.6 times Kanti's, Flite's about 15.4 times, and Nano's about 108 times.

![Bar chart of speech data for four systems on one linear scale: Kanti Tiny 0.23 megabytes, eSpeak NG 0.83, Flite SLT 3.51 and KittenTTS Nano 24.69, with code excluded for all four.](img/compare.png)

:::describe
Four horizontal bars on one linear scale. Kanti Tiny's bar is a thin yellow sliver labelled 0.23 megabytes. eSpeak NG reaches 0.83, Flite SLT 3.51, and KittenTTS Nano runs most of the width of the chart at 24.69 megabytes. The count is selected speech files and tables with code excluded, as Kanti reports it.
:::

Size is not the same as quality, and the project says so itself. Kanti states that none of the four voices in its comparison has been through its blind listening test yet — a test where listeners rate clips without knowing which system made them — so every listening score on that page is unrated. What the page does offer is matched-loudness clips of the same sentence from each system, so you can listen and judge with your own ears. That is the right kind of evidence to publish alongside a size claim, and it is also the limit of what can be said today: the byte counts are exact, the sound is for you to hear, and no independent listening result exists yet.

# When a voice beats recordings

Here is the arithmetic that decides whether a voice like this is worth its bytes. Suppose instead you record phrases in advance. At Kanti's own output settings — 24,000 samples a second, two bytes per sample — one second of raw, uncompressed speech is 48,000 bytes, so the whole 260,241-byte voice is the size of about 5.4 seconds of raw recording. Compression changes the picture a lot. At 32 kilobits a second, a modest rate for clear speech, one second is 4,000 bytes and the same 260,241 bytes hold about 65 seconds of recorded phrases. If your device only ever says twenty fixed things, recordings are smaller, simpler and sound exactly as recorded. Kanti's own page makes this point: if you know every phrase in advance, ship recordings.

The crossover comes when the phrases stop being fixed. A two-second phrase at that rate is 8,000 bytes, so about 33 recorded phrases cost as much storage as the entire voice — and the 33rd phrase, the one with a new room name or a person's name in it, cannot be recorded at all, because nobody knew it was coming. The voice does not grow when the sentence changes. "Probe two, minus three degrees" and "Ari's fig cuttings, minus three degrees" cost the same 260,241 bytes, and so does every sentence after them. That is the real trade: recordings spend storage per phrase, a voice spends it once and accepts whatever sentence arrives.

![Animation comparing a fixed 260,241-byte voice against recorded two-second phrases accumulating at 8,000 bytes each, passing the voice at about 33 phrases and reaching 320,000 bytes at 40 phrases.](img/phrases.gif){poster=img/phrases-poster.png}

:::describe
Two bars. The top bar, labelled Kanti Tiny, any sentence, stays fixed at 260,241 bytes. The bottom bar grows as recorded phrases are added: 8 phrases at 64,000 bytes, 16 at 128,000, 24 at 192,000, 32 at 256,000, then 40 at 320,000, where it turns red and passes the voice. The caption notes that about 33 phrases in, recordings pass the engine, and each new name needs a new recording.
:::

*Still frame: 40 recorded phrases at 320,000 bytes, past the fixed 260,241-byte voice. The animation adds phrases eight at a time.*

# What has run on real chips

A voice that fits still has to keep up. Kanti reports speed as seconds of work for each second of speech: below 1, the chip makes speech faster than you hear it; above 1, you wait. Two boards have been measured on real hardware. On an ESP32-P4 with extra memory, it needs 0.5 seconds of work per second of speech, using two processor cores and the chip's vector unit, a part of the processor built for doing many small calculations at once; that measurement came from a contributor running it on their own board, and all 50 of the project's test sentences matched the desktop build sample for sample. On the cheaper ESP32-C3, one core and no extra memory, it took 9.96 seconds to make "Hello, I am Kanti," which is 1.65 seconds of speech — about 6 seconds of work per second of speech, so expect a pause before each line. The project is plain about this: its film of the C3 speaking has the waiting cut out.

The board the voice is designed for, the ESP32-S3 N16R8, the version with 8 megabytes of extra memory, has so far been tested in an emulator — software that imitates the chip — where the output matched the desktop build and the speed is estimated at 0.56 to 0.97 seconds of work per second of speech on two cores. That is an estimate, not a measurement, and the distinction is exactly the kind that matters before designing a product around a number. Several smaller boards do not have the roughly 0.5 megabytes of working memory the current code needs, and the project lists them as needing more memory rather than leaving you to find out.

![Bar chart of seconds of work per second of speech: ESP32-P4 measured at 0.5, ESP32-S3 N16R8 estimated at 0.56 to 0.97, and ESP32-C3 measured at 6.0, against a real-time line at 1.](img/boards.png)

:::describe
Three bars against a yellow line at 1, labelled real time. The ESP32-P4 bar, measured, stops at 0.5, left of the line. The ESP32-S3 N16R8 bar, an emulator estimate, runs from 0.56 to 0.97, still left of the line. The ESP32-C3 bar, measured, runs far past the line to 6.0. Below 1 the chip keeps up with speech; above it, you wait.
:::

# The limits, in the open

Kanti Tiny is English only, one voice. Common words are right far more often than rare ones: in Kanti's own tests, about 1 in 5 rare words and more than 1 in 3 rare names came out wrong, and the suggested fix is to respell the word the way it should sound. Numbers, prices, times, dates and measurements are read as words, and the browser demo shows you the words it is about to say so you can correct a reading before it speaks — a sensible guard, since a label like "Room 4C" and a temperature like "60C" use the same letters to mean different things. The voice was trained on about 11 hours of speech the team generated with a larger open speech model, Ming-3.0-tts-0.5B, then filtered and aligned themselves, with sentences drawn partly from their own collection of things devices say and partly from Wikipedia. A larger sibling, Kanti Small at 5.4 megabytes, can be heard on the project page, with its open weights promised in the coming days; it is not part of the 254 kilobytes.

None of that dims the shape of the thing. For years, a device that could say a sentence nobody had recorded needed either a network connection or megabytes of storage. A complete English voice — dictionary, rules, weights and engine, counted honestly — now fits in the space of about five seconds of its own raw output, runs offline on chips that cost a few dollars, and can be shipped in a product under a permissive licence. Whether it sounds good enough for your device is a listening question, and the clips are public. The bytes, at least, are settled.

# Try it, and check my arithmetic

Type your own sentence at [kantiai.com](https://kantiai.com/) and hear it made in your browser, or read the [repository](https://github.com/kantiai/kanti-tts), which includes the engine, the weights, the word rules and 50 test sentences. There are also Python and Node packages and an Android voice app linked from the repository. My arithmetic in this post — the percentages, the comparison ratios, and the recording crossover — is in [voice_bytes.py](voice_bytes.py), with its output in [results.json](results.json). It recomputes from Kanti's published figures; it does not run the voice itself.

# Sources

- Kanti Tiny repository, README, size breakdown, board table and licence: [github.com/kantiai/kanti-tts](https://github.com/kantiai/kanti-tts)
- Kanti AI project page, browser demo, comparison counts and listening clips: [kantiai.com](https://kantiai.com/)
- CMU Pronouncing Dictionary: [speech.cs.cmu.edu](http://www.speech.cs.cmu.edu/cgi-bin/cmudict)

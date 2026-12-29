---
title: "Stem Fission un-mixes a song for free"
slug: stem-fission-un-mixes-a-song-for-free
date: 2026-12-29
description: "Meta's free Stem Fission splits a finished song into vocals, drums, bass and other, and blind listeners rated its vocals like the real studio stem."
tags: [ai, music, audio, meta, open-source]
cover: img/cover.png
coverAlt: "Title card reading: Stem Fission un-mixes a song for free. Meta's open model splits a finished song into vocals, drums, bass and other. In a blind test, listeners rated its vocals like the real stem. Below, one white waveform labelled the song, and four smaller coloured waveforms labelled vocals, drums, bass and other."
---

![Title card reading: Stem Fission un-mixes a song for free. Meta's open model splits a finished song into vocals, drums, bass and other. In a blind test, listeners rated its vocals like the real stem. Below, one white waveform labelled the song, and four smaller coloured waveforms labelled vocals, drums, bass and other.](img/cover.png)

You have a song as one file, and you want the singing without the band — for a karaoke night, a remix, a video edit, or to practise the bass line with the bass turned down. In the studio, that is easy: each part was recorded separately, on its own track. Those separate tracks are called **stems**. Once the song is released, you only get the mix, everything already stirred together. Getting the stems back out of the mix is called source separation, or un-mixing, and it is the kind of problem that sounds impossible until you hear it work.

Meta has now released a model that does it, free. It is called [Stem Fission](https://github.com/facebookresearch/stem-fission), the code and the model files are under the MIT licence — the permissive licence that lets you use, copy and sell what you build with it — and the paper behind it, by Reuben Dunn, Labinot Polisi, Zhentian Qian, Jiahui Cheng and Gene-Ping Yang, went up on [arXiv on December 17](https://arxiv.org/abs/2612.27694). The code repository appeared on December 23. In the authors' blind listening test, people rated its separated vocals 3.89 out of 5, and the real studio vocals 3.86. That is the claim worth slowing down for, and this post takes it apart: what a stem is, why un-mixing is hard, how this model does it, and what its numbers do and do not prove.

One thing up front: I did not run Stem Fission. The big model wants a graphics card with 7 GB of memory, and a model run is not the interesting part here anyway. Instead I built a tiny song of my own from four known stems, so I could measure the two things any un-mixer has to fight — instruments colliding in the same place, and errors leaking into the leftover stem. The song, the measurements and a playable mixer are all downloadable at the end.

# Hear what a stem is

A stem is one part of a song on its own: the vocals, the drums, the bass, and a fourth bucket called "other" that holds everything else — guitars, piano, strings, synths. A finished song is just those four added together, sample by sample. Adding is easy. The whole difficulty of un-mixing is that addition throws information away: given only the sum, there are endless combinations of four parts that add up to it, and only one of them is the real song.

To make that concrete, I synthesized an eight-second song — a melody standing in for the vocals, drums, a bass line and soft chord pads as "other", over an Am–F–C–G chord loop. The animation below shows its four stems separating out of the single mix. All four lanes share one volume scale, so a taller waveform really is louder.

![Animation of four coloured waveforms that start overlapped in the middle as one mix and separate into four labelled lanes: vocals in yellow, drums in red, bass in green and other in blue.](img/split.gif){poster=img/split-poster.png}

:::describe
The animation starts with the four stem waveforms stacked on top of each other in the centre, labelled "the mix". They then slide apart into four horizontal lanes, labelled vocals, drums, bass and other, each with its own waveform from the eight-second song built for this post. The point is that a song is a sum of parts, and un-mixing means recovering the parts from the sum alone.
:::

*Still frame: the four separated lanes, vocals, drums, bass and other. The animation starts with them overlapped as one mix and slides them apart.*

There is also a [stem mixer](stem-mixer.html) you can download and open in a browser. It plays the same loop with a volume slider, a Solo button and a Mute button per stem. Solo the bass and you hear what a bassist practising along would want. Mute the vocals and you have the karaoke track. That is the product an un-mixer sells: those four sliders, recovered from a file that no longer has them.

# Why un-mixing is hard, measured

The natural way to look at a song is a **spectrogram**: a grid where one axis is time, the other is pitch, and each cell says how much sound sits at that pitch at that moment. Think of it as a piano roll of the whole recording. If every instrument owned its own cells, un-mixing would be a sorting job. They do not. A snare drum is a burst of noise spread across almost every pitch at once. A guitar chord and a singing voice happily occupy the same notes.

I measured the collisions on my eight-second song. For each spectrogram cell, I checked which stems hold at least 1% of the cell's energy — energy here just means loudness squared, the standard way to add up sound. Then I asked how much of each stem's energy sits in cells that at least one other stem also uses.

![Bar chart titled Where the instruments collide, showing the share of each stem's energy in spectrogram cells another stem also uses: drums 59.3 percent, other 39.8 percent, bass 22.1 percent, vocals 7.3 percent. Across all four stems, 24.3 percent of their combined energy sits in shared cells.](img/overlap.png)

:::describe
Four horizontal bars. Drums lead at 59.3 percent of their energy in shared cells, then other at 39.8 percent, bass at 22.1 percent and vocals at 7.3 percent. A line underneath says that across all four stems, 24.3 percent of their combined energy sits in shared cells. Measured on the eight-second synthesized song built for this post.
:::

Even in a song this simple — four clean synthesized parts, no room echo, no crowd — 24.3% of the four stems' combined energy sits in cells shared by two or more stems. The drums are the worst offender at 59.3%, because noise bursts spray across the whole pitch range. The melody fares best at 7.3%, because it sings above the chord pads. A real recording is messier on every axis: more instruments, reverb smearing each note into the next moment, and a mastering step that squeezes the loud and quiet parts together. Every shared cell is a small judgement call — how much of this energy is the voice, how much is the guitar — and the model has to make millions of them consistently, so the voice does not warble or pick up a ghost of the drums. That ghosting has a name in this field: bleed.

# How Stem Fission does it

The scarce ingredient in this field is training examples. To teach a model to un-mix, you need songs where you have both the mix and the true stems, and few are published. The standard public test set, MUSDB18-HQ, has 50 test songs. The paper says Stem Fission's separator was trained on a private set of about 17,000 songs with full stems. Most earlier academic systems added only a few hundred to roughly 1,600 songs beyond the public data, though the paper notes one exception: Spleeter, an earlier open separator, trained on more than 24,000 tracks. The separator's training set contained no tracks from the MUSDB18-HQ or MoisesDB benchmarks; the paper does not say whether the borrowed-ears model's 100,000 hours excluded them.

The second ingredient is the idea in the paper's title: pre-learned embeddings, which in plain words means borrowed ears. Before the separator ever sees a labelled song, it is connected to another model, PupuM2D, that was trained on about 100,000 hours of ordinary mixed music with no stems at all. That kind of training is called self-supervised: the model learns the structure of music — what a voice sounds like against a band, how drums sit in a mix — just from listening, the way you learn to pick a friend's voice out of a noisy room without anyone labelling the sounds for you. PupuM2D is kept frozen during Stem Fission's training, meaning its numbers do not change; the separator learns to ask it questions. The paper's tests of swapping parts in and out measure what those borrowed ears add: on the final separator, about 0.7 decibels on the public test set and 0.4 on the team's private one — a decibel here is just the unit of the score explained below, and fractions of one matter at this level.

In use, the model works in overlapping eight-second chunks and can refine its guesses over several passes, feeding its own stem estimates back in. There are three downloads. `v1-Large`, the default, is about a billion parameters — parameters are the model's internal numbers — needs 4.1 GB of storage and 7 GB of graphics-card memory. `v1-Small` is 444 million parameters, 1.8 GB, 4 GB of graphics memory, and the README says it runs around 40 times faster, aimed at on-device and consumer hardware. Those memory figures are at bf16, a compact number format models often run in. A third model, `dereverb-v1-Large`, takes an isolated vocal and splits it into the dry voice and its reverb, the room echo baked into the recording. A **GPU**, by the way, is the graphics card chip that does the heavy maths for models like this; the README strongly recommends one and needs Python 3.11 or later. Running it takes two commands — the first installs it with uv, a Python package tool, and the second does the separation:

```
uv tool install --python 3.12 git+https://github.com/facebookresearch/stem-fission
stem-fission song.wav
```

That writes `separated/song/vocals.wav`, `drums.wav`, `bass.wav` and `other.wav`, at the song's length and sample rate. The weights — the model's learned numbers — download on first use.

# The leftover stem, and where errors go

One design choice in the large model is worth understanding because it shapes what you hear. It runs one network per stem for vocals, drums and bass. "Other" is not predicted at all. It is the **residual**: whatever is left when you subtract the three predicted stems from the mix. The small model instead predicts all four stems jointly, so this section is about the large one.

```
other = mix − vocals − drums − bass
```

That guarantees the four stems always add back up to exactly the original song, which is elegant. It also means every mistake in the other three stems lands in "other". Miss a piece of the vocal and that piece is, by arithmetic, part of "other" now. I measured this on my song by making the vocal estimate deliberately too quiet and watching the leftover.

![Animation titled Other is whatever is left over, showing the true other waveform in blue above the leftover waveform in white, with a yellow piece of vocal leaking into the leftover as the vocal estimate is made 5, 10 and then 20 percent too quiet.](img/residual.gif){poster=img/residual-poster.png}

:::describe
Four stages. With an exact vocal estimate, the leftover waveform matches the true other stem. As the vocal estimate is made 5, 10 and then 20 percent too quiet, a yellow waveform — the missing piece of the vocal — grows inside the leftover. The final stage is labelled with the leftover scoring 9.0 dB against the true other stem. Both lanes share one scale.
:::

*Still frame: the final stage, vocal estimate 20% too quiet, with the leaked yellow vocal piece inside the leftover. The animation steps through exact, 5%, 10% and 20%.*

With the vocal estimate 10% too quiet, the leaked piece carries energy equal to 3.16% of the true "other" stem's energy, and the leftover scores 15.0 dB against the true stem. At 20% too quiet it is 12.63% and 9.0 dB. Keep those two numbers in mind, because they are the same size as the scores in the next section — a tenth of the vocal, missing, is already a visible error. In the paper's results, "other" is also the lowest-scoring stem, at 12.05 dB. The paper notes the residual inherits the other stems' errors, which are most audible where "other" itself is quiet.

# The scores, and what they rest on

The field's standard score is cSDR, measured in decibels. In plain words it compares the energy of the true stem with the energy of the error: 10 decibels means the error carries a tenth of the stem's energy, 20 means a hundredth. Higher is closer to the real stem. On MUSDB18-HQ's 50 test songs, the paper reports Stem Fission averaging 14.97 dB across the four stems — 15.30 vocals, 16.84 drums, 15.68 bass, 12.05 other — and 14.48 dB under the strictest scoring protocol, where all four stems are judged jointly. The authors say this leads every prior published academic system and the commercial splitters they could score, on every stem.

![Bar chart of average four-stem scores on MUSDB18-HQ as reported in the paper: Stem Fission 14.97 dB, Logic Pro splitter 12.14 dB, BS-RoFormer 11.99 dB, iZotope Photon 11.82 dB, AudioShake 11.68 dB and HTDemucs FT 9.27 dB. Below, the blind listening test: Stem Fission 3.89 of 5, real studio vocals 3.86, Demucs 2.85, from 11 listeners and 330 ratings.](img/scores.png)

:::describe
Six horizontal bars of average four-stem cSDR on the MUSDB18-HQ test set, as reported in the paper. Stem Fission leads at 14.97 dB, then the Logic Pro splitter at 12.14, BS-RoFormer at 11.99, iZotope Photon at 11.82, AudioShake at 11.68 and HTDemucs FT at 9.27. Underneath, the blind listening test results for vocals: Stem Fission 3.89 of 5, the real studio vocals 3.86, Demucs 2.85, from 11 listeners giving 330 ratings.
:::

Decibels hide how big a gap is, so here is the same table translated into leftover error. The score is computed in one-second chunks and averaged, so this translation is an illustration rather than a measured energy ratio — but as a scale: 14.97 dB corresponds to error energy of about 3.18% of the stem's energy. Logic Pro's 12.14 dB is about 6.11% — roughly twice as much error energy. HTDemucs FT at 9.27 dB is about 11.83%, close to four times Stem Fission's. And the vocal score of 15.30 dB is about 2.95% error energy, in the same territory as my 10%-too-quiet experiment above. That is the honest scale of "state of the art" here: not perfection, but a few percent of the sound in the wrong place, spread thinly enough that ears mostly forgive it.

The listening test is the more human number. Eleven listeners each rated 30 randomized ten-second vocal clips from 10 songs, across R&B, folk, pop, rock and dance, without knowing which was which, scoring absence of artifacts, absence of bleed and naturalness: 330 ratings in total. Stem Fission averaged 3.89 stars, the real isolated vocals 3.86, and Demucs, an earlier open separator, 2.85. The gap between Stem Fission and the real stems was not statistically significant, meaning a gap that size could plausibly come from chance in a study this small. The paper itself notes that 330 ratings on ten-second clips cannot prove the output is identical to a real stem. The study also covered vocals only and was run by the team that built the model. What it shows is that listeners did not rate the separated vocal below the studio one in that setting. The README's broader phrasing — listeners rate its outputs as highly as ground truth stems, ground truth meaning the real recorded stems — rests on this one vocal study.

Two more cautions belong with the chart, and they are why its subtitle says protocols differ. Stem Fission's 14.97, Logic Pro 13.0.1's 12.14 and iZotope Photon 4 Stem Ultra's 11.82 use an each-stem-alone protocol; HTDemucs FT's 9.27 uses the stricter all-four-jointly protocol; BS-RoFormer L=12's 11.99 comes with its protocol undisclosed; and AudioShake's 11.68 is vendor-reported with no disclosed metric or protocol, averaged by the authors from four stem scores. The two commercial splitters the team scored directly, Logic Pro and Photon, were run through the same scoring code as Stem Fission. Under the strictest all-four-jointly protocol, the paper reports Stem Fission at 14.48 dB, against 11.72 for Logic Pro and 11.40 for Photon scored the same way. All of these remain the authors' numbers; the weights are public, so other teams can check them.

# What to try, and the catches

If you make music, sample, remix, edit video or build karaoke tracks, the practical question is which model fits your machine. The small model at 1.8 GB and 4 GB of graphics memory is the lighter download; the README says it gives up some quality for around 40 times the speed. Asking for only the vocals from the large model takes a third of the time of all four stems, because it runs one network instead of three.

The catches are plain. Four stems is four stems: there is no separate guitar, piano or kick drum, and in the large model "other" carries the other stems' mistakes by construction. The code is a reference implementation — a correct version meant to be read and built on, not tuned for speed. Meta says faster versions are possible with optimized kernels, the low-level routines that run the maths on the graphics card, which are not included. A GPU is strongly recommended, WAV files work out of the box, and other formats need extra system libraries. The MIT licence covers the code and weights, including the borrowed-ears encoder; it says nothing about your rights to the song you feed in, and separating a track does not give you rights to the vocal you pull out of it.

What is new here is the combination, as the authors report it: the highest scores in their comparison table on the standard test set, a blind vocal test where listeners rated the separated vocal alongside the studio original, and code and weights released under the MIT licence, so a bedroom producer, a karaoke app or a research lab can download and build on them. Earlier open separators such as Demucs and Spleeter already made un-mixing a free command; Stem Fission's contribution, on the evidence published so far, is how close the result now gets to the real stems, and that the model behind it is open for anyone to run and check.

# Downloads

- [stem-mixer.html](stem-mixer.html) — the playable four-stem mixer from this post. Open it in a browser; everything is synthesized locally, nothing is uploaded.
- [unmixing_lab.py](unmixing_lab.py) — builds the eight-second song from known stems and measures the spectrogram collisions, the residual leakage and the decibel conversions. Needs only numpy.
- [unmixing-results.json](unmixing-results.json) — the measured numbers behind the charts.

# Sources

- [Stem Fission repository](https://github.com/facebookresearch/stem-fission) — model table, sizes, memory, licence, commands, quality settings, residual definition. Created December 23, 2026.
- [Stem Fission: Source Separation Using Pre-learned Embeddings](https://arxiv.org/abs/2612.27694) — Dunn, Polisi, Qian, Cheng and Yang, submitted December 17, 2026. Scores, training data, borrowed-ears design and listening study as reported by the authors.

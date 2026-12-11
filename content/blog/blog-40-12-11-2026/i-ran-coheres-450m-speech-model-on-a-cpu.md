---
title: "I ran Cohere's 450M speech model on a CPU with no GPU"
slug: i-ran-coheres-450m-speech-model-on-a-cpu
date: 2026-12-11
description: "I ran Cohere's 450M Transcribe 2 Nano on four CPU threads with no GPU: about five times faster than real time, 895 MiB peak memory, zero word errors on the clips with known transcripts."
tags: [speech, asr, measurement, cpu]
cover: img/cover.png
coverAlt: "Title card reading 'I ran Cohere's 450M speech model on a CPU with no GPU.' Below it: RTF 0.17-0.24, about five times faster than real time on 4 threads; 0 word errors on 104 reference words across four scored transcriptions of three clips; 895 MiB peak memory, model loaded in about 2 seconds."
---

![Title card reading "I ran Cohere's 450M speech model on a CPU with no GPU." Below it: RTF 0.17-0.24, about five times faster than real time on 4 threads; 0 word errors on 104 reference words across four scored transcriptions of three clips; 895 MiB peak memory, model loaded in about 2 seconds.](img/cover.png)

Cohere's Transcribe 2 Nano is a 450M-parameter speech recognition model, open-weight under Apache 2.0, covering 14 languages with word-level timestamps, automatic language detection, and verbatim or clean transcripts, [per its model card](https://huggingface.co/CohereLabs/cohere-transcribe-2.0-nano). The question I wanted answered was narrow: what does it cost to run on a plain CPU, with no GPU anywhere near it? So I ran it on this machine — four CPU threads, no GPU — and measured download size, load time, transcription speed, memory, and accuracy against clips with known transcripts.

The short version: a 29.30-second English clip transcribed in 6.50 seconds on the first run and 5.47 on the second. Across ten transcriptions in two runs, the real-time factor stayed between 0.171 and 0.235, so roughly five times faster than real time. Peak memory was 895 MiB. And across the four scored transcriptions where I had a reference transcript — 104 reference words in total, with the Barcelona clip counted in both modes — it made zero word errors. That last number needs its caveat up front: three short, clean clips is a smoke test, not a benchmark.

## What I actually ran

Not the official weights through Transformers. I ran [whisperian's community ONNX conversion](https://huggingface.co/whisperian/cohere-transcribe-2.0-nano-onnx) of the same model, on ONNX Runtime, because it is the CPU-shaped build: 4-bit MatMul weights in the encoder and cache initializer, an INT8 decoder, a small runner script, no serving stack. That distinction matters for every number below. The conversion's own README says it was checked against the original model on 300 recordings across all 14 languages, with 9 recordings gaining a meaning-changing mistake, usually in a single word, and 10 more gaining minor spelling or grammar mistakes. So the build I measured is close to Cohere's model, not identical to it, and the speed and memory figures belong to this build on this machine.

The download was 339,780,720 bytes — the 340 MB the conversion's README advertises for the variant with word timestamps. Unpacked, it is 546,229,918 bytes on disk. The text-only variant skips the timestamp files and is smaller; I took the timestamp variant because word times are half the point of this model. Loading the four ONNX sessions (encoder with timestamps, cache initializer, decoder, alignment) plus the tokenizer and alignment components took 2.00 seconds on the first run and 1.83 on the second. Peak resident memory for the whole process, PyTorch frontend included, was 895 MiB, then 899 MiB on the repeat.

One honest wart: the runner still needs PyTorch, not for the model but for the log-Mel spectrogram frontend in its `transcribe.py`. ONNX Runtime does the inference; torch turns the waveform into features. If you were packaging this for a laptop app, that frontend is the part you would reimplement to drop the dependency.

![Diagram of the CPU pipeline: audio, mono 16 kHz, then a mel frontend producing a log-Mel spectrogram, then the FastConformer encoder in one pass, then a decoder generating tokens greedily, then text plus word times. Two small heads on the encoder time the words. Download 339,780,720 bytes, unpacked 546,229,918 bytes, loaded in about 2 seconds, peak memory 895 MiB.](img/pipeline.png)

:::describe
Pipeline diagram. Audio, mono at 16 kHz, goes through a mel frontend that produces a log-Mel spectrogram. The FastConformer encoder reads it in one pass; two small heads on the encoder time the words, so timestamps come from the same encoder pass as the transcript, via a separate alignment graph in this build. A lightweight Transformer decoder then generates the text greedily, token by token. The community ONNX bundle downloads at 339,780,720 bytes and unpacks to 546,229,918 bytes. On this machine it loaded in about 2 seconds and peaked at 895 MiB of memory.
:::

## The clips

Four clips, five transcriptions, chosen so that most of them have a known answer:

| Clip | Audio | What it tests | Reference |
|---|---:|---|---|
| FLEURS English sample | 29.30 s | Long-form English, word timestamps | Transcript printed on the model card |
| Model repo test clip | 10.02 s | English, no published transcript | None |
| Barcelona weather clip | 11.04 s | Verbatim vs clean on the same audio | Both transcripts printed on the model card |
| FLEURS Spanish sample | 7.68 s | Language detection, no language given | Transcript printed on the model card |

The English, Spanish, and Barcelona clips are the examples from Cohere's own model card, which is exactly why their transcripts are known — and also why zero errors on them should not impress anyone too much. A model card's example clips are the friendliest possible test. The fourth clip is a test file from the model repository with no published transcript, included so at least one output was not a known answer. The runner script attached to this post, [run-cohere-nano.py](run-cohere-nano.py), downloads the model and the clips, transcribes them, times everything, scores word errors against the references, and writes [run-cohere-nano.json](run-cohere-nano.json). I ran it twice; the numbers below are both runs.

## Speed: about five times faster than real time

Real-time factor is wall time divided by audio length, so below 1.0 means faster than the audio plays.

| Clip | Audio | Run 1 wall | Run 1 RTF | Run 2 wall | Run 2 RTF |
|---|---:|---:|---:|---:|---:|
| English, with timestamps | 29.30 s | 6.50 s | 0.222 | 5.47 s | 0.187 |
| English test clip | 10.02 s | 1.85 s | 0.185 | 2.08 s | 0.208 |
| Barcelona, verbatim | 11.04 s | 2.31 s | 0.209 | 1.89 s | 0.171 |
| Barcelona, clean | 11.04 s | 1.99 s | 0.180 | 2.07 s | 0.187 |
| Spanish, auto-detect | 7.68 s | 1.80 s | 0.235 | 1.60 s | 0.208 |

The longest clip is the fairest number: 29.30 seconds of speech in 5.47 to 6.50 seconds, timestamps included. The short clips likely carry fixed overhead — frontend, encoder setup, decoder warmup — spread over less audio, which would explain why a 7.68-second clip can post a worse RTF than a 29.30-second one; I did not isolate that overhead. Even so, nothing here is close to real time. On four threads of an unremarkable VM, an hour of audio at RTF 0.2 is about twelve minutes of compute. That is the practical meaning of "450M parameters" for this model: dictation and batch transcription of short recordings are comfortably CPU work on this evidence; meeting-length audio was not tested here, and the roughly 2-second model load is only part of a cold start — Python and library startup sit on top of it.

![Bar chart of audio length against transcription time for five transcriptions, first run: English 29.30 s audio in 6.50 s, RTF 0.222; English test clip 10.02 s in 1.85 s, RTF 0.185; Barcelona verbatim 11.04 s in 2.31 s, RTF 0.209; Barcelona clean 11.04 s in 1.99 s, RTF 0.180; Spanish auto-detect 7.68 s in 1.80 s, RTF 0.235. Second run RTF 0.171 to 0.208.](img/speed.png)

:::describe
Bar chart, first of two runs, four CPU threads, no GPU. Grey bars are audio length, yellow bars are transcription wall time. English clip with timestamps: 29.30 seconds of audio, 6.50 seconds wall, real-time factor 0.222. English test clip: 10.02 seconds audio, 1.85 wall, RTF 0.185. Barcelona verbatim: 11.04 audio, 2.31 wall, RTF 0.209. Barcelona clean: 11.04 audio, 1.99 wall, RTF 0.180. Spanish with language auto-detection: 7.68 audio, 1.80 wall, RTF 0.235. On the second run the same clips scored RTF 0.171 to 0.208.
:::

## Accuracy on the clips I could score

Zero word errors, four times. The 29.30-second English clip came back word-for-word identical to the model card's reference, all 50 words, including "Glenn Cushing of the United States Geological Survey Astrogeology Team" — proper nouns are usually where small models fall over. The Spanish clip, transcribed with no language specified, came back in Spanish and exact, which is the language detection doing its one job. The Barcelona clip is the interesting one, because it is the same audio in both modes:

Verbatim: "Yesterday it was, uh, 35 degrees in Barcelona, but today the temperature will go go down to minus, uh, 20 degrees."

Clean: "Yesterday it was 35 degrees in Barcelona, but today the temperature will go down to minus 20 degrees."

The fillers and the repeated "go" survive in verbatim mode and vanish in clean mode, and nothing else changes. Both match the model card's printed outputs exactly. For dictation you want clean; for anything where the hesitation is part of the record — interviews, legal, medical notes — verbatim is the honest transcript, and having both from one model is genuinely useful rather than a settings-page gimmick.

The clip without a reference, the model repo's English test file, produced: "Congress began funding the Obscenity Initiative in fiscal 2005 and specified that the FBI must devote 10 agents to adult pornography." I cannot score it, but it is fluent, punctuated, and specific in the way real speech is specific. If it hallucinated, it hallucinated convincingly, which is worth remembering: fluent output is not evidence of correct output, and only the scored clips above say anything about accuracy.

And that evidence is thin by design. 104 reference words of clean, read speech tells you the pipeline works end to end; it says almost nothing about accents, noise, overlapping speakers, or a bad microphone. For that, Cohere's own numbers are the ones to argue with. On the model card's benchmark table, Nano scores 5.77% average English word error rate across the Open ASR Leaderboard's nine sets, against 6.72% for the previous 2B release, `cohere-transcribe-03-2026`; on FLEURS across all 14 languages it is 4.51% against 5.33% (word error rate, except character error rate for Japanese, Korean, and Chinese). Those are Cohere's reported figures, with different provenance: the card says leaderboard rows are the leaderboards' published results, while the FLEURS rows are Cohere's own runs, scored after its own text normalization with the models detecting language automatically in verbatim mode. The claim that a 450M model beats the 2B model it replaces is Cohere's claim, attributed as such. What I verified locally is only that this build runs fast on a CPU and transcribes clean clips exactly.

## Word timestamps

The English clip returned all 50 words with start and end times. The first few: "Their" 0.98–1.14, "thermal" 1.14–1.58, "behavior" 1.58–2.37, "is" 2.76–2.92. The last word, "Arizona.", ends at 27.26 seconds in a 29.30-second clip, which is consistent with trailing silence after the sentence, though I did not inspect the waveform to confirm it. The model card says the timestamps come from two small heads on the encoder, at 10 ms resolution in the Transformers path, from the same pass that transcribes. In this ONNX build they come from a separate alignment graph fed by the encoder's timestamp and boundary outputs plus the original input features and attention mask, and they cost the extra download size: the timestamp variant is the 340 MB one. The conversion's README says the text-only variant transcribed 17% faster and used 7.4% less peak memory in its initial tests. If you do not need word times, that is free speed.

![Word timestamps for the first 4.91 seconds of the English clip: Their 0.98, thermal 1.14, behavior 1.58, is 2.76, not 2.92, as 3.23, steady 3.35, as 3.87, large 4.05, caves 4.50. All 50 words of the 29.30 second clip came back timed, the last ending at 27.26 seconds.](img/timestamps.png)

:::describe
Timeline of the first ten word timestamps from the 29.30-second English clip, times in seconds from the start of the audio. Their starts at 0.98, thermal at 1.14, behavior at 1.58, is at 2.76, not at 2.92, as at 3.23, steady at 3.35, as at 3.87, large at 4.05, and caves at 4.50, ending at 4.91. The gap between behavior ending at 2.37 and is starting at 2.76 is a pause in the speech. All 50 words of the clip were timed, the last ending at 27.26 seconds.
:::

![Animated version of the word timestamp timeline, highlighting each word in turn from Their at 0.98 seconds to caves ending at 4.91 seconds.](img/timestamps.gif){poster=img/timestamps-poster.png}

*The same timeline as a still: the first ten words of the English clip positioned by their start times, five of them labelled with the time, from "Their" at 0.98 s to "caves" ending at 4.91 s.*

## The limits, stated plainly

This was one VM, four threads, four clips, two runs. The clips are clean and short; the longest is under 30 seconds, so nothing here tests long-form chunking, and nothing tests noise, accents, or crosstalk. The build is a community conversion with 4-bit encoder and cache-initializer weights and an INT8 decoder, so both the speed and the accuracy belong to that build — the official Transformers path would give somewhat different numbers, and I did not run it. Among the limits on Cohere's card: no native streaming, no free-form prompting or custom vocabulary, and no speaker diarization, so multi-speaker audio still needs a separate diarization model. Word-timestamp quality has been evaluated on English, French, and Dutch only, automatic language detection weakens on clips under about 4 seconds, and code-switching is notably worse than on the 2B model (14.91% vs 7.05% WER on SwitchLingua, per the card).

What the run does establish is the shape of the thing. A current, Apache 2.0 speech model with timestamps and 14 languages fits in a 340 MB download, loads in about 2 seconds, peaks under 900 MiB of memory, and transcribes at about five times real time on four CPU threads. Five years ago that sentence would have described a server product. Now it describes a file you can download and a script you can read. The attached runner reproduces the measurement procedure — timings and memory will vary by machine; run it on your own hardware and see where it lands.

## Sources

- Cohere Transcribe 2 Nano model card, [CohereLabs/cohere-transcribe-2.0-nano](https://huggingface.co/CohereLabs/cohere-transcribe-2.0-nano) — architecture, languages, modes, benchmark table, limitations, and the example clips and reference transcripts used here. Read December 11, 2026.
- Community ONNX conversion, [whisperian/cohere-transcribe-2.0-nano-onnx](https://huggingface.co/whisperian/cohere-transcribe-2.0-nano-onnx) — the build actually run: download sizes, 4-bit encoder weights, and its 300-recording accuracy check against the original model. Read December 11, 2026.
- Test audio: the model card's example clips from the `hf-internal-testing/dummy-audio-samples` dataset (FLEURS English and Spanish samples, Barcelona weather clip) and `tests/audio/en_us-1671__row_000110.wav` from the model repository.
- The runner attached to this post, [run-cohere-nano.py](run-cohere-nano.py), and its output, [run-cohere-nano.json](run-cohere-nano.json), from the second of the two runs reported above.

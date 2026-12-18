---
title: "Search by meaning, inside the building: I ran Google's medical search model offline"
slug: search-by-meaning-inside-the-building
date: 2026-12-18
description: "I ran Google's offline medical search model against keyword search on 36 invented notes: 21 of 24 questions each, and never the same misses."
tags: [health, embeddings, search, local-ai]
cover: img/cover.png
coverAlt: "Title card reading: Search by meaning, inside the building. Google's EmbeddingGemma for Biomedicine, run offline on a CPU. Stats: 21 of 24 for meaning search, 21 of 24 for keyword search (BM25), 310 MB model file I ran. A scatter of teal note points and yellow question rings sits on the right, labelled 36 notes, 24 questions. Below: they won different questions; together, one of them was right every time."
---

A hospital's records are the one dataset that cannot go to the cloud. Patient notes, scans, lab results: privacy rules and plain caution keep them inside the building, on the hospital's own computers. That has mostly meant hospital search stayed dumb. You type the exact words, and you get back the notes that contain those exact words. Type "sugar levels too high" and a note that says "HbA1c 78, type 2 diabetes" does not come back, because none of your words are in it.

On December 17, Google DeepMind released a model aimed exactly at that gap: [EmbeddingGemma for Biomedicine](https://blog.google/innovation-and-ai/technology/health/embeddinggemma-biomed/). It is small enough to run on a workstation or a phone, it works offline, and it turns medical text and medical images into numbers you can search by meaning instead of by spelling. I downloaded the text half, ran it on a plain CPU (the main processor chip in a computer, no graphics card), and put it against keyword search on a set of patient notes I invented for the test. The result was a tie, 21 of 24 questions each. The interesting part is which questions each one missed: never the same ones.

# What the model actually does

An embedding model does not write text and does not answer questions. It reads a piece of text (or an image) and outputs a list of numbers, called an embedding or a vector. Think of the list as coordinates on a map: things with similar meaning land near each other, things with different meaning land far apart. Searching then becomes geometry. Turn the question into coordinates, turn every note into coordinates, and return the notes whose coordinates are closest.

EmbeddingGemma for Biomedicine outputs 768 numbers per input. Google says it maps medical images (chest X-rays, mammograms, pathology slides, skin and eye images), clinical text (notes, records, guidelines, papers), and single-cell gene profiles into that one shared space, so a text question can in principle find a similar image and the other way round ([Google's announcement](https://blog.google/innovation-and-ai/technology/health/embeddinggemma-biomed/)). It comes in pieces you load only if you need them: 270 million parameters (parameters are the model's internal dials, set during training) for text only, 440 million for text plus images, both packed inside a 740-million-parameter file that also carries an audio part inherited from the general model it was built on. Google puts the memory at roughly 550 MB for text only and 880 MB with images, with compressed phone versions starting under 200 MB. The context window, how much it can read in one go, is 8,192 tokens; a token is a chunk of text, roughly a short word, so that is a full radiology report in one pass.

Two catches before the test. First, the licence: the weights are free to download but under Google's [Health AI Developer Foundations terms](https://developers.google.com/health-ai-developer-foundations/embeddinggemma-biomed), not a plain open-source licence like Apache or MIT (the two licences most free software uses), and on Hugging Face you log in and accept those terms first. Second, Google is explicit that this is a developer tool, not a medical device: its output is numbers, and those numbers are not meant to directly inform diagnosis or treatment. Search is the job. What a doctor does with what search finds is a separate, regulated step.

![Scatter map titled Every note becomes a point on a map. Teal dots are 36 invented patient notes, yellow rings are 24 questions, plotted by squashing each note's 768 numbers down to two. A few notes are labelled: rib pain, migraine, reflux, heart attack, angina, diabetes, sepsis, stroke, hip fracture.](img/map.png)

:::describe
The map plots all 36 invented notes as teal dots and all 24 questions as yellow rings. Each note's 768 numbers were squashed flat to two numbers so they can be drawn, which distorts distances, so the picture is approximate. Even squashed, some related notes sit near each other: heart attack and angina are neighbours, and the chest-pain lookalikes (rib pain, reflux) sit in the same corner. The squashing also lies a little: several question rings land well away from the note cloud, because flattening 768 numbers to two throws away most of the geometry. The search itself uses all 768 numbers, not this picture.
:::

# The before: keyword search, done properly

The honest "before" is not counting shared words like a toy. Real keyword search uses a scoring method called BM25, decades old, which rewards rare words more than common ones: matching "troponin" counts for far more than matching "pain", because "pain" turns up in a third of my test notes. BM25 is what sits inside most search engines' keyword half, it needs no model, no graphics card, and it is effectively instant.

So the test had four searchers over the same 36 invented notes and the same 24 questions:

- counting shared words (the toy baseline),
- BM25 keyword search (the real before),
- meaning search with all 768 numbers,
- meaning search cut down to the first 256 numbers, which Google supports as a way to shrink the index (the stored list of every note's numbers) to a third of the size.

The notes are invented, written by me for this test, and deliberately include lookalikes: heart attack next to angina, reflux, rib pain and panic attacks; a leg clot next to cellulitis; gallstones next to an inflamed gallbladder. The questions are mostly plain words a patient might use ("sugar levels too high, always thirsty and peeing a lot"), plus two in doctor shorthand ("SOB orthopnoea, pedal oedema, reduced EF" — shortness of breath, breathless lying flat, swollen ankles, weak heart pump). The model file I ran was the text encoder as a 310 MB download from [Ollama's library](https://ollama.com/library/embeddinggemma-biomed), run locally with llama.cpp (a program for running models like this on ordinary computers) on four CPU threads (four parallel lanes of the processor). It loaded in about 2 seconds, turned all 36 notes into numbers in about 9 seconds, and answered each question in a median of about 0.12 seconds. I did not test the image half; everything below is text searching text.

![Bar chart titled Before and after: 24 questions, 36 invented notes. Counting shared words scores 18 of 24. Keyword search done well (BM25) scores 21 of 24. Meaning search with 768 numbers scores 21 of 24. Meaning search cut to 256 numbers scores 19 of 24. Below: BM25 and meaning search each missed 3, but never the same 3.](img/scoreboard.png)

:::describe
Four horizontal bars show how many of the 24 questions each searcher answered with the correct note first. Counting shared words: 18. BM25 keyword search: 21. Meaning search with the full 768 numbers: 21. Meaning search truncated to 256 numbers: 19. The caption underneath makes the point of the post: BM25 and meaning search each missed three questions, but never the same three.
:::

# Where meaning search won

Three questions went to meaning search alone, and all three are vocabulary gaps, exactly the failure this model exists to fix.

"High temperature, coughing up rusty coloured phlegm" shares almost no useful words with the pneumonia note, which says "fever 39.2, productive cough with rusty sputum". BM25's top answer was a thyroid note. Meaning search put pneumonia first.

"Sugar levels too high, always thirsty and peeing a lot" against a note that says "thirsty, passing lots of urine, HbA1c 78 mmol/mol, type 2 diabetes mellitus". The one useful shared word is "thirsty", but BM25 ranked a thyroid note first, because the word "high" matches "TSH high" there. Meaning search did not miss.

And the shorthand question, "SOB orthopnoea, pedal oedema, reduced EF", where the abbreviations are the whole content. BM25 put the right note second, close but not first. The model, trained on clinical text, knew what the abbreviations mean and returned the heart failure note first, though only just: the runner-up, a lung clot note, scored 0.7398 against the winner's 0.7418. That closeness matters, and I will come back to it.

![Animation titled Before: keyword search, then After: meaning search, for the question sugar levels too high, always thirsty and peeing a lot. Before: keyword search looks for the exact words, the diabetes note shares only one, a thyroid note scores the same, top answer wrong. After: meaning search turns question and notes into 768 numbers each, the closest numbers are the diabetes note at 0.76, top answer right.](img/before-after.gif){poster=img/before-after-poster.png}

*Still frame: the after panel, meaning search, with the diabetes note as top answer. The animation first shows keyword search missing the same question, then meaning search finding it.*

![Animation of similarity bars for the question high temperature, coughing up rusty coloured phlegm. Five bars grow: pneumonia 0.77, rib pain 0.76, arthritis 0.75, inflamed bowel 0.74, anaemia 0.74. A note says bars start at 0.65, not 0, so the gaps are small. Similarity 1.00 would be identical meaning, 0 unrelated.](img/nearest.gif){poster=img/nearest-poster.png}

*Still frame: the final frame, all five bars with scores, pneumonia first at 0.77. The animation grows the bars from zero length. Scores are similarity: 1.00 would mean identical, 0 unrelated, and the bars start at 0.65 so small gaps look bigger than they are.*

# Where keyword search won

Meaning search missed three, and they are instructive misses, because in each case the exact words were sitting right there.

"Crushing pain in the middle of the chest going into the arm, sweaty" should be the heart attack note, which contains "crushing central chest pain radiating to the left arm, sweating". BM25 found it easily. Meaning search returned the rib pain note first, the musculoskeletal lookalike. The meaning of "chest pain" swamped the detail that makes it a heart attack.

"Cannot breathe when lying flat and ankles are puffy" should be heart failure ("breathless lying flat, swollen ankles"). Meaning search returned the lung clot note, by a hair: 0.7409 against 0.7401. BM25 got it right.

"Pain that moved to the lower right tummy" should be appendicitis. Meaning search returned mechanical back pain, again narrowly, 0.7481 against 0.7437 for the appendix note in second place. BM25 got it right.

The pattern is consistent. Meaning search is good at topic and weaker at the one discriminating detail: which arm, lying flat, lower right. Keyword search is the reverse: blind to synonyms, exact on details. That is why real search systems run both and merge the results, a setup called hybrid search. In this small test, at least one of the two was right on all 24 questions. That is not a system, it is an upper bound: a real hybrid still has to decide how to merge two rankings without knowing the answer. But it shows the two methods fail in different places, which is the precondition for combining them to help at all.

Cutting the numbers from 768 to 256, the storage-saving trick Google advertises, cost two questions here (19 of 24 instead of 21), including the shorthand one. On 36 notes that is noise-level evidence, but it is a reminder that "up to 3x smaller with minimal quality loss" is Google's average over its benchmarks, and your mileage on your data is the number that counts.

# What Google claims, and what I can check

Google's own scorecard, in its model card, says the model beats specialist baselines on 32 of 33 primary biomedical benchmarks, beats MedSigLIP (a medical image-and-text model nearly twice its active size) on 26 of 27 imaging and clinical text tasks, and leads on all six single-cell tests. On a synthetic health-record question-answering test, retrieving with this model let a larger Google model reach 95.0% accuracy using only the top five retrieved records, against a 97.4% ceiling when given all the relevant records directly. Every one of those numbers is Google's, on benchmarks Google chose, and the health-record test is synthetic, meaning simulated records rather than real ones. I found no independent repetition of them yet; the model is a day old. Google itself says public benchmarks may overestimate real performance and advises testing on your own private data first, which is the right advice and also, conveniently, the thing the model's offline design makes possible.

The use case Google points to is concrete: Crane AI Labs in Uganda is building offline retrieval so frontline health workers can search national clinical guidelines, referral notes and clinical imagery with no internet connection. That is the shape of the breakthrough here. Not a chatbot that diagnoses, but search that understands medical language, small enough and private enough to run where the data already is: a hospital server, a clinic laptop, a phone with no signal.

# The catch list

- **It is a part, not a product.** You get numbers. Building the search box, the index, the merging with keyword results, and the clinical validation on top is your job, and Google says the raw output is not meant to inform diagnosis or treatment.
- **The licence is Google's terms**, not Apache or MIT. Free to download under those terms, but a hospital legal team will read them before building on it, and the Hugging Face download sits behind accepting them.
- **Close calls are the norm.** Several of my results, right and wrong, were decided by less than 0.01 of similarity. On a real archive with millions of notes, the top answer will often be a near-tie, which is another argument for showing several results and merging with keyword search rather than trusting one winner.
- **My test is small and invented.** 36 notes I wrote, 24 questions I wrote, text only. It shows the mechanism working and failing in the expected places; it says nothing about accuracy on real records. Google's benchmarks say more, with the caveat that they are Google's.

# Try it

The text model is a 310 MB download through [Ollama](https://ollama.com/library/embeddinggemma-biomed) (`ollama pull embeddinggemma-biomed`), and Google lists support in Hugging Face Transformers, Sentence Transformers, llama.cpp and others. My test script and its full results are downloads below: [run-biomed-search.py](run-biomed-search.py) and [results.json](results.json). The script contains all 36 invented notes and 24 questions, runs the four searchers, and prints every question's winner and runner-up, so you can see the near-ties for yourself. It expects the model file saved as `model-q8_0.gguf` next to the script and a llama.cpp `llama-server` binary in the folder named by the `LLAMA_DIR` setting at the top; those are the two things to set up.

If you run a clinic, a lab, or any archive that cannot leave the building, the practical takeaway is narrow and useful: meaning search over medical text no longer requires sending the text anywhere, and it no longer requires a big machine. Pair it with the keyword search you already have. Each one covers the other's blind spot, and in my little test, between them, they covered everything.

# Sources

- [Introducing EmbeddingGemma for Biomedicine](https://blog.google/innovation-and-ai/technology/health/embeddinggemma-biomed/) — Google, December 17, 2026. Release, sizes, memory, benchmark claims, Crane AI Labs example.
- [EmbeddingGemma for Biomedicine, Health AI Developer Foundations](https://developers.google.com/health-ai-developer-foundations/embeddinggemma-biomed) — Google for Developers. Configurations, context window, performance highlights, intended use and limits.
- [google/embeddinggemma-biomed](https://huggingface.co/google/embeddinggemma-biomed) — Hugging Face model card. Parameters, architecture, licence gating.
- [embeddinggemma-biomed](https://ollama.com/library/embeddinggemma-biomed) — Ollama library. The 310 MB text model file I ran, and its intended-use note.
- [run-biomed-search.py](run-biomed-search.py) and [results.json](results.json) — my test: 36 invented notes, 24 questions, four searchers, every score.

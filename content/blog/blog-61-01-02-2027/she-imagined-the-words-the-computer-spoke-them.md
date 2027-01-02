---
title: "She imagined the words. The computer spoke them."
slug: she-imagined-the-words-the-computer-spoke-them
date: 2027-01-02
description: "Mary, 68, is losing her speech to a motor neuron disease. A brain implant with 421 electrodes is learning to turn the words she imagines into a voice, and a small simulation lets you feel why that training is hard."
tags: [brain-computer-interface, paradromics, ai, health]
cover: img/cover.png
coverAlt: "Title card reading: She imagined the words. The computer spoke them. A brain implant with 421 electrodes is learning to turn imagined speech into a voice, one practised sentence at a time. Beside the text, a grid of 421 small dots, some lit in yellow."
---

![Title card reading: She imagined the words. The computer spoke them. A brain implant with 421 electrodes is learning to turn imagined speech into a voice, one practised sentence at a time. Beside the text, a grid of 421 small dots, some lit in yellow.](img/cover.png)
:::describe
The cover grid has 421 dots, one for each electrode in the implant described in this post. A few dozen are lit yellow, standing for the electrodes that fire most for one imagined word. The rest stay dark.
:::

"I am able to communicate with others in conversation," Mary said, in an interview where she did not try to speak out loud at all. "I am so happy I chose to do this."

Mary is 68, a retired nurse living outside Bay City, Michigan. She has primary lateral sclerosis, a disease that slowly breaks down the nerve cells that control movement, including the muscles used for speaking. Her husband Bob often has to interpret her words for other people, and as he put it to [Michigan Medicine](https://www.michiganmedicine.org/health-lab/new-brain-implant-helps-michigan-woman-communicate-converting-thoughts-speech), the hardest part is timing: a conversation moves on before she can join it.

In June 2026, surgeons at the University of Michigan implanted a device called Connexus, made by a company called Paradromics, in Mary's brain. She is the first person to receive it for long-term use, as part of a clinical trial called Connect-One for people who struggle to communicate because of paralysis. On December 30, Michigan Medicine published an update on her progress, and the newest part of it is the part in the title of this post: she has been practising generating speech by imagining words, without making any sound, and the system turns those imagined words into text and a spoken voice.

That is a different thing from reading minds, and the difference matters. Nobody is pulling private thoughts out of her head. Mary deliberately forms words in her mind, the way you silently rehearse a sentence before saying it, and software trained on her own practice sessions recognises the pattern. This post explains how that training works, why imagined speech is the hard version of the problem, and what happened when I rebuilt the training loop as a small simulation you can run yourself.

# First she spoke, then she whispered, then she imagined

The story did not start with imagined speech. In September 2026, Mary used the implant to produce unprompted speech in real time: she attempted to speak, and her chosen words came out of a computer speaker. Her first free sentence was "Ok, I have a lot to say" — Michigan Medicine's spelling; Paradromics writes "Okay". That same afternoon she talked with her surgeon and had a phone conversation with her daughter and two of her grandchildren, according to Michigan Medicine. [Paradromics' own announcement](https://www.businesswire.com/news/home/20260914434545/en/Paradromics-Achieves-Real-Time-Speech-with-Connexus-Brain-Computer-Interface) from September 14 says that first sentence was decoded exactly as she intended, with no errors. That is the company's account of its own milestone, and neither report gives independent accuracy figures across many sentences, so treat the perfect sentence as a demonstration, not a measured error rate.

Attempted speech means trying to produce the words, moving toward speech even if the sound is weak or absent. It worked first, and it worked best. But her disease is progressive, which means the ability to attempt speech may fade too. So the team deliberately walked her down a ladder: from speaking, to whispering, to imagining words with no sound at all. In one of her first recorded conversations using imagined speech, Michigan Medicine reports, she talked about retiring from nursing, her favourite winter activity — "sitting by the fire" — and why she loves her community.

Why is the last rung of that ladder so much harder? When you attempt to speak, your brain sends strong, well-practised commands toward the muscles of your mouth and throat, and activity like that is what the implant listens to. When you only imagine speaking, the signals are weaker and more variable — the same word does not produce quite the same pattern twice. Michigan Medicine notes that studies have shown decoding imagined speech is substantially more difficult than decoding spoken language. Weaker signal, wandering pattern: that is the whole engineering problem in one sentence, and it is exactly what my simulation below is built to show.

![Animation comparing two rows of channel bars for the same word. The top row, attempted speech, shows tall steady yellow bars. The bottom row, imagined speech, shows shorter, jittery bars.](img/signal.gif){poster=img/signal-poster.png}
:::describe
Two rows of 421 thin bars stand for the implant's electrodes during one word. In the attempted-speech row the important bars are tall and steady from frame to frame. In the imagined-speech row the same bars are shorter and jump around, because the signal is weaker and less consistent. The bars are a sketch of the idea, not recorded brain data.
:::
*Still frame: attempted speech above, imagined speech below, same word.*

# How a thought becomes a sentence

A brain-computer interface, or BCI, is a device that records activity from the brain and turns it into commands for a computer. Connexus contains 421 microelectrodes — tiny sensors that read signals from individual neurons, the cells that carry messages in the brain. A lead wire carries the data to a sending unit implanted in Mary's chest, which sends it through her skin to a receiver she wears. Nothing pokes through the skin, which matters for a device meant to stay in place for years. From the receiver, the signal reaches a computer, where the intended words are decoded and turned into text and speech.

![Diagram of six steps: Mary imagines a word making no sound, 421 electrodes read neuron signals, a chest unit sends data through skin, a worn receiver passes it to a computer, a decoder matches patterns to words, and text and voice speak it out loud.](img/pipeline.png)
:::describe
Six boxes in a row show the path from intention to voice. Mary imagines a word. The 421 electrodes read signals from individual neurons. A unit in her chest sends the data through intact skin to a receiver she wears. The receiver passes it to a computer, where decoder software matches the pattern to intended words, and the result is spoken aloud and shown as text.
:::

The decoder is the AI part of this story, and it is worth being precise about what it does. It does not understand English the way a chatbot does. It is pattern-matching software: during practice, it learns what Mary's brain activity looks like when she intends a particular word, and later it compares new activity against what it learned in practice and produces the words it judges most likely. Paradromics says it has found distinct patterns for listening, preparing to speak, attempted speech, and imagined speech, and that Mary and the decoder adapt to each other over time. Neither report says what kind of model the decoder is, how large its vocabulary is, or how fast it runs, so anything beyond "trained on her practice" would be guessing.

The practice itself has a name: copy tasking. A word or phrase appears on a screen, Mary attempts or imagines saying it, and the engineers compare what she intended with what the decoder produced. Every mismatch is a lesson. It is the same basic loop as training any AI system — show it examples with known answers, measure the errors, adjust — except the examples come from one person's brain, one sentence at a time, week after week. As the neurosurgeon who led her implantation, Matthew Willsey, put it: "Learning to use a BCI is — in some ways — similar to learning how to speak or walk again after an injury. It takes practice, patience and dedication."

# I rebuilt the training loop to feel the hard part

Reading about weaker, more variable signals is one thing. I wanted to see what that weakness does to a decoder, so I built a small simulation of the copy-task loop. To be clear about what this is: it is a teaching simulation with invented patterns, not Paradromics' system and not brain data. It keeps only the shape of the problem — many channels, words as patterns, practice as the cure.

Here is the setup. There are 421 simulated channels, matching the electrode count, and 200 words. Each word has a fixed pattern across the channels, with about 12 percent of channels strongly active, the way a chord uses some piano keys and not others. One trial of a word is that pattern scaled by a signal strength, plus random noise. The decoder is the simplest honest one: during training it averages the pattern it sees for each word across the copy-task repetitions, and during testing it guesses whichever word's average pattern looks most similar to the new trial. I ran three conditions. Attempted speech gets full signal strength and moderate noise. Whispered gets less strength and a little pattern drift, meaning the pattern itself wanders slightly each trial. Imagined gets under half the strength and more drift, so the noise looms larger against the weaker signal. Those numbers are my choices to model "weaker and more variable", not measurements from Mary's implant.

![Line chart of simulated word accuracy against copy-task repetitions per word. Attempted speech starts near 100 percent. Whispered starts at 44.5 percent and climbs to near 100. Imagined starts at 7.2 percent and climbs to 91.5 percent at 50 repetitions.](img/accuracy.png)
:::describe
Three lines show how word accuracy grows with practice in the simulation. Attempted speech is already at 99.5 percent after one practice try per word. Whispered speech starts at 44.5 percent and reaches about 100 percent by 20 tries. Imagined speech starts at 7.2 percent — still far above the 0.5 percent of pure guessing — and climbs steadily to 91.5 percent at 50 tries, without fully catching up.
:::

The result is a clean picture of why the team climbed down that ladder slowly instead of starting at imagined speech. With one practice try per word, the simulated decoder gets 99.5 percent of attempted words right, 44.5 percent of whispered words, and just 7.2 percent of imagined words. Practice fixes most of it: at 50 tries per word, imagined decoding reaches 91.5 percent. But notice what practice cannot fully fix in this setup — the imagined line is still climbing at the right edge of the chart, and by 50 tries it still has not reached the attempted line, because the weaker signal and the drift keep the target moving.

There is a second number worth feeling. A conversation is sentences, not single words. If each imagined word is right 78.8 percent of the time — the simulation's figure at 20 practice tries — then a six-word sentence comes through completely correct only about 24 percent of the time, assuming each word succeeds or fails on its own. That gap between "most words right" and "the sentence I meant" is why speech systems often add a language model on top — software that uses context to repair likely mistakes — and why a single perfect first sentence in a press release tells you less than an error rate over a thousand sentences would.

![Animation stepping through practice counts of 1, 2, 5, 10, 20 and 50 tries per word, with imagined-speech accuracy in the simulation rising from 7.2 percent to 91.5 percent.](img/training.gif){poster=img/training-poster.png}
:::describe
Six frames show the same row of 421 channel bars sharpening as practice increases. The accuracy figure under the bars rises with each frame: 7.2 percent after 1 try per word, 14.7 after 2, 36.2 after 5, 58.2 after 10, 78.8 after 20, and 91.5 after 50. The bars are a sketch; the percentages are the simulation's measured results.
:::
*Still frame: after 50 practice tries per word, 91.5 percent of imagined words decoded correctly in the simulation.*

You can run this yourself. [decoder-trainer.html](decoder-trainer.html) is a single page you can open in a browser: pick the attempted, whispered, or imagined preset, set the practice repetitions, and watch it train and decode "I have a lot to say". The script behind the chart is [decoder_sim.py](decoder_sim.py), and its full numbers are in [results.json](results.json). Both are small enough to read in one sitting, which is the point — the loop that teaches a decoder is not mysterious. The hard part is doing it with real neurons, in a real person, safely, for years.

# What is proven, and what is not yet

It helps to separate the layers here. What Michigan Medicine and Paradromics have reported is one participant, implanted in June 2026, who by September was choosing her own sentences in real time through attempted speech, and who was reported on December 30 to have practised conversations through imagined speech. She is followed as part of Connect-One, an early feasibility study — a small first trial whose main job is preliminary safety information, registered as NCT07357428. The device received an Investigational Device Exemption from the FDA in November 2025, which is permission to test it in people, not approval to sell it. Michigan is one of three sites recruiting more participants, and researchers will follow Mary for six years.

What neither report includes: a peer-reviewed paper, a words-per-minute speed, an error rate over many sentences, how large the vocabulary is, or results from a second person. None of that makes the milestone smaller — a fully implanted system, with nothing crossing the skin, carrying a person's own chosen sentences to her grandchildren by phone, through attempted speech, is a real step. It just means the honest headline is the one about one woman and a training loop, not a finished product. The six-year follow-up exists precisely because the open questions are about durability: do the electrodes keep hearing clearly, does the decoder stay accurate as the disease progresses, and does imagined speech keep improving with practice the way the simulation suggests it can?

There is one more thing this story clarifies. The AI here is personal, not general. It is trained on one person's practice sentences, adapting as she adapts. Mary is, in a literal sense, teaching the software her own inner voice, one copy task at a time — and what she teaches it, Paradromics' chief scientific officer Vikash Gilja noted, will shape how the next participants learn with their decoders. "Every participant helps the next."

Before her surgery, Mary said she felt like "an astronaut" preparing for launch, and that she joined the study because she wants everyone to benefit from the device. The December update is what that looks like from the inside: not a sudden breakthrough moment, but a retired nurse practising sentences she only imagines, while 421 electrodes listen and a decoder gets a little better at hearing her.

# Sources

- Michigan Medicine, December 30, 2026: [New brain implant helps Michigan woman communicate by converting thoughts to speech](https://www.michiganmedicine.org/health-lab/new-brain-implant-helps-michigan-woman-communicate-converting-thoughts-speech) — Mary's story, the 421 electrodes, copy tasking, the move from speaking to whispering to imagining, and the six-year follow-up.
- Paradromics via Business Wire, September 14, 2026: [Paradromics Achieves Real-Time Speech with Connexus Brain-Computer Interface](https://www.businesswire.com/news/home/20260914434545/en/Paradromics-Achieves-Real-Time-Speech-with-Connexus-Brain-Computer-Interface) — the September free-speech milestone, the first sentence, and the company's account of attempted versus imagined patterns.
- Connect-One early feasibility study, registered as NCT07357428 on ClinicalTrials.gov — the trial design and its safety-first purpose.
- My simulation: [decoder_sim.py](decoder_sim.py), [results.json](results.json), and the playable [decoder-trainer.html](decoder-trainer.html). Invented patterns, seed 20270102; the accuracy figures in this post come from those files.

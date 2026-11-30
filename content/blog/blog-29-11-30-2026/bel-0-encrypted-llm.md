---
title: "Can a chatbot answer a question it never reads? Bel-0, explained"
slug: bel-0-encrypted-llm
date: 2026-11-30
description: "Belfort's Bel-0 runs Llama 3.1 8B entirely under fully homomorphic encryption — 1.7 tokens a second, first token in 4.8 seconds, and a public demo that runs on a single shared key."
tags: [Bel-0, fully homomorphic encryption, FHE, privacy, LLM inference]
cover: img/cover.png
coverAlt: "Title card reading 'Can a chatbot answer a question it never reads? Bel-0, explained.' Below it, three facts: 1.7 tokens a second generation speed, first token in 4.8 seconds, on eight B200 GPUs; 32 layers under encryption, attention, feed-forward, token choice — all of it; and 1 shared key in the public demo — the design is private, this preview is not."
---

![Title card reading "Can a chatbot answer a question it never reads? Bel-0, explained." Below it, three facts: 1.7 tokens a second generation speed, first token in 4.8 seconds, on eight B200 GPUs; 32 layers under encryption, attention, feed-forward, token choice — all of it; and 1 shared key in the public demo — the design is private, this preview is not.](img/cover.png)

On November 30, 2026 — the fourth anniversary of ChatGPT's launch — a Belgian startup called Belfort Labs opened a public demo of something that sounds impossible: a chatbot that answers your questions without ever reading them. Bel-0 runs Meta's Llama 3.1 8B entirely under fully homomorphic encryption, or FHE. Your browser scrambles the prompt before it leaves your device, the server runs the whole model on that scrambled text, and only your key can turn the reply back into words. Belfort describes it as the first LLM built to use FHE, and the first encrypted LLM to produce more than one token per second.

The two numbers that matter are 1.7 tokens a second and one shared key. The first is a genuine milestone: encrypted language models used to take minutes for every token, and Bel-0 is roughly twenty times faster than the best academic prototype. The second is the catch: the public demo runs on a single encryption key stored on Belfort's own server and shared by every visitor, so the demo is not actually private. Belfort says so itself, and Wired's advice is blunt — do not send it secrets.

This post is about the idea underneath the launch. What it means for a model to compute on data it cannot see, why that has always been so slow, why 1.7 tokens a second is the number that matters, what it costs, and what would have to change before any of this is practical. The milestone is real, and so are the limits.

## What Bel-0 is

Belfort Labs is a spinout of COSIC, the cryptography group at KU Leuven — the lab behind AES, the encryption standard most of the internet runs on. The company says Google is its first customer and that it works with LG, Swift, and NATO. Bel-0 is its first public demonstration: a research preview, live for three days at bel.belfortlabs.com, and explicitly a proof of feasibility rather than a product. There is no app, no price, and no commercial version.

The launch numbers, as Belfort reports them:

| | Bel-0 |
| --- | --- |
| Model | Meta Llama 3.1 8B Instruct, unmodified |
| Hardware | 8 NVIDIA B200 GPUs, one user at a time |
| Time to first token | 4.8 seconds |
| Generation speed | 1.7 tokens per second |
| Encryption | CKKS fully homomorphic encryption, 128-bit security |
| Prompt cap | 128 tokens; 513 tokens per request, answer included |
| Memory | None — every question starts from scratch |

The speed and cost figures in this post come from Belfort's own white paper and announcement, as reported by Wired and others — nothing in them has been independently reproduced yet.

Two details in that table do more work than the rest. "Unmodified" matters because the usual way to make a model run under encryption is to change the model — swap out the awkward operations for friendlier ones, shrink it, quantize it hard. Belfort says it ran Llama 3.1 8B as released, all 32 transformer layers, including attention, feed-forward, and normalization — and even the choice of the next token stays encrypted, so the server generates a full response without ever seeing a plaintext prompt, the model's activations, or the answer. And "one user at a time" matters because eight of Nvidia's largest GPUs are serving a single person at roughly two words a second.

## How a model computes on data it cannot see

Fully homomorphic encryption is an old idea that took decades to become practical for anything at all. The first scheme that could do it was proven possible by Craig Gentry at IBM in 2009. The concept is simple to state and strange to picture: you encrypt a number, hand the ciphertext to a computer that has no key, and the computer adds and multiplies those ciphertexts. When you decrypt the result, you get the same answer as if the computation had been done on the original numbers. The computer did the arithmetic without ever seeing the values.

Bel-0 uses the CKKS scheme, published by Cheon, Kim, Kim, and Song in 2017. CKKS is the standard choice for machine learning under encryption because it works on real numbers and accepts from the start that the answer will be approximate — the same way a floating-point number is approximate. A neural network's weights and activations are already approximate, so a scheme that returns an answer "correct to a number of bits" fits the workload. The security level is 128 bits, the usual target, and the scheme is lattice-based, which is also the family behind most post-quantum cryptography.

The workflow has four steps:

![Four-step diagram. Step 1, your device: tokenizes the prompt and encrypts it with CKKS at 128-bit security — only the keyholder can read it. Step 2, Belfort's server: runs all 32 transformer layers on the ciphertext, never decrypting it. Step 3, back to you: the server returns encrypted tokens and never sees the answer either. Step 4, your device again: decrypts the reply with the key. Plaintext exists only at the two ends. A note adds that in the public demo, step 4 uses one key shared by all visitors.](img/workflow.gif){poster=img/workflow-poster.png}

That last step is where the demo departs from the design, and it is worth being precise about. In a private deployment, you would generate your own key, keep it on your device, and the server would never hold anything that could decrypt your traffic. In this preview, generating a key takes about an hour and the server needs around 45 GB of extra key material per user, so Belfort uses one shared key stored on its own servers — and publishes the seed it was generated from, which means anyone who obtains a preview ciphertext can decrypt it. The design's guarantee is real. The demo's arrangement does not deliver it. Belfort says the preview should be used only with test data.

## Why encrypted math is slow: noise

The reason FHE is slow is not that encryption is slow. It is that every encrypted multiplication makes the ciphertext noisier, and a transformer is an enormous pile of multiplications.

A CKKS ciphertext is a pair of large polynomials with thousands of coefficients. Each number you want to compute on becomes one of these. Adding two ciphertexts is cheap. Multiplying them is expensive, and it grows the noise buried inside the ciphertext — the random error that keeps the encryption secure. Multiply a few too many times and the noise swallows the signal: decrypt, and you get garbage.

The fix is called bootstrapping. It runs the decryption function itself, homomorphically, inside the ciphertext — refreshing the noise without ever exposing the plaintext. It works, and it is by far the most expensive operation in the whole system. A single inference runs 32 layers of matrix multiplications, each one growing the noise, each one eventually needing a refresh. The diagram below is schematic, not measured, but the shape is the point: noise climbs with every multiply, bootstrapping knocks it back down, and the computation only survives because the resets keep happening.

![Schematic diagram of noise against depth of computation. A line climbs steadily as multiplications accumulate, then drops sharply at each bootstrapping step, forming a sawtooth that stays below the line marked 'too noisy to decrypt'. Vertical markers label the drops as bootstraps. A caption reads: a transformer is 32 layers of multiplies — without bootstrapping, the noise would drown the answer long before the last layer.](img/noise.png)

This is also why transformers are a particularly unfriendly workload for FHE. The scheme natively supports addition and multiplication, and not much else. Everything a transformer does that is not a multiply — the softmax that turns scores into probabilities, the activation functions, the layer normalizations, the comparisons involved in picking the next token — has to be approximated with polynomials, and each approximation costs multiplications, which cost noise, which costs bootstraps. Attention is quadratic in sequence length, so a longer prompt does not just cost more compute, it costs more noise budget. That is one reason the preview caps prompts at 128 tokens.

The approximation has a visible consequence: Bel-0's answers are not bit-identical to the plaintext model's. In Belfort's own accuracy test — 304,061 tokens generated from 1,000 prompts — 0.028% of next tokens differed from a plaintext reference, and every difference was between near-tied candidates, where a tiny numeric wobble is enough to flip the choice. That is a reassuring number for the encryption, and it is also a reminder of what it does not say: it measures fidelity to the plaintext model, not whether the answers are good. Llama 3.1 8B is a small model by 2026 standards, and in Wired's brief testing Bel-0 gave plenty of partially or fully wrong answers — including lunch recommendations scattered across New York when asked about a single Brooklyn neighborhood. The encryption preserves the model faithfully. The model itself is the limit on quality.

## Why 1.7 tokens a second matters

For years, the honest answer to "can you run an LLM under FHE?" was "in principle, yes; in practice, minutes per token." Belfort's CTO, Michiel Van Beirendonck, puts it the same way in the announcement: "Encrypted LLMs used to take minutes for every token." The best academic work had pushed that down to seconds per token. Sylph, a June 2026 paper that runs Llama 3.1 8B under CKKS on multiple GPUs, reports about 20 seconds to process a 128-token encrypted prompt and roughly 18 seconds per generated token on eight RTX PRO 6000 GPUs — about 0.056 tokens a second, which would make Bel-0 roughly thirty times faster. Belfort's white paper puts Sylph at 0.083 tokens a second instead, measured on four B200s, which gives the twenty-times gap Belfort claims in its press release. Different hardware, different numbers; either comparison puts Bel-0 an order of magnitude ahead — and it is the first encrypted LLM past one token per second.

![Bar chart of time to write 100 tokens, per Belfort's white-paper table. Sylph, June 2026, at 0.083 tokens a second, takes about 20 minutes. Bel-0, November 2026, at 1.7 tokens a second, takes about 1 minute. A note adds that a typical chatbot does the same 100 tokens in under a second, at about 140 words a second according to Wired, and that the gap of roughly 70 times is the whole story. The arithmetic is shown: 100 divided by 0.083 is about 1,205 seconds; 100 divided by 1.7 is about 59 seconds. Sylph's own paper reports about 18 seconds per token — on that figure, 100 tokens take about 30 minutes. Bar lengths are on a log scale; the labels are the real numbers.](img/speed.gif){poster=img/speed-poster.png}

One token per second is an arbitrary line, but it is a meaningful one. Below it, the system is a batch job: you submit a prompt and come back later. Above it, it is an interactive system, just a very slow one. At 1.7 tokens a second, a hundred-token answer — a few sentences — takes about a minute. The first token arrives after 4.8 seconds, which is the prefill: processing the whole encrypted prompt before generation starts. You can watch a chatbot think at that speed, the way Wired's Andy Greenberg did, and he compared it to talking to the sloth at the DMV counter in Zootopia. But the direction of travel is what matters: minutes per token, then seconds per token, then tokens per second. Bel-0 is the first step that reads as a rate rather than a wait.

## What it costs

Speed is only half the price. The other half is money, and Belfort does not hide it either. Wired reports that Bel-0 costs Belfort more than 600 times as much to run as a typical LLM, and about 70 times slower — roughly two words a second against a typical chatbot's 140.

The white paper gives a second, steeper figure for a different configuration. In its most economical setup — several users sharing one B200 GPU, estimated, and far slower per user — Belfort puts the cost at about 2,800 tokens per dollar, against 5,600,000 tokens per dollar for the same model in plaintext on premises. That is a gap of roughly 2,000 times. The preview as run, one user on eight B200s, is about 440 tokens per dollar. These two cost figures measure different setups against different baselines, so they do not contradict each other; they bracket the gap. Both come from Belfort, and neither has been independently verified.

![Bar chart of what a dollar buys, in tokens, on a log scale. Plaintext reference, same model on premises: 5,600,000 tokens. Bel-0, cheapest (shared B200, estimated): 2,800 tokens. Bel-0, preview (one user, eight B200s): 440 tokens. Sylph, cheapest config: 87 tokens. A note adds that the cheapest Bel-0 config costs about 2,000 times the plaintext reference, and that Wired reports a separate figure — over 600 times the running cost of a typical LLM. Different setups, different baselines; both come from Belfort.](img/cost.png)

Why so expensive? Three things stack up. First, the ciphertexts are enormous: every number in the model becomes a large polynomial, so the memory and bandwidth dwarf the plaintext computation. Second, bootstrapping is pure overhead — computation that exists only to keep the encryption alive, producing nothing the user asked for. Third, the hardware is wrong for the job: GPUs are built for dense floating-point matrix math, and FHE spends much of its time on polynomial transforms and key switching that GPUs handle poorly. Eight B200s serving one user at two words a second is the price of running a workload the hardware was never designed for.

## The demo is not private

This is the part of the story that deserves the most care, because it is the easiest to get wrong in either direction. Bel-0's design is genuinely private: in a real deployment, the server would never hold your key, never see your prompt, never see the answer. The public demo is not that deployment, and the reason is an engineering constraint, not a trick. Generating a user's keys takes about an hour, and the server needs around 45 GB of extra key material per user. For a three-day public preview, per-user keys were not feasible, so Belfort used one key for everyone, stored it on its own server, and published the seed it was generated from.

The consequence is plain: Belfort can decrypt demo conversations, and so can anyone else who obtains a preview ciphertext. Wired puts it plainly: the privacy promises are "currently for demonstration purposes only," and the company's own guidance is to use test data only. That is the right way to read the demo — as a public proof that the computation works end to end, not as a private service. The distinction matters because the launch's whole pitch is privacy, and a reader who tries the demo with a real contract or a real patient file would be making exactly the mistake the demo's own documentation warns against.

The shared key is disclosed, not buried, and the company publishes the numbers that make it look bad — the speed, the cost, the caps — alongside the numbers that make it look good. That disclosure is part of why the launch is worth taking seriously, and it is also why the demo's limits are stated here rather than discovered by a reader.

## Where it sits

Bel-0 is not the first attempt at private AI in the cloud. It is the third approach, and the other two are far more practical today. That is the judgment of Johns Hopkins cryptographer Matthew Green, who called Bel-0 "a huge technical achievement" and "orders of magnitude of improvements over the state of the art," while adding that it is "not practical yet."

The first approach is the simplest: run the model yourself. A local model on your own machine never sends your data anywhere. It is also the most limited, because the models you can run locally are small and your hardware is finite.

The second is trusted hardware. Services like Confer and Maple run models inside trusted execution environments — secure enclaves on the processor that the rest of the machine cannot inspect. A TEE-based model runs at roughly normal speed, which is why Wired calls it the best current balance of practicality and privacy. The catch is that the data is decrypted inside the enclave, so the guarantee rests on the hardware behaving as promised. It has not always done so: research like Georgia Tech and Purdue's TEE.fail has shown side-channel attacks that defeat enclave protections, most plausibly by a malicious insider or someone with physical access to the server. By the strict definition — no unencrypted data ever present on a server, only on users' devices — TEE-based models are not end-to-end encrypted, even when they describe themselves that way.

FHE is the third approach, and its advantage is exactly that strict definition. Nothing is ever decrypted on the server, so there is no enclave to attack and no plaintext in memory to subpoena. Its disadvantage is everything in the previous three sections: seventy times slower, hundreds to thousands of times more expensive, small models only, short prompts, no memory. A fourth option is contractual rather than technical — pay a major provider for zero data retention — which protects you against the provider's business model, not against the provider itself. Green again: "We need every possible tool available to us, and this gives us a tool. Now we have a third approach. And that's valuable."

## What would have to change

Belfort's roadmap has three steps, and each one is doing different work. Next year comes Bel-1, a 27-billion-parameter model designed for encrypted computing from the ground up, with a target of up to 37.6 tokens a second. The target assumes a further twofold improvement in the underlying algorithms by the end of 2027, and the model itself does not exist yet — it is a plan, not a measurement. The design-for-FHE idea is the important part: a model whose operations are chosen to be cheap under encryption, rather than a standard model forced through an encryption-shaped hole, should need fewer of the expensive polynomial approximations that make Bel-0 slow.

After that comes dedicated hardware — chips built for FHE's polynomial transforms rather than for dense floating-point math. The company aims, by 2029, to make encrypted cloud AI cheaper than buying GPUs and running models in-house. That is the number to watch, because it is the point at which the argument stops being about cryptography and starts being about total cost of ownership. De Poorter again: "We're betting that it will be actually cheaper in terms of total cost of ownership to use this end-to-end encrypted cloud computing model than to start buying a lot of GPUs and putting them in your basement in order to run AI with total privacy."

Three things could break that bet: the algorithmic gains might not arrive on schedule, the hardware might cost more or arrive later, and the models that matter by 2029 might be far larger than 27 billion parameters — a quality gap as well as a speed gap. None of that is an argument against the work. It is an argument for reading the roadmap as bets with dates attached, and checking them when the dates arrive.

## The bottom line

Bel-0 is a real milestone with honest limits. A complete language model — all 32 layers, token selection included — now runs entirely on encrypted data at 1.7 tokens a second, twenty times faster than the best academic prototype, on hardware that was never designed for the job. The encryption barely changes the model's answers. The cost is hundreds to thousands of times a plaintext run, the prompts are capped at 128 tokens, there is no conversation memory, and the public demo's shared key means the preview itself is not private.

None of that makes the launch less interesting. It makes it more interesting, because the interesting question was never "is this usable today" — it plainly is not. The question is whether the third approach to private AI exists at all, and whether its costs fall fast enough to matter. On November 30, 2026, the answer to the first half became yes, in public, with numbers attached. The second half is a bet with a 2029 date on it. I will be checking.

## Sources

- Belfort, "Belfort launches the first encrypted LLM to enable companies to use AI without decrypting their data," PRNewswire, November 30, 2026. https://www.prnewswire.com/news-releases/belfort-launches-the-first-encrypted-llm-to-enable-companies-to-use-ai-without-decrypting-their-data-302951839.html
- Andy Greenberg, "An Actual End-to-End Encrypted AI Chatbot Has Arrived — Sort Of," Wired, November 30, 2026. Wired's site is paywalled; the full text is readable via syndication at https://dailyfoxnews.com/news/73003/an-actual-end-to-end-encrypted-ai-chatbot-has-arrived-sort-of
- Neuralbrew, "Belfort opens Bel-0, a language model that computes on encrypted data," November 30, 2026 — detailed reading of Belfort's white paper, including the Bel-0/Sylph comparison table and the cost estimates. Belfort's white paper itself is linked from the demo site; the figures quoted here are from Neuralbrew's reading of it. https://neuralbrew.ai/en/articles/2026/11/belfort-bel-0-llm-encrypted-data-homomorphic-encryption/
- Unite.AI, "Belfort Labs Releases Bel-0, an LLM Running Entirely on Encrypted Data," November 30, 2026. https://www.unite.ai/belfort-labs-releases-bel-0-an-llm-running-entirely-on-encrypted-data/
- gptonline.ai, "Bel-0 Encrypted LLM Answers Questions It Never Sees," November 30, 2026 — key-generation time and key-material figures, and the accuracy test. https://gptonline.ai/belfort-bel-0-encrypted-llm/
- "Scaling up FHE-based Privacy-Preserving ML: Higher Throughput, Longer Inputs for LLama-3-8B" (Sylph), arXiv:2601.18511, June 2026. https://arxiv.org/html/2601.18511
- Cheon, Kim, Kim, and Song, "Homomorphic Encryption for Arithmetic of Approximate Numbers" (CKKS), ASIACRYPT 2017. Background on the scheme: https://www.lattices.io/dev/fhe
- Craig Gentry, "Fully Homomorphic Encryption Using Ideal Lattices," STOC 2009.
- Demo: https://bel.belfortlabs.com/

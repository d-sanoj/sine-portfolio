---
title: "I counted the tokens in my agent prompt. 85% of them aren't the question."
slug: i-counted-the-tokens-in-my-agent-prompt
date: 2026-12-07
description: "OpenAI's rule of thumb says 1,000 tokens is about 750 words. I ran four real tokenizers over prose, code, JSON, numbers, and my own agent prompt — and the rule only holds for prose."
tags: [tokens, tokenization, LLM, prompts, measurement]
cover: img/cover.png
coverAlt: "Title card reading 'I counted the tokens in my agent prompt. 85% of them aren't the question.' Below it, three numbers: 85% of the prompt is scaffolding, 1,000 tokens hold 924 words of prose but only 333 words of code, and plain English costs 12 tokens where JSON costs 33."
---

![Title card reading "I counted the tokens in my agent prompt. 85% of them aren't the question." Below it, three numbers: 85% of the prompt is scaffolding, 1,000 tokens hold 924 words of prose but only 333 words of code, and plain English costs 12 tokens where JSON costs 33.](img/cover.png)

Every price in LLM-land is quoted in tokens, and every context window is measured in them. But nobody tells you what a token actually costs you, in the text you write. The rule everyone quotes is OpenAI's: one token is about four characters, about three-quarters of a word, so 1,000 tokens is about 750 words. I have quoted it myself. This week I decided to check it — not by reading about tokenizers, but by running four real ones over text I actually send: prose, code, JSON, numbers, URLs, and the full prompt of a code-review agent I use.

The short version: the rule of thumb is fine for prose and wrong for almost everything else. My prose came out denser than the rule says — 924 words per 1,000 tokens, not 750. My code came out far thinner: 333 words per 1,000 tokens on the newest tokenizer, 215 on GPT-2's. And the agent prompt I was proud of turned out to be 85% scaffolding. The question I actually wanted answered was 47 tokens out of 314.

# How a tokenizer actually cuts text

A model never sees your words. It sees integers, and a tokenizer is the program that turns one into the other. Almost every model you use does it with byte-pair encoding, BPE, adapted from a 2016 machine-translation paper by Sennrich and colleagues: start with single characters, then repeatedly merge the most frequent adjacent pair into a new piece, until the vocabulary reaches its size. The pieces the merges produce become the tokens. A common word like `hello` earns a token of its own because it appeared constantly in training; a rare word gets cut into fragments because no merge ever covered it.

GPT-2's version, from Radford and colleagues in 2019, works at the byte level instead of the character level: text is first split into UTF-8 bytes, so any string at all can be encoded — there is no "unknown character", only more tokens. Before any merging happens, a regular expression pre-splits the text into chunks: contractions like `'t` get cut off, words are separated from following punctuation, and runs of digits are kept together. Then BPE merges run inside each chunk, using a table of about 50,000 merges learned from training data.

I wanted to be sure I understood that mechanism rather than just calling a library, so I wrote a from-scratch GPT-2 encoder in about 120 lines of Python — the byte mapping, the pre-tokenization regex, the merge loop — reading the real vocabulary and merge table from the GPT-2 files on my own machine. Then I checked it against `tiktoken`, OpenAI's own tokenizer library, on every piece of text in this post's measurements: 16 texts, and the two agreed token-for-token on all of them. The mechanism below is what that encoder does, and the counts below all come from `tiktoken` itself, using the four encodings it ships: `gpt2` (2019), `p50k_base` (the GPT-3/Codex era), `cl100k_base` (GPT-4 and GPT-3.5), and `o200k_base` (GPT-4o and newer). The encoding-to-model mapping is from OpenAI's own tiktoken cookbook. Vocabularies grew as the encodings did: 50,257 tokens for GPT-2, about 100,000 for `cl100k_base`, about 200,000 for `o200k_base`.

The script that ran every count, the from-scratch encoder, and the full results file are attached as downloads, and the same three files live in [this gist](https://gist.github.com/d-sanoj/3c18ffec85b14cc71bcc0a580484266f). Everything below is reproducible from them.

# What I counted

I wrote seven fixed samples — the kind of text that actually goes into a model — and counted each one four ways. The prose is a 98-word paragraph about tokenization. The code is a 10-line Python function. The JSON is a realistic API payload with a nested user record and a chat request. The rest are a Markdown doc, a numbers-heavy paragraph, two URLs, and a line mixing emoji, German, and Chinese. Words are counted the naive way, split on whitespace, because that is how the rule of thumb thinks about them.

| Sample | Words | GPT-2 | p50k | cl100k | o200k |
| --- | --- | --- | --- | --- | --- |
| Prose | 98 | 107 | 107 | 106 | 106 |
| Code | 39 | 181 | 151 | 117 | 118 |
| JSON | 48 | 238 | 206 | 178 | 176 |
| Markdown | 38 | 77 | 77 | 66 | 66 |
| Numbers | 16 | 51 | 51 | 53 | 53 |
| URLs | 6 | 52 | 52 | 43 | 41 |
| Emoji + German + Chinese | 11 | 47 | 47 | 36 | 31 |

Read the prose row first, because it is the most boring row in the table and that is the point. All four tokenizers, five years apart, count my paragraph at 106 to 107 tokens — about 1.08 tokens per word. English prose was already solved by GPT-2's tokenizer. If all you ever send is prose, the tokenizer generation does not matter, and you can stop reading the table there.

Everything else is where the generations differ, and code is where they differ most. My 39-word function costs 181 tokens under GPT-2 and 117 under `cl100k_base` — 35% fewer, for the same characters. JSON is the same story: 238 tokens under GPT-2, 176 under `o200k_base`, 26% fewer. The newer vocabularies learned the pieces code is made of — four spaces of indentation are one token under `cl100k_base` and four under GPT-2, `elif ` is two tokens instead of three, and `):` plus a newline is one instead of two — so they stop cutting code into fragments. `cl100k_base` and `o200k_base` are a dead heat on my code sample, 117 against 118; the big jump was GPT-2 to `cl100k_base`, not `cl100k_base` to `o200k_base`.

![Grouped bar chart of tokens per word for four text types across four tokenizers. Prose is flat at about 1.1 tokens per word for all four. Code falls from 4.6 tokens per word under GPT-2 to 3.0 under cl100k_base. JSON falls from 5.0 to 3.7. Numbers stay expensive at about 3.2 tokens per word for all four.](img/tokens-by-type.png)

:::describe
Tokens per word for four kinds of text, counted with four tokenizers. Prose is flat: 1.09 tokens per word under GPT-2, 1.08 under cl100k_base and o200k_base. Code falls from 4.64 under GPT-2 to 3.87 under p50k_base, 3.00 under cl100k_base, and 3.03 under o200k_base. JSON falls from 4.96 under GPT-2 to 3.71 under cl100k_base and 3.67 under o200k_base. The numbers sample — prices, an order number, a date, a phone number, pi — stays expensive everywhere: 3.19 under GPT-2 and 3.31 under cl100k_base and o200k_base. Newer tokenizers got dramatically better at code and structured text, and no better at numbers.
:::

The numbers row is the one that surprised me. It is the only row where the newer tokenizers are *worse*: 51 tokens under GPT-2, 53 under `cl100k_base` and `o200k_base`. The reason is visible in how they cut a long number. GPT-2 splits `1234567890` into `123`, `45`, `678`, `90`; the newer encodings split it into `123`, `456`, `789`, `0` — regular three-digit groups, left to right. Both take four tokens for ten digits. But the rest of my numbers paragraph — a price with commas and decimals, a phone number with dashes — tips the other way, and the totals land within two tokens of each other. The honest summary is that numbers are expensive under every tokenizer, about 3.2 tokens per word, and five years of vocabulary growth did not fix that. URLs improved (52 to 41 tokens, 21% fewer), and non-English text improved nearly as much (47 to 31 tokens, 34% fewer): eight Chinese characters take 15 tokens under GPT-2 and 8 under `o200k_base`, and two emoji take 6 tokens under GPT-2 and 4 under `o200k_base`.

Now the budget version of the same numbers, because budgets are what people actually feel. A thousand tokens buys 916 words of my prose under GPT-2 and 924 under `cl100k_base` and `o200k_base` — denser than OpenAI's 750-word rule of thumb, because my paragraph is plain common words and the rule is an average over messier text. A thousand tokens buys 333 words of my code under `cl100k_base` and only 215 under GPT-2. So the rule of thumb is a prose number. If you are budgeting a coding agent's context window in words, you are off by a factor of three before you start.

# The agent prompt is 85% scaffolding

The sample that matters most is the one I actually send: a code-review agent prompt, built the way most agent prompts are built. A system prompt telling it to reply with JSON only and rank issues as blocking, should-fix, or nit. A JSON schema defining the reply shape. Two few-shot examples, one with an issue and one clean. Then the user's question: a real one, about a retry loop in `payments.py` that calls `charge()` three times on timeout with no idempotency key.

Counted with `cl100k_base`, the prompt is 314 tokens. The question is 47 of them — 15.0%. The rest is scaffolding:

| Section | Tokens (cl100k) | Share |
| --- | --- | --- |
| System prompt | 60 | 19.1% |
| JSON reply schema | 141 | 44.9% |
| Few-shot example 1 | 50 | 15.9% |
| Few-shot example 2 | 16 | 5.1% |
| The actual question | 47 | 15.0% |

The JSON schema alone is 45% of the prompt — nearly three times the question it exists to serve. Under GPT-2's tokenizer the picture is worse: 427 tokens total, 370 of them scaffolding, 86.7%. The proportions barely move across encodings, because the scaffolding is mostly JSON and schema keywords, and those compress at roughly the same rate as the question. Sending the prompt as one chat message adds 6 more tokens of framing by OpenAI's own cookbook formula — 3 per message plus 3 to prime the reply — for 320 total. The framing is a rounding error. The schema is the cost.

![Stacked horizontal bar of the 314-token agent prompt under cl100k_base. The JSON schema is the longest segment at 141 tokens, 45%. Then the system prompt at 60, the two few-shot examples together at 66 tokens, and the actual question at 47 tokens, 15%.](img/scaffolding-breakdown.png)

:::describe
The agent prompt under cl100k_base, 314 tokens total, drawn as one stacked bar. From left to right: the JSON reply schema, 141 tokens, 44.9% of the prompt; the system prompt, 60 tokens, 19.1%; few-shot example one, 50 tokens, 15.9%; few-shot example two, 16 tokens, 5.1%; and the actual user question, 47 tokens, 15.0%. Scaffolding — everything except the question — is 267 tokens, 85.0% of the prompt.
:::

This is not an argument against schemas. The schema is what makes the reply parseable, and a reply you cannot parse is worth nothing. It is an argument for knowing the price before you pay it. Every field you add to a schema, every few-shot example you keep "just in case", every line of system prompt that restates the schema — all of it is billed at the same rate as the question, on every single call, and it is most of the call. My prompt's scaffolding costs more than five times the question. If I send it a thousand times a day, I am buying the question a thousand times and the scaffolding a thousand times too.

# The same instruction in three formats

The cheapest lever I found is also the most boring one: say it in English. I took one instruction — summarize a quarterly report in one paragraph for executives — and wrote it three ways:

| Format | Characters | Tokens (cl100k) |
| --- | --- | --- |
| JSON | 110 | 33 |
| YAML | 89 | 19 |
| Plain English | 63 | 12 |

The same instruction, three prices: 33, 19, and 12 tokens. JSON costs 2.75 times the English sentence, and the gap is structural, not accidental. JSON pays for every quote, brace, colon, and key name. YAML drops the braces and quotes and lands in the middle. English drops the structure entirely and wins by a lot. None of this says JSON is wrong — when the consumer is a parser, JSON is the right format and its 33 tokens are the price of reliability. It says that when the consumer is a model, and the instruction is one sentence, writing it as JSON is paying triple for formatting the model does not need.

![Three horizontal bars comparing token counts for the same instruction in three formats, counted with cl100k_base. JSON: 33 tokens. YAML: 19 tokens. Plain English: 12 tokens.](img/three-ways.png)

:::describe
The same instruction — summarize quarterly-report.pdf in one paragraph for executives — counted with cl100k_base in three formats. JSON takes 33 tokens, YAML takes 19, and a plain English sentence takes 12. The content is identical; only the formatting changes, and JSON costs 2.75 times the English sentence.
:::

# Numbers, URLs, and emoji pay a tax

The small cuts are worth seeing once, because they explain where the counts above come from. The animation below shows `1234567890` being cut two ways: GPT-2 makes `123`, `45`, `678`, `90`; `cl100k_base` makes `123`, `456`, `789`, `0`. Same digits, same token count, different boundaries — the newer cut groups digits regularly, but the count is identical.

![Animation: the string 1234567890 is cut into tokens two ways. GPT-2 cuts it as 123, 45, 678, 90. cl100k_base cuts it as 123, 456, 789, 0. Both use four tokens; the newer cut is regular three-digit groups.](img/number-split.gif){poster=img/number-split-poster.png}

*Still frame: the two cuts side by side — GPT-2: 123 | 45 | 678 | 90; cl100k_base: 123 | 456 | 789 | 0.*

The other small cuts: `don't` is two tokens under GPT-2 (`don`, `'t`) and one token under `o200k_base` — the newer vocabulary finally learned the contraction whole. The date `2026-12-07` is six tokens under both, but cut differently: GPT-2 reads `20`, `26`; `cl100k_base` reads `202`, `6`. And the byte-level fallback shows up in the emoji: a character the vocabulary never learned does not become an "unknown" token, it falls back to its UTF-8 bytes, which is why two emoji cost 6 tokens under GPT-2 — three tokens each, for characters you can see in a single glance.

The second animation is the one I keep coming back to. It builds the agent prompt section by section — system, schema, few-shots, question — with the running token total climbing beside it. Watch where the total jumps: the schema adds 141 tokens in one step — more than the question and both few-shot examples combined.

![Animation: the agent prompt assembles section by section with a running token total. System prompt: 60. JSON schema: plus 141, total 201. Few-shot examples: plus 66, total 267. The question: plus 47, total 314. The schema is the single biggest jump.](img/scaffolding-build.gif){poster=img/scaffolding-build-poster.png}

*Still frame: the finished prompt with all five sections and the final total, 314 tokens under cl100k_base — 267 of them scaffolding, 47 the question.*

# What to do with this

Four things I am actually changing after counting:

**Count with the model's own tokenizer, not a word count.** The rule of thumb is fine for prose and a factor of three off for code. `tiktoken` is one `pip install` away for OpenAI models, and the same idea — count before you send — is what Anthropic's token-counting endpoint and the provider counting APIs are for. If a number will appear in a budget, count it; do not estimate it from words.

**Treat the schema as the budget, not the question.** In my prompt the schema was 45% of the cost. Before adding a field, ask whether the parser needs it or whether the model can be told in a sentence. Every field you cut is tokens saved on every call, forever.

**Write instructions in English when the consumer is a model.** JSON is for parsers. For a one-sentence instruction to a model, English cost me 12 tokens where JSON cost 33. Save the structure for the reply, where it earns its keep.

**Remember what numbers cost.** Dates, prices, phone numbers, and IDs run about three tokens per word under every tokenizer I tested. If you are stuffing a long list of IDs or timestamps into a prompt, that list is heavier than it looks — and no tokenizer upgrade will save you, because the newer ones count numbers the same way.

# The catch

The honest limits, before anyone over-reads the numbers. My samples are small and mine: one paragraph, one function, one prompt. The exact percentages will move with different text, and the prose number — 924 words per 1,000 tokens — is denser than OpenAI's 750-word average because my paragraph is plain common words. Treat the table as a measurement of *these* texts, not a universal conversion chart. The counts are exact for the texts shown; the generalizations are directions, not guarantees.

Two more caveats. First, token counts are not cost by themselves. Output tokens usually cost more than input tokens, cached input costs less than fresh input, and a tokenizer generation does not predict model quality — `cl100k_base` counting my code in fewer tokens says nothing about which model writes better code. Second, the ChatML framing figure — 6 tokens on a 314-token prompt — uses OpenAI's cookbook formula, which OpenAI itself calls an estimate, not a guarantee: the exact framing varies by model, and it does not cover tools or files. The content counts are exact; the framing is the documented approximation.

The durable point survives all of that: a token is not a word, the conversion depends on what kind of text you are sending, and the scaffolding around your question is usually most of what you pay for. Count it once, and the next thousand prompts get cheaper on their own.

## Sources

- OpenAI, [Understanding and counting tokens](https://help.openai.com/en/articles/4936856-what-are-tokens-and-how-to-count-them) — the rule of thumb (1 token ≈ 4 characters ≈ ¾ of a word; 100 tokens ≈ 75 words) and the note that message structure, tools, and schemas affect the full input count.
- OpenAI, [How to count tokens with Tiktoken](https://cookbook.openai.com/examples/how_to_count_tokens_with_tiktoken) — the encoding-to-model mapping (o200k_base for GPT-4o, cl100k_base for GPT-4/GPT-3.5, p50k_base for Codex/davinci, r50k_base for GPT-3) and the message-counting formula (3 tokens per message, 3 to prime the reply).
- OpenAI, [tiktoken](https://github.com/openai/tiktoken) — the tokenizer library used for every count in this post.
- Sennrich, Haddow, and Birch, [Neural Machine Translation of Rare Words with Subword Units](https://arxiv.org/abs/1508.07909) (2016) — byte-pair encoding for subword tokenization.
- Radford et al., [Language Models are Unsupervised Multitask Learners](https://cdn.openai.com/better-language-models/language_models_are_unsupervised_multitask_learners.pdf) (2019) — GPT-2 and its byte-level BPE.
- OpenAI, [Tokenizer](https://platform.openai.com/tokenizer) — the interactive demo for seeing how text splits.

The measurement script, the from-scratch GPT-2 encoder, and the full results file are attached as downloads — [count_tokens.py](count_tokens.py), [gpt2_bpe.py](gpt2_bpe.py), and [tokenizer-counts.json](tokenizer-counts.json) — and the same files live in [this gist](https://gist.github.com/d-sanoj/3c18ffec85b14cc71bcc0a580484266f).

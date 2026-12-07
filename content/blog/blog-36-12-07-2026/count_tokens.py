#!/usr/bin/env python3
"""Count tokens the way production tokenizers actually count them.

Tokenizers: gpt2, p50k_base, cl100k_base, o200k_base (tiktoken).
The pure-Python GPT-2 BPE in gpt2_bpe.py is cross-checked against
tiktoken's gpt2 on every sample; the two must agree exactly.

Corpus: fixed samples, written for this measurement. The agent prompt
is a realistic code-review agent: system prompt + JSON reply schema +
two few-shot examples + the user's question. Section token counts show
how much of the prompt is scaffolding and how much is the actual ask.

Run: /tmp/tok-venv/bin/python count_tokens.py
Writes: tokenizer-counts.json (all counts + token splits).
"""
import json
import os
import sys

import tiktoken

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gpt2_bpe

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "tokenizer-counts.json")

ENCODINGS = ["gpt2", "p50k_base", "cl100k_base", "o200k_base"]
ENCS = {name: tiktoken.get_encoding(name) for name in ENCODINGS}

PROSE = (
    "The tokenizer sits between your words and the model, and it is the "
    "only part of the pipeline that never gets a benchmark. It turns text "
    "into integers by matching the longest pieces it learned during "
    "training, so a common word like the becomes a single token while a "
    "rare word is cut into fragments. That split is invisible in the chat "
    "window, but it decides how much of your context window a prompt "
    "actually consumes, how much you pay per request, and how far the "
    "model can see into a document before it runs out of room."
)

CODE = '''def get_worktree_port(base=8000, name=None):
    """Return a stable port for this git worktree."""
    root = subprocess.run(
        ["git", "rev-parse", "--show-toplevel"],
        capture_output=True, text=True, check=True,
    ).stdout.strip()
    if name is None:
        return base
    digest = hashlib.sha256(f"worktreeport/1\\0{name}\\0{root}".encode()).digest()
    return base + 1 + int.from_bytes(digest[:8], "big") % 999
'''

JSON_SAMPLE = '''{
  "user": {
    "id": "usr_9f2c41a7",
    "name": "Sanoj D",
    "email": "sanoj.doddapaneni9@gmail.com",
    "created_at": "2026-11-05T06:49:00-06:00",
    "plan": "pro",
    "verified": true
  },
  "request": {
    "endpoint": "/v1/chat/completions",
    "model": "gpt-4o",
    "max_tokens": 1024,
    "temperature": 0.7,
    "messages": [
      {"role": "system", "content": "You are a helpful assistant."},
      {"role": "user", "content": "Explain tokenization in one paragraph."}
    ]
  }
}'''

MARKDOWN = """# Tokenization

A tokenizer turns **text** into integers. See [the docs](https://example.com/tokenizer)
for the full table.

- Common words: one token each
- Rare words: split into pieces
- `code spans` cost more than prose

```python
print("hello world")
```
"""

SYSTEM = (
    "You are a code review assistant. Read the diff and reply with JSON "
    "only, no prose outside the JSON object. Be specific: name the file "
    "and line for every issue, and rank each issue as blocking, should-fix, "
    "or nit. If the diff is clean, return an empty issues array."
)

SCHEMA = '''{
  "type": "object",
  "properties": {
    "issues": {
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "file": {"type": "string"},
          "line": {"type": "integer"},
          "severity": {"type": "string", "enum": ["blocking", "should-fix", "nit"]},
          "message": {"type": "string"}
        },
        "required": ["file", "line", "severity", "message"]
      }
    },
    "summary": {"type": "string"}
  },
  "required": ["issues", "summary"]
}'''

FEWSHOT_1 = '''{"issues": [{"file": "auth.py", "line": 42, "severity": "blocking", "message": "Password compared with == instead of a constant-time compare."}], "summary": "One blocking issue in auth.py."}'''
FEWSHOT_2 = '''{"issues": [], "summary": "Clean diff, no issues found."}'''

USER_Q = (
    "Review this diff: in payments.py, the retry loop calls charge() three "
    "times on timeout with no idempotency key, and the amount is read from "
    "the request body instead of the order record. Is that a real bug?"
)

THREE_WAYS_JSON = '{"task": "summarize", "document": "quarterly-report.pdf", "length": "one paragraph", "audience": "executives"}'
THREE_WAYS_YAML = "task: summarize\ndocument: quarterly-report.pdf\nlength: one paragraph\naudience: executives"
THREE_WAYS_ENGLISH = "Summarize quarterly-report.pdf in one paragraph for executives."

NUMBERS = (
    "The price is $1,234,567.89. Order 9876543210 shipped on 2026-12-07 "
    "at 06:49. Call 555-014-2837. Pi is 3.14159265358979."
)
URLS = (
    "See https://github.com/d-sanoj/sine-portfolio/pull/64 and "
    "https://sanoj.dev/blog/sixteen-branches-outlived-their-pull-requests/ "
    "for details."
)
UNICODE = (
    "Emoji cost more: 🎉🚀✨. German: Die Tokenisierung ist unsichtbar. "
    "Chinese: 分词器是看不见的。"
)


def words(text):
    return len(text.split())


def count(enc_name, text):
    return len(ENCS[enc_name].encode(text))


def splits(enc_name, text):
    enc = ENCS[enc_name]
    return [enc.decode([i]) for i in enc.encode(text)]


def main():
    result = {"tokenizers": ENCODINGS, "samples": {}, "agent_prompt": {},
              "three_ways": {}, "splits": {}, "cross_check": {}}

    samples = {
        "prose": PROSE, "code": CODE, "json": JSON_SAMPLE,
        "markdown": MARKDOWN, "numbers": NUMBERS, "urls": URLS,
        "unicode": UNICODE,
    }
    for name, text in samples.items():
        entry = {"chars": len(text), "words": words(text)}
        for enc in ENCODINGS:
            n = count(enc, text)
            entry[enc] = {"tokens": n,
                          "tokens_per_word": round(n / words(text), 3),
                          "tokens_per_100_chars": round(100 * n / len(text), 2)}
        result["samples"][name] = entry

    # Agent prompt: section breakdown, cl100k as the reference encoding.
    sections = {"system": SYSTEM, "json_schema": SCHEMA,
                "few_shot_1": FEWSHOT_1, "few_shot_2": FEWSHOT_2,
                "user_question": USER_Q}
    full = "\n\n".join(sections.values())
    agent = {"sections": {}, "total": {}}
    for enc in ENCODINGS:
        total = count(enc, full)
        agent["total"][enc] = total
        agent["sections"][enc] = {}
        for sec, text in sections.items():
            n = count(enc, text)
            agent["sections"][enc][sec] = {
                "tokens": n, "share_pct": round(100 * n / total, 1)}
    scaffolding = ["system", "json_schema", "few_shot_1", "few_shot_2"]
    for enc in ENCODINGS:
        scaf = sum(agent["sections"][enc][s]["tokens"] for s in scaffolding)
        agent["sections"][enc]["scaffolding_total"] = {
            "tokens": scaf,
            "share_pct": round(100 * scaf / agent["total"][enc], 1)}
        agent["sections"][enc]["user_question_share_pct"] = round(
            100 * agent["sections"][enc]["user_question"]["tokens"]
            / agent["total"][enc], 1)
    # ChatML framing, OpenAI cookbook model (3 tokens per message + 3 for
    # the reply primer; the cookbook's own caveat: an estimate, not a
    # guarantee). The agent prompt sent as ONE user message.
    # Note: <|im_start|> is not a special token in tiktoken's public
    # encodings, so framing cannot be measured by encoding the literal
    # string; the cookbook formula is the documented model.
    for enc in ["cl100k_base", "o200k_base"]:
        content = agent["total"][enc]
        agent.setdefault("chatml_single_message", {})[enc] = {
            "content_tokens": content,
            "framing_tokens": 6,
            "total_with_framing": content + 6}
    result["agent_prompt"] = agent

    # Same instruction, three formats.
    for label, text in [("json", THREE_WAYS_JSON), ("yaml", THREE_WAYS_YAML),
                        ("english", THREE_WAYS_ENGLISH)]:
        result["three_ways"][label] = {
            "chars": len(text),
            **{enc: count(enc, text) for enc in ENCODINGS}}

    # How each tokenizer cuts the same strings.
    for label, text in [("long_number", "1234567890"),
                        ("price", "$1,234,567.89"),
                        ("date", "2026-12-07"),
                        ("hello_world", "hello world"),
                        ("contraction", "don't"),
                        ("emoji", "🎉🚀")]:
        result["splits"][label] = {
            enc: splits(enc, text) for enc in ENCODINGS}

    # Cross-check: from-scratch GPT-2 BPE vs tiktoken gpt2, every sample.
    all_texts = dict(samples)
    all_texts.update(sections)
    all_texts["agent_full"] = full
    all_texts.update({"tw_" + k: v for k, v in
                      [("json", THREE_WAYS_JSON), ("yaml", THREE_WAYS_YAML),
                       ("english", THREE_WAYS_ENGLISH)]})
    mismatches = []
    for name, text in all_texts.items():
        mine = gpt2_bpe.encode(text)
        ref = ENCS["gpt2"].encode(text)
        if mine != ref:
            mismatches.append(name)
        result["cross_check"][name] = {
            "pure_python_gpt2_tokens": len(mine),
            "tiktoken_gpt2_tokens": len(ref),
            "agree": mine == ref}
    result["cross_check_mismatches"] = mismatches

    # Budget: how many words of prose / lines of code fit in 1000 tokens.
    for enc in ENCODINGS:
        prose_1000 = 1000 / result["samples"]["prose"][enc]["tokens_per_word"]
        code_1000 = 1000 / result["samples"]["code"][enc]["tokens_per_word"]
        result.setdefault("budget_1000_tokens", {})[enc] = {
            "prose_words": round(prose_1000),
            "code_words": round(code_1000)}

    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    print("wrote", OUT)
    print("cross-check mismatches:", mismatches or "none")
    for name in ["prose", "code", "json", "markdown"]:
        e = result["samples"][name]
        print(f"{name:9s} words={e['words']:4d} " +
              " ".join(f"{enc}={e[enc]['tokens']}" for enc in ENCODINGS))
    for enc in ENCODINGS:
        s = agent["sections"][enc]
        print(f"agent {enc}: total={agent['total'][enc]} "
              f"scaffolding={s['scaffolding_total']['tokens']} "
              f"({s['scaffolding_total']['share_pct']}%) "
              f"question={s['user_question']['tokens']} "
              f"({s['user_question_share_pct']}%)")
    for label in ["json", "yaml", "english"]:
        print("three-ways", label, result["three_ways"][label])
    for label, d in result["splits"].items():
        print("split", label, {enc: d[enc] for enc in ENCODINGS})


if __name__ == "__main__":
    main()

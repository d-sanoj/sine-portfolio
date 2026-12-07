#!/usr/bin/env python3
"""From-scratch GPT-2 byte-level BPE encoder (stdlib + `regex` only).

Reads the real GPT-2 vocabulary and merge table from the Hugging Face
cache (models--gpt2 snapshot: vocab.json, merges.txt) and implements the
exact GPT-2 pre-tokenization + BPE merge loop. Verified against
tiktoken's `gpt2` encoding on every sample in count_tokens.py — the two
must agree token-for-token.

Usage: python3 gpt2_bpe.py "some text"   -> prints token ids and pieces.
"""
import json
import os
import sys

import regex as re

HF = os.path.expanduser("~/.cache/huggingface/hub/models--gpt2/snapshots")
SNAP = os.path.join(HF, os.listdir(HF)[0])
VOCAB = os.path.join(SNAP, "vocab.json")
MERGES = os.path.join(SNAP, "merges.txt")


def bytes_to_unicode():
    bs = list(range(ord("!"), ord("~") + 1))
    bs += list(range(ord("¡"), ord("¬") + 1))
    bs += list(range(ord("®"), ord("ÿ") + 1))
    cs = bs[:]
    n = 0
    for b in range(256):
        if b not in bs:
            bs.append(b)
            cs.append(256 + n)
            n += 1
    return dict(zip(bs, (chr(c) for c in cs)))


BYTE_ENCODER = bytes_to_unicode()
BYTE_DECODER = {v: k for k, v in BYTE_ENCODER.items()}
PAT = re.compile(
    r"""'s|'t|'re|'ve|'m|'ll|'d| ?\p{L}+| ?\p{N}+| ?[^\s\p{L}\p{N}]+|\s+(?!\S)|\s+"""
)

with open(VOCAB, encoding="utf-8") as f:
    ENCODER = json.load(f)
DECODER = {v: k for k, v in ENCODER.items()}

with open(MERGES, encoding="utf-8") as f:
    lines = f.read().split("\n")[1:-1]
BPE_RANKS = {tuple(line.split()): i for i, line in enumerate(lines) if line}
CACHE = {}


def get_pairs(word):
    pairs = set()
    prev = word[0]
    for ch in word[1:]:
        pairs.add((prev, ch))
        prev = ch
    return pairs


def bpe(token):
    if token in CACHE:
        return CACHE[token]
    word = tuple(token)
    pairs = get_pairs(word)
    if not pairs:
        return token
    while True:
        bigram = min(pairs, key=lambda p: BPE_RANKS.get(p, float("inf")))
        if bigram not in BPE_RANKS:
            break
        first, second = bigram
        new_word = []
        i = 0
        while i < len(word):
            try:
                j = word.index(first, i)
            except ValueError:
                new_word.extend(word[i:])
                break
            new_word.extend(word[i:j])
            i = j
            if word[i] == first and i < len(word) - 1 and word[i + 1] == second:
                new_word.append(first + second)
                i += 2
            else:
                new_word.append(word[i])
                i += 1
        word = tuple(new_word)
        if len(word) == 1:
            break
        pairs = get_pairs(word)
    word = " ".join(word)
    CACHE[token] = word
    return word


def encode(text):
    ids = []
    for piece in PAT.findall(text):
        bpe_token = bpe("".join(BYTE_ENCODER[b] for b in piece.encode("utf-8")))
        ids.extend(ENCODER[p] for p in bpe_token.split(" "))
    return ids


def decode(ids):
    text = "".join(DECODER[i] for i in ids)
    return bytes(BYTE_DECODER[c] for c in text).decode("utf-8")


if __name__ == "__main__":
    text = sys.argv[1] if len(sys.argv) > 1 else "hello world"
    ids = encode(text)
    print("ids:  ", ids)
    print("pieces:", [DECODER[i] for i in ids])
    print("roundtrip ok:", decode(ids) == text)

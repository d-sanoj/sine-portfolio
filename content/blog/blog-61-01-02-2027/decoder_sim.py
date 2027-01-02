#!/usr/bin/env python3
"""Synthetic decoder simulation for blog post 61 (2027-01-02).

NOT Paradromics' system and NOT brain data. A teaching simulation of the
copy-task training loop: 421 simulated channels, 200 words, each word has a
fixed pattern across channels. A trial = gain * pattern + noise. The decoder
is nearest-centroid, trained on copy-task repetitions, tested on fresh trials.
Conditions differ only in gain/noise/drift, modelling the published finding
that imagined speech signals are weaker and more variable than attempted.
"""
import json
import numpy as np

rng = np.random.default_rng(20270102)
CHANNELS, WORDS = 421, 200
# Each word: sparse pattern - about 12% of channels strongly active
patterns = rng.normal(0, 0.25, (WORDS, CHANNELS))
mask = rng.random((WORDS, CHANNELS)) < 0.12
patterns += mask * rng.normal(1.6, 0.4, (WORDS, CHANNELS))

CONDITIONS = {
    "attempted": dict(gain=1.0, noise=0.95, drift=0.0),
    "whispered": dict(gain=0.72, noise=0.95, drift=0.15),
    "imagined":  dict(gain=0.45, noise=0.75, drift=0.30),
}

def trials(word_ids, cond, gen):
    p = patterns[word_ids].copy()
    if cond["drift"]:
        p = (1 - cond["drift"]) * p + cond["drift"] * gen.normal(0, 0.9, p.shape)
    return cond["gain"] * p + gen.normal(0, cond["noise"], p.shape)

def accuracy(cond, reps, test_per_word=250, seed=7):
    gen = np.random.default_rng(seed)
    # train: reps copy tasks per word, average into centroids
    centroids = np.zeros((WORDS, CHANNELS))
    for w in range(WORDS):
        centroids[w] = trials(np.full(reps, w), cond, gen).mean(axis=0)
    # test: fresh trials, nearest centroid by cosine similarity
    ids = np.repeat(np.arange(WORDS), test_per_word)
    x = trials(ids, cond, gen)
    xn = x / np.linalg.norm(x, axis=1, keepdims=True)
    cn = centroids / np.linalg.norm(centroids, axis=1, keepdims=True)
    pred = (xn @ cn.T).argmax(axis=1)
    return float((pred == ids).mean())

results = {"channels": CHANNELS, "words": WORDS, "conditions": CONDITIONS,
           "accuracy_by_training_reps": {}}
for name, cond in CONDITIONS.items():
    results["accuracy_by_training_reps"][name] = {
        str(r): round(accuracy(cond, r), 4) for r in (1, 2, 5, 10, 20, 50)}
    print(name, results["accuracy_by_training_reps"][name])

# 6-word sentence exact match at 20 training reps (independence assumption)
for name in CONDITIONS:
    a = results["accuracy_by_training_reps"][name]["20"]
    results.setdefault("sentence_6_words_exact_at_20_reps", {})[name] = round(a ** 6, 4)
print("sentence exact:", results["sentence_6_words_exact_at_20_reps"])
print("chance level:", 1 / WORDS)
with open("results.json", "w") as f:
    json.dump(results, f, indent=2)

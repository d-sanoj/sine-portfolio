#!/usr/bin/env python3
"""A peak-matching puzzle: why a checker beats a guesser.

This is NOT NMR and NOT Google's system. It is a small, labelled puzzle
that keeps one idea from that work: a candidate structure can be scored
by simulating the peaks it *would* produce and comparing them with the
peaks you actually measured.

The puzzle
----------
A hidden chain of 8 beads. The formula is fixed: 5 carbon-like beads (C),
2 nitrogen-like beads (N) and 1 oxygen-like bead (O). That leaves
8! / (5! 2! 1!) = 168 possible chains with the same formula.

Each bead produces one "peak". Where the peak sits depends on the bead
itself and on its two neighbours, the way an atom's NMR signal depends
on its chemical surroundings:

    peak = base[bead] + 0.35 * base[left] + 0.35 * base[right]

(end beads have one neighbour). You are given the 8 peak positions as a
sorted list, with no labels saying which bead made which peak.

Three ways to answer
--------------------
1. Guess: pick a chain that fits the formula, never look at the peaks.
2. Check a small pool: a proposer suggests K chains; a checker simulates
   each one's peaks and keeps the closest match.
3. Check every candidate: simulate all 168 and keep the closest match.

A chain and its mirror image (read right to left) make identical peaks,
so either reading counts as correct.

Run:  python3 peak_puzzle.py   (writes results.json next to itself)
"""
import itertools
import json
import os
import random
import statistics

BASE = {"C": 2.0, "N": 5.0, "O": 8.0}
FORMULA = "CCCCC" + "NN" + "O"          # 5 C, 2 N, 1 O -> 168 chains
TRIALS = 400
SEED = 20261224


def peaks(chain):
    """Simulated peak list for a chain, sorted (labels are lost)."""
    out = []
    for i, bead in enumerate(chain):
        value = BASE[bead]
        if i > 0:
            value += 0.35 * BASE[chain[i - 1]]
        if i < len(chain) - 1:
            value += 0.35 * BASE[chain[i + 1]]
        out.append(round(value, 6))
    return sorted(out)


def error(candidate_peaks, measured):
    """Mean absolute difference between two sorted peak lists."""
    return sum(abs(a - b) for a, b in zip(candidate_peaks, measured)) / len(measured)


def same(hidden, guess):
    return guess == hidden or guess == hidden[::-1]


def main():
    candidates = sorted(set(itertools.permutations(FORMULA)))
    candidate_peaks = [peaks(c) for c in candidates]
    rng = random.Random(SEED)

    # How many chains share the exact same peak list as the hidden one?
    survivors = []
    for hidden in candidates:
        hp = peaks(hidden)
        survivors.append(sum(1 for cp in candidate_peaks if cp == hp))

    results = {
        "formula": {"C": 5, "N": 2, "O": 1},
        "candidates_with_same_formula": len(candidates),
        "exact_peak_matches_per_hidden_chain": {
            "min": min(survivors),
            "median": statistics.median(survivors),
            "max": max(survivors),
        },
        "trials": TRIALS,
        "seed": SEED,
    }

    for noise in (0.0, 0.05, 0.15):
        guess_hits = 0
        pool_hits = {5: 0, 20: 0, 100: 0}
        check_all_hits = 0
        check_all_top3 = 0
        for _ in range(TRIALS):
            hidden = rng.choice(candidates)
            measured = sorted(p + rng.gauss(0, noise) for p in peaks(hidden))

            # 1. Guess from the formula alone.
            if same(hidden, rng.choice(candidates)):
                guess_hits += 1

            # 2. Proposer suggests K chains; checker keeps the closest.
            for k in pool_hits:
                pool = rng.sample(range(len(candidates)), k)
                best = min(pool, key=lambda i: error(candidate_peaks[i], measured))
                if same(hidden, candidates[best]):
                    pool_hits[k] += 1

            # 3. Checker scores every candidate.
            ranked = sorted(range(len(candidates)),
                            key=lambda i: error(candidate_peaks[i], measured))
            if same(hidden, candidates[ranked[0]]):
                check_all_hits += 1
            if any(same(hidden, candidates[i]) for i in ranked[:3]):
                check_all_top3 += 1

        results[f"noise_sigma_{noise}"] = {
            "guess_from_formula_only": guess_hits,
            "check_pool_of_5": pool_hits[5],
            "check_pool_of_20": pool_hits[20],
            "check_pool_of_100": pool_hits[100],
            "check_all_168_top1": check_all_hits,
            "check_all_168_top3": check_all_top3,
        }

    print(json.dumps(results, indent=2))
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "results.json"), "w") as fh:
        json.dump(results, fh, indent=2)
        fh.write("\n")


if __name__ == "__main__":
    main()

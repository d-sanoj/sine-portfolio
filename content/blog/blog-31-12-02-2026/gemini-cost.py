#!/usr/bin/env python3
"""Price a Gemini API job: what it cost before and after 1 December 2026.

Google doubled the Gemini 4 Carbon and Argon API prices on 1 December 2026,
when their introductory rates ended: Standard went from $2/$10 to $4/$20 per
million input/output tokens, and every other tier doubled with it (Batch and
Flex $1/$5 -> $2/$10, Priority $3.60/$18 -> $7.20/$36, cached input
$0.10 -> $0.20). Neon ($3/$15) and Hydrogen ($1.50/$7.50) did not move.

Prices below are from Google's Gemini Developer API pricing page, read
2 December 2026. Output prices include thinking tokens. The three example
jobs use token counts measured on real files with OpenAI's cl100k_base
tokenizer as a stand-in (Google publishes no offline Gemini tokenizer), so
treat the dollar figures as estimates and the ratios between tiers as exact.

Usage:
    python3 gemini-cost.py                  # print the three example jobs
    python3 gemini-cost.py 100000 5000     # price 100k in / 5k out on Carbon
    python3 gemini-cost.py 100000 5000 neon batch
"""

import sys

# (input, output) USD per 1M tokens. "old" = through 30 Nov 2026.
RATES = {
    "carbon":   {"std_old": (2.00, 10.00), "std_new": (4.00, 20.00),
                 "batch_new": (2.00, 10.00), "flex_new": (2.00, 10.00),
                 "prio_new": (7.20, 36.00), "cached_new": 0.20},
    "argon":    {"std_old": (2.00, 10.00), "std_new": (4.00, 20.00),
                 "batch_new": (2.00, 10.00), "flex_new": (2.00, 10.00),
                 "prio_new": (7.20, 36.00), "cached_new": 0.20},
    "neon":     {"std_new": (3.00, 15.00), "batch_new": (1.50, 7.50),
                 "flex_new": (1.50, 7.50), "prio_new": (5.40, 27.00),
                 "cached_new": 0.15},
    "hydrogen": {"std_new": (1.50, 7.50), "batch_new": (0.75, 3.75),
                 "flex_new": (0.75, 3.75), "prio_new": (2.70, 13.50),
                 "cached_new": 0.075},
    # 3.8 Flash doubles again on 1 Jan 2027: $0.75/$3.75 -> $1.50/$7.50.
    "flash-3.8": {"std_dec": (0.75, 3.75), "std_jan": (1.50, 7.50),
                  "batch_dec": (0.375, 1.875), "batch_jan": (0.75, 3.75)},
}

# Token counts measured on real files (see the blog post for the method).
JOBS = {
    "review yesterday's PR (.md + .py)": 10_414,
    "review yesterday's PR (+ results JSON)": 22_687,
    "summarise the whole blog (30 posts)": 145_258,
    "open a million-token repo": 1_000_000,
}


def price(rate, n_in, n_out=0):
    i, o = rate
    return n_in / 1e6 * i + n_out / 1e6 * o


def money(v):
    return f"${v:.2f}" if v >= 0.01 else f"${v:.4f}"


def one_job(name, n_in, n_visible_out=1_500, thinking=5_000):
    r = RATES["carbon"]
    n_out = n_visible_out + thinking
    print(f"{name}: {n_in:,} input tokens")
    print(f"  input only, Standard new: {money(price(r['std_new'], n_in))}"
          f"  (old: {money(price(r['std_old'], n_in))})")
    print(f"  + {n_visible_out:,} visible + {thinking:,} thinking tokens,"
          f" Standard new: {money(price(r['std_new'], n_in, n_out))}"
          f"  (old: {money(price(r['std_old'], n_in, n_out))})")
    print(f"  same job on Batch (new):  {money(price(r['batch_new'], n_in, n_out))}"
          f"  — exactly the old Standard price")
    print(f"  cached re-read of the input: {money(n_in / 1e6 * r['cached_new'])}")
    print(f"  Neon Standard: {money(price(RATES['neon']['std_new'], n_in, n_out))}"
          f"   Hydrogen Standard: {money(price(RATES['hydrogen']['std_new'], n_in, n_out))}")


def monthly():
    """A month of the habit in the post: one PR review every working day
    (22 a month, 5,000 thinking tokens each) plus one whole-blog summary
    a week (4 a month, 2,000 visible tokens, no thinking)."""
    r = RATES["carbon"]
    review_new = price(r["std_new"], 10_414, 6_500)
    review_old = price(r["std_old"], 10_414, 6_500)
    summary_new = price(r["std_new"], 145_258, 2_000)
    summary_old = price(r["std_old"], 145_258, 2_000)
    m_new = 22 * review_new + 4 * summary_new
    m_old = 22 * review_old + 4 * summary_old
    m_batch = 22 * price(r["batch_new"], 10_414, 6_500) + 4 * price(
        r["batch_new"], 145_258, 2_000)
    print("A month (22 working days, 4 weekly summaries):")
    print(f"  Standard new: ${m_new:.2f}   old: ${m_old:.2f}"
          f"   Batch new: ${m_batch:.2f}")
    t_new = 100 * 22 * review_new
    t_old = 100 * 22 * review_old
    print(f"  A team doing 100 reviews every working day:"
          f" ${t_new:.2f} new vs ${t_old:.2f} old")
    inc = t_new - t_old
    th = 100 * 22 * price(r["std_new"], 0, 5_000) - 100 * 22 * price(
        r["std_old"], 0, 5_000)
    inp = 100 * 22 * price(r["std_new"], 10_414, 0) - 100 * 22 * price(
        r["std_old"], 10_414, 0)
    vis = 100 * 22 * price(r["std_new"], 0, 1_500) - 100 * 22 * price(
        r["std_old"], 0, 1_500)
    print(f"  Of the ${inc:.2f} team increase: thinking ${th:.2f},"
          f" input ${inp:.2f}, visible answer ${vis:.2f}")


def main(argv):
    if len(argv) >= 3:
        n_in, n_out = int(argv[1]), int(argv[2])
        model = argv[3] if len(argv) > 3 else "carbon"
        tier = {"std": "std_new", "batch": "batch_new", "flex": "flex_new",
                "prio": "prio_new"}.get(argv[4], argv[4]) if len(argv) > 4 else "std_new"
        print(f"${price(RATES[model][tier], n_in, n_out):.4f}"
              f"  ({model} {tier}: {n_in:,} in, {n_out:,} out)")
        return
    print("Gemini API prices, per 1M tokens (Carbon/Argon):")
    print("  Standard: $2/$10 through 30 Nov 2026 -> $4/$20 from 1 Dec 2026")
    print("  Batch/Flex: $1/$5 -> $2/$10.  Priority: $3.60/$18 -> $7.20/$36.")
    print("  Cached input: $0.10 -> $0.20.  Neon $3/$15, Hydrogen $1.50/$7.50"
          " (unchanged).")
    print()
    for name, n_in in JOBS.items():
        visible = 1_500 if "PR" in name else 2_000 if "blog" in name else 3_000
        one_job(name, n_in, visible)
        print()
    monthly()


if __name__ == "__main__":
    main(sys.argv)

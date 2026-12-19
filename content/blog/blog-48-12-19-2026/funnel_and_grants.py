#!/usr/bin/env python3
"""Arithmetic on Anthropic's published Claude Conjectures numbers.

Inputs are the figures Anthropic published on 17 December 2026:
the lead funnel from its technical paper, and the grant terms from
the catalog's About page. Everything else here is plain division,
labelled as scenarios where an assumption is needed. No experiment
was run and no biology was tested by this script.

Run:  python3 funnel_and_grants.py
Writes results.json next to itself and prints the same numbers.
"""
import json
import os

# --- Published funnel (Anthropic technical paper, 17 Dec 2026) ---
# "approximately 2.3 million unique leads, of which about 331,000 were
#  flagged as promising ... posted ~60,000 to a forum for human review.
#  From these, we engaged with ~2,000, ultimately curating 270
#  conjectures"
FUNNEL = [
    ("unique leads recorded by agents", 2_300_000),
    ("flagged promising, reviewed by other agents", 331_000),
    ("posted to a forum for human review", 60_000),
    ("engaged with by Anthropic scientists", 2_000),
    ("curated conjectures in the catalog", 270),
]

# --- Published grant terms (conjectures.claude.com/about) ---
HEADLINE_USD = 100_000_000   # "up to $100 million in funding"
CASH_PER_PROJECT = 120_000   # includes up to $20,000 indirect costs
CREDITS_PER_PROJECT = 100_000
CATALOG = 270


def funnel_rows():
    rows = []
    for i, (label, n) in enumerate(FUNNEL):
        row = {"stage": label, "count": n}
        if i:
            prev = FUNNEL[i - 1][1]
            row["kept_from_previous_pct"] = round(100 * n / prev, 2)
            row["one_in"] = round(prev / n, 1)
        rows.append(row)
    overall = FUNNEL[0][1] / FUNNEL[-1][1]
    return rows, {
        "overall_one_in": round(overall),
        "overall_kept_pct": round(100 * FUNNEL[-1][1] / FUNNEL[0][1], 4),
    }


def grant_scenarios():
    all_cash = CATALOG * CASH_PER_PROJECT
    all_credits = CATALOG * CREDITS_PER_PROJECT
    return {
        # If every catalog entry got exactly one initial grant.
        "fund_every_conjecture_once": {
            "cash_usd": all_cash,
            "credits_usd_face": all_credits,
            "total_face_usd": all_cash + all_credits,
        },
        # Two readings of the $100M headline. Anthropic does not say
        # whether the credits count toward it, so both are scenarios.
        "headline_reading_cash_only_projects": HEADLINE_USD // CASH_PER_PROJECT,
        "headline_reading_cash_plus_credits_projects":
            HEADLINE_USD // (CASH_PER_PROJECT + CREDITS_PER_PROJECT),
        # Toy truth-rate scenarios: cash spent funding all 270 once,
        # divided by how many turn out true. Assumptions, not data.
        "cash_per_true_finding_if_all_funded": {
            "1_in_10_true": round(all_cash / (CATALOG * 0.1)),
            "1_in_3_true": round(all_cash / (CATALOG / 3)),
            "1_in_2_true": round(all_cash / (CATALOG * 0.5)),
        },
    }


def model_switch():
    # Paper: ~75% of curated conjectures were first found after the
    # switch to Model 7, which ran 4 weeks vs Model 4's 7 weeks.
    after = round(CATALOG * 0.75)
    before = CATALOG - after
    return {
        "found_in_7_weeks_model_4_approx": before,
        "found_in_4_weeks_model_7_approx": after,
        "per_week_model_4": round(before / 7, 1),
        "per_week_model_7": round(after / 4, 1),
        "per_week_ratio": round((after / 4) / (before / 7), 1),
    }


def main():
    rows, overall = funnel_rows()
    out = {
        "inputs_published_by_anthropic_2026_12_17": {
            "funnel": [n for _, n in FUNNEL],
            "headline_usd": HEADLINE_USD,
            "cash_per_project_usd": CASH_PER_PROJECT,
            "credits_per_project_usd": CREDITS_PER_PROJECT,
        },
        "funnel": rows,
        "funnel_overall": overall,
        "grants": grant_scenarios(),
        "model_switch": model_switch(),
    }
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "results.json"), "w") as f:
        json.dump(out, f, indent=2)
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()

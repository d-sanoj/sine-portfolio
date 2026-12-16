#!/usr/bin/env python3
"""Lyria 4 editing maths (2026-12-16).

Price verified on Google's Gemini API pricing page: Lyria 4 is $0.10 per
request on the paid tier, billed per request including each editing turn;
blocked requests are not billed. Lyria 3.5 is $0.08 per song.
This script does NOT call the API. It prices editing sessions.
"""
import json

PRICE = 0.10          # USD per Lyria 4 request, each edit turn included
OLD_PRICE = 0.08      # USD per Lyria 3.5 song

def session(edits, branches=0):
    requests = 1 + edits + branches
    return {"edits": edits, "branches": branches,
            "requests": requests, "cost_usd": round(requests * PRICE, 2)}

results = {
    "price_per_request_usd": PRICE,
    "lyria_3_5_price_per_song_usd": OLD_PRICE,
    "price_rise_percent": round((PRICE - OLD_PRICE) / OLD_PRICE * 100),
    "sessions": {
        "one_shot_no_edits": session(0),
        "fix_the_chorus_once": session(1),
        "three_rounds_of_fixes": session(3),
        "ten_rounds_of_fixes": session(10),
        "album_10_songs_3_edits_each": {
            "songs": 10, "edits_per_song": 3,
            "requests": 10 * 4, "cost_usd": round(10 * 4 * PRICE, 2)},
        "album_10_songs_no_edits": {
            "songs": 10, "requests": 10, "cost_usd": round(10 * PRICE, 2)},
        "hundred_songs_3_edits_each": {
            "songs": 100, "requests": 400, "cost_usd": round(400 * PRICE, 2)},
    },
    # Toy model, labelled as such in the post: if each of 6 sections of a
    # song has an independent chance p of coming out right in a one-shot
    # generation, the chance all 6 are right at once is p**6, so the
    # expected number of full regenerations to get one all-right song is
    # 1 / p**6. Editing fixes one section at a time instead.
    "toy_model": {
        "sections": 6,
        "rows": [
            {"p_section_right": p,
             "chance_all_6_right_percent": round(p ** 6 * 100, 1),
             "expected_full_regenerations": round(1 / p ** 6, 1),
             "expected_regeneration_cost_usd": round(OLD_PRICE / p ** 6, 2)}
            for p in (0.9, 0.8, 0.7)
        ],
        "edit_path": "1 generation + up to 6 section edits = at most 7 requests = $0.70, and each fix keeps the sections that already work (Google's claim).",
    },
    "length": {"min_seconds": 45, "max_seconds": 300,
               "cost_per_minute_at_max_length_usd": round(PRICE / 5, 2),
               "cost_per_minute_at_min_length_usd": round(PRICE / 0.75, 3)},
}
print(json.dumps(results, indent=2))
with open("results.json", "w") as f:
    json.dump(results, f, indent=2)

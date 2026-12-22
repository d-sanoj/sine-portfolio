#!/usr/bin/env python3
"""A tiny doorway robot that learns in a notebook, not in its weights.

Toy model of the SIMON loop (arXiv:2612.35514): a motion program is a few
editable numbers, a physics check reports *why* an attempt failed, and the
lesson is written into a notebook that can carry to the next scene.
Nothing here is a neural network and nothing is retrained.

Each scene is a doorway. The robot is 0.48 m wide face-forward and 0.30 m
wide side-on. It must pass through the gap and finish within 0.03 m of the
doorway centre line. Its body also has a hidden, constant sideways lag of
+0.04 m (the toy version of a tracker that trails its reference), plus a
small random wobble per attempt. The program can aim off-centre to cancel
the lag, but only once a diagnostic has revealed it.

Three conditions, same 240 seeded scenes:
  isolated   - notebook wiped before every scene (relearns each time)
  notebook   - lessons carry across scenes
  drifting   - notebook carries, but the lag is redrawn every scene
               (a tracker that wanders, so yesterday's lesson is stale)
"""
import json
import random
import statistics

SEED = 51
N_SCENES = 240
LAG = 0.04            # hidden constant sideways drift, metres
WOBBLE = 0.015         # per-attempt random error, metres (1 sigma)
WIDTH_FRONT = 0.48
WIDTH_SIDE = 0.30
TOLERANCE = 0.03      # must finish this close to the centre line
MAX_ATTEMPTS = 12


def make_scenes():
    rng = random.Random(SEED)
    return [round(rng.uniform(0.38, 0.72), 3) for _ in range(N_SCENES)]


def attempt(gap, side_on, aim, rng, lag=LAG):
    """Run one attempt. Returns (passed, final_offset, collided)."""
    width = WIDTH_SIDE if side_on else WIDTH_FRONT
    offset = aim + lag + rng.gauss(0, WOBBLE)
    collided = abs(offset) + width / 2 > gap / 2
    passed = (not collided) and abs(offset) <= TOLERANCE
    return passed, offset, collided


def run_condition(name, gaps):
    rng = random.Random(SEED + 1)  # same wobble stream shape per condition
    notebook = {"side_on_below": None, "lag_estimate": 0.0}
    first_try_pass = 0
    attempts = []
    first_try_by_scene = []

    for gap in gaps:
        lag = LAG + rng.gauss(0, 0.04) if name == "drifting" else LAG
        if name == "isolated":
            notebook = {"side_on_below": None, "lag_estimate": 0.0}
        tries = 0
        while tries < MAX_ATTEMPTS:
            tries += 1
            side_on = (
                notebook["side_on_below"] is not None
                and gap < notebook["side_on_below"]
            )
            aim = -notebook["lag_estimate"]
            passed, offset, collided = attempt(gap, side_on, aim, rng, lag)
            if tries == 1:
                first_try_by_scene.append(int(passed))
                first_try_pass += int(passed)
            if passed:
                break
            # --- write the lesson down ---
            if collided and not side_on:
                # "Narrower than my shoulders: turn side-on."
                notebook["side_on_below"] = max(
                    notebook["side_on_below"] or 0, round(gap + 0.10, 3)
                )
            # Diagnostic says exactly how far off it finished, so the
            # notebook can store the correction for next time.
            notebook["lag_estimate"] = round(
                notebook["lag_estimate"] + offset, 4
            )
        attempts.append(tries)

    return {
        "first_attempt_success_pct": round(100 * first_try_pass / len(gaps), 1),
        "first_attempt_after_scene_20_pct": round(
            100 * sum(first_try_by_scene[20:]) / len(first_try_by_scene[20:]), 1
        ),
        "mean_attempts_per_scene": round(statistics.mean(attempts), 2),
        "total_attempts": sum(attempts),
        "scenes_solved": sum(1 for a in attempts if a < MAX_ATTEMPTS),
        "first_try_by_scene": first_try_by_scene,
    }


def main():
    gaps = make_scenes()
    results = {
        "seed": SEED,
        "scenes": N_SCENES,
        "gap_range_m": [min(gaps), max(gaps)],
        "hidden_lag_m": LAG,
        "conditions": {
            name: run_condition(name, gaps)
            for name in ("isolated", "notebook", "drifting")
        },
    }
    with open("results.json", "w") as f:
        json.dump(results, f, indent=2)
    for name, r in results["conditions"].items():
        print(
            f"{name:10s} first-try {r['first_attempt_success_pct']:5.1f}%  "
            f"(after scene 20: {r['first_attempt_after_scene_20_pct']:5.1f}%)  "
            f"mean attempts {r['mean_attempts_per_scene']:.2f}  "
            f"total {r['total_attempts']}"
        )


if __name__ == "__main__":
    main()

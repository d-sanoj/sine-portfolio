"""Recompute every percentage in the post from the published counts.

Counts are transcribed from the OpenMOSS ETA-RL-27B model card
(Full-Bench and VLABench tables) and the OpenETA-RL README
(Franka Research 3 real-robot table: 10 trials per task, three tasks).
Run: python3 scoreboard_numbers.py  -> writes scoreboard-results.json
"""
import json, math

FULL_BENCH = [
    ("LIBERO-Std", 565, 650), ("LIBERO-Pro", 650, 800),
    ("LIBERO-Pro2", 172, 200), ("RoboSuite", 41, 55),
    ("RoboTwin 2.0", 165, 250), ("RoboCasa", 143, 235),
]
VLABENCH = [("base model", 59, 247), ("ETA-RL-27B", 190, 250)]
FRANKA = [("base model", 4, 30), ("ETA-RL-27B", 26, 30)]  # derived from published 13.3% / 86.7% of 30 trials

def wilson(s, t, z=1.96):
    p = s / t; d = 1 + z * z / t
    c = (p + z * z / (2 * t)) / d
    h = z * math.sqrt(p * (1 - p) / t + z * z / (4 * t * t)) / d
    return [round(100 * (c - h), 1), round(100 * (c + h), 1)]

def row(name, s, t):
    return {"name": name, "successes": s, "episodes": t,
            "failures": t - s, "percent": round(100 * s / t, 2),
            "wilson95_percent": wilson(s, t)}

out = {"full_bench": [row(*r) for r in FULL_BENCH]}
tot_s = sum(r[1] for r in FULL_BENCH); tot_t = sum(r[2] for r in FULL_BENCH)
out["full_bench_total"] = row("Overall", tot_s, tot_t)
out["full_bench_failures_per_10"] = round(10 * (1 - tot_s / tot_t), 2)
out["vlabench"] = [row(*r) for r in VLABENCH]
out["vlabench_gap_points"] = round(100 * 190 / 250 - 100 * 59 / 247, 2)
out["franka"] = [row(*r) for r in FRANKA]
out["reported_only"] = {
    "full_bench_base_percent": 11.2,
    "full_bench_gap_points": round(100 * tot_s / tot_t - 11.2, 2),
    "no_criteria_percent": 79.73, "raw_prompt_percent": 68.24,
    "training_tasks": 186, "rl_step": 436,
}
with open("scoreboard-results.json", "w") as f:
    json.dump(out, f, indent=2)
print(json.dumps(out, indent=2))

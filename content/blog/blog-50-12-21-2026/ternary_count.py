#!/usr/bin/env python3
"""Count what changes when one AI layer uses only -1, 0, +1 weights.

This is a toy counting bench, not a language model. No model is run.
One layer: 4,096 inputs -> 4,096 outputs = 16,777,216 weights.
For each weight, a normal layer multiplies then adds. A ternary layer
adds, subtracts, or skips. We count operations and storage exactly,
time both shapes on an ordinary CPU, and check what happens if you
simply round a finished layer's weights to -1/0/+1 after the fact.
"""
import json
import time

import numpy as np

rng = np.random.default_rng(20261221)
N = 4096
W = rng.normal(0, 1 / np.sqrt(N), size=(N, N)).astype(np.float32)
x = rng.normal(0, 1, size=N).astype(np.float32)
weights = N * N

# --- 1. Operation counts (exact, by construction) ---
# Ternary weights with the mix a trained ternary layer might have is
# unknowable here, so count two stated mixes: even thirds, and the
# 90%-removed mix the UC Santa Cruz team used to fit fewer chips.
def count_mix(zero_fraction):
    rest = (1 - zero_fraction) / 2
    return {
        "adds": round(weights * rest),
        "subtracts": round(weights * rest),
        "skips": weights - 2 * round(weights * rest),
        "multiplications": 0,
    }

counts = {
    "layer": f"{N} inputs x {N} outputs",
    "weights": weights,
    "normal_layer": {"multiplications": weights, "adds": weights},
    "ternary_even_thirds": count_mix(1 / 3),
    "ternary_90_percent_removed": count_mix(0.90),
}

# --- 2. Storage (exact arithmetic) ---
storage = {
    "float16_bytes": weights * 2,
    "ternary_packed_2bits_bytes": weights * 2 // 8,
    "ratio_float16_to_packed_ternary": 8.0,
    "model_2_7b_float16_gb": round(2.7e9 * 2 / 1e9, 2),
    "model_2_7b_packed_ternary_gb": round(2.7e9 * 2 / 8 / 1e9, 3),
}

# --- 3. Energy per token from the reported figures (arithmetic) ---
energy = {
    "reported_watts": 2.5,
    "reported_tokens_per_second": 100,
    "millijoules_per_token": 2.5 / 100 * 1000,
    "tokens_per_kilowatt_hour": round(3.6e6 / 2.5 * 100),
    "hours_on_10wh_battery_at_2_5w": 10 / 2.5,
}

# --- 4. Timing on an ordinary CPU (this machine, median of 21) ---
def median_time(fn, reps=21):
    fn()
    times = []
    for _ in range(reps):
        t0 = time.perf_counter()
        fn()
        times.append(time.perf_counter() - t0)
    return round(float(np.median(times)) * 1000, 3)

T = rng.choice(np.array([-1, 0, 1], dtype=np.int8), size=(N, N))
timing_ms = {
    "float32_matrix_times_vector": median_time(lambda: W @ x),
    "int8_ternary_matrix_times_vector": median_time(
        lambda: T.astype(np.float32) @ x
    ),
    "note": "int8 path casts to float32 first; ordinary CPUs are built "
            "to multiply, which is the point of the brain-inspired chip",
}

# --- 5. Rounding a finished layer after the fact (toy check) ---
# Scale ternary weights to the float layer's average size, then compare
# outputs over 200 random inputs by cosine similarity (1 = same answer).
scale = float(np.mean(np.abs(W)))
T_round = np.sign(W).astype(np.float32) * scale
T_round[np.abs(W) < 0.5 * scale] = 0.0
sims, errs = [], []
for _ in range(200):
    v = rng.normal(0, 1, size=N).astype(np.float32)
    a, b = W @ v, T_round @ v
    sims.append(float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b))))
    errs.append(float(np.linalg.norm(a - b) / np.linalg.norm(a)))
rounding = {
    "zeroed_fraction": round(float(np.mean(T_round == 0)), 4),
    "mean_cosine_similarity": round(float(np.mean(sims)), 4),
    "mean_relative_error": round(float(np.mean(errs)), 4),
    "note": "random untrained layer; shows rounding after training is "
            "not the same as training with -1/0/+1 from the start",
}

results = {
    "counts": counts,
    "storage": storage,
    "energy": energy,
    "timing_ms_median_of_21": timing_ms,
    "rounding_after_the_fact": rounding,
}
print(json.dumps(results, indent=2))
with open("results.json", "w") as f:
    json.dump(results, f, indent=2)

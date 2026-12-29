#!/usr/bin/env python3
"""Un-mixing lab: build a tiny song from four known stems, then measure
why separating a finished mix is hard.

The song is synthesized here, so every stem is known exactly. That lets us
measure two things a separator has to fight:

1. Overlap: in a spectrogram (a grid of time slices x pitch bands), how
   much of each stem's energy sits in cells that another stem also uses.
   A cell shared by two instruments cannot be given to both by a simple
   volume knob; the model has to guess the split.

2. Residual leakage: Stem Fission's "other" stem is what is left after
   subtracting vocals, drums and bass from the mix. If the vocal estimate
   is a little too quiet, the missing piece of the vocal lands in "other".
   We inject a known error and measure where it goes.

It also converts the paper's decibel scores into plain error energy.

Needs only numpy. Run: python3 unmixing_lab.py
Writes unmixing-results.json next to this file and prints a summary.
"""
import json
import os

import numpy as np

SR = 22050          # samples per second
SECONDS = 8.0
N = int(SR * SECONDS)
rng = np.random.default_rng(7)


def tone(freq, start, dur, amp=1.0, harmonics=(1.0,), vibrato=0.0):
    """One note placed into a silent track."""
    out = np.zeros(N)
    i0, i1 = int(start * SR), min(N, int((start + dur) * SR))
    t = np.arange(i1 - i0) / SR
    f = freq * (1 + vibrato * np.sin(2 * np.pi * 5.5 * t))
    phase = 2 * np.pi * np.cumsum(f) / SR
    wave = sum(a * np.sin((k + 1) * phase) for k, a in enumerate(harmonics))
    env = np.minimum(1, t / 0.03) * np.exp(-t / (dur * 0.9))
    out[i0:i1] = amp * wave * env
    return out


def noise_burst(start, dur, amp, bright=False):
    out = np.zeros(N)
    i0, i1 = int(start * SR), min(N, int((start + dur) * SR))
    x = rng.standard_normal(i1 - i0)
    if bright:                      # crude high-pass: keep the hiss
        x = np.diff(np.concatenate([[0], x]))
    t = np.arange(i1 - i0) / SR
    out[i0:i1] = amp * x * np.exp(-t / (dur / 3))
    return out


# Chord progression Am - F - C - G, two seconds each. Frequencies in Hz.
CHORDS = [
    ("Am", 110.00, [220.00, 261.63, 329.63]),
    ("F",   87.31, [174.61, 220.00, 261.63]),
    ("C",  130.81, [196.00, 261.63, 329.63]),
    ("G",   98.00, [196.00, 246.94, 293.66]),
]
MELODY = [440.00, 523.25, 659.25, 523.25,      # over Am
          698.46, 659.25, 523.25, 440.00,      # over F
          523.25, 659.25, 783.99, 659.25,      # over C
          587.33, 493.88, 587.33, 783.99]      # over G

vocals = sum(tone(f, i * 0.5, 0.48, amp=0.50,
                  harmonics=(1.0, 0.35, 0.12), vibrato=0.006)
             for i, f in enumerate(MELODY))
other = np.zeros(N)
bass = np.zeros(N)
for c, (_, root, triad) in enumerate(CHORDS):
    for f in triad:                 # pad chords: the "other" stem
        other += tone(f, c * 2.0, 2.0, amp=0.16, harmonics=(1.0, 0.2))
    for beat in range(4):           # bass on every half second
        bass += tone(root, c * 2.0 + beat * 0.5, 0.45, amp=0.55,
                     harmonics=(1.0, 0.25))

drums = np.zeros(N)
for beat in range(16):
    t = beat * 0.5
    if beat % 2 == 0:               # kick: a sine that falls in pitch
        i0, i1 = int(t * SR), int((t + 0.25) * SR)
        tt = np.arange(i1 - i0) / SR
        drums[i0:i1] += 0.9 * np.sin(2 * np.pi * (120 - 70 * tt / 0.25) * tt) \
            * np.exp(-tt / 0.08)
    else:                           # snare
        drums += noise_burst(t, 0.18, 0.35)
    drums += noise_burst(t + 0.25, 0.06, 0.16, bright=True)   # hat

STEMS = {"vocals": vocals, "drums": drums, "bass": bass, "other": other}
mix = sum(STEMS.values())
peak = np.max(np.abs(mix))
for name in STEMS:
    STEMS[name] = STEMS[name] / peak
mix = mix / peak


def spectrogram(x, size=1024, hop=256):
    """Magnitude grid: rows are pitch bands, columns are time slices."""
    window = np.hanning(size)
    frames = [np.abs(np.fft.rfft(x[i:i + size] * window))
              for i in range(0, len(x) - size, hop)]
    return np.array(frames).T       # [bands, slices]


specs = {name: spectrogram(x) for name, x in STEMS.items()}
energy = {name: s ** 2 for name, s in specs.items()}

# A cell counts as "used" by a stem when that stem holds at least 1% of
# the total stem energy in the cell. Cells below a tiny floor are ignored.
total = sum(energy.values())
floor = total.max() * 1e-6
used = {name: (energy[name] >= 0.01 * total) & (total > floor)
        for name in STEMS}
n_users = sum(u.astype(int) for u in used.values())
audible = total > floor

overlap = {}
for name in STEMS:
    shared = used[name] & (n_users >= 2)
    overlap[name] = {
        "energy_in_shared_cells_pct":
            round(100 * energy[name][shared].sum() / energy[name].sum(), 1),
        "cells_used": int(used[name].sum()),
        "cells_shared": int(shared.sum()),
    }
cells = {
    "audible_cells": int(audible.sum()),
    "cells_with_2plus_stems_pct":
        round(100 * (audible & (n_users >= 2)).sum() / audible.sum(), 1),
    "mix_energy_in_shared_cells_pct":
        round(100 * total[audible & (n_users >= 2)].sum()
              / total[audible].sum(), 1),
}

# Residual leakage: "other" = mix - (vocals + drums + bass) estimates.
# Make the vocal estimate 10% too quiet and see what lands in "other".
leakage = {}
for miss in (0.05, 0.10, 0.20):
    vocal_est = (1 - miss) * STEMS["vocals"]
    other_est = mix - vocal_est - STEMS["drums"] - STEMS["bass"]
    err = other_est - STEMS["other"]
    leakage[f"vocal_{int(miss * 100)}pct_too_quiet"] = {
        "leaked_vocal_energy_vs_other_pct":
            round(100 * (err ** 2).sum() / (STEMS["other"] ** 2).sum(), 2),
        "other_sdr_db": round(
            10 * np.log10((STEMS["other"] ** 2).sum() / (err ** 2).sum()), 2),
    }

# What the paper's decibel scores mean as leftover error energy.
# SDR in dB = 10 * log10(signal energy / error energy).
def db_to_error_pct(db):
    return round(100 * 10 ** (-db / 10), 2)

scores = {
    "stem_fission_average_14.97db_error_pct": db_to_error_pct(14.97),
    "stem_fission_vocals_15.30db_error_pct": db_to_error_pct(15.30),
    "logic_pro_12.14db_error_pct": db_to_error_pct(12.14),
    "htdemucs_ft_9.27db_error_pct": db_to_error_pct(9.27),
}

results = {
    "song": "8 seconds, synthesized here: Am-F-C-G, melody + drums + "
            "bass + pad chords, 22050 Hz mono",
    "spectrogram": "1024-sample windows, 256-sample hop; a cell is "
                   "'used' by a stem holding >=1% of the cell's energy",
    "overlap_by_stem": overlap,
    "cells": cells,
    "residual_leakage": leakage,
    "paper_scores_as_error_energy": scores,
}

here = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(here, "unmixing-results.json"), "w") as fh:
    json.dump(results, fh, indent=2)
print(json.dumps(results, indent=2))

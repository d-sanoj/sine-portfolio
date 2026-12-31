#!/usr/bin/env python3
"""Recompute every number in 'A whole English voice in 254 kilobytes'.

Inputs are the figures Kanti publishes in its README and on kantiai.com
(checked 2026-12-30). This script does arithmetic only; it does not run
the Kanti engine.
"""
import json

PARTS = {
    "voice weights": 189_893,
    "lookup tables": 2_417,
    "voice engine code": 12_700,
    "dictionary and rules data": 35_440,
    "word-rule code": 19_791,
}
TOTAL = sum(PARTS.values())
SPEECH_DATA = PARTS["voice weights"] + PARTS["lookup tables"] + PARTS["dictionary and rules data"]

# Speech-data totals Kanti publishes for the comparison (code excluded).
COMPARISON = {
    "Kanti Tiny": SPEECH_DATA,
    "eSpeak NG": 827_481,
    "Flite SLT": 3_509_139,
    "KittenTTS Nano (approx.)": 24_690_000,
}

# 24 kHz, 16-bit, mono: 24,000 samples/s x 2 bytes.
RAW_BYTES_PER_SECOND = 24_000 * 2
# Illustrative compressed recording: 32 kbit/s.
COMPRESSED_BYTES_PER_SECOND = 32_000 // 8
PHRASE_SECONDS = 2

results = {
    "parts_bytes": PARTS,
    "total_bytes": TOTAL,
    "total_kib": round(TOTAL / 1024, 1),
    "parts_percent": {k: round(v / TOTAL * 100, 1) for k, v in PARTS.items()},
    "speech_data_bytes": SPEECH_DATA,
    "comparison_speech_data_bytes": COMPARISON,
    "comparison_ratio_to_kanti": {
        k: round(v / SPEECH_DATA, 1) for k, v in COMPARISON.items()
    },
    "raw_audio_seconds_that_fit_in_total": round(TOTAL / RAW_BYTES_PER_SECOND, 2),
    "compressed_32kbps_seconds_that_fit_in_total": round(
        TOTAL / COMPRESSED_BYTES_PER_SECOND, 1
    ),
    "two_second_phrases_at_32kbps_to_match_total": round(
        TOTAL / (PHRASE_SECONDS * COMPRESSED_BYTES_PER_SECOND), 1
    ),
    "esp32_c3_work_per_second_of_speech": round(9.96 / 1.65, 2),
}

if __name__ == "__main__":
    print(json.dumps(results, indent=2))

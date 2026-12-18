#!/usr/bin/env python3
"""Synthetic early-warning simulation for the Project BEACON blog post.

This is NOT real patient data and NOT a model of any real baby.
It is a toy that shows one trade-off every early-warning system faces:
warn earlier and you catch more real cases, but you also raise more
false alarms, and a ward that stops trusting alarms stops answering them.

Setup (all invented, stated plainly):
- 2,000 synthetic newborns, each watched for 72 hours.
- A risk score is computed every hour. Healthy babies: score wanders
  around 1.0 with noise. Babies who will deteriorate (8% here) get a
  score that starts climbing some hours before the event at hour 72.
- An alarm fires the first hour the score crosses a threshold.
- We sweep the threshold and report, for each setting: how many real
  cases were caught, how many hours of warning they got (median), and
  how many false alarms fired per 100 baby-days of watching.
"""
import json
import random
import statistics

random.seed(47)

BABIES = 2000
HOURS = 72
CASE_RATE = 0.08  # invented: 8 in 100 synthetic babies deteriorate


def make_baby(is_case):
    """One synthetic hourly risk-score trace, hours 0..71, event at 72."""
    base = random.gauss(1.0, 0.2)          # this baby's usual level
    onset = random.uniform(18, 48) if is_case else None  # climb starts
    strength = random.uniform(0.7, 2.0) if is_case else 0.0
    trace = []
    level = base
    for h in range(HOURS):
        level += random.gauss(0, 0.06)      # slow wander
        level += (base - level) * 0.05      # pulled back to usual
        signal = 0.0
        if is_case and h > 72 - onset:
            frac = (h - (72 - onset)) / onset
            signal = strength * frac * frac  # quiet, then faster
        trace.append(level + signal + random.gauss(0, 0.18))
    return trace


babies = []
for _ in range(BABIES):
    is_case = random.random() < CASE_RATE
    babies.append((is_case, make_baby(is_case)))

cases = sum(1 for c, _ in babies if c)
baby_days = BABIES * HOURS / 24

rows = []
for threshold in [1.4, 1.6, 1.8, 2.0, 2.2, 2.5]:
    caught, leads, false_alarms = 0, [], 0
    for is_case, trace in babies:
        alarm_hour = next((h for h, s in enumerate(trace) if s >= threshold), None)
        if alarm_hour is None:
            continue
        if is_case:
            caught += 1
            leads.append(72 - alarm_hour)
        else:
            false_alarms += 1
    rows.append({
        "threshold": threshold,
        "cases_caught": caught,
        "cases_total": cases,
        "caught_pct": round(100 * caught / cases),
        "median_lead_hours": statistics.median(leads) if leads else None,
        "false_alarms": false_alarms,
        "false_per_100_baby_days": round(100 * false_alarms / baby_days, 1),
    })

result = {
    "synthetic": True,
    "note": "Invented traces. Shows the lead-time vs false-alarm trade-off only.",
    "babies": BABIES,
    "hours_each": HOURS,
    "cases": cases,
    "rows": rows,
    # scale arithmetic from the announcement's own numbers
    "beacon_hours_per_baby": round(1_600_000 / 11_000, 1),
    "beacon_days_per_baby": round(1_600_000 / 11_000 / 24, 1),
    "beacon_dollars_per_baby": round(37_400_000 / 11_000),
}

print(json.dumps(result, indent=2))
with open("results.json", "w") as f:
    json.dump(result, f, indent=2)

#!/usr/bin/env python3
"""Toy simulation: coordinated vs uncoordinated ocean-robot survey.

Invented world, clearly labelled. Six robots of three types (speeds loosely
inspired by the FleetClaw fleet: fast surface boat, medium surface boat,
slow wave-powered boat, plus underwater gliders) survey a 60x60 grid of
cells. Each robot moves one cell per tick times its speed class and scans
the cell it sits on.

- Uncoordinated: every robot greedily heads for the nearest cell it
  *personally* has not scanned. Robots do not share what they have seen,
  so they re-scan each other's cells.
- Coordinated: robots share one fleet picture (the FleetClaw idea in
  miniature). Each robot heads for the nearest cell nobody has scanned
  and nobody else is already heading to.

We measure ticks to cover 95% of the grid and how much scanning was
wasted on already-covered cells. This is not FleetClaw, not the real
vehicles, and not the real ocean; it only shows why a shared picture
matters. Run: python3 fleet_survey_sim.py
"""
import json, random
from collections import deque

GRID = 60
TARGET = 0.95
# name, cells per tick (speed class), start corner
FLEET = [
    ("fast surface boat", 3, (0, 0)),
    ("electric surface boat", 2, (GRID - 1, 0)),
    ("wave boat A", 1, (0, GRID - 1)),
    ("wave boat B", 1, (GRID - 1, GRID - 1)),
    ("underwater robot A", 1, (GRID // 2, 0)),
    ("underwater robot B", 1, (GRID // 2, GRID - 1)),
]

def nearest_unseen(pos, seen, claimed):
    """Breadth-first search for nearest cell not in seen/claimed."""
    q = deque([pos]); came = {pos: None}
    while q:
        x, y = q.popleft()
        if (x, y) not in seen and (x, y) not in claimed:
            path = []
            while (x, y) != pos:
                path.append((x, y)); x, y = came[(x, y)]
            return path[::-1]
        for dx, dy in ((1,0),(-1,0),(0,1),(0,-1)):
            n = (x+dx, y+dy)
            if 0 <= n[0] < GRID and 0 <= n[1] < GRID and n not in came:
                came[n] = (x, y); q.append(n)
    return []

def run(coordinated, seed):
    rng = random.Random(seed)
    robots = [{"name": n, "speed": s, "pos": p, "seen": set(), "path": []}
              for n, s, p in FLEET]
    fleet_seen, scans, wasted, tick = set(), 0, 0, 0
    while len(fleet_seen) < TARGET * GRID * GRID and tick < 100000:
        tick += 1
        claimed = set()
        for r in robots:
            for _ in range(r["speed"]):
                if not r["path"]:
                    seen = fleet_seen if coordinated else r["seen"]
                    r["path"] = nearest_unseen(r["pos"], seen, claimed)
                    if r["path"] and coordinated:
                        claimed.add(r["path"][-1])
                if r["path"]:
                    r["pos"] = r["path"].pop(0)
                scans += 1
                if r["pos"] in fleet_seen:
                    wasted += 1
                fleet_seen.add(r["pos"]); r["seen"].add(r["pos"])
    return {"ticks_to_95pct": tick, "total_scans": scans,
            "wasted_scans": wasted,
            "wasted_share_pct": round(100 * wasted / scans, 1),
            "coverage_pct": round(100 * len(fleet_seen) / (GRID * GRID), 1)}

if __name__ == "__main__":
    results = {"simulation": True, "grid": f"{GRID}x{GRID}",
               "robots": [n for n, _, _ in FLEET],
               "uncoordinated": run(False, 7),
               "coordinated": run(True, 7)}
    print(json.dumps(results, indent=2))
    with open("results.json", "w") as f:
        json.dump(results, f, indent=2)

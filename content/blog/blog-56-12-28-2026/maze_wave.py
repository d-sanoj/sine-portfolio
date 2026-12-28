#!/usr/bin/env python3
"""Plain-code maze wave, to make one search step visible.

This is NOT the MBZUAI transformer and does not run any model. It generates
perfect mazes (one route between any two cells), spreads a breadth-first
wave from the goal one cell per step, then walks the shortest path back.
It counts the steps, so readers can see why a bigger maze needs more
repeats of the same step rather than a bigger step.

Run: python3 maze_wave.py  -> writes maze-wave-results.json next to itself
and prints a table.
"""
import json
import random
import statistics
from collections import deque
from pathlib import Path


def make_maze(side, rng):
    """Recursive-backtracker maze on an odd-sided grid. 1 = wall, 0 = open."""
    grid = [[1] * side for _ in range(side)]
    stack = [(1, 1)]
    grid[1][1] = 0
    while stack:
        r, c = stack[-1]
        nxt = [(r + dr, c + dc) for dr, dc in ((-2, 0), (2, 0), (0, -2), (0, 2))
               if 0 < r + dr < side - 1 and 0 < c + dc < side - 1
               and grid[r + dr][c + dc] == 1]
        if not nxt:
            stack.pop()
            continue
        nr, nc = rng.choice(nxt)
        grid[(r + nr) // 2][(c + nc) // 2] = 0
        grid[nr][nc] = 0
        stack.append((nr, nc))
    return grid


def wave(grid, start, goal):
    """Breadth-first distances from the goal; returns (distance, path)."""
    dist = {goal: 0}
    q = deque([goal])
    while q:
        r, c = q.popleft()
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nb = (r + dr, c + dc)
            if nb not in dist and grid[nb[0]][nb[1]] == 0:
                dist[nb] = dist[(r, c)] + 1
                q.append(nb)
    path = [start]
    while path[-1] != goal:
        r, c = path[-1]
        path.append(min(((r + dr, c + dc) for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1))),
                        key=lambda p: dist.get(p, 10 ** 9)))
    return dist, path


def main():
    results = {}
    for side, trials, seed in ((31, 200, 28), (61, 100, 29), (101, 50, 30)):
        rng = random.Random(seed)
        steps = []
        for _ in range(trials):
            grid = make_maze(side, rng)
            dist, path = wave(grid, (1, 1), (side - 2, side - 2))
            assert len(path) - 1 == dist[(1, 1)]
            steps.append(dist[(1, 1)])
        results[str(side)] = {
            "mazes": trials,
            "median_shortest_path_steps": statistics.median(steps),
            "min_steps": min(steps),
            "max_steps": max(steps),
            "median_wave_plus_path_steps": 2 * statistics.median(steps),
        }
        print(side, results[str(side)])
    out = Path(__file__).with_name("maze-wave-results.json")
    out.write_text(json.dumps(results, indent=2) + "\n")
    print("wrote", out.name)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""A tiny box world, built to feel the JiT-World idea in miniature.

No AI model here. A rule-based 'agent' places boxes (tree, bench, duck...)
only in regions near the walker, a 'world engine' keeps their state, and a
'renderer' would paint them. We measure three things:
  1. how much of a 12x12-region world gets built on one walk,
  2. whether things keep changing while you look away, and persist,
  3. how big a box description is next to a coarse-mesh description
     of the same 96 objects (the scene size in the JiT-World paper).
"""
import json, math, random

GRID = 12                 # the world is 12 x 12 regions, if you built it all
OBJECTS_PER_REGION = 8
VIEW_RADIUS = 1           # build the walker's region and its neighbours
KINDS = ["tree", "bench", "lamp", "stall", "duck", "sign", "bush", "cart"]

def make_region(rx, ry):
    """The 'agent': invent this region's boxes, deterministically."""
    rng = random.Random(rx * 1000 + ry)
    return [{"kind": rng.choice(KINDS),
             "x": round(rx + rng.random() * 0.55, 2), "y": round(ry + rng.random() * 0.55, 2),
             "w": round(rng.uniform(0.1, 0.4), 2), "h": round(rng.uniform(0.1, 0.5), 2)}
            for _ in range(OBJECTS_PER_REGION)]

# --- 1. Walk a path; build regions only near the walker -------------------
path = [(1,6),(2,6),(3,6),(3,5),(3,4),(4,4),(5,4),(5,3),(6,3),(7,3),(7,4),
        (7,5),(8,5),(9,5),(9,6),(9,7),(8,7),(7,7),(7,6),(6,6),(5,6),(4,6),
        (3,6),(2,6),(1,6)]                      # out, around, and back home
built = {}
for (x, y) in path:
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            rx, ry = x + dx, y + dy
            if 0 <= rx < GRID and 0 <= ry < GRID and (rx, ry) not in built:
                built[(rx, ry)] = make_region(rx, ry)

# --- 2. A duck that keeps walking while you look away ---------------------
duck = {"x": 1.2, "y": 6.5}
gate_open = False
for tick, (x, y) in enumerate(path):
    duck["x"] = round(duck["x"] + 0.11, 2)      # the engine ticks every step,
    duck["y"] = round(6.5 + 0.3 * math.sin(tick / 3), 2)   # seen or not
    if tick == 4:
        gate_open = True                        # you open the gate on the way out
duck_at_home_again = dict(duck)                 # state when the walker returns

# --- 3. Box vs coarse mesh: description size for 96 objects ---------------
scene = [make_region(rx, ry) for rx in range(3) for ry in range(4)]
objects = [o for region in scene for o in region]          # 12 regions x 8 = 96
box_text = json.dumps(objects, separators=(",", ":"))
def as_mesh(o):
    # a coarse mesh: 8 corners of the box in 3D + 12 triangles, as code-ish text
    x, y, w, h = o["x"], o["y"], o["w"], o["h"]
    corners = [(x+dx, y+dy, dz) for dx in (0, w) for dy in (0, w) for dz in (0, h)]
    faces = [(0,1,3),(0,3,2),(4,6,7),(4,7,5),(0,4,5),(0,5,1),
             (2,3,7),(2,7,6),(0,2,6),(0,6,4),(1,5,7),(1,7,3)]
    return {"kind": o["kind"], "vertices": corners, "faces": faces}
mesh_text = json.dumps([as_mesh(o) for o in objects], separators=(",", ":"))

results = {
  "world_regions_if_prebuilt": GRID * GRID,
  "regions_built_on_walk": len(built),
  "share_built_percent": round(100 * len(built) / (GRID * GRID), 1),
  "boxes_placed": sum(len(v) for v in built.values()),
  "walk_steps": len(path),
  "duck_start": {"x": 1.2, "y": 6.5},
  "duck_when_you_return": duck_at_home_again,
  "gate_still_open_on_return": gate_open,
  "scene_objects": len(objects),
  "box_description_bytes": len(box_text),
  "mesh_description_bytes": len(mesh_text),
  "mesh_to_box_ratio": round(len(mesh_text) / len(box_text), 2),
}
print(json.dumps(results, indent=2))
with open("results.json", "w") as f:
    json.dump(results, f, indent=2)

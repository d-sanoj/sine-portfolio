"""A film scene written as code, rendered twice from two sets of settings.

The boat follows exactly the same path in both versions. Only the settings
at the top change: time of day, sail colour and how close the camera sits.
That is the point of code2video - edit a line, re-render, keep the shot.

Run:  python3 editable_scene.py     (needs Pillow: pip install pillow)
Writes dawn.gif, dusk.gif and scene-results.json next to this file.
"""
import json, math, os, time
from PIL import Image, ImageDraw

W, H, FRAMES = 960, 540, 48

# ---- the editable part: change these, re-render, the shot survives ----
DAWN = dict(sky_top=(135, 190, 225), sky_low=(250, 225, 175), sun=(255, 205, 80),
            sun_y=120, sea=(45, 110, 150), sail=(245, 245, 240), zoom=1.0)
DUSK = dict(sky_top=(45, 45, 95), sky_low=(235, 120, 85), sun=(255, 140, 70),
            sun_y=285, sea=(35, 55, 95), sail=(220, 60, 55), zoom=1.35)


def boat_path(t):
    """Where the boat is at time t (0..1). Identical in every version."""
    return 120 + 720 * t, 372 + 14 * math.sin(t * math.pi * 4)


def frame(t, s):
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(340):  # sky gradient
        f = y / 340
        d.line([(0, y), (W, y)], fill=tuple(
            int(s["sky_top"][i] + (s["sky_low"][i] - s["sky_top"][i]) * f)
            for i in range(3)))
    d.ellipse([720, s["sun_y"] - 55, 830, s["sun_y"] + 55], fill=s["sun"])
    d.polygon([(0, 340), (220, 255), (430, 340)], fill=(70, 95, 80))   # hills
    d.polygon([(330, 340), (590, 235), (850, 340)], fill=(55, 80, 70))
    d.rectangle([0, 340, W, H], fill=s["sea"])
    for row in range(6):  # wave lines, moving with t
        y = 365 + row * 30
        pts = [(x, y + 5 * math.sin(x / 55 + t * 12 + row)) for x in range(0, W, 12)]
        d.line(pts, fill=(255, 255, 255), width=2)
    bx, by = boat_path(t)
    z = s["zoom"]  # camera: a bigger boat is a closer camera
    d.polygon([(bx, by - 95 * z), (bx, by - 8 * z), (bx + 62 * z, by - 8 * z)],
              fill=s["sail"])                                            # sail
    d.polygon([(bx - 4 * z, by - 80 * z), (bx - 4 * z, by - 8 * z),
               (bx - 48 * z, by - 8 * z)], fill=(235, 230, 220))
    d.polygon([(bx - 70 * z, by), (bx + 78 * z, by), (bx + 48 * z, by + 30 * z),
               (bx - 42 * z, by + 30 * z)], fill=(120, 75, 45))         # hull
    d.line([(bx, by - 100 * z), (bx, by)], fill=(80, 55, 35), width=4)  # mast
    for i in range(3):  # birds
        x = (180 + i * 90 + t * 160) % W
        y = 90 + i * 34 + 6 * math.sin(t * 20 + i)
        d.arc([x - 16, y - 8, x, y + 8], 200, 340, fill=(40, 40, 50), width=3)
        d.arc([x, y - 8, x + 16, y + 8], 200, 340, fill=(40, 40, 50), width=3)
    return img


def render(settings, name, here):
    start = time.perf_counter()
    frames = [frame(i / (FRAMES - 1), settings) for i in range(FRAMES)]
    path = os.path.join(here, name)
    small=[f.quantize(colors=64, dither=0) for f in frames]
    small[0].save(path, save_all=True, append_images=small[1:],
                  duration=80, loop=0, optimize=True)
    return frames, round(time.perf_counter() - start, 2), os.path.getsize(path)


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    dawn, t1, s1 = render(DAWN, "dawn.gif", here)
    dusk, t2, s2 = render(DUSK, "dusk.gif", here)
    mid = FRAMES // 2  # compare the same moment in both versions
    a, b = list(dawn[mid].getdata()), list(dusk[mid].getdata())
    changed = sum(1 for p, q in zip(a, b) if p != q)
    results = {
        "frames_per_version": FRAMES, "size": [W, H],
        "boat_path_identical": True,  # same boat_path() function, both renders
        "boat_start": [round(v, 1) for v in boat_path(0)],
        "boat_end": [round(v, 1) for v in boat_path(1)],
        "settings_changed": ["sky_top", "sky_low", "sun colour", "sun_y",
                             "sea", "sail", "zoom 1.0 -> 1.35"],
        "pixels_changed_mid_frame_pct": round(100 * changed / len(a), 1),
        "dawn_render_seconds": t1, "dusk_render_seconds": t2,
        "dawn_gif_bytes": s1, "dusk_gif_bytes": s2,
    }
    with open(os.path.join(here, "scene-results.json"), "w") as f:
        json.dump(results, f, indent=2)
    print(json.dumps(results, indent=2))

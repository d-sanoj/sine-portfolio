#!/usr/bin/env python3
"""Measure how much of a picture changes outside the area you meant to edit.

Two modes:

1. Demo (no arguments): builds a small test picture, makes 100 small edits
   inside one patch two ways, and reports what happened outside the patch.
   - confined: only the patch is touched, the rest is left alone.
   - whole-image re-save: the same edits, but the whole picture is saved
     as a JPEG (quality 85) after every edit, the way a file passed from
     app to app gets re-encoded again and again.
   This is an illustration of why touching the whole image matters. It is
   not a measurement of any AI image editor.

2. Measure your own edit chain:
     python3 edit_drift.py first.png round100.png --patch x0 y0 x1 y1
   Prints the share of pixels outside the patch that changed, the mean
   absolute difference there, and the largest single-channel difference.
   Use it on the first and last frame of any editor's edit chain to check
   a "nothing else changed" claim for yourself.

Needs Pillow and NumPy:  pip install pillow numpy
"""
import argparse
import io
import json
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

PATCH = (620, 380, 760, 520)  # x0, y0, x1, y1: the only area edits may touch
ROUNDS = 100
JPEG_QUALITY = 85


def test_picture():
    """A flat test scene with text, edges and a gradient: easy to damage."""
    im = Image.new("RGB", (800, 600), (245, 240, 225))
    d = ImageDraw.Draw(im)
    for y in range(600):
        d.line([(0, y), (800, y)], fill=(245 - y // 15, 240 - y // 15, 225 - y // 20))
    d.ellipse([560, 60, 680, 180], fill=(242, 193, 78))          # sun
    d.polygon([(0, 600), (300, 320), (520, 600)], fill=(90, 140, 110))
    d.polygon([(280, 600), (560, 360), (800, 600)], fill=(60, 110, 90))
    d.rectangle([90, 380, 260, 540], fill=(180, 90, 70))         # house
    d.polygon([(70, 380), (175, 300), (280, 380)], fill=(120, 60, 50))
    d.rectangle([150, 450, 205, 540], fill=(80, 50, 40))         # door
    try:
        font = ImageFont.truetype("DejaVuSans.ttf", 44)
    except OSError:
        font = ImageFont.load_default()
    d.text((60, 50), "Dear Maya,", font=font, fill=(40, 40, 50))
    d.text((60, 110), "the house by the hill", font=font, fill=(40, 40, 50))
    return im


def apply_edit(im, i, patch=PATCH):
    """Edit number i: one small coloured dot inside the patch."""
    d = ImageDraw.Draw(im)
    x = patch[0] + 10 + (i % 10) * 13
    y = patch[1] + 10 + (i // 10) * 13
    colours = [(214, 110, 96), (127, 178, 217), (242, 193, 78), (140, 200, 150)]
    d.ellipse([x, y, x + 10, y + 10], fill=colours[i % 4])
    return im


def drift(original, edited, patch=PATCH):
    """What changed outside the patch, comparing two same-size images."""
    a = np.asarray(original.convert("RGB")).astype(int)
    b = np.asarray(edited.convert("RGB")).astype(int)
    if a.shape != b.shape:
        raise ValueError(f"image sizes differ: {a.shape} vs {b.shape}")
    mask = np.ones(a.shape[:2], bool)
    mask[patch[1]:patch[3], patch[0]:patch[2]] = False
    per_pixel = np.abs(a - b).max(axis=2)[mask]
    return {
        "changed_outside_pct": round(float((per_pixel > 0).mean() * 100), 3),
        "mean_abs_diff_outside": round(float(np.abs(a - b)[mask].mean()), 4),
        "max_diff_outside": int(per_pixel.max()),
    }


def demo():
    original = test_picture()

    confined = original.copy()
    for i in range(ROUNDS):
        confined = apply_edit(confined, i)

    resaved = original.copy()
    checkpoints = {}
    for i in range(1, ROUNDS + 1):
        resaved = apply_edit(resaved, i - 1)
        buf = io.BytesIO()
        resaved.save(buf, format="JPEG", quality=JPEG_QUALITY)
        buf.seek(0)
        resaved = Image.open(buf).convert("RGB").copy()
        if i in (1, 3, 5, 10, 25, 50, 100):
            checkpoints[str(i)] = drift(original, resaved)

    return {
        "patch_xyxy": list(PATCH),
        "rounds": ROUNDS,
        "jpeg_quality": JPEG_QUALITY,
        "confined_after_100": drift(original, confined),
        "whole_image_resave_checkpoints": checkpoints,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("images", nargs="*", help="first and last image of a chain")
    parser.add_argument("--patch", nargs=4, type=int, metavar=("X0", "Y0", "X1", "Y1"),
                        help="the area edits were allowed to touch")
    args = parser.parse_args()

    if not args.images:
        print(json.dumps(demo(), indent=2))
        return
    if len(args.images) != 2 or not args.patch:
        parser.error("give two images and --patch x0 y0 x1 y1, or no arguments for the demo")
    first, last = (Image.open(p) for p in args.images)
    print(json.dumps(drift(first, last, tuple(args.patch)), indent=2))


if __name__ == "__main__":
    sys.exit(main())

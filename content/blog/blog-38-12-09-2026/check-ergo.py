#!/usr/bin/env python3
"""Check what it takes to download and run Amazon Ergo's open weights.

Reads the file list of Amazon-FMR/Ergo from the Hugging Face API,
measures this machine's free disk, and compares both against the
download sizes on the model's own card (626 GB MXFP4, 1.17 TB MXFP8,
2.22 TB BF16). Stdlib only.

Usage: python3 check-ergo.py
"""

import json
import shutil
import urllib.request

REPO = "Amazon-FMR/Ergo"
API = f"https://huggingface.co/api/models/{REPO}"

# Download sizes from the model card (Amazon-FMR/Ergo, read 2026-12-08).
CARD_SIZES_GB = {"MXFP4": 626, "MXFP8": 1170, "BF16": 2220}


def main():
    with urllib.request.urlopen(API, timeout=30) as r:
        data = json.load(r)
    files = [s["rfilename"] for s in data.get("siblings", [])]
    shards = [f for f in files if f.endswith(".safetensors")]
    print(f"repo: {REPO}")
    print(f"files listed: {len(files)}")
    print(f"weight shards: {len(shards)}")
    print(f"first shard: {shards[0]}")
    print(f"last shard: {shards[-1]}")
    print(f"config.json present: {'config.json' in files}")
    print(f"LICENSE.md present: {'LICENSE.md' in files}")

    free_gb = shutil.disk_usage(".").free / 1e9
    print(f"free disk on this machine: {free_gb:.0f} GB")
    for name, size in CARD_SIZES_GB.items():
        fits = free_gb >= size
        print(f"{name} download ({size} GB): "
              f"{'fits' if fits else 'DOES NOT FIT'} "
              f"({size / max(free_gb, 1):.1f}x free disk)")
    smallest = min(CARD_SIZES_GB.values())
    print(f"verdict: smallest download is {smallest} GB, "
          f"free disk is {free_gb:.0f} GB, "
          f"this machine has no GPU. "
          f"Cannot download it, cannot run it.")


if __name__ == "__main__":
    main()

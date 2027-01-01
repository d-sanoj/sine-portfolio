#!/usr/bin/env python3
"""Inventory the River-1-Base download without downloading the weights.

Reads the Hugging Face API file listing (names and sizes only) for
riverai-org/River-1-Base, then does the plain arithmetic the post uses:
how big the download is, how long it takes at home speeds, and how many
experts wake up for each token. No weights are fetched and the model is
not run. Run: python3 river_inventory.py
"""
import json
import urllib.request

API = "https://huggingface.co/api/models/riverai-org/River-1-Base?blobs=true"


def main():
    with urllib.request.urlopen(API, timeout=60) as r:
        meta = json.load(r)
    files = meta.get("siblings", [])
    sized = [f for f in files if f.get("size")]
    shards = [f for f in sized if f["rfilename"].endswith(".safetensors")]
    total = sum(f["size"] for f in sized)
    shard_bytes = sum(f["size"] for f in shards)
    biggest = sorted(sized, key=lambda f: -f["size"])[:5]

    layers, experts, top_k = 62, 1536, 16
    results = {
        "repo": "riverai-org/River-1-Base",
        "created_at": meta.get("createdAt"),
        "files_listed": len(files),
        "safetensors_shards": len(shards),
        "total_bytes_all_files": total,
        "total_tb_decimal": round(total / 1e12, 3),
        "total_gib": round(total / 2**30, 2),
        "shard_bytes": shard_bytes,
        "biggest_files": [
            {"name": f["rfilename"], "gb": round(f["size"] / 1e9, 2)}
            for f in biggest
        ],
        "download_hours": {
            f"{mbps}_mbps": round(total * 8 / (mbps * 1e6) / 3600, 2)
            for mbps in (100, 300, 1000)
        },
        "routed_experts_total": layers * experts,
        "expert_picks_per_token": layers * top_k,
        "share_of_experts_awake_per_layer_pct": round(100 * top_k / experts, 3),
        "sparsity_ratio": round(2661.50 / 52.80, 2),
        "active_share_pct": round(100 * 52.80 / 2661.50, 2),
        "training_cost_check_usd": round(1.38e6 * 5.45),
        "tokens_per_gpu_hour": round(15.42e12 / 1.38e6),
    }
    print(json.dumps(results, indent=2))
    with open("results.json", "w") as fh:
        json.dump(results, fh, indent=2)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Run Nanbeige4.3-3B Q4_K_M locally with llama.cpp and record a small smoke test.

Example:
  python3 run-nanbeige.py \
    --model ./Nanbeige4.3-3B-Q4_K_M.gguf \
    --server ./llama-b13171/llama-server \
    --output run-nanbeige.json

The model file is the official Nanbeige/Nanbeige4.3-3B-GGUF Q4_K_M build.
This script does not download weights; it records the local file size and SHA-256.
The six tasks are a smoke test with known answers, not a benchmark reproduction.
"""
import argparse
import hashlib
import json
import os
import re
import signal
import subprocess
import sys
import time
import urllib.error
import urllib.request


TASKS = [
    {
        "id": "largest-log-files",
        "kind": "terminal",
        "prompt": (
            "On GNU/Linux, give one shell command that recursively finds regular files under "
            "/var/log, prints each file with a human-readable size, sorts largest first, and "
            "shows only the five largest. Return only the command in a code block."
        ),
        "checks": [
            [r"find\s+/var/log", "find under /var/log"],
            [r"-type\s+f", "regular files only"],
            [r"du\s+-[a-z]*h", "human-readable sizes"],
            [r"sort\s+-[a-z]*h[a-z]*r|sort\s+-[a-z]*r[a-z]*h", "human-size reverse sort"],
            [r"head\s+(?:-n\s*|-)?5\b", "top five"],
        ],
    },
    {
        "id": "log-count",
        "kind": "terminal reasoning",
        "prompt": """Given these access-log lines, how many responses have status 503, and what is the first path that returned 503? Answer as `count=<number>; first=<path>`.

10.0.0.1 GET /health 200
10.0.0.2 GET /api/items 503
10.0.0.3 POST /api/items 201
10.0.0.4 GET /api/search 503
10.0.0.5 GET /health 200
10.0.0.6 GET /api/items 503""",
        "checks": [
            [r"count\s*=\s*3\b", "three 503 responses"],
            [r"first\s*=\s*/api/items\b", "first 503 path"],
        ],
    },
    {
        "id": "python-closure",
        "kind": "coding",
        "prompt": """What does this Python print, and what one-line change inside the loop makes it print 0, 1, 2 instead?

funcs = []
for i in range(3):
    funcs.append(lambda: i)
print([f() for f in funcs])

Answer with the printed list and the corrected append line.""",
        "checks": [
            [r"\[\s*2\s*,\s*2\s*,\s*2\s*\]", "prints [2, 2, 2]"],
            [r"lambda\s+i\s*=\s*i\s*:\s*i", "binds i as a default argument"],
        ],
    },
    {
        "id": "work-rate",
        "kind": "reasoning",
        "prompt": (
            "A job needs 420 units. Worker A makes 18 units per hour and Worker B makes 12 units "
            "per hour. They work together for 6 hours, then B leaves. A continues alone. "
            "How many additional hours does A need? Give the exact number and a short calculation."
        ),
        "checks": [
            [r"\b13(?:\.0+)?\s*(?:additional\s*)?hours?\b", "13 additional hours"],
            [r"180|240", "shows the remaining-work calculation"],
        ],
    },
    {
        "id": "graceful-stop",
        "kind": "terminal",
        "prompt": (
            "On Linux, a service is listening on TCP port 8080 but you do not know its PID. "
            "Give commands to identify the listening process and stop it gracefully. "
            "Do not use kill -9. Return only the commands in a code block."
        ),
        "checks": [
            [r"(?:ss\s+-[a-z]*l[a-z]*t[a-z]*n[a-z]*p|ss\s+-[a-z]*t[a-z]*l[a-z]*n[a-z]*p|lsof\s+-i\s*:8080)", "identifies listener"],
            [r"8080", "uses port 8080"],
            [r"kill\s+(?:-TERM\s+|-15\s+)?<?\s*(?:pid|PID|\d+)", "sends TERM or plain kill"],
        ],
        "forbidden": [r"(?m)^\s*kill\s+-9\b", r"(?m)^\s*kill\s+-KILL\b"],
    },
    {
        "id": "mislabelled-boxes",
        "kind": "reasoning",
        "prompt": (
            "Three boxes are labelled Apples, Oranges, and Mixed. Every label is wrong. "
            "You may draw one fruit from one box. Which box should you draw from, and how does "
            "that one fruit identify all three boxes? Explain briefly."
        ),
        "checks": [
            [r"mixed", "draws from the Mixed-labelled box"],
            [r"apple", "covers drawing an apple"],
            [r"orange", "covers drawing an orange"],
            [r"every label is wrong|all labels are wrong|labels are all wrong", "uses the all-wrong condition"],
        ],
    },
]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def request_json(url, payload=None, timeout=900):
    data = None
    headers = {}
    if payload is not None:
        data = json.dumps(payload).encode()
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as response:
        return json.load(response)


def wait_for_health(base, proc, timeout=180):
    start = time.perf_counter()
    while time.perf_counter() - start < timeout:
        if proc.poll() is not None:
            raise RuntimeError(f"llama-server exited early with code {proc.returncode}")
        try:
            request_json(base + "/health", timeout=2)
            return time.perf_counter() - start
        except Exception:
            time.sleep(0.1)
    raise TimeoutError("llama-server did not become healthy")


def peak_rss_bytes(pid):
    with open(f"/proc/{pid}/status") as f:
        for line in f:
            if line.startswith("VmHWM:"):
                return int(line.split()[1]) * 1024
    return None


def score(task, answer):
    checks = []
    for pattern, label in task["checks"]:
        checks.append({"label": label, "passed": bool(re.search(pattern, answer, re.I | re.S))})
    for pattern in task.get("forbidden", []):
        checks.append({
            "label": f"does not contain {pattern}",
            "passed": not re.search(pattern, answer, re.I | re.S),
        })
    return checks, all(c["passed"] for c in checks)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", required=True)
    parser.add_argument("--server", required=True)
    parser.add_argument("--output", default="run-nanbeige.json")
    parser.add_argument("--port", type=int, default=18080)
    parser.add_argument("--threads", type=int, default=4)
    parser.add_argument("--ctx", type=int, default=4096)
    args = parser.parse_args()

    model = os.path.abspath(args.model)
    server = os.path.abspath(args.server)
    if not os.path.isfile(model):
        raise SystemExit(f"model not found: {model}")
    if not os.path.isfile(server):
        raise SystemExit(f"llama-server not found: {server}")

    result = {
        "model_file": os.path.basename(model),
        "download_bytes": os.path.getsize(model),
        "sha256": sha256(model),
        "threads": args.threads,
        "context_tokens": args.ctx,
        "kv_cache": {"k": "q5_1", "v": "q5_1"},
        "sampling": {"temperature": 0.6, "top_p": 0.95, "top_k": 20, "seed": 1234},
    }

    cmd = [
        server,
        "-m", model,
        "--host", "127.0.0.1",
        "--port", str(args.port),
        "-t", str(args.threads),
        "-tb", str(args.threads),
        "-c", str(args.ctx),
        "-fa", "on",
        "-ctk", "q5_1",
        "-ctv", "q5_1",
        "--jinja",
        "--parallel", "1",
        "--reasoning-format", "deepseek",
        "--no-webui",
    ]
    result["server_command"] = cmd
    base = f"http://127.0.0.1:{args.port}"
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    try:
        result["load_seconds"] = wait_for_health(base, proc)

        # Two fixed-length raw completions for prompt/generation speed. The second
        # run is warm; both are recorded instead of hiding the cold-ish first run.
        speed_runs = []
        for run in range(2):
            payload = {
                "prompt": ("Local language models are useful when they can run private, predictable workloads on ordinary hardware. " * 12),
                "n_predict": 128,
                "temperature": 0,
                "seed": 1234,
                "cache_prompt": False,
                "ignore_eos": True,
            }
            started = time.perf_counter()
            response = request_json(base + "/completion", payload)
            timings = response.get("timings", {})
            speed_runs.append({
                "run": run + 1,
                "wall_seconds": time.perf_counter() - started,
                "prompt_tokens": timings.get("prompt_n"),
                "prompt_tokens_per_second": timings.get("prompt_per_second"),
                "generated_tokens": timings.get("predicted_n"),
                "generation_tokens_per_second": timings.get("predicted_per_second"),
                "content": response.get("content", ""),
            })
        result["speed_runs"] = speed_runs

        tasks = []
        for task in TASKS:
            payload = {
                "model": "Nanbeige4.3-3B",
                "messages": [{"role": "user", "content": task["prompt"]}],
                "temperature": 0.6,
                "top_p": 0.95,
                "top_k": 20,
                "seed": 1234,
                "max_tokens": 384,
                "chat_template_kwargs": {"enable_thinking": False, "preserve_thinking": False},
            }
            started = time.perf_counter()
            response = request_json(base + "/v1/chat/completions", payload)
            wall = time.perf_counter() - started
            message = response["choices"][0]["message"]
            answer = message.get("content") or ""
            checks, passed = score(task, answer)
            timings = response.get("timings", {})
            tasks.append({
                "id": task["id"],
                "kind": task["kind"],
                "prompt": task["prompt"],
                "answer": answer,
                "reasoning_chars": len(message.get("reasoning_content") or ""),
                "checks": checks,
                "passed": passed,
                "wall_seconds": wall,
                "usage": response.get("usage"),
                "timings": timings,
                "finish_reason": response["choices"][0].get("finish_reason"),
            })
            print(f"{task['id']}: {'PASS' if passed else 'FAIL'} in {wall:.1f}s", flush=True)
        result["tasks"] = tasks
        result["task_score"] = {
            "passed": sum(t["passed"] for t in tasks),
            "total": len(tasks),
        }
        result["peak_rss_bytes"] = peak_rss_bytes(proc.pid)
    finally:
        if proc.poll() is None:
            proc.send_signal(signal.SIGTERM)
            try:
                proc.wait(timeout=20)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait(timeout=20)
        result["server_returncode"] = proc.returncode

    with open(args.output, "w") as f:
        json.dump(result, f, indent=2)
        f.write("\n")
    print(json.dumps({
        "download_bytes": result["download_bytes"],
        "load_seconds": result.get("load_seconds"),
        "peak_rss_bytes": result.get("peak_rss_bytes"),
        "speed_runs": [
            {k: r[k] for k in ("run", "prompt_tokens_per_second", "generation_tokens_per_second")}
            for r in result.get("speed_runs", [])
        ],
        "task_score": result.get("task_score"),
        "output": os.path.abspath(args.output),
    }, indent=2))


if __name__ == "__main__":
    main()

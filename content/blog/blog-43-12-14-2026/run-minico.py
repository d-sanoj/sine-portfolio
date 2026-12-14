#!/usr/bin/env python3
"""Run Minico M2 1.7B (Q4_K_M GGUF) on CPU and try six everyday tasks.

Starts llama-server, waits for it to load, then asks each task twice:
once with reasoning_effort=low and once with high. Records wall time,
tokens generated, generation speed, and the answers. Writes JSON.

Usage: python3 run-minico.py <model.gguf> <llama-server-binary> [out.json]
"""
import json
import os
import subprocess
import sys
import time
import urllib.request

MODEL = sys.argv[1]
SERVER = sys.argv[2]
OUT = sys.argv[3] if len(sys.argv) > 3 else "run-minico.json"
PORT = 8899

TASKS = [
    ("summarize",
     "Summarize this in two sentences or fewer:\n\n"
     "The city council voted on Tuesday to close the Elm Street library branch "
     "at the end of March, citing a $400,000 budget shortfall. About 200 residents "
     "attended the meeting, most of them opposed. The council said the main library, "
     "two miles away, will extend its hours on weekends. A group of residents said "
     "they will raise money to keep the branch open."),
    ("email",
     "Write a short, polite email to my manager, Priya, asking to move our "
     "Thursday 2 pm meeting to Friday morning because of a dentist appointment."),
    ("minutes",
     "How many minutes are there in 2.5 hours? Answer with just the number."),
    ("code",
     "Write a Python function called is_palindrome that takes a string and "
     "returns True if it reads the same forwards and backwards, ignoring "
     "case and spaces. Give only the code."),
    ("bat-ball",
     "A bat and a ball cost $1.10 in total. The bat costs $1.00 more than "
     "the ball. How much does the ball cost?"),
    ("bill",
     "Four friends split a restaurant bill of $86.40 and add a 20% tip. "
     "How much does each person pay?"),
]


def post(payload):
    req = urllib.request.Request(
        f"http://127.0.0.1:{PORT}/v1/chat/completions",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=900) as r:
        return json.load(r)


def rss_bytes(pid):
    with open(f"/proc/{pid}/status") as f:
        for line in f:
            if line.startswith("VmHWM:"):
                return int(line.split()[1]) * 1024
    return None


def main():
    t0 = time.time()
    proc = subprocess.Popen(
        [SERVER, "-m", MODEL, "--jinja", "-c", "8192",
         "--no-reasoning-preserve", "-t", "4",
         "--host", "127.0.0.1", "--port", str(PORT)],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    try:
        # wait for health
        while True:
            try:
                with urllib.request.urlopen(
                        f"http://127.0.0.1:{PORT}/health", timeout=5) as r:
                    if r.status == 200:
                        break
            except Exception:
                if time.time() - t0 > 300:
                    raise RuntimeError("server did not start")
                time.sleep(0.5)
        load_s = time.time() - t0
        results = {
            "model_file": os.path.basename(MODEL),
            "model_bytes": os.path.getsize(MODEL),
            "load_seconds": round(load_s, 2),
            "threads": 4,
            "tasks": [],
        }
        for name, prompt in TASKS:
            for effort in ("low", "high"):
                t1 = time.time()
                resp = post({
                    "messages": [{"role": "user", "content": prompt}],
                    "temperature": 0.6, "top_p": 0.95, "min_p": 0.05,
                    "seed": 1234, "max_tokens": 2048,
                    "chat_template_kwargs": {"reasoning_effort": effort},
                })
                wall = time.time() - t1
                msg = resp["choices"][0]["message"]
                usage = resp.get("usage", {})
                timings = resp.get("timings", {})
                results["tasks"].append({
                    "task": name,
                    "effort": effort,
                    "wall_seconds": round(wall, 2),
                    "prompt_tokens": usage.get("prompt_tokens"),
                    "completion_tokens": usage.get("completion_tokens"),
                    "gen_tokens_per_second": timings.get("predicted_per_second"),
                    "answer": (msg.get("content") or "").strip(),
                    "thinking_chars": len(msg.get("reasoning_content") or ""),
                })
                print(name, effort, f"{wall:.1f}s",
                      usage.get("completion_tokens"), "tokens", flush=True)
        results["peak_rss_bytes"] = rss_bytes(proc.pid)
        with open(OUT, "w") as f:
            json.dump(results, f, indent=2)
        print("load", results["load_seconds"], "s; peak RSS",
              results["peak_rss_bytes"], "bytes; wrote", OUT)
    finally:
        proc.terminate()


if __name__ == "__main__":
    main()

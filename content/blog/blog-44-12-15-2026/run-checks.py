#!/usr/bin/env python3
"""Miniature check-and-retry experiment inspired by IBM ProgInf (Dec 14, 2026).

IBM's trained adapter is not released yet, so this is NOT ProgInf. It tests the
core idea with a small local model (Qwen3.5-2B Q4_K_M, CPU, llama.cpp):
  arm A: answer directly, one call.
  arm B: same first answer, then Python checks (written by me) verify every
         stated rule; failures go back as feedback, up to 3 attempts total.
  arm C: can the model write the checks itself? For each task it writes a
         Python check(text) function; we run it on a known-good and a
         known-bad sample answer.
Results -> run-checks.json next to this script.
"""
import ast, json, os, re, subprocess, sys, time, urllib.request

MODEL = os.path.expanduser("~/workspace/blog/2026-12-13-decision/Qwen3.5-2B-Q4_K_M.gguf")
SERVER = os.path.expanduser("~/workspace/blog/nanbeige-work/llama/llama-b13171/llama-server")
PORT = 8101

def words(s): return len(re.findall(r"[A-Za-z0-9']+", s))
def lines(s): return [l.strip() for l in s.strip().splitlines() if l.strip()]
def bullets(s): return [l for l in lines(s) if re.match(r"^[-*•]\s+", l)]

# Each task: prompt, checks = [(name, fn(text)->bool, feedback)], good/bad samples
TASKS = [
 dict(id="moon-table",
  prompt='List and explain, in a table format with columns "Reason" and "Explanation", three reasons why the moon can be visible during the day. Each explanation should not exceed 20 words in length. Reply with only the table.',
  checks=[
   ("header has Reason and Explanation", lambda t: bool(lines(t)) and "reason" in lines(t)[0].lower() and "explanation" in lines(t)[0].lower(), "The first line must be a table header containing 'Reason' and 'Explanation'."),
   ("exactly 3 data rows", lambda t: len([l for l in lines(t)[1:] if "|" in l and not re.match(r"^\|?[\s:|-]+\|?$", l)]) == 3, "The table must have exactly 3 data rows."),
   ("each explanation <= 20 words", lambda t: all(words((l.strip().strip('|').split('|') + [''])[1]) <= 20 for l in lines(t)[1:] if "|" in l and not re.match(r"^\|?[\s:|-]+\|?$", l) and len(l.strip().strip('|').split('|')) >= 2), "Each explanation (second column) must be at most 20 words."),
  ],
  good="| Reason | Explanation |\n| --- | --- |\n| Orbit | The Moon orbits Earth, so it is sometimes up in daytime. |\n| Brightness | It reflects sunlight brightly enough to see against blue sky. |\n| Rotation | Earth rotates, bringing the Moon into view before sunset. |",
  bad="| Reason | Explanation |\n| --- | --- |\n| Orbit | The Moon goes around the Earth once every month or so which means that quite often it happens to be above the horizon during the daytime hours too. |"),
 dict(id="email-3-sentences",
  prompt="Write a short email to a landlord asking to fix a leaking tap. Exactly 3 sentences in the body. Include the word 'Thursday'. Do not use the word 'please'. Reply with only the email body, no subject line.",
  checks=[
   ("exactly 3 sentences", lambda t: len(re.findall(r"[.!?]+(?=\s|$)", t.strip())) == 3, "The body must contain exactly 3 sentences."),
   ("includes Thursday", lambda t: "thursday" in t.lower(), "Include the word 'Thursday'."),
   ("no 'please'", lambda t: "please" not in t.lower(), "Do not use the word 'please' anywhere."),
  ],
  good="The kitchen tap has been leaking since Monday. Could someone come to fix it on Thursday morning? The drip is getting worse each day.",
  bad="Please fix the tap. It leaks. Come Thursday."),
 dict(id="packing-list",
  prompt="Give a packing list for a rainy weekend trip. Exactly 5 bullet points, each starting with '- '. Each bullet at most 4 words. One bullet must mention an umbrella. Reply with only the list.",
  checks=[
   ("exactly 5 bullets", lambda t: len(bullets(t)) == 5, "Exactly 5 bullet points, each starting with '- '."),
   ("each bullet <= 4 words", lambda t: all(words(re.sub(r"^[-*•]\s+", "", b)) <= 4 for b in bullets(t)), "Each bullet must be at most 4 words."),
   ("mentions umbrella", lambda t: "umbrella" in t.lower(), "One bullet must mention an umbrella."),
  ],
  good="- waterproof jacket\n- sturdy umbrella\n- warm socks\n- phone charger\n- dry bag",
  bad="- jacket\n- socks\n- charger"),
 dict(id="json-book",
  prompt='Reply with only a JSON object (no code fence) with exactly these keys: "title", "author", "year", "pages". Invent a book. "year" must be a number between 1900 and 2026 and "pages" a number under 400.',
  checks=[
   ("valid JSON, exact keys", lambda t: _json_keys(t) == {"title", "author", "year", "pages"}, 'Reply with only a JSON object with exactly the keys "title", "author", "year", "pages".'),
   ("year in range", lambda t: isinstance(_json(t).get("year"), (int, float)) and 1900 <= _json(t)["year"] <= 2026, '"year" must be a number between 1900 and 2026.'),
   ("pages under 400", lambda t: isinstance(_json(t).get("pages"), (int, float)) and _json(t)["pages"] < 400, '"pages" must be a number under 400.'),
  ],
  good='{"title": "The Salt Road", "author": "M. Iqbal", "year": 2019, "pages": 312}',
  bad='{"title": "The Salt Road", "year": 1800, "pages": 900}'),
 dict(id="summary-25-words",
  prompt="Summarise why the sky is blue in at most 25 words. Include the word 'scatters'. Do not use the word 'because'. Reply with only the summary.",
  checks=[
   ("at most 25 words", lambda t: words(t) <= 25, "At most 25 words in total."),
   ("includes scatters", lambda t: "scatters" in t.lower(), "Include the word 'scatters'."),
   ("no because", lambda t: "because" not in t.lower(), "Do not use the word 'because'."),
  ],
  good="Sunlight hits air molecules, which scatters short blue wavelengths in every direction, so blue light reaches your eyes from all over the sky.",
  bad="The sky is blue because air scatters blue light more than other colours, and that scattered blue light is what your eyes end up seeing from every direction above you."),
 dict(id="alphabetical-fruits",
  prompt="List 4 fruits, one per line, in alphabetical order. No bullets, no numbers, no extra text. Each line is just the fruit name in lowercase.",
  checks=[
   ("exactly 4 lines", lambda t: len(lines(t)) == 4, "Exactly 4 lines, one fruit per line, no extra text."),
   ("alphabetical", lambda t: [l.lower() for l in lines(t)] == sorted(l.lower() for l in lines(t)), "The fruits must be in alphabetical order."),
   ("lowercase, no bullets", lambda t: all(l == l.lower() and not re.match(r"^[-*\d]", l) for l in lines(t)), "Each line just the fruit name in lowercase, no bullets or numbers."),
  ],
  good="apple\nbanana\nmango\npear",
  bad="pear\napple\nmango\nbanana"),
 dict(id="haiku-counts",
  prompt="Write a haiku about autumn leaves: exactly 3 lines. The middle line must contain the word 'wind'. The last line must end with the word 'ground'. Reply with only the haiku.",
  checks=[
   ("exactly 3 lines", lambda t: len(lines(t)) == 3, "Exactly 3 lines."),
   ("middle line has wind", lambda t: len(lines(t)) >= 2 and "wind" in lines(t)[1].lower(), "The middle line must contain the word 'wind'."),
   ("ends with ground", lambda t: bool(lines(t)) and re.sub(r"[^\w ]", "", lines(t)[-1]).strip().lower().endswith("ground"), "The last line must end with the word 'ground'."),
  ],
  good="red leaves drift down slow\ncold wind shakes the bare branches\nall rest on the ground",
  bad="red leaves fall\nbranches shake\non the soil"),
 dict(id="meeting-agenda",
  prompt="Write a meeting agenda with exactly 4 numbered items (1. 2. 3. 4.). Each item at most 6 words. The last item must contain the word 'budget'. Reply with only the agenda.",
  checks=[
   ("4 numbered items", lambda t: len([l for l in lines(t) if re.match(r"^\d+[.)]\s+", l)]) == 4, "Exactly 4 numbered items like '1. ...'."),
   ("each item <= 6 words", lambda t: all(words(re.sub(r"^\d+[.)]\s+", "", l)) <= 6 for l in lines(t) if re.match(r"^\d+[.)]\s+", l)), "Each item at most 6 words."),
   ("last item has budget", lambda t: bool(lines(t)) and "budget" in lines(t)[-1].lower(), "The last item must contain the word 'budget'."),
  ],
  good="1. Welcome and introductions\n2. Last quarter results\n3. Hiring plan update\n4. Review the budget",
  bad="1. Welcome everyone to the meeting today\n2. Results\n3. Hiring"),
 dict(id="password-rules",
  prompt="Invent a password that is exactly 12 characters long, contains at least one digit, contains at least one uppercase letter, and contains no spaces. Reply with only the password.",
  checks=[
   ("exactly 12 chars, no spaces", lambda t: len(t.strip()) == 12 and " " not in t.strip(), "Exactly 12 characters and no spaces; reply with only the password."),
   ("has digit", lambda t: any(c.isdigit() for c in t.strip()), "Include at least one digit."),
   ("has uppercase", lambda t: any(c.isupper() for c in t.strip()), "Include at least one uppercase letter."),
  ],
  good="RiverStone42",
  bad="riverstone"),
 dict(id="recipe-steps",
  prompt="Give a recipe for boiled eggs in exactly 4 steps. Start each step with 'Step 1:' 'Step 2:' and so on. One step must mention '7 minutes'. Reply with only the steps.",
  checks=[
   ("4 steps labelled", lambda t: all(f"step {i}:" in t.lower() for i in range(1, 5)), "Exactly 4 steps, labelled 'Step 1:' to 'Step 4:'."),
   ("mentions 7 minutes", lambda t: "7 minutes" in t.lower(), "One step must mention '7 minutes'."),
   ("no Step 5", lambda t: "step 5" not in t.lower(), "No fifth step."),
  ],
  good="Step 1: Put eggs in a pan of cold water.\nStep 2: Bring the water to a boil.\nStep 3: Turn off heat, cover, wait 7 minutes.\nStep 4: Cool in cold water and peel.",
  bad="Step 1: Boil water.\nStep 2: Add eggs.\nStep 3: Wait a bit."),
 dict(id="two-paragraphs",
  prompt="Write exactly 2 paragraphs about bicycles. The first paragraph must start with the word 'Bicycles'. The second paragraph must contain the word 'city'. Each paragraph at most 30 words. Reply with only the two paragraphs.",
  checks=[
   ("exactly 2 paragraphs", lambda t: len([p for p in t.strip().split("\n\n") if p.strip()]) == 2, "Exactly 2 paragraphs separated by a blank line."),
   ("starts with Bicycles", lambda t: t.strip().startswith("Bicycles"), "The first paragraph must start with the word 'Bicycles'."),
   ("second has city, each <=30 words", lambda t: len([p for p in t.strip().split("\n\n") if p.strip()]) == 2 and "city" in [p for p in t.strip().split("\n\n") if p.strip()][1].lower() and all(words(p) <= 30 for p in t.strip().split("\n\n") if p.strip()), "Second paragraph must contain 'city'; each paragraph at most 30 words."),
  ],
  good="Bicycles are cheap to run and easy to park almost anywhere.\n\nIn a busy city they often beat cars across short trips.",
  bad="Bikes are great.\n\nThey are fun.\n\nRide one."),
 dict(id="shout-headline",
  prompt="Write a newspaper headline about a local bakery winning an award. The headline must be in ALL CAPS, at most 8 words, and contain the word 'BAKERY'. Reply with only the headline.",
  checks=[
   ("all caps", lambda t: t.strip() == t.strip().upper() and any(c.isalpha() for c in t), "The headline must be in ALL CAPS."),
   ("at most 8 words", lambda t: words(t) <= 8, "At most 8 words."),
   ("contains BAKERY", lambda t: "BAKERY" in t, "Contain the word 'BAKERY'."),
  ],
  good="LOCAL BAKERY WINS NATIONAL AWARD",
  bad="Local bakery wins a big national award this year"),
 dict(id="prices-total",
  prompt="List three items with prices in a table with columns 'Item' and 'Price', then a final row 'Total' whose price is the sum of the three. Prices as plain numbers with two decimals, no currency symbol. Reply with only the table.",
  checks=[
   ("3 items + total row", lambda t: len(_price_rows(t)) == 4, "A table with 3 item rows and a final Total row."),
   ("total is the sum", lambda t: len(_price_rows(t)) == 4 and abs(sum(_price_rows(t)[:3]) - _price_rows(t)[3]) < 0.005, "The Total price must equal the sum of the three item prices."),
   ("two decimals, no symbol", lambda t: all(re.search(r"\d+\.\d{2}\s*\|?\s*$", l) for l in lines(t) if "|" in l and not re.match(r"^\|?[\s:|-]+\|?$", l) and "item" not in l.lower()) and "$" not in t and "£" not in t, "Prices as plain numbers with two decimals, no currency symbol."),
  ],
  good="| Item | Price |\n| --- | --- |\n| Bread | 2.50 |\n| Milk | 1.25 |\n| Eggs | 3.00 |\n| Total | 6.75 |",
  bad="| Item | Price |\n| --- | --- |\n| Bread | 2.50 |\n| Milk | 1.25 |\n| Eggs | 3.00 |\n| Total | 7.00 |"),
 dict(id="yes-no-quiz",
  prompt="Write 3 quiz questions about geography, one per line, each ending with a question mark. The second question must mention 'river'. No numbering. Reply with only the questions.",
  checks=[
   ("3 lines ending ?", lambda t: len(lines(t)) == 3 and all(l.endswith("?") for l in lines(t)), "Exactly 3 lines, each ending with a question mark."),
   ("second mentions river", lambda t: len(lines(t)) >= 2 and "river" in lines(t)[1].lower(), "The second question must mention 'river'."),
   ("no numbering", lambda t: all(not re.match(r"^\d", l) for l in lines(t)), "No numbering at line starts."),
  ],
  good="What is the capital of Japan?\nWhich river flows through Egypt?\nWhat is the largest desert on Earth?",
  bad="1. Capital of Japan?\n2. Largest desert?"),
 dict(id="apology-note",
  prompt="Write an apology note for missing a friend's birthday. Between 20 and 30 words in total. Include the word 'sorry' exactly twice. Reply with only the note.",
  checks=[
   ("20-30 words", lambda t: 20 <= words(t) <= 30, "Between 20 and 30 words in total."),
   ("sorry exactly twice", lambda t: len(re.findall(r"\bsorry\b", t.lower())) == 2, "Include the word 'sorry' exactly twice."),
  ],
  good="I am so sorry I missed your birthday dinner last night. Work ran late and I lost track of time. I am sorry, and I owe you cake this weekend.",
  bad="Sorry I missed it. Happy birthday!"),
 dict(id="csv-cities",
  prompt="Reply with only CSV data: a header row 'city,country,population' and exactly 3 data rows. Populations as plain numbers with no commas inside them. No code fence, no extra text.",
  checks=[
   ("header + 3 rows", lambda t: len(lines(t)) == 4 and lines(t)[0].replace(" ", "") == "city,country,population", "Header row 'city,country,population' plus exactly 3 data rows."),
   ("3 fields per row", lambda t: all(len(l.split(",")) == 3 for l in lines(t)[1:]), "Each data row exactly 3 comma-separated fields; populations with no commas inside."),
   ("population numeric", lambda t: all(l.split(",")[-1].strip().isdigit() for l in lines(t)[1:] if len(l.split(",")) == 3), "Population must be a plain number."),
  ],
  good="city,country,population\nOslo,Norway,709037\nPerth,Australia,2141834\nQuito,Ecuador,2011388",
  bad="city,country,population\nOslo,Norway,709,037"),
]

def _json(t):
    try: return json.loads(t.strip().strip("`"))
    except Exception: return {}
def _json_keys(t):
    d = _json(t); return set(d) if isinstance(d, dict) else set()
def _price_rows(t):
    out = []
    for l in lines(t):
        if "|" not in l or re.match(r"^\|?[\s:|-]+\|?$", l) or "item" in l.lower(): continue
        m = re.search(r"(\d+\.\d{2})\s*\|?\s*$", l)
        if m: out.append(float(m.group(1)))
    return out

def chat(prompt, seed, max_tokens=400):
    body = json.dumps({"messages": [{"role": "user", "content": prompt}],
        "temperature": 0.7, "seed": seed, "max_tokens": max_tokens,
        "chat_template_kwargs": {"enable_thinking": False}}).encode()
    req = urllib.request.Request(f"http://127.0.0.1:{PORT}/v1/chat/completions",
        data=body, headers={"Content-Type": "application/json"})
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=600) as r:
        d = json.load(r)
    msg = d["choices"][0]["message"]
    text = (msg.get("content") or "").strip()
    # strip any think block if present
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.S).strip()
    return text, d.get("usage", {}).get("completion_tokens", 0), round(time.time() - t0, 1)

def run_checks(task, text):
    return [(name, bool(fn(text)), fb) for name, fn, fb in task["checks"]]

def model_written_check(task, seed):
    prompt = ("Write a Python function `def check(text):` that takes an answer as a string and returns a list of "
      "strings, one per rule the answer breaks (empty list if it breaks none). The answer must obey these rules:\n"
      + task["prompt"] + "\nReply with only Python code for the function, no explanation, no code fence. "
      "Use only the standard library (re, json).")
    code, toks, secs = chat(prompt, seed, max_tokens=700)
    code = re.sub(r"^```(?:python)?|```$", "", code.strip(), flags=re.M).strip()
    result = {"code": code, "tokens": toks, "seconds": secs, "runs": False,
              "passes_good": False, "catches_bad": False, "error": None}
    try:
        tree = ast.parse(code)
        for node in ast.walk(tree):
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                for a in node.names:
                    if a.name.split(".")[0] not in ("re", "json", "string"):
                        raise ValueError(f"import {a.name} not allowed")
            if isinstance(node, ast.Name) and node.id in ("open", "eval", "exec", "__import__", "os", "sys", "subprocess"):
                raise ValueError(f"name {node.id} not allowed")
    except Exception as e:
        result["error"] = f"rejected: {e}"; return result
    harness = code + "\nimport json,sys\nsamples=json.load(sys.stdin)\nout=[]\nfor s in samples:\n    try:\n        r=check(s); out.append(list(r) if r is not None else None)\n    except Exception as e:\n        out.append('ERROR: '+str(e))\nprint(json.dumps(out))\n"
    try:
        p = subprocess.run([sys.executable, "-c", harness],
            input=json.dumps([task["good"], task["bad"]]),
            capture_output=True, text=True, timeout=10)
        out = json.loads(p.stdout.strip().splitlines()[-1])
        result["runs"] = True
        result["good_verdict"] = out[0]; result["bad_verdict"] = out[1]
        result["passes_good"] = out[0] == []
        result["catches_bad"] = isinstance(out[1], list) and len(out[1]) > 0
    except Exception as e:
        result["error"] = f"run failed: {e}"
    return result

def main():
    proc = subprocess.Popen([SERVER, "-m", MODEL, "--port", str(PORT),
        "-t", "4", "-tb", "4", "-c", "4096", "-fa", "on", "--no-webui"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        t0 = time.time()
        while True:
            try:
                urllib.request.urlopen(f"http://127.0.0.1:{PORT}/health", timeout=5); break
            except Exception:
                if time.time() - t0 > 300: raise RuntimeError("server did not start")
                time.sleep(1)
        load_s = round(time.time() - t0, 1)
        print("loaded in", load_s, "s", flush=True)
        rows = []
        for i, task in enumerate(TASKS):
            seed = 1000 + i
            # sanity: my checks pass the good sample, fail the bad one
            assert all(ok for _, ok, _ in run_checks(task, task["good"])), task["id"] + " good"
            assert not all(ok for _, ok, _ in run_checks(task, task["bad"])), task["id"] + " bad"
            attempts = []
            prompt = task["prompt"]
            for attempt in range(1, 4):
                text, toks, secs = chat(prompt, seed + attempt * 77)
                verdicts = run_checks(task, text)
                attempts.append({"attempt": attempt, "text": text, "tokens": toks,
                    "seconds": secs, "checks": [{"name": n, "ok": ok} for n, ok, _ in verdicts],
                    "all_ok": all(ok for _, ok, _ in verdicts)})
                print(task["id"], "attempt", attempt, "all_ok", attempts[-1]["all_ok"],
                      [n for n, ok, _ in verdicts if not ok], f"{secs}s", flush=True)
                if attempts[-1]["all_ok"]: break
                fails = [fb for _, ok, fb in verdicts if not ok]
                prompt = (task["prompt"] + "\n\nYour previous answer was:\n" + text +
                    "\n\nIt broke these rules:\n" + "\n".join("- " + f for f in fails) +
                    "\nWrite a corrected answer that obeys every rule. Reply with only the answer.")
            mwc = model_written_check(task, seed + 500)
            print(task["id"], "model-check runs", mwc["runs"], "passes_good", mwc["passes_good"],
                  "catches_bad", mwc["catches_bad"], mwc["error"] or "", flush=True)
            rows.append({"id": task["id"], "prompt": task["prompt"], "attempts": attempts,
                         "direct_ok": attempts[0]["all_ok"],
                         "retry_ok": attempts[-1]["all_ok"],
                         "n_attempts": len(attempts), "model_check": mwc})
            json.dump({"partial": True, "rows": rows}, open("run-checks.json", "w"), indent=1)
        summary = {
            "model": "Qwen3.5-2B Q4_K_M GGUF (1,280,835,840 bytes), llama.cpp b13171, 4 CPU threads, no GPU",
            "temperature": 0.7, "load_seconds": load_s, "n_tasks": len(rows),
            "direct_pass": sum(r["direct_ok"] for r in rows),
            "retry_pass": sum(r["retry_ok"] for r in rows),
            "total_attempts": sum(r["n_attempts"] for r in rows),
            "direct_tokens": sum(r["attempts"][0]["tokens"] for r in rows),
            "retry_tokens_total": sum(a["tokens"] for r in rows for a in r["attempts"]),
            "direct_seconds": round(sum(r["attempts"][0]["seconds"] for r in rows), 1),
            "retry_seconds_total": round(sum(a["seconds"] for r in rows for a in r["attempts"]), 1),
            "model_check_runs": sum(r["model_check"]["runs"] for r in rows),
            "model_check_passes_good": sum(r["model_check"]["passes_good"] for r in rows),
            "model_check_catches_bad": sum(r["model_check"]["catches_bad"] for r in rows),
            "model_check_both": sum(r["model_check"]["passes_good"] and r["model_check"]["catches_bad"] for r in rows),
        }
        json.dump({"summary": summary, "rows": rows}, open("run-checks.json", "w"), indent=1)
        print(json.dumps(summary, indent=1))
    finally:
        proc.terminate()

if __name__ == "__main__":
    main()

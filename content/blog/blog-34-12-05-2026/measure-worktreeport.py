#!/usr/bin/env python3
"""Measure worktreeport 0.1.0 (installed from PyPI) on this machine.

Reproduces the numbers quoted in the blog post 'Every git worktree gets
the same port, every time' (2026-12-05). Creates a scratch repo under
/tmp/wtp-demo, runs the CLI and the library against it, and writes
worktreeport-measurements.json next to this script.

Nothing here touches the reader's repos: all paths are under /tmp/wtp-demo
and the scratch repo is removed at the end (unless --keep is passed).
"""
import argparse
import json
import os
import shutil
import statistics
import subprocess
import sys
import time

BASE = "/tmp/wtp-demo"
RESULTS = {}


def sh(args, cwd=None, env=None, timeout=60):
    full_env = dict(os.environ)
    if env:
        full_env.update(env)
    p = subprocess.run(args, cwd=cwd, env=full_env, capture_output=True,
                       text=True, timeout=timeout)
    return p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--keep", action="store_true")
    args = ap.parse_args()

    import worktreeport as wp
    RESULTS["worktreeport_version"] = wp.__version__
    RESULTS["python"] = sys.version.split()[0]
    RESULTS["platform"] = sys.platform

    # --- scratch repo: main checkout + two linked worktrees ---
    shutil.rmtree(BASE, ignore_errors=True)
    os.makedirs(BASE)
    assert sh(["git", "init", "-b", "main", "app"], cwd=BASE).returncode == 0
    assert sh(["git", "config", "user.email", "test@example.com"],
              cwd=f"{BASE}/app").returncode == 0
    assert sh(["git", "config", "user.name", "Test"],
              cwd=f"{BASE}/app").returncode == 0
    open(f"{BASE}/app/README.md", "w").write("# demo\n")
    assert sh(["git", "add", "."], cwd=f"{BASE}/app").returncode == 0
    assert sh(["git", "commit", "-m", "init"], cwd=f"{BASE}/app").returncode == 0
    assert sh(["git", "worktree", "add", "../app-fix-login", "-b", "fix-login"],
              cwd=f"{BASE}/app").returncode == 0
    assert sh(["git", "worktree", "add", "../app-billing-v2", "-b", "billing-v2"],
              cwd=f"{BASE}/app").returncode == 0
    paths = {
        "main": f"{BASE}/app",
        "fix-login": f"{BASE}/app-fix-login",
        "billing-v2": f"{BASE}/app-billing-v2",
    }
    RESULTS["worktrees"] = paths

    # --- 1. ports, and stability across processes and PYTHONHASHSEED ---
    ports = {}
    for name, path in paths.items():
        seen = set()
        for seed in ("0", "1", "42"):
            p = sh([sys.executable, "-m", "worktreeport"], cwd=path,
                   env={"PYTHONHASHSEED": seed})
            assert p.returncode == 0, p.stderr
            seen.add(int(p.stdout.strip()))
        # in-process, cache cleared between calls
        for _ in range(3):
            wp.clear_cache()
            seen.add(wp.get_worktree_port(8000, path=path))
        assert len(seen) == 1, (name, seen)
        ports[name] = seen.pop()
    RESULTS["ports"] = ports
    assert ports["main"] == 8000, ports
    assert len(set(ports.values())) == 3, ports
    RESULTS["main_is_base_port"] = ports["main"] == 8000
    RESULTS["stable_across_processes_and_hashseeds"] = True

    # --- 2. named ports are distinct within a worktree ---
    named = wp.get_worktree_ports(["api", "db"], 8000,
                                  path=paths["fix-login"])
    RESULTS["named_ports_fix_login"] = named
    assert len(set(named.values())) == 2
    assert named["api"] != ports["fix-login"] and named["db"] != ports["fix-login"]
    RESULTS["named_ports_distinct"] = True

    # --- 3. collision probabilities vs the README table (span 1000 -> 999 slots) ---
    table = {2: 0.001, 5: 0.010, 10: 0.044, 20: 0.174, 30: 0.356, 50: 0.713}
    probs = {}
    for n, readme in table.items():
        got = wp.collision_probability(n, 999)
        probs[n] = {"computed": round(got, 4), "readme": readme,
                    "matches_readme": abs(got - readme) < 0.0005}
    RESULTS["collision_probabilities_span1000"] = probs
    assert all(v["matches_readme"] for v in probs.values()), probs

    # --- 4. no unsafe port in 20,000 synthetic paths; distribution sanity ---
    bad = set(wp.UNSAFE_PORTS)
    counts = {}
    n_paths = 20000
    os.makedirs("/tmp/wtp-dist", exist_ok=True)
    for i in range(n_paths):
        os.makedirs(f"/tmp/wtp-dist/wt-{i:05d}", exist_ok=True)
    for i in range(n_paths):
        p = wp.get_worktree_port(8000, path=f"/tmp/wtp-dist/wt-{i:05d}",
                                 use_git=False, cache=False)
        counts[p] = counts.get(p, 0) + 1
    RESULTS["distribution_sample"] = {
        "paths": n_paths,
        "distinct_ports": len(counts),
        "min_per_port": min(counts.values()),
        "max_per_port": max(counts.values()),
        "mean_per_port": round(n_paths / len(counts), 2),
    }
    RESULTS["unsafe_ports_returned"] = sorted(set(counts) & bad)
    assert not (set(counts) & bad)
    RESULTS["unsafe_ports_count"] = len(bad)
    assert len(bad) == 83, len(bad)
    # README: "a 50% chance needs 38 worktrees at the default span", and
    # "2 to 6 worktrees: roughly a 0.1% to 1.5% chance".
    RESULTS["collision_probability_38_worktrees"] = round(
        wp.collision_probability(38, 999), 4)
    RESULTS["collision_probability_6_worktrees"] = round(
        wp.collision_probability(6, 999), 4)
    assert abs(wp.collision_probability(38, 999) - 0.5) < 0.01
    assert abs(wp.collision_probability(6, 999) - 0.015) < 0.001

    # --- 5. timings on this machine (medians) ---
    wp.clear_cache()
    wp.get_worktree_port(8000, path=paths["fix-login"])  # warm
    t0 = time.perf_counter()
    for _ in range(2000):
        wp.get_worktree_port(8000, path=paths["fix-login"])
    RESULTS["timing_cached_us_median"] = round(
        (time.perf_counter() - t0) / 2000 * 1e6, 1)
    first = []
    for _ in range(11):
        p = sh([sys.executable, "-c",
                "import time, sys; import worktreeport as w; "
                "t=time.perf_counter(); "
                "w.get_worktree_port(8000, path=sys.argv[1]); "
                "print((time.perf_counter()-t)*1000)",
                paths["fix-login"]])
        first.append(float(p.stdout.strip()))
    RESULTS["timing_first_call_ms_median"] = round(statistics.median(first), 2)
    RESULTS["timing_first_call_note"] = ("first call after import, fresh "
                                         "process each time")
    imports = []
    for _ in range(11):
        p = sh([sys.executable, "-c",
                "import time; t=time.perf_counter(); "
                "import worktreeport; print((time.perf_counter()-t)*1000)"])
        imports.append(float(p.stdout.strip()))
    RESULTS["timing_import_ms_median"] = round(statistics.median(imports), 1)
    # How much of the first call is the git subprocess alone?
    revparse = []
    for _ in range(11):
        t0 = time.perf_counter()
        sh(["git", "rev-parse", "--git-dir", "--git-common-dir"],
           cwd=paths["fix-login"])
        revparse.append((time.perf_counter() - t0) * 1000)
    RESULTS["timing_git_revparse_ms_median"] = round(
        statistics.median(revparse), 1)

    # --- 6. run -- substitution ---
    p = sh([sys.executable, "-m", "worktreeport", "run", "--", "sh", "-c",
            "echo PORT=$PORT"], cwd=paths["fix-login"])
    RESULTS["run_substitution"] = p.stdout.strip()
    assert p.stdout.strip() == f"PORT={ports['fix-login']}", p.stdout

    # --- 7. status sees a real server, stop removes it ---
    port = ports["fix-login"]
    server = subprocess.Popen(
        [sys.executable, "-m", "http.server", str(port)],
        cwd=paths["fix-login"], stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL)
    try:
        time.sleep(1.0)
        p = sh([sys.executable, "-m", "worktreeport", "status"],
               cwd=paths["fix-login"])
        RESULTS["status_with_server"] = p.stdout.strip()
        assert str(port) in p.stdout and "running" in p.stdout, p.stdout
        assert str(server.pid) in p.stdout, p.stdout
        p = sh([sys.executable, "-m", "worktreeport", "stop", "--dry-run"],
               cwd=paths["fix-login"])
        RESULTS["stop_dry_run"] = p.stdout.strip()
        assert "would_stop" in p.stdout, p.stdout
        assert server.poll() is None  # dry run must not kill anything
        p = sh([sys.executable, "-m", "worktreeport", "stop", "--yes"],
               cwd=paths["fix-login"])
        RESULTS["stop_real"] = p.stdout.strip()
        time.sleep(1.0)
        RESULTS["server_exited_after_stop"] = server.poll() is not None
        assert server.poll() is not None, "server still running after stop"
        RESULTS["port_free_after_stop"] = wp.is_port_free(port)
        assert wp.is_port_free(port)
    finally:
        if server.poll() is None:
            server.terminate()
            server.wait(timeout=5)

    # --- 8. list --fail-on-collision exits 0 (no collision in this repo) ---
    p = sh([sys.executable, "-m", "worktreeport", "list", "--fail-on-collision"],
           cwd=paths["fix-login"])
    RESULTS["list_fail_on_collision_exit"] = p.returncode
    RESULTS["list_output"] = p.stdout.strip()
    assert p.returncode == 0, p.stdout + p.stderr

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "worktreeport-measurements.json")
    with open(out, "w") as f:
        json.dump(RESULTS, f, indent=2)
    print(json.dumps(RESULTS, indent=2))
    print("wrote", out)
    if not args.keep:
        shutil.rmtree(BASE, ignore_errors=True)


if __name__ == "__main__":
    main()

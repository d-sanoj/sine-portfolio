---
title: "Every worktree gets its own port — the same one, every time"
slug: every-worktree-gets-its-own-port
date: 2026-12-05
description: "I kept losing track of which dev server belonged to which git worktree, so I built a tiny package that hashes the worktree's path into a stable port — then measured whether the hash actually holds up."
tags: [git, Python, dev tools, worktree, PyPI]
cover: img/cover.png
coverAlt: "Title card reading 'Every worktree gets its own port — the same one, every time.' Below it, three worktrees and their ports: app on main, 8000; app-fix-login, 8728; app-billing-v2, 8433. Same worktree, same port, every run."
---

![Title card reading "Every worktree gets its own port — the same one, every time." Below it, three worktrees and their ports: app on main, 8000; app-fix-login, 8728; app-billing-v2, 8433. Same worktree, same port, every run.](img/cover.png)

I work in `git worktree` a lot. One checkout per branch, each with its own dev server, so I can keep a fix and a feature running side by side without stashing. The workflow is good. The ports are not.

Every server wants port 8000. The first one gets it. The second one dies with `Address already in use`, and then I do what everyone does: I pick a port by hand. 8001 for the fix, 8080 for the feature, 3005 because I saw it in a tutorial once. A week later I have four terminal tabs, four ports, and no idea which tab is which branch.

The other standard answer is no better: pick a random free port at startup. That works exactly once. The next run picks a different one, and everything that remembered the old port breaks — the bookmark, the OAuth redirect URI, the CORS allow-list, the proxy config. A random port solves the collision and keeps the confusion.

So I built [worktreeport](https://github.com/d-sanoj/worktreeport), a small Python package that hashes the worktree into a port. The same worktree gets the same port every time, on every run, in every process — and different worktrees almost always get different ports. Version 0.1.0 went up on [PyPI](https://pypi.org/project/worktreeport/) on December 3, 2026. It is MIT-licensed, has zero runtime dependencies, and supports Python 3.9 and up. This post is the build story: how the mapping works, what I measured to check it, and where it honestly falls short.

## The idea in one paragraph

A port is a number from a range, and a worktree is a path. If the number is a deterministic function of the path — same input, same output, forever, in any process — then there is nothing to remember, nothing to store, and nothing that can go stale. No config file, no daemon, no registry. You ask "what port is this worktree?" and the answer is computed on the spot, from the directory you are standing in.

The obvious objection is the real one: a hash can map two worktrees to the same port. That is not a bug I missed; it is the trade-off the whole design is built around, and I do the math on it below instead of waving at it. First, the mechanism.

## How the mapping works

`get_worktree_port(8000)` does four things, in order:

**1. Find the worktree root, with one `git rev-parse` call.** The call asks for `--git-dir` versus `--git-common-dir`, which is what separates the main checkout from a linked worktree, plus `--show-superproject-working-tree` for submodules and `--is-bare-repository` for bare repos. The result is cached per path for the life of the process. If `git` is not on `PATH`, or exits with an error — "dubious ownership" is the one you will actually hit — the `.git` files are parsed directly instead. Paths are normalized first: symlinks resolved, `/` separators, case-folded on Windows and case-insensitive filesystems, NFC on macOS. Two spellings of the same directory must hash the same way, or the whole promise breaks.

**2. The main checkout gets the base port.** With the default `main="base"`, the main checkout always gets the first usable port of the range — 8000 itself, unless 8000 is browser-blocked. Linked worktrees, submodules, bare repositories and plain directories are hashed into the *remaining* ports, so none of them can ever collide with the main checkout. This is the rule that makes the tool safe to adopt: the port you already use keeps working, and nothing new can take it. (Several clones of one repo are each a "main" checkout, so they would all get the base port; `main="hash"` hashes clones by path like linked worktrees.)

**3. Hash the normalized path.** The hash is `sha256("worktreeport/1" NUL salt NUL "path" NUL <normalized path>)`, the first 8 bytes taken as an integer, modulo the number of usable ports. The `"worktreeport/1"` prefix is a domain separator, and the `1` is a scheme version: changing what port a given worktree receives would require a major version, and the tests pin golden values. It is never Python's `hash()`, so the answer does not depend on `PYTHONHASHSEED`, the interpreter, or the OS. The unusable ports — the 83 ports on the WHATWG Fetch "bad ports" list, including 6000, which Chrome and Firefox refuse to connect to — are removed from the range *before* the modulo, so the choice stays uniform and needs no retry loop.

**4. Named ports are separate hashes of the same worktree.** A worktree often runs more than one service, so `get_worktree_port(8000, name="api")` returns another deterministic port, never equal to the worktree's default. `get_worktree_ports(["api", "db"], 8000)` guarantees all of them distinct from each other and from the default — if two names hash to the same port, the alphabetically later one is deterministically re-hashed. The guarantee is within one worktree, for the set of names you passed; across worktrees the birthday math runs on worktrees times one plus the number of names — the default port counts too.

![Diagram of the mapping: the path /tmp/wtp-demo/app-fix-login goes into SHA-256 with the domain prefix worktreeport/1, the first 8 bytes become an integer, modulo 999 usable slots gives 8728. The main checkout skips the hash and takes 8000 directly. The 83 browser-blocked ports are removed from the range before the modulo, so no port can land on one.](img/hash-diagram.png)

:::describe
How a worktree becomes a port. The normalized path goes into SHA-256 together with the domain prefix "worktreeport/1", an optional salt, and the key "path". The first 8 bytes of the digest become an integer, taken modulo the number of usable slots in the range — 999 for the default span of 1000, because the 83 browser-blocked ports are removed first. The main checkout skips the hash entirely and takes the first usable port of the range, 8000. Named ports hash the same path with the name mixed in.
:::

That is the whole core: one subprocess call, one hash, one modulo. The rest of the package — the `status` view, the `run` wrapper, the `stop` command — is built on top of that function and does not change the answer.

## What I measured

A hash function is a claim about the future: that the same input gives the same output everywhere, and that different inputs spread out evenly. I installed 0.1.0 from PyPI into a clean virtualenv and tested both claims on this machine, against a scratch repo with a main checkout and two linked worktrees. The script and its full output are attached as downloads — [measure-worktreeport.py](measure-worktreeport.py) and [worktreeport-measurements.json](worktreeport-measurements.json) — so the numbers below are reproducible, not asserted.

The three worktrees came out as 8000, 8728, and 8433:

```console
$ cd /tmp/wtp-demo/app && worktreeport
8000
$ cd ../app-fix-login && worktreeport
8728
$ cd ../app-billing-v2 && worktreeport
8433
```

Stability first. I ran the CLI in each worktree across separate processes with `PYTHONHASHSEED` set to 0, 1, and 42, and called the library function in-process with the cache cleared between calls. All three worktrees returned the same port every time — the hash does not depend on the process or the hash seed, exactly as the design requires. The main checkout got 8000, as the rule promises. Named ports for the fix-login worktree came out as `api` 8882 and `db` 8293 — distinct from each other and from the worktree's own 8728.

![Terminal animation: worktreeport printed in three worktrees returns 8728, 8433, and 8000, and running it again with PYTHONHASHSEED=42 returns 8728 again. Same worktree, same port, every run and every process.](img/ports-stable.gif){poster=img/ports-stable-poster.png}

*Same worktree, same port. The CLI returns 8728 for app-fix-login, 8433 for app-billing-v2, and 8000 for the main checkout — and running it again with PYTHONHASHSEED=42 returns 8728 again. The port depends on the path, not on the process.*

Then the spread. I hashed 20,000 synthetic worktree paths into the default range and counted how the ports landed. All 999 usable slots were hit: the least-used port got 8 paths, the most-used got 41, against a mean of 20.02 — what a uniform hash looks like at this sample size. And zero of the 20,000 landed on a browser-blocked port, which is the point of removing them before the modulo rather than retrying after it.

The collision probabilities in the README's table also reproduce exactly. The package ships `collision_probability(n, slots)`, which computes the birthday formula exactly, and its output matches the table to the printed precision: 0.1% for 2 worktrees, 1.0% for 5, 4.4% for 10, 17.4% for 20, 35.6% for 30, 71.3% for 50, all at the default span of 1000. The two claims the README makes in prose check out as well: 38 worktrees gives a 51% chance of at least one collision, and 2 to 6 worktrees gives 0.1% to 1.5%.

Timings, measured on this machine — a small shared Linux VM running CPython 3.12.3, not the machine the README's numbers come from. A cached `get_worktree_port` call takes about 14 microseconds; the first call for a path, in a fresh process after import, takes about 31 milliseconds, of which about 23 milliseconds is the `git rev-parse` subprocess alone. Importing the package takes about 30 milliseconds. The README reports 9 microseconds cached, 2.7 milliseconds for the first call, and a 16 millisecond import, measured on CPython 3.13 on an 8-core Linux machine. The absolute numbers differ — this VM is slower at spawning processes — but the shape is the same on both: the cached call is about 2,218 times cheaper than the first, because the first one pays for a process spawn and the cached one pays for a hash.

Finally the two features that touch the real world: `status` and `stop`. I started a real HTTP server on the fix-login worktree's port, 8728, from inside that worktree:

```console
$ worktreeport status
WORKTREE                        BRANCH      PORT  STATE    PID/PROCESS
  /tmp/wtp-demo/app             main        8000  idle     -
  /tmp/wtp-demo/app-billing-v2  billing-v2  8433  idle     -
* /tmp/wtp-demo/app-fix-login   fix-login   8728  running  10179 python
```

It found the server, its PID, and that it was Python — by reading `/proc/net/tcp*` and `/proc/<pid>/fd` on Linux (macOS and BSD use `lsof`; Windows uses `netstat` and `tasklist`). Then the dry run, and the real thing:

```console
$ worktreeport stop --dry-run
PORT  PID    PROCESS  OUTCOME     WORKTREE / NOTE
8728  10179  python   would_stop  /tmp/wtp-demo/app-fix-login
$ worktreeport stop --yes
PORT  PID    PROCESS  OUTCOME     WORKTREE / NOTE
8728  10179  python   terminated  /tmp/wtp-demo/app-fix-login
```

The dry run reported `would_stop` without signalling anything; the real `stop` terminated PID 10179 and left the port free. The dry run is the point: `stop` kills processes, and the first thing it should do is show you what it would kill.

![Terminal animation: a server is started on port 8728, worktreeport status shows it running with PID 10179, stop --dry-run reports would_stop without killing anything, stop --yes terminates it, and a final status shows the worktree idle. The server is gone and the port is free.](img/status-stop.gif){poster=img/status-stop-poster.png}

*The stop flow, live. A server on 8728 shows up in `status` as running with its PID; `--dry-run` reports `would_stop` without signalling anything; the real `stop` terminates it, and the port is free afterwards.*

## The collision math, honestly

A hash into 999 slots is the birthday problem, and the README prints the table instead of hiding it. Here it is again, for the default span of 1000 — which is 999 usable slots, because one port in the range is browser-blocked:

![Bar chart of collision probability against the number of linked worktrees at the default span of 1000: 2 worktrees 0.1%, 5 worktrees 1.0%, 10 worktrees 4.4%, 20 worktrees 17.4%, 30 worktrees 35.6%, 50 worktrees 71.3%. The chance stays small while the worktree count stays small, then climbs steeply.](img/collision-chart.png)

:::describe
Collision probability by worktree count at the default span of 1000 (999 usable slots), from the package's own collision_probability function. 2 worktrees: 0.1%. 5 worktrees: 1.0%. 10 worktrees: 4.4%. 20 worktrees: 17.4%. 30 worktrees: 35.6%. 50 worktrees: 71.3%. Most people have 2 to 6 worktrees alive at once, which is a 0.1% to 1.5% chance; a 50% chance needs 38 worktrees.
:::

Most people have 2 to 6 worktrees alive at once, which is a 0.1% to 1.5% chance of any collision. That is the range the tool is designed for, and it is small enough to live with — but it is not zero, and the failure mode is the confusing one: two servers, one port, and the second one dying with `Address already in use`, which is the exact error this package exists to prevent. The honest statement is that the package makes that error rare, not impossible. Nothing is stored anywhere, so there is no registry that can go stale — and no coordination that can guarantee anything.

When it happens, there are four remedies, in order of cost. First, look: `worktreeport list` marks a collision with `!`, and `list --fail-on-collision` exits 3, so it works as a one-line check in a dev script or CI. Second, re-roll with a different salt — `--salt v2`, or `WORKTREEPORT_SALT` — which re-hashes every non-main port; the salt has to be the same for every worktree of the project, so it belongs in one shared place, like the dev script. Third, widen the range with `--span 5000`, which drops the 10-worktree chance from 4.4% to 0.9%. Fourth, `find_free_port`, which probes forward if the hashed port is busy — opt-in, because the answer then depends on what else is running, and determinism is gone.

## Why stop is deliberately conservative

`stop` is the feature I was most careful about, because it kills processes, and a tool that kills the wrong process is worse than no tool at all. It only stops a process when all three of these hold: it listens on this worktree's port (the port is computed, never guessed), it belongs to you (same user), and its working directory — or that of one of its parent processes — is inside this worktree. Anything else on that port, another user's process, a Docker proxy, a server started from a different directory, is reported as `skipped_foreign` and left running.

And there is a hard list of things it never touches, even with `--allow-foreign`: PID 1, the `worktreeport` process itself, and every one of its ancestors — your shell, your terminal. A process group that contains `worktreeport` or one of its ancestors is never expanded. Reload-style servers get special handling, because the process holding the socket is usually a child of a supervisor (`nodemon`, `flask --debug`, `uvicorn --reload`, `npm run dev`) that would respawn it: the listener's descendants and the other members of its process group that pass the same checks are stopped too, supervisors first, and shown with role `related`. The sequence is graceful first — `SIGTERM`, wait up to the timeout (default 5 seconds) — then `SIGKILL` with `--force`. Without force, a process that ignores the request is reported as `survived` and the exit code is 1.

![Diagram of the three gates a process must pass before stop touches it: it listens on this worktree's computed port, it belongs to you, and its working directory or a parent's is inside this worktree. Below, the never-touch list: PID 1, the worktreeport process itself, and every one of its ancestors.](img/stop-safety.png)

:::describe
The three gates for `worktreeport stop`. A process is stopped only when all three hold: it listens on this worktree's port, computed from the path, never guessed; it belongs to the same user; and its working directory, or that of one of its parent processes, is inside this worktree. Anything else is reported as skipped_foreign and left running. PID 1, the worktreeport process itself, and every one of its ancestors are never touched, even with --allow-foreign.
:::

On Windows the same rules apply with different machinery — `taskkill` instead of signals, no process groups, so a supervisor that merely launched the server cannot be stopped.

## What already existed

I did not invent this idea. Several command-line tools already assign ports to worktrees by hashing, they did it first, and some do more — reverse proxies, subdomains. The worktreeport README lists six of them, and I checked the PyPI half of its claim: on December 5, 2026, none of `wtport`, `wtdev`, `portree`, or `worktree-portless` exists on PyPI — their project pages return 404 — and the PyPI name `comport` belongs to an unrelated stub, version 0.0.1 from October 2023. All five GitHub repositories the README links to do exist. `branch-localhost` is an npm package, not a PyPI one, and hashes the branch name into a port with `my-feature.localhost:4123` URLs.

| Tool | What it does | Shape |
| --- | --- | --- |
| [wtport](https://github.com/igtm/worktree-port) | Hashes the worktree name into a port, fails if two collide | CLI |
| [comport](https://github.com/windymelt/comport) | Hashes the worktree path into a port range | CLI |
| [wtdev](https://github.com/Dave-56/wtdev) | Main checkout on port 3000, other worktrees hashed from their path | CLI |
| [portree](https://github.com/fairy-pitta/portree) | Hashes branch and service into ports, plus a reverse proxy | CLI |
| [branch-localhost](https://npm.io/package/branch-localhost) | Hashes the branch name into a port, gives `my-feature.localhost:4123` URLs | npm package |
| [worktree-portless](https://github.com/chiefkes/worktree-portless) | Hashes repo and worktree name into ports, with subdomains | CLI |
| **worktreeport** | Same hashing idea as an importable, zero-dependency Python library with named ports, a status view, and `run` | PyPI package |

The difference is the shape, not the idea. If your project is not Python, or you want subdomains or a reverse proxy, use one of them. `worktreeport` is for Python tools, dev scripts, test fixtures, and frameworks that want `get_worktree_port()` as a function call, with the edge cases — linked worktrees, bare repos, submodules, no git, symlinks, browser-blocked ports — handled and tested. The neighbours that solve a different problem are `portpicker` and `free-port`: they pick a random free port, different on every run, which is what `find_free_port` does as an opt-in fallback.

## The limits, stated plainly

The trade-off is the whole design, so here is what it cannot do. Hash-based means collisions are possible; there is no shared registry, by design. Moving or renaming a worktree changes its port, because the port belongs to the path — use `key="branch"` if you would rather the port follow the branch, and accept that switching branches changes it instead. Separate clones of one repo are each a "main" checkout and share the base port unless you pass `main="hash"`. Named ports are unique within a worktree, not across worktrees. `find_free_port` and `status` are point-in-time snapshots and inherently racy. And it does not start servers, proxy traffic, or edit your config files.

The test suite is where the edge cases get their due: Linux for Python 3.9 through 3.13, macOS and Windows for 3.9 and 3.13, with real servers in real linked worktrees, and a 200,000-path distribution test that passes a chi-square check. The failure modes of this tool are all in the corners — a submodule inside a worktree, a detached HEAD, a `.git` file instead of a directory — and corners are what tests are for.

## Using it

Install it, then stop thinking about ports:

```console
$ pip install worktreeport
```

In Python, one call where the port used to be a literal:

```python
from worktreeport import get_worktree_port

port = get_worktree_port(8000)  # 8000..8999, stable for this worktree
uvicorn.run("app:app", port=port)
```

On the command line, `worktreeport` prints the port, `worktreeport env` prints `PORT=...` lines (`--export` for `eval`, `--dotenv` for a `.env` file or docker compose), `worktreeport run -- uvicorn app:app --port {port}` runs a command with the port substituted, and `status` and `stop` do what the last two sections showed. Two gotchas worth knowing: `PORT=$(worktreeport) cmd "$PORT"` does not work, because `$PORT` in the arguments is expanded before the assignment applies — use `cmd --port "$(worktreeport)"` or `worktreeport run` instead. And Vite ignores the `PORT` variable, so pass the flag: `worktreeport run -- vite --port {port} --strictPort`.

The repository is [d-sanoj/worktreeport](https://github.com/d-sanoj/worktreeport), the package is [worktreeport 0.1.0 on PyPI](https://pypi.org/project/worktreeport/), and the measurements behind this post are attached: [measure-worktreeport.py](measure-worktreeport.py), [worktreeport-measurements.json](worktreeport-measurements.json).

## Sources

- The package itself: [d-sanoj/worktreeport](https://github.com/d-sanoj/worktreeport) — README, [CHANGELOG.md](https://github.com/d-sanoj/worktreeport/blob/main/CHANGELOG.md) (0.1.0, December 3, 2026), and the [test workflow](https://github.com/d-sanoj/worktreeport/blob/main/.github/workflows/test.yml) (Linux Python 3.9–3.13, macOS and Windows 3.9 and 3.13).
- [worktreeport 0.1.0 on PyPI](https://pypi.org/project/worktreeport/) — uploaded December 3, 2026, 17:37 UTC; wheel 49,089 bytes; requires Python >= 3.9; no runtime dependencies; MIT.
- The measurements behind this post are attached as downloads: [measure-worktreeport.py](measure-worktreeport.py), [worktreeport-measurements.json](worktreeport-measurements.json). Run on December 5, 2026, in a clean virtualenv with worktreeport 0.1.0 from PyPI, CPython 3.12.3 on Linux.
- The WHATWG Fetch "bad ports" list, which the package skips: [fetch.spec.whatwg.org/#port-blocking](https://fetch.spec.whatwg.org/#port-blocking).
- The collision math is the birthday problem: [en.wikipedia.org/wiki/Birthday_problem](https://en.wikipedia.org/wiki/Birthday_problem).
- The earlier tools, from the worktreeport README's comparison: [wtport](https://github.com/igtm/worktree-port), [comport](https://github.com/windymelt/comport), [wtdev](https://github.com/Dave-56/wtdev), [portree](https://github.com/fairy-pitta/portree), [branch-localhost](https://npm.io/package/branch-localhost), [worktree-portless](https://github.com/chiefkes/worktree-portless). PyPI absence checked December 5, 2026 (`wtport`, `wtdev`, `portree`, `worktree-portless` return 404; `comport` is an unrelated 0.0.1 stub from October 2023).

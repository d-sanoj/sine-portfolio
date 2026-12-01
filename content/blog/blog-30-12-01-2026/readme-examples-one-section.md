---
title: "Your README's examples work — until a reader copies just one section"
slug: readme-examples-one-section
date: 2026-12-01
description: "I ran all 132 runnable examples in seven popular Python READMEs: 120 pass when typed top to bottom, 101 when copied from a single section — and 12 fail either way."
tags: [README, doctest, documentation, measurement, Python]
cover: img/cover.png
coverAlt: "Title card reading 'Your README's examples work — until a reader copies just one section.' Below it: 132 examples in seven READMEs — 120 pass when typed top to bottom, 101 when copied from one section, 12 fail either way."
---

![Title card reading "Your README's examples work — until a reader copies just one section." Below it: 132 examples in seven READMEs — 120 pass when typed top to bottom, 101 when copied from one section, 12 fail either way.](img/cover.png)

A few days ago, Szabolcs Keri ran every example in xmltodict's README and found 11 of 25 worked as copied. The first person to notice a broken README example is usually a new user who copies it, gets an error, and wonders what they did wrong — so I wanted to know whether xmltodict was the exception or the rule. I built a small checker and ran it across seven popular Python libraries: 132 runnable examples in total. Typed top to bottom in one session, 120 of them work. Copied from a single section into a fresh interpreter — the way most people actually use a README — 101 work. Twelve fail either way, and the gap between the two numbers is the interesting part: 19 examples only work if you have already typed everything above them.

## The checker runs every example twice

The checker is a single Python file, standard library only, built on `doctest` — the module Python ships for exactly this job, running `>>>` examples and comparing the output. It pulls every fenced `python` block containing `>>>` lines out of a Markdown file (for `.rst` files, every indented doctest run) and runs each block twice:

- **In order:** one shared namespace, top to bottom, the way a reader typing from the start would. A block can use anything an earlier block defined.
- **Standalone:** a fresh namespace per block, the way a reader who jumps straight to one section would. A block gets only what it defines itself.

Plain `python` blocks with no `>>>` are listed, not run — most of them are fragments, a class definition or half a function, and executing fragments proves nothing. Shell blocks are never run: they have side effects by design. Before a block runs it is scanned for network calls, destructive filesystem calls, subprocesses, and interactive input; a block that trips the scan is skipped with the reason, not run. Everything runs in a throwaway directory, in a child process, with a 20-second timeout per block.

Three things count as a pass with a note rather than a failure, and the checker says so in its output. A whitespace-only mismatch passes: `unparse(pretty=True)` emits tabs, and two blocks in xmltodict's README show spaces — the content is identical, and a reader comparing by eye would not notice. An example that prints output the README does not show passes: the code ran, the README just did not print the result. And an example that raises exactly the exception the README shows — with the stack abbreviated as `<...>` — passes: the behaviour is right, only the notation is not literal doctest.

The corpus is seven libraries with `>>>` examples in the README, cloned on December 1, 2026, each pinned to the commit I measured. Every library was installed the way a reader installs it — `pip install` from PyPI where the package needs a build step, otherwise importable straight from the clone. Two more READMEs, httpx and requests, are in the run as a control: every example in both calls the network, so the checker refused to run them. That is a limit of the method, stated plainly below.

| Library | README | HEAD | Examples | In order | Standalone |
| --- | --- | --- | --- | --- | --- |
| xmltodict | README.md | 6e29fba, 2026-08-19 | 25 | 19 | 11 |
| humanize | README.md | 74f1c4a, 2026-11-30 | 62 | 61 | 50 |
| attrs | README.md | 5079a77, 2026-12-01 | 11 | 11 | 11 |
| dateutil | README.rst | 261e291, 2026-11-17 | 13 | 13 | 13 |
| more-itertools | README.rst | b891e1f, 2026-11-30 | 11 | 11 | 11 |
| rich | README.md | 3a109cc, 2026-11-07 | 6 | 5 | 5 |
| tqdm | README.rst | 9cf5a12, 2026-09-11 | 4 | 0 | 0 |
| **Total** | | | **132** | **120** | **101** |

![Grouped bars for the seven READMEs: for each library, the number of examples that pass in order and the number that pass standalone. xmltodict drops from 19 to 11, humanize from 61 to 50, rich stays at 5 of 6, tqdm stays at 0 of 4, and attrs, dateutil, and more-itertools stay perfect at 11, 13, and 11.](img/repo-bars.png)

:::describe
Grouped bar chart, one group per library. xmltodict: 19 pass in order, 11 standalone, out of 25. humanize: 61 in order, 50 standalone, out of 62. attrs: 11 and 11, out of 11. dateutil: 13 and 13, out of 13. more-itertools: 11 and 11, out of 11. rich: 5 and 5, out of 6. tqdm: 0 and 0, out of 4. The gap between the two bars is the examples that only work when read in order.
:::

Three of the seven are perfect: attrs, dateutil, and more-itertools pass every example under both measures. That matters, because it means a perfect score is achievable — the failures below are not an inevitable property of READMEs. What the three clean ones have in common is that every block imports what it needs: dateutil's single doctest block starts by importing everything it uses, and more-itertools' blocks each import the function they demonstrate.

First, the reproduction. Running xmltodict exactly as Keri describes it — each block as found, with no setup — my checker gives 11 of 25, the same number he got. Supplying the imports the docs assume (`import json, xmltodict; from xmltodict import parse, unparse`) gives 21 of 25, also the same number. His numbers reproduce exactly, which is the point of re-running someone else's measurement before extending it: the checker is measuring the same thing. The new number is the second measure, 19 of 25 in one session — and the eight examples between 11 and 19 are the story of this post.

## The 12 that fail either way

Six of the twelve are in xmltodict, and they are worth going through one by one, because each is a different way a README stops being true.

**Four are a name the README never defines at that point.** The first block uses `json.dumps(...)` without ever importing `json` — there is no `import json` anywhere in the file. Block 5 uses `unparse` without ever importing it. Blocks 2 and 3 use `xmltodict` before the file's only `import xmltodict`, which sits in block 6 of 9. A reader typing from the top hits five failing blocks before reaching the one line that would have cleared the missing-`xmltodict` error for three of them. The fix is one line at the top of the Usage section, and it is the cheapest fix in this whole post.

**Two are actually wrong — and the missing import hides it.** Blocks 2 and 3 show namespace comparisons returning `True`:

```python
>>> xmltodict.parse(xml, process_namespaces=True) == {
...     'http://defaultns.com/:root': {
...         'http://defaultns.com/:x': '1',
...         'http://a.com/:y': '2',
...         'http://b.com/:z': '3',
...     }
... }
True
```

Both return `False`. With namespace processing on, the root element also gets an `@xmlns` mapping of the declared namespaces — I ran both forms myself to confirm — so the dict `parse` returns has one more key than the one the README shows, in the full-URI form and in the collapsed-prefix form alike. Keri found the first one too, and sent a fix upstream. These are the only two examples in the whole corpus that are wrong about the value the code returns, even with everything set up correctly — and in the as-copied run you cannot see it, because the missing import fails first. In the as-copied run, block 3 fails on the missing `import xmltodict`, like block 2; supply the imports with `--setup` and it gets past that and fails on the wrong output — the comparison returns `False`.

**One example is stale.** Block 6 shows `unparse` producing `<text stroke="2" color="red">`. The code produces `<text color="red" stroke="2">` — the attributes come out in a different order than the README shows. The content is right and the order is wrong, which is the least harmful failure here, but it is still a README disagreeing with the code it documents.

**One example needs a file that is not there.** Block 4 streams a Discogs data file through `GzipFile`, and the README never shows `from gzip import GzipFile` — so the example fails on a missing import before it can fail on the file; with the setup imports supplied, the failure is the missing `GzipFile` import. But even with the import, `discogs_artists.xml.gz` is not in the repo. That one is fine as an example and should be labelled as such: it cannot run in isolation, and the README should say so instead of letting a reader discover it.

The other six failures are spread across the rest of the corpus. Humanize has one: the internationalisation section shows `activate("pt_BR", path="path/to/my/own/translation/")` returning a translation object, but that path is a placeholder and does not exist, so it raises `FileNotFoundError` where the README shows success. Rich has one: a later block calls `console.print(...)`, and `console = Console()` lives in a plain `python` block above it — the kind my checker lists but does not run. The example is fine in the README's own order and fails the moment the context is not executed. And tqdm has four, all the same shape: its `>>>` lines are fragments of API docstrings reproduced in the README — `t = tqdm(total=filesize)` inside the `update` docstring, `with tqdm.wrapattr(file_obj, ...)` inside another — with `filesize`, `stream`, and `file_obj` never defined anywhere. They are illustrations of an API, not runnable examples, and the checker cannot tell the difference. That is a limitation of the method, not of tqdm's docs — but it is also the reason the checker reports failures for a human to classify instead of failing a build on its own.

![Nine blocks in xmltodict's README, in order: blocks 1 to 5 fail on a missing import, block 6 contains the only import xmltodict line in the file, and blocks 7 to 9 pass in order because the import carries forward. The single import sits two-thirds of the way down the page.](img/import-map.png)

:::describe
Diagram of xmltodict's nine doctest blocks in file order. Blocks 1 to 5 are marked failing: block 1 uses json without importing it, blocks 2 to 5 use xmltodict or unparse without importing them. Block 6 contains the only "import xmltodict" line in the README. Blocks 7 to 9 are marked passing in order, because the import from block 6 carries forward in a shared session. The import sits two-thirds of the way down the page.
:::

## The 19 that only work in order

Nineteen examples pass when typed top to bottom and fail when copied from one section. Eight are xmltodict's blocks 7, 8, and 9, which ride on the single import in block 6. Eleven are humanize's, across three blocks that lean on names from earlier sections — `dt` and `delta` from the datetime block, and `humanize` itself, which those blocks never import. A reader who lands mid-page from a search result — which is how most people arrive at a README section — fails on every one of them.

This is the gap the two measures exist to show. "Works in order" is what the author tested, if they tested it at all: they wrote the README top to bottom, in one session, and everything they needed was already defined. "Works standalone" is what the reader does. The difference between 120 and 101 is the number of examples that assume a reader who read the whole page first. Nobody reads the whole page first.

The fix is boring, which is why it does not happen: every block imports what it uses, even if the import already appeared above. Dateutil does this — one block, all imports up front — and scores 13 of 13 under both measures. Humanize mostly does it too: nine of its twelve blocks import `humanize` themselves, and it scores 61 of 62 in order. The three blocks that do not are exactly the three that fail standalone.

![Funnel: 132 runnable examples narrow to 120 that pass in order, then to 101 that pass standalone. The 12 in-order failures break down as 5 missing imports, 1 stale output, 1 placeholder path, 1 context in a plain block, and 4 docstring fragments in tqdm — and two of the 5 missing-import examples, the namespace comparisons, are also actually wrong underneath. The 19 order-only examples are 8 in xmltodict and 11 in humanize.](img/funnel.png)

:::describe
Funnel diagram. Top: 132 runnable examples across seven READMEs. Middle: 120 pass in order, 12 fail — 5 on a missing import, 1 stale output, 1 placeholder path, 1 context in a plain block, and 4 docstring fragments in tqdm. Two of the 5 missing-import examples, the two namespace comparisons in xmltodict, are also actually wrong underneath: with the imports supplied they return False, because parse adds an @xmlns mapping the README does not show. Bottom: 101 pass standalone — the other 19 pass only in order, 8 in xmltodict and 11 in humanize, because they use names defined in earlier blocks.
:::

## What the clean READMEs do differently

It is worth saying plainly what "good" looks like here, because three READMEs achieve it and the pattern is visible. Each block is self-contained: it imports the names it uses, defines the variables it needs, and shows output that matches what the code produces. Dateutil's README is a single `.. doctest::` block that imports everything first and then demonstrates — thirteen examples, thirteen passes, both measures. More-itertools' two blocks each import the function they show. Attrs' single block imports `attrs` and builds its examples from definitions inside the block.

None of that is onerous. It is one import line per block, and it is the difference between a README that works for the reader who jumps to the section they need and one that works only for the reader who started at the top. Humanize mostly does it too: nine of its twelve blocks import `humanize` themselves, and it scores 61 of 62 in order. The three that don't — blocks 5, 6, and 11 — are three of the four blocks that fail standalone; the fourth is the placeholder path.

There is a packaging footnote from the measurement itself, and it is worth one paragraph because it nearly corrupted the numbers. Humanize's translations ship as compiled `.mo` files, and the repository only tracks the `.po` sources — the `.mo` files are compiled at release time. My first run installed humanize from the cloned source, and five internationalisation examples failed with "No translation file found", which would have been a completely wrong finding. The published wheel on PyPI carries 36 `.mo` files, including the Russian and Turkish ones the README's examples activate, and with that install the section passes. So the README is right and the source install is broken in a way a reader doing `pip install humanize` never sees — but a contributor building from the checkout hits it on their first try. I measured the PyPI install, because that is what a reader gets.

![Two readers side by side on the same README. The first types the blocks top to bottom in one session: blocks 1 to 5 light up red on a missing import, block 6 lights up yellow — it is the import — and blocks 7 to 9 light up green, 19 of 25 passing in order. The second jumps straight to block 8 and pastes it into a fresh interpreter: that one block lights up red, the rest unrun. Same README, same code, different result.](img/two-readers.gif)

*Two readers, one README. The first types every block top to bottom in one session — blocks 1 to 5 fail on a missing import, block 6 is the import itself, and blocks 7 to 9 pass on its back: 19 of 25 in order. The second jumps to block 8 alone and pastes it into a fresh interpreter — the same block fails, because the import it needs is two sections up. The README did not change between them.*

## The skill: readme-run

I turned the checker from this experiment into a skill, [readme-run](https://github.com/d-sanoj/claude-skills/tree/skill/readme-run/readme-run), in the skills repo. It does the mechanical part deterministically and leaves the judgement to you:

```bash
python3 scripts/readme-run.py check README.md --pythonpath src
python3 scripts/readme-run.py check README.md --setup "import json, xmltodict" --json report.json
```

The check extracts the doctest blocks, runs each one in order and standalone, classifies every failure — missing import, not imported yet, needs earlier context, stale output, placeholder path, docstring fragment, network-skipped — and prints a table with the file, the line, and the reason. It exits 1 while anything fails and 0 when the run is clean. It never runs shell blocks, never touches the network, and never fixes anything itself: the fix step is yours, and the re-run is the proof. The full workflow, the test fixtures, and a before-and-after example are in the skill folder.

![Four-step workflow diagram: extract the doctest blocks from the README, run each one in order and standalone, classify every failure with its cause, fix and re-run until clean. Each step shows what it produces: blocks with line numbers, two pass counts, a failure table, a green report.](img/workflow.gif)

*The workflow, step by step: extract — every doctest block, with its line number; run — each block in order and standalone, in a throwaway directory with a timeout; classify — every failure gets a cause, not just a red line; fix and re-run — the report is the proof, and the re-run is what keeps it true.*

## The catch

Four limits, stated plainly. First, the corpus is seven READMEs, all Python, all libraries I picked because they had `>>>` examples — not a random sample, and not representative of READMEs in general. Your rate will differ; the way to know it is the way I did it here: run the checker on your README and count.

Second, this is precision on the examples found, not recall. The extractor finds fenced `python` blocks and indented doctest runs; it misses examples written as console sessions, examples split across prose, and examples in `docs/` that the README links to. A clean report means the examples it found pass, not that the docs are correct.

Third, the checker is strict in a way a human reviewer is not. It counts a block as failed when one example in it fails, and it treats a missing import as a failure even when the import appears three sections down. That strictness is the point — it is the reader's strictness, not the author's — but it means the report needs a human to classify, which is why the skill prints causes instead of just failing.

Fourth, the numbers are pinned to December 1, 2026: the commits in the table above, humanize 4.17.0 from PyPI, Python 3.12. READMEs change, and a fix upstream changes the score — xmltodict's namespace example already has a fix proposed. Re-run the checker instead of quoting this post.

The check itself is the takeaway, and it is cheap: one file, standard library only, no dependencies, no model calls, runnable in CI today. Documentation rots the same way code rots — silently, one changed signature at a time — and the fix is the same as for code. Make the computer check it.

## Sources

- Szabolcs Keri, "I ran every example in a popular library's README. 11 of 25 worked." — [dev.to](https://dev.to/szabolcskeri/i-ran-every-example-in-a-popular-librarys-readme-11-of-25-worked-4dkc) (November 28, 2026; the xmltodict numbers reproduced here, and the upstream fix for the namespace example, xmltodict#442).
- Fundesk, "AI-Native Documentation: Keep READMEs Alive with Checks and Agents" — [fundesk.io](https://www.fundesk.io/ai-native-documentation-2026) (October 2026; "dead docs" and the README-example checker).
- NetSnippets, "Docs That Don't Run Are Just Vibes: A CI Harness for README Snippets" — [netsnippets.com](https://www.netsnippets.com/docs-dont-run-ci-harness-readme-snippets-2026/) (November 2026; tagging runnable snippets, pinning dependencies, running in CI).
- The Bored Dev, "A Lying Readme Is Worse Than None" — [theboreddev.com](https://theboreddev.com/a-lying-readme-is-worse-than-none/) (October 2026; the three hours lost to a Quick Start describing a decommissioned architecture).
- Python documentation, `doctest` — [docs.python.org](https://docs.python.org/3/library/doctest.html) (the `DocTest` globs copy, `NORMALIZE_WHITESPACE`, and the expected-exception format).
- The experiment data behind this post — the checker and the full per-block results for all nine READMEs — is attached as downloads: [readme-run.py](readme-run.py), [readme-run-results.json](readme-run-results.json). The skill is [readme-run](https://github.com/d-sanoj/claude-skills/tree/skill/readme-run/readme-run).

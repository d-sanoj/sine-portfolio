---
title: "My README listed 11 skills. The repo had 13."
slug: readme-listed-11-repo-had-13
date: 2026-12-04
description: "Two skills were invisible from my repo's own front door for a week — I counted the folders, found the gap, and built the checker that closes it."
tags: [README, skills, Claude Code, Python, automation]
cover: img/cover.png
coverAlt: "Title card reading 'My README listed 11 skills. The repo had 13.' Below it: 2 of 13 skills invisible from the front door — link-guard invisible 7 days, dead-code-hunt invisible 5 days. The list said 'Thirteenth' right after 'Tenth' — and meant it."
---

![Title card reading "My README listed 11 skills. The repo had 13." Below it: 2 of 13 skills invisible from the front door — link-guard invisible 7 days, dead-code-hunt invisible 5 days. The list said "Thirteenth" right after "Tenth" — and meant it.](img/cover.png)

My skills repo has thirteen skill folders. Its README listed eleven of them. Two skills — link-guard and dead-code-hunt — were invisible from the repo's own front door: link-guard for seven days, dead-code-hunt for five. And the list itself insisted it was complete. The last entry read "Thirteenth skill in this repo", sitting right after "Tenth". The numbering was right for the repo and wrong for the list as written, which is how a stale list lies about its own completeness.

I found it by counting. On December 1, while publishing the [readme-run skill](https://sanoj.dev/blog/readme-examples-one-section/), I noticed the README's list ended at Flake hunter, the tenth skill, and then jumped to readme-run, the thirteenth — with link-guard and dead-code-hunt, the eleventh and twelfth, nowhere in between. I flagged it in that day's run log and left it alone. Three days later it was still there, so today I measured it properly, found out how it happened, and built the thing that stops it happening again: a skill called readme-sync, with a checker that owns the list and a `--check` mode for CI.

## When it happened

The repo lands one skill every two days — thirteen folders from November 7 to December 1, each one its own pull request. The list kept up for the first ten. Then it stopped, twice in a row.

![Timeline of five events: November 25, flake-hunt lands as PR 10, listed as Tenth, 10 of 10 listed. November 27, link-guard lands as PR 11, no list update, 10 of 11. November 29, dead-code-hunt lands as PR 12, no list update, 10 of 12. December 1, readme-run lands as PR 13, listed as Thirteenth, 11 of 13. December 4, readme-sync fixes the list with 2 added lines, 13 of 13.](img/timeline.png)

:::describe
Timeline of five events. November 25: flake-hunt lands as PR 10, listed as Tenth — 10 listed out of 10 on disk. November 27: link-guard lands as PR 11, no list update — 10 listed out of 11. November 29: dead-code-hunt lands as PR 12, no list update — 10 listed out of 12. December 1: readme-run lands as PR 13, listed as Thirteenth — 11 listed out of 13. December 4: readme-sync fixes the list with 2 added lines — 13 listed out of 13. Skills 1 to 10 each got a list-update commit; skills 11 and 12 did not.
:::

Link-guard landed on November 27 as PR #11. It audits the links in a repo's Markdown files — the skill behind the [link-rot post](https://sanoj.dev/blog/link-rot-is-self-inflicted/) from the same week. Dead-code-hunt landed on November 29 as PR #12, the skill behind the [dead-code-detectors post](https://sanoj.dev/blog/dead-code-detectors-cry-wolf/). Both are real, finished skills with their own READMEs, tests, and examples. Neither was ever added to the list.

The README's own history shows the pattern. Every one of the first ten skills has a list-update commit alongside it — "Docs: add X to the skills list", or a one-line README upload for scope-guard and flake-hunt. Link-guard's PR has none. Dead-code-hunt's PR has none. Two of the last three skill PRs skipped the step. And readme-run's PR, which did update the list, numbered itself "Thirteenth" — counting two skills it could not see.

That is 2 of 13 folders missing, 15% of the repo invisible from its front door. The cost is not abstract: the README is how a reader finds a skill. A visitor browsing the list on November 30 would have concluded the repo had ten skills and that neither link-guard nor dead-code-hunt existed — three days after link-guard merged, one day after dead-code-hunt did.

## Why a list goes stale and stays stale

The list update is a separate manual step from the skill itself. The skill PR adds a folder; the list update is a second commit, or a second edit in the same PR, that touches a different file. Nothing in the repo requires it, nothing fails without it, and the person merging the PR has no signal that it is missing — the PR looks complete, because the skill is complete. The list is the only thing that is incomplete, and the list is not in the PR's diff unless someone remembered to put it there.

Worse, the list asserts its own completeness. An index with eleven entries and no numbering invites a count; an index whose last entry says "Thirteenth" tells you not to bother. The ordinal is doing the job a count would do, and doing it wrong: it is right for the repo (readme-run really is the thirteenth skill) and wrong for the list (it is the eleventh entry in the list as written). A reader who trusts the ordinal — and why wouldn't they, it is printed right there — never counts the lines. That is the worst kind of drift: not a list that is visibly out of date, but a list that looks finished while it is missing two items.

This is the same shape as the other two README problems this repo has already met. Link-guard exists because links rot silently after the branch they point at is deleted. Readme-run exists because examples stop working silently when the code they demonstrate changes. In both cases the fix was the same: stop relying on someone remembering, and make the computer check it. The index is the third instance of the same failure, so it gets the same treatment.

## The skill: readme-sync

The skill is [readme-sync](https://github.com/d-sanoj/claude-skills/tree/skill/readme-sync/readme-sync), in the skills repo. Its checker is one Python file, standard library only:

```bash
python3 scripts/sync-readme.py --check                  # exit 1 when the list drifted
python3 scripts/sync-readme.py --check --json report.json
python3 scripts/sync-readme.py                          # rewrite the list in place
```

It owns three things — membership, order, and ordinals — and nothing else:

- **Membership.** Every folder containing a `SKILL.md` must have exactly one entry. A folder with no entry is missing; an entry with no folder is an orphan; an entry listed twice is a duplicate.
- **Order.** Entries must be in the order the folders landed, taken from git first-commit dates. Without git history it falls back to alphabetical and says so in the report.
- **Ordinals.** The trailing "Nth skill in this repo." phrase must match the entry's position, and is renumbered when it does not.

It deliberately never rewrites an existing entry's wording. The listed descriptions are hand-written paraphrases — "find the flaky test before it eats your morning" is not the first sentence of the flake-hunt README, and it is better than the first sentence would be. A checker that "fixed" those would be destroying information, so it does not touch them. Its job is that the skill is listed at all, in the right place, with the right number.

A generated entry is deliberately plain: its display name comes from the folder README's `# Title` line, and its description is the first sentence of the SKILL.md frontmatter description, lowercased to match the list style. The author can polish the wording afterwards; the checker will not touch it again.

![Flow diagram: 13 folders on disk and 11 lines in the list feed into a compare step, which reports missing entries, orphans, wrong order, and wrong ordinals. The report reads: missing link-guard and dead-code-hunt; orphans none; listed twice none; wrong order none; wrong ordinal readme-run, 11th in the list but says Thirteenth. The fix inserts 2 lines as Eleventh and Twelfth; readme-run stays Thirteenth; after the fix, 13 entries, 13 folders, and check exits 0.](img/checker-flow.png)

:::describe
Flow diagram with three stages: 13 folders on disk (every folder with a SKILL.md), 11 lines in the list (parsed from the ## Skills section), and a compare step (missing, orphans, order, ordinals). The compare report reads: missing from the list — link-guard, dead-code-hunt; listed but no folder — none; listed twice — none; wrong order — none, landing order matches; wrong ordinal — readme-run, 11th in the list, says Thirteenth. The fix inserts 2 lines as Eleventh and Twelfth; readme-run stays Thirteenth, no renumber needed once the gap is filled; after the fix, 13 entries, 13 folders, and --check exits 0.
:::

## The run

Here is the checker on the real repo, before the fix:

```text
$ python3 scripts/sync-readme.py --check
README list: 11 entries; folders on disk: 13
missing from the list: link-guard, dead-code-hunt
wrong ordinal: readme-run
```

The "wrong ordinal" line is the tell. Readme-run is the eleventh entry in the list as written, so "Thirteenth" is wrong for the list — right for the repo, wrong for the list. That contradiction is what a missing entry looks like from the inside, and it is the one thing in the report that points at the gap rather than just naming it.

The fix:

```text
$ python3 scripts/sync-readme.py
README list: 11 entries; folders on disk: 13
missing from the list: link-guard, dead-code-hunt
wrong ordinal: readme-run
fixed: added link-guard as Eleventh
fixed: added dead-code-hunt as Twelfth
```

The diff is two added lines and nothing else:

```diff
 - **Flake hunter** — [flake-hunt](flake-hunt): find the flaky test before it
   eats your morning — run the suite N times, name every test that changed its
   answer, isolate each suspect alone, and quarantine what it finds. Tenth skill
   in this repo.
+- **Link-guard** — [link-guard](link-guard): audit the links in a repo's
+  Markdown files before a reader finds the dead ones. Eleventh skill in this
+  repo.
+- **Dead-code-hunt** — [dead-code-hunt](dead-code-hunt): triage dead-code
+  detector output instead of trusting it. Twelfth skill in this repo.
 - **Readme runner** — [readme-run](readme-run): run every runnable example in
   a README, in order and standalone, and name the ones that fail for a reader
   who copies them. Thirteenth skill in this repo.
```

Readme-run's "Thirteenth" needed no change — once the two missing entries are in, it is thirteenth again. That is a small thing, but it is the check that the fix is right: if the inserted entries had gone in the wrong positions, the ordinal would have had to move, and the diff would have been bigger than two lines. After the fix:

```text
$ python3 scripts/sync-readme.py --check
README list: 13 entries; folders on disk: 13
in sync
```

![Side-by-side panels of the end of the list. Before, 11 entries: Flake hunter as Tenth, then a gap marked two entries missing here, then Readme runner as Thirteenth. After, 13 entries: Flake hunter as Tenth, Link-guard as Eleventh and Dead-code-hunt as Twelfth highlighted in green, then Readme runner as Thirteenth. The diff is 2 lines; nothing else in the README changed.](img/before-after.png)

:::describe
Two panels showing the end of the list. Before, 11 entries: Flake hunter as Tenth skill in this repo, then a gap marked "two entries missing here", then Readme runner as Thirteenth skill in this repo. After, 13 entries: Flake hunter as Tenth, Link-guard as Eleventh and Dead-code-hunt as Twelfth highlighted in green, then Readme runner as Thirteenth. The generated entries are the first sentence of each skill's own description, plain on purpose. The diff is 2 lines; nothing else in the README changed.
:::

![Animated diagram of the fix, line by line: the list starts with Flake hunter as Tenth, two red markers for the missing link-guard and dead-code-hunt entries, and Readme runner as Thirteenth. Then the link-guard line appears highlighted in green as Eleventh, then the dead-code-hunt line appears as Twelfth, and the footer changes to 13 entries, 13 folders, check exits 0.](img/list-gap.gif){poster=img/list-gap-poster.png}

*The fix, line by line. The list starts with Flake hunter as Tenth, two markers for the missing entries, and Readme runner as Thirteenth — 11 entries, 13 folders. The link-guard line appears as Eleventh, then the dead-code-hunt line as Twelfth, and the list is whole again: 13 entries, 13 folders, and the check exits 0. Nothing else in the list moves.*

The skill's test suite — 10 tests, all self-contained, fixtures built in temp dirs — covers the cases on small fake repos: an in-sync list that passes unchanged, one missing entry, two missing in the middle, an orphan entry with no folder, a duplicated entry, a wrong ordinal with the wording left alone, entries in the wrong order, a JSON report, git landing order beating alphabetical, and an empty list. All 10 pass. The git-order test caught a real bug during development: two folders committed in the same second share a timestamp, so the checker now breaks ties by the commit's position in the log before falling back to alphabetical.

## The catch

Four limits, stated plainly. First, the checker needs the repo to follow the convention it was built for: a `## Skills` section containing only entries, one per line, in the `- **Name** — [slug](slug): description. Ordinal skill in this repo.` shape, with one folder per item carrying a `SKILL.md`. If the section contains lines that are not entries, the checker refuses to rewrite it rather than guessing. `--section` and `--marker` point it at a differently-shaped list, but the shape still has to be regular.

Second, the ordering rule needs git. Without history it sorts alphabetically and flags the order as unverified — which is honest, but it means the check is weaker on a repo that was copied rather than cloned. The two skills that went missing here landed two days apart, so the dates separate them cleanly; two folders added in a single commit are indistinguishable by date, and the checker falls back to alphabetical for that pair without saying so — a known gap, and a reason to land one skill per commit.

Third, a generated description is plain by design. "Audit the links in a repo's Markdown files before a reader finds the dead ones" is a fine entry, but it is the skill's own first sentence, not a line anyone wrote for the list. The list's existing entries are better than that — they are paraphrases with the interesting detail pulled forward. The checker gets the skill onto the list; making the entry good is still a human's job, and the checker staying out of the wording is what makes that safe.

Fourth, the numbers are pinned to December 4, 2026: the skills repo at main `f76b8b8`, thirteen folders, the two missing entries, the two-line fix. The fourteenth skill is already due — the cadence says December 3 — and the point of the skill is that it gets listed by a check, not by someone remembering.

The use is the same as the other two README skills. Run `--check` on every pull request that touches the repo — a PR that adds a folder without adding its list entry fails the check the same way a failing test does. Fix it locally, review the two-line diff, commit it with the skill. The list update stops being a step someone remembers and becomes a step something enforces, which is the only kind of step that survives a run of thirteen PRs in twenty-four days.

## Sources

- The skills repo itself: [d-sanoj/claude-skills](https://github.com/d-sanoj/claude-skills) — 13 skill folders on main at `f76b8b8` (December 1, 2026); the README listed 11 of them until this fix. Git history for the landing dates and the list-update commits: PR #1 motion-reel (Nov 7) through PR #13 readme-run (Dec 1).
- The two skills that went missing: [link-guard](https://github.com/d-sanoj/claude-skills/tree/main/link-guard) (PR #11, merged November 27) and [dead-code-hunt](https://github.com/d-sanoj/claude-skills/tree/main/dead-code-hunt) (PR #12, merged November 29). Their stories are in the posts [Link rot is mostly self-inflicted](https://sanoj.dev/blog/link-rot-is-self-inflicted/) and [Dead-code detectors cry wolf](https://sanoj.dev/blog/dead-code-detectors-cry-wolf/).
- The staleness was first flagged in the December 1 run, in the post [Your README's examples work — until a reader copies just one section](https://sanoj.dev/blog/readme-examples-one-section/) — the readme-run skill, PR #13.
- The checker and the report behind this post are attached as downloads: [sync-readme.py](sync-readme.py), [sync-readme-report.json](sync-readme-report.json). The skill is [readme-sync](https://github.com/d-sanoj/claude-skills/tree/skill/readme-sync/readme-sync).

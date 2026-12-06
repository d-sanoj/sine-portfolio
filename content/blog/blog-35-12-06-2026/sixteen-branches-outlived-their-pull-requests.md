---
title: "Sixteen branches outlived their pull requests"
slug: sixteen-branches-outlived-their-pull-requests
date: 2026-12-06
description: "My repos had sixteen branches for pull requests that merged weeks ago — and one branch no tool should ever delete on its own. So I built a skill that has to prove a branch is dead before it touches it."
tags: [git, github, measurement, skills, branch-janitor]
cover: img/cover.png
coverAlt: "Title card reading 'Sixteen branches outlived their pull requests.' Below it, a count: 18 branches in sine-portfolio, 15 dead, 1 to ask about, 2 to keep — plus 1 dead in claude-skills."
---

![Title card reading "Sixteen branches outlived their pull requests." Below it, a count: 18 branches in sine-portfolio, 15 dead, 1 to ask about, 2 to keep — plus 1 dead in claude-skills.](img/cover.png)

Saturday morning, I ran `git branch -a` on my own repos and counted. My portfolio repo had 18 branches. Two of them were `main`. One held a commit nobody could prove was anywhere else. The other fifteen were dead: every one of them had a merged pull request behind it, and the oldest had been dead for 20 days. My skills repo had one more. Sixteen dead branch refs across two repos — fifteen distinct branch names, since one of them exists both locally and on the remote.

I have a rule about deleting branches: before one goes, I ask "are you sure?" and I expect a verified answer, not a feeling. The usual cleanup advice cannot give one. So I built a skill that has to prove a branch is dead before it touches it — and that refuses, out loud, the one branch it cannot prove anything about. It is called branch-janitor, it is the fifteenth skill in [my skills repo](https://github.com/d-sanoj/claude-skills/tree/skill/branch-janitor/branch-janitor) (branch link until the pull request merges), and this post is the audit it ran on my own repos.

# Where dead branches come from

A branch's job ends the moment its pull request merges. Nothing removes it by default — not git, not GitHub. GitHub will delete the head branch for you, but only when "Automatically delete head branches" is on, and it is off unless someone turns it on. I checked both of my repos: `delete_branch_on_merge` is `false` on each of them. I never turned it on, and nothing turns it on for you.

So, unless somebody deleted it by hand, every merge since November left its branch behind. This blog alone creates a branch a day — one per post, one per fix — and every one of those branches stays unless somebody deletes it by hand. I do delete some: when I merge a pull request on GitHub there is a "Delete branch" button, and sometimes I click it. The ones I did not click are the pile I counted on Saturday: four stale branches still on the remote for the portfolio repo, eleven more sitting in my local checkout, one stale remote branch in the skills repo.

That is the whole mechanism. There is no bug and no mystery. A checkbox is off, and the branches accumulate one merge at a time until the list is long enough that nobody can tell which entries still hold work. The fix has two halves: turn the checkbox on so the pile stops growing, and audit what is already there. The second half is where the judgement lives, because "merged" is not the same as "safe to delete", and the difference is exactly one branch in my audit.

# The one-liner everyone reaches for, and its two holes

The standard advice is a one-liner:

```text
git branch --merged main | grep -v "^\*\|main" | xargs git branch -d
```

It has two holes, and I have a live example of each in my own repos.

The first hole is the squash-merge trap, and the branch that demonstrates it is `fix/measure-chrome-cleanup`. Its pull request (#24, "Build: wait for Chrome to exit before deleting its profile dir") merged on November 16. The work is on `main`. The branch should be deletable. But `git branch --merged` does not list it, so the one-liner leaves it forever — it has already left it for 20 days.

The reason is ancestry. `--merged` lists branches whose tip is an ancestor of `main` — branches whose commits are literally in `main`'s history. The commit that landed for PR #24 is `b638081`. The commit on the branch is `63c00b3`. Same parent, same subject line, same patch — different commit id. The pull request merged a copy of the change, and the local branch kept the original. Git cannot connect the two by ancestry, so as far as `--merged` is concerned the branch is unmerged. Squash-merged branches land in the same trap for the same reason: a squash merge records the change as one new commit, and the branch's commits are not ancestors of anything on `main`.

The tool that sees through this is `git cherry`. It compares patches, not ids: for each commit on the branch it asks whether an equivalent change already exists on the base. A `-` means the patch is there under another id; a `+` means it is not. For `fix/measure-chrome-cleanup`, `git cherry main` marks its one commit `-`. That is the evidence that makes it safe to delete — not a feeling about its age, but a patch-by-patch comparison.

![Two commit graphs side by side. Left: a merge commit joins the branch tip into main, so the tip is an ancestor and git branch --merged lists the branch. Right: the commit that landed on main has the same patch but a different id, so the branch tip is not an ancestor and --merged is blind to it; git cherry marks the branch commit with a minus, meaning its patch is already on main.](img/squash-trap.png)

:::describe
The diagram shows two small commit graphs. On the left, a branch tip is joined into main by a merge commit, so the tip is an ancestor of main and `git branch --merged` lists the branch. On the right, the change landed on main as a different commit with the same patch — the shape a squash merge or a re-created commit produces — so the branch tip is not an ancestor and `--merged` misses it. Below the right graph, `git cherry` output marks the branch's commit with a minus sign, which means an equivalent patch is already on main. The lesson is that ancestry answers "is this commit in main's history" while cherry answers "is this change in main", and for deletion the second question is the one that matters.
:::

The second hole is the opposite one: the one-liner deletes whatever is merged, with no judgement about what "merged" left out. The branch that demonstrates it is `restructure/blog-folders`. It is from November 17, it has one commit, and `git branch --merged` does not list it either. It looks exactly like the first branch. It is not the same at all.

Its one commit has no equivalent patch on `main` — `git cherry` marks it `+` — and its pull request (#26, "Blog: one folder per post") was closed without merging on November 17. The restructure it contains did land on `main`: the one-folder-per-post layout is live in the repo today. But it arrived through a different series of commits, so git cannot connect the branch's commit to `main`'s history. Deleting the branch would destroy the only copy of that commit. Maybe nothing would be lost — the same change exists in another form — but that is a human judgement, and no command can make it. A tool that deletes by age, or by "looks dead", deletes this branch. The skill I built says ASK and leaves it standing.

Those two branches are the whole design. A cleanup tool has to catch the first one and refuse the second one, and the difference between them is not visible from the branch list. It is visible only from the evidence: ancestry, patch equivalence, and pull-request state, per branch, printed where a human can read it before anything is deleted.

# Three verdicts, and what each one has to prove

Branch-janitor classifies every local and remote branch into one of three verdicts. The classification is the skill; the deletion is an afterthought that needs to be asked for twice.

**DELETE** means the work is provably in the base branch. A branch earns it in one of three ways: its tip is an ancestor of the base; every one of its commits has an equivalent patch already on the base (`git cherry` says `-` for all of them); or its tree adds nothing over the merge-base, so deleting it loses no content. It also needs a clean record: no open pull request, and no tag pointing at the tip.

**ASK** means a human decides. The branch holds unique commits git cannot prove are elsewhere, or it has an open pull request, or its pull-request state is unknown because `gh` is not installed. Nothing in this class is ever deleted by the script, in any mode.

**KEEP** means do not touch it, ever, in this run: the base branch, the checked-out branch, a branch a tag points at, or a branch on the `--keep` list.

Nothing is deleted unless `--delete` and `--yes` are both given, and even then only DELETE branches, with `git branch -d` locally — never `-D` — and `git push <remote> --delete` remotely. The `-d` flag is a second safety net: git itself refuses to delete a branch that is not fully merged, so the script's classification and git's own check have to agree before a branch goes. The default run is a report. Pull-request state comes from `gh` when it is installed; without it, the report says so and the git evidence still stands on its own.

![A flowchart for classifying one branch. First: is it the base branch, the checked-out branch, tagged, or on the keep list? If yes, KEEP. Next: does it have an open pull request? If yes, ASK. Next: is its tip an ancestor of the base? If yes, DELETE. Next: does git cherry mark every commit with a minus? If yes, DELETE. Next: is the diff over the merge-base empty? If yes, DELETE. Otherwise ASK.](img/decision-tree.png)

:::describe
The flowchart classifies one branch. It starts with protection: base branch, checked-out branch, tagged tip, or keep list means KEEP. Then an open pull request means ASK. Then three DELETE tests in order: tip is an ancestor of the base; every commit has an equivalent patch on the base according to git cherry; or the diff over the merge-base is empty. A branch that passes none of the three tests is ASK — it holds unique commits git cannot place, and a human decides.
:::

# The audit

Here is what it found on Saturday, December 6, 2026. The full machine-readable reports are attached below as downloads.

sine-portfolio — 18 branches: 15 DELETE, 1 ASK, 2 KEEP.

| Branch | Last commit | Evidence |
| --- | --- | --- |
| local `anim/gather-circle-breaks-into-beads` | Nov 30 | merged; PR #53 merged |
| local `blog/2026-11-29-dead-code-detectors-cry-wolf` | Nov 29 | merged; PR #49 merged |
| local `blog/2026-12-01-readme-examples-one-section` | Dec 1 | merged; PR #54 merged |
| local `blog/2026-12-04-readme-listed-11-repo-had-13` | Dec 4 | merged; PR #61 merged |
| local `docs/readme-refresh` | Nov 28 | merged; PR #48 merged |
| local `fix/blog-branch-links` | Nov 25 | merged; PR #40 merged |
| local `fix/epigcorpus-blog-link` | Nov 26 | merged; PR #41 merged |
| local `fix/matrix-post-gist-links` | Dec 2 | merged; PR #59 merged |
| local `fix/measure-chrome-cleanup` | Nov 16 | patch-equivalent; PR #24 merged |
| local `fix/sine-links-right-click` | Nov 20 | merged; PR #34 merged |
| local `site/sine-portfolio-first-project` | Dec 6 | merged; PR #63 merged |
| remote `blog/2026-11-18-chunk-by-section-not-by-word-count` | Nov 18 | merged; PR #30 merged |
| remote `blog/2026-11-26-what-0-7-actually-means` | Nov 26 | merged; PR #42 merged |
| remote `blog/2026-11-27-link-rot-is-self-inflicted` | Nov 27 | merged; PR #43 merged |
| remote `blog/2026-12-01-readme-examples-one-section` | Dec 1 | merged; PR #54 merged |
| local `restructure/blog-folders` | Nov 17 | **ASK** — 1 unique commit, no equivalent patch; PR #26 closed unmerged |

claude-skills — 3 branches: 1 DELETE, 0 ASK, 2 KEEP. The one DELETE is remote `skill/readme-run`, last commit December 1, PR #13 merged.

Sixteen refs, fifteen names. The two numbers differ because `blog/2026-12-01-readme-examples-one-section` exists in both places — the local checkout kept a copy and the remote kept a copy of the same merged branch. Counting refs is what a branch list shows; counting names is what you actually have to think about. Either way, the pile is the same shape: one branch a day, more or less, for a month, minus the ones I happened to delete by hand.

![Terminal frames showing the audit running on sine-portfolio: branch rows appear one by one with their verdicts, ending with the summary line 18 branches: 15 DELETE, 1 ASK, 2 KEEP.](img/audit-run.gif){poster=img/audit-run-poster.png}

*The audit running on sine-portfolio: rows appear with their verdicts, ending on 18 branches — 15 DELETE, 1 ASK, 2 KEEP.*

The oldest dead branch is the instructive one. `fix/measure-chrome-cleanup` died on November 16 and sat for 20 days, invisible to the standard command, because its commit id does not match the commit that landed. The newest is `site/sine-portfolio-first-project`, merged today in PR #63 — dead on arrival, because the setting that would have deleted it is off. Between them, every row in the table has the same shape: no commit without an equivalent patch on main, one merged pull request. That is what "dead" looks like when you can prove it.

![Terminal frames showing git branch -a before and after: a long list of branches shrinks to main and restructure/blog-folders, the one branch the audit refused to delete.](img/branches-before-after.gif){poster=img/branches-before-after-poster.png}

*Before and after: the branch list shrinks to `main` and `restructure/blog-folders` — the one branch the audit refused to delete.*

# Turn the setting on, then clear the pile

The setting is the first half of the fix, and it is one command or one checkbox: Settings → General → Pull Requests → "Automatically delete head branches", or `gh repo edit --delete-branch-on-merge`. It only acts on merges from now on, and only on pull requests merged after it is turned on; branches whose pull requests were closed without merging stay, and so does everything that merged before the change. That is why the audit still matters after the setting is on: the setting stops the next pile, it does nothing about the one already there.

The second half is the audit itself, run on a schedule rather than as a gate. Branch cleanup is a weekly habit, not something that should fail a pull request. Run `--check` on a schedule; a failing check means dead branches are waiting. Read the table. Run `--delete --yes` when the DELETEs are all as expected. The ASKs stay until someone looks at them — that is not a failure of the tool, it is the tool doing its job.

One more thing the same morning proved. My skills repo has a skill called readme-sync, whose job is to check the repo README's skills list against the folders on disk. I ran its `--check` while building this skill, and it reported 13 entries against 14 folders: readme-sync itself was never added to the list. Its own pull request had fixed two missing entries and never added its own. The fix was two lines in the same pull request as this skill — readme-sync as Fourteenth, branch-janitor as Fifteenth — and `--check` passes now, 15 listed against 15 on disk. The list-maintenance loop works, including on the tool that maintains the list. I wrote about the original drift in [the December 4 post](https://sanoj.dev/blog/readme-listed-11-repo-had-13/).

# What I did not do

I did not delete anything yet. The audit is a report, not a deletion, and the sixteen branches are still there as I write this. The report is the deliverable; the deletion happens when I run `--delete --yes` after reading it — which is the point. A cleanup tool that deletes first and reports later has the order backwards. The question I ask before a branch goes — "are you sure?" — deserves a verified answer, and now there is a tool whose job is to produce one: here is the branch, here is the merged pull request, here is the proof that everything on the branch is already on main, in one form or another. If any of that is missing, the answer is "ask a human", and the branch stays.

# What it does not do

Three limits, stated plainly. First, `git cherry` compares patch-ids, which are computed from the changed lines: if a squash merge resolved a conflict by changing the content, the patch-id differs, cherry says `+`, and the branch lands in ASK. A multi-commit branch squashed into one commit is the same shape: cherry compares commit by commit, none of the branch's commits matches the single squashed commit, so every one shows `+` — I checked that in a scratch repo, two commits in, squash-merged, both `+`. That is the safe direction — a branch that might still hold work is never deleted — but it means the tool will occasionally ask about a branch that is in fact dead. Second, pull-request state needs `gh`; without it, the report marks PR state unknown, and an unmerged branch with an unknown PR state is ASK rather than DELETE. Third, the tool cannot judge process reasons: a branch that is technically dead but serves as a release line, or one someone is about to revive, is a `--keep` entry, not a classification. The verdicts are about git evidence. The rest is still yours.

# Get the skill

Branch-janitor is the fifteenth skill in [d-sanoj/claude-skills](https://github.com/d-sanoj/claude-skills/tree/skill/branch-janitor/branch-janitor) (branch link until the pull request merges). It is original work, MIT licensed: a stdlib-only Python checker, 11 tests that build synthetic repos for the merged, squash-merged, unmerged, tagged, and empty-diff cases, plus a fake `gh` on PATH for the pull-request tests. The audit script and both JSON reports from this post are attached below, so you can check my numbers against your own repos before trusting the verdicts.

```bash
cp -r branch-janitor ~/.claude/skills/
python3 scripts/audit-branches.py --check      # exit 1 when cleanup is pending
python3 scripts/audit-branches.py --delete --yes
```

And turn the setting on. The pile stops growing the day you do.

# Downloads

- [audit-branches.py](audit-branches.py) — the checker, byte-identical to the one in the skill folder.
- [audit-sine-portfolio.json](audit-sine-portfolio.json) — the full audit report for sine-portfolio, December 6, 2026.
- [audit-claude-skills.json](audit-claude-skills.json) — the full audit report for claude-skills, December 6, 2026.

# Sources

- [Managing the automatic deletion of branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-the-automatic-deletion-of-branches) — GitHub Docs. Automatic deletion requires the setting to be enabled; it only acts on merges, and branch protection rules can still prevent it.
- [git-cherry](https://git-scm.com/docs/git-cherry) — git documentation. `-` means an equivalent change exists upstream; `+` means it does not.
- [git-branch](https://git-scm.com/docs/git-branch) — git documentation. `--merged` lists branches whose tips are reachable from the named commit; `-d` refuses to delete a branch that is not fully merged.
- [Clean Up Merged and Stale Branches Locally and on Remote](https://zeroexp.dev/library/git-cleanup-branches) — the squash-merge trap, demonstrated with a five-branch repo: squash-merged branches look unmerged to git, and `git cherry` is the check that sees through it.
- [Deleting merged branches: GitHub's auto-delete, GitLab's equivalent, and the local clone](https://til.housni.eu/git/delete-merged-branches-github-gitlab-and-local.html) — the setting only acts on merges from now on, and `gh pr merge --delete-branch` deletes the branch for a single merge.
- [Git Branch Hygiene: The Complete Guide to a Clean Repository](https://dev.to/axiom_agent/git-branch-hygiene-the-complete-guide-to-a-clean-repository-1kni) — the one-liner, its risks, and the `[origin/...: gone]` marker for branches whose remote counterpart is already deleted.
- [My README listed 11 skills. The repo had 13.](https://sanoj.dev/blog/readme-listed-11-repo-had-13/) — the December 4 post about the skills-repo README drift that this skill's pull request finishes fixing.

---
title: "I checked the dates in my last seven posts. 74% of them had no source."
slug: i-checked-the-dates-in-my-last-seven-posts
date: 2026-12-08
description: "A new skill, claim-check, traces every dated claim in a draft to a live primary source checked the same day — and my own last seven posts failed it in instructive ways."
tags: [skills, fact-checking, writing, claude-code]
cover: img/cover.png
coverAlt: "Audit results for 114 dated claims in seven posts: 84 with no source, 16 matched, 4 absent, 2 fetch-failed, 1 unparsed, 7 skipped."
---

![Title card reading "I checked the dates in my last seven posts. 74% of them had no source." Below it, three numbers: 114 dated claims in posts #30-36, 84 with no cited source at all, and 6 of 16 matches were the date as a different event.](img/cover.png)

Monday, December 7, somebody asked me about Crunch Fitness coupons in McKinney, Texas. I found two offers. The first was real: code `BELLS`, $1 to join plus 30 days free at the Eldorado Parkway club, stated to end December 8 — verified live on the join page that day, the code applied, the prices as stated. The second was not: a one-day Cyber Sale on December 12 at the new McKinney North club, the first 500 to join online for $1 plus the first month free. It sounded specific — a date, a club, a number of people — and it was wrong.

A re-check the same day could not verify any December 12 sale at North. The only one-day Cyber Sale anywhere in the record was a July 10 press release announcing a sale on Saturday, July 11 — for the Eldorado Parkway club, not North, five months earlier. North, at 1707 W University Drive, was still in presale with Founder's Rate reservations, its own pages saying "coming soon". If the December 12 date had been waited for, the real offer — stated to end December 8 — would have been gone. The correction went out the same day: do not wait for December 12.

The error was not a typo. It was a date taken from somewhere that was not the thing itself: a search result, an aggregator, a page that had copied the words "one-day Cyber Sale" away from their date and their club. That is the whole post, really. Dates are the fastest-rotting claims in a draft, and the fix is a small skill I built the next morning.

![Two panels. Left, green: Eldorado Parkway club, 8551 Eldorado Parkway, one-day Cyber Sale Saturday, July 11, 2026, announced July 10, 2026 in a PR Newswire release, first 500 members exclusive perks, verified. Right, red: McKinney North club, 1707 W University Dr, claimed sale December 12, first 500 join online for $1 plus first month free, no Dec 12 sale found, club still in presale, not verified. An arrow points from the left panel to the right.](img/two-clubs-two-dates.png)

:::describe
Two clubs and two dates. The Eldorado Parkway club's one-day Cyber Sale was on Saturday, July 11, 2026, announced July 10 in a PR Newswire release, for the club at 8551 Eldorado Parkway, with exclusive perks for the first 500 members. The McKinney North club at 1707 W University Dr had a December 12 sale claimed for it that was never verified; the club was still in presale. An arrow runs from the July 11 sale to the December 12 claim, showing how the date was detached from its club and its month.
:::

# A date is a claim about a moving target

A price can sit still for a year. A deadline moves every day, and yesterday's true date is today's false one. A release date is true once and then only historical. An offer's end date is true until the morning it isn't. Every other kind of claim in a draft — a mechanism, a measurement, an opinion — either holds still or is wrong in a way you can see. A date goes stale silently, while the sentence around it keeps reading fine.

That is why the usual defences don't catch it. A link checker tells you the link is alive, not that the claim is true. A spellchecker has no opinion about December 12. A fact-check pass that reads the draft and nods at the citations is checking that the citations exist, not that they say the date the draft says they say. And the sources a writer reaches for first are the worst ones for dates: search snippets, aggregators, coupon sites. They copy each other, they never say when they checked, and the date they show is the date they were indexed, not the date the thing happened.

So the rule I now write with is this: every dated claim in a draft must trace to a live primary source checked the same day, with the check date and the URL recorded. A primary source is the official page for the thing — the join page for an offer, the release page for a version, the preprint server for a paper, the commit page for a landing date — or a press release from the organization itself. A search snippet is not a source. An aggregator is not a source. A front page cited for a historical state is not a source; the page that shows that state is. Two clubs with the same brand, in the same town, are two different sources, and "one-day Cyber Sale" is not a source at all — the release that announced it, with its date and its address, is.

# The skill: extract, fetch, read the context

The skill is called claim-check, and it is the sixteenth skill in [d-sanoj/claude-skills](https://github.com/d-sanoj/claude-skills/tree/skill/claim-check/claim-check). It does the mechanical half of the rule and leaves the verdict to a human. Two stdlib-only Python scripts, no model calls:

```bash
python3 scripts/extract-claims.py draft.md --json claims.json
python3 scripts/check-claims.py claims.json --json report.json
python3 scripts/check-claims.py claims.json --check   # exit 1 unless
                                                       # every claim is MATCH
                                                       # or SKIPPED
```

The extractor finds dated claims in the prose: full dates ("December 8, 2026", "Dec 8", "2026-12-08", "8 December"), month precision ("November 2026"), and deadline language ("ends", "until", "expires", "sale"). It skips YAML frontmatter and fenced code blocks — a date in a code sample is not a claim — and it marks a sentence about the author's own checking ("verified Dec 7") as a retrieval note, which the checker skips, because that is a note about the author's work, not a claim about the world. A table row and a list item are each their own paragraph, so one bullet's link is never another bullet's source, and a claim's source is the link nearest its date in the sentence: one sentence can hold two claims about two things, each with its own link.

The checker fetches each cited source live, today, and reports one of five verdicts:

- **MATCH.** A rendering of the claimed date appears on the source. The report records the matched rendering and the surrounding text — because MATCH means "the date is on the page", and a human reads the context to confirm it is the same event.
- **ABSENT.** The source was fetched and the date is not on it. Fix the source or drop the claim; do not reword the date to fit.
- **NO-SOURCE.** The claim cites no link. Unverifiable by construction.
- **FETCH-FAILED.** The source could not be fetched — HTTP error, timeout, or a bot-challenge page returned instead of the article.
- **UNPARSED.** The source is a PDF or another non-HTML document, which the checker does not read.

![Animation: the claim-check pipeline. Step 1, extract: 114 dated claims found, 84 with no source. Step 2, fetch: the same sentence with its source linked, fetched live today. Step 3, match: the date is on the page. Step 4, read the context: is it the same event?](img/pipeline.gif){poster=img/pipeline-poster.png}

*Still frame: all four steps, with the warning that 6 of the 16 matches were the date as a different event.*

It never rewrites the draft and never decides a claim is true. It reports, with evidence, and the human decides. That division of labour is the point, and the audit below is why.

# The audit: 114 claims, seven posts

I ran the skill over my own last seven posts, December 1–7, and checked every cited source live on December 8. The extractor found 114 dated claims. The counts:

| Verdict | Claims | What it means |
| --- | --- | --- |
| NO-SOURCE | 84 | No cited link in the paragraph. |
| MATCH | 16 | The date is on the cited source. |
| SKIPPED | 7 | Retrieval notes ("checked Dec 7"), not claims about the world. |
| ABSENT | 4 | Source fetched, date not on it. |
| FETCH-FAILED | 2 | Bot-challenge page instead of the article. |
| UNPARSED | 1 | A PDF the checker does not read. |

![Horizontal bar chart of the 114 dated claims by verdict: no source 84, matched 16, retrieval note 7, absent 4, fetch failed 2, unparsed 1. Below, a stacked bar splits the 16 matches: 10 confirm the claim, 6 matched the date as a different event.](img/audit-results.png)

:::describe
The audit results for 114 dated claims in seven posts: 84 with no source, 16 matched, 7 skipped as retrieval notes, 4 absent, 2 fetch-failed, and 1 unparsed. Of the 16 matches, 10 genuinely confirm their claim and 6 matched the date as a different event — the author's join date, a blog archive menu, an audit date, a post's publication date, a date a link disappeared, and the author's run date in a skill's README.
:::

Start with the big number: 84 of 114 claims — 74% — cite no source at all. Thirty of those are in tables (commit dates, landing dates in audit tables); the other 54 are in prose. Before you conclude the posts are sloppy, look at what those 84 are. Most are the author's own dated actions — "cloned on December 1", "run on December 2–3", "the audit on December 6" — or dates in figure captions and table cells. Their evidence is not a web page; it is a measurement file in the post folder, or the author's own log. The rule for those is not "add a URL". It is "name the file next to the claim, so a reader can re-run it". A first-hand date with no pointer to the run that produced it is exactly as unverifiable as an outward date with no link — the fix is a filename, not a hyperlink.

The 23 claims that did have a cited source are where it gets interesting, because the checker did its job and the job turned out to be subtler than "match or no match".

# Six of the sixteen matches were the wrong event

Read the matched context for each of the 16 MATCHes, and 5 of them match the date as a *different event*:

| Claim | What the page actually said | The date is real; the event is not the claim |
| --- | --- | --- |
| dev.to article, November 28, 2026 | "Joined Nov 28, 2026" | The author's account join date, not the article's date. |
| The Bored Dev article, October 2026 | "October 2026" in the archive menu | The blog's archive list, not the article's date. |
| Link-guard landed November 27 | "The second audit is today, Friday, November 27" | The audit's date, not the merge date. |
| Dead-code-hunt landed November 29 | "29 November 2026" | The post's publication date, not the landing date. |
| Link-guard merged November 27 | "gone by November 27" | The date a linked article disappeared, not the merge date. |
| Dead-code-hunt merged November 29 | "Saturday, November 29: I ran knip…" | The author's run date in the skill's README, not the merge date. |

A script that stopped at MATCH would have certified six claims on the wrong evidence. A date is a short string — "November 27" appears on any page that mentions that day for any reason — and a page about a person, a project, or a month is full of other people's dates. That is why the checker records the matched text and its context, and why MATCH is the start of the human check rather than the end of it. The other 10 MATCHes genuinely confirm their claims: a publication date on the publisher's own page, a submission date on the preprint server, a release date in a CHANGELOG. The difference between the two groups is visible in one line of context each, and invisible in the verdict column alone.

# The four absences were wrong sources, not wrong dates

None of the 4 ABSENTs is a date that turned out to be false. All four are the source being the wrong page for the claim:

- Three cite the skills repo's front page for historical states — "13 skill folders on main at commit f76b8b8, December 1", landing dates of November 7 and December 1. A repo front page shows today, not December 1. The right source is the commit page, or the pull request that merged that day.
- One cites the experiment repo for the author's own run dates ("run on December 2–3, 2026"). The repo does not state when the author ran anything. The evidence is the measurement file in the post folder.

The fix in each case is a better source, not a different date. That is the audit's most useful finding, because it generalises: when a date check fails, the first question is not "is the date wrong" but "is this the page that could possibly say this date". A front page cannot confirm a historical state. A repo cannot confirm a run date. A join page cannot confirm a sale at a different club. The claim and the source have to be about the same thing, on the same day, and the checker's real job is to make the mismatch visible.

The remaining three verdicts are tool limits, stated plainly. Two fetches hit PyPI, which returns a "Client Challenge" page to a plain HTTP client instead of the project page — the date might be right, and the tool cannot tell, so the verdict is FETCH-FAILED and a human opens the page in a browser. One source is a preprint PDF, which the checker does not parse — UNPARSED, check by hand. A tool that reported those as ABSENT would be lying about what it knows.

# This morning's re-check: the offer is live, and the page says nothing

The Crunch story got a coda this morning. I re-checked the `BELLS` join page live at 06:58 CST on December 8 — the day the offer was stated to end. The offer is still live and applied: $1.00 enrollment and 30 days free on all three membership cards, $1.08 due today. The prices are unchanged from yesterday: Base $15.99 a month ($9.99 with an annual commitment), Peak $24.99, Peak Results $29.99, $2.25 processing fee.

But the rendered page states no end date at all. There is no "expire" and no "December" anywhere on it — not on the offer cards, not in the promo box, not in the fine print. So "ends December 8" cannot be re-confirmed from the page itself. The offer was live this morning and the page is silent on when it stops. If the December 8 end date was right, today is the last day; the page will not tell you that.

The page also showed a third date for the annual fee: $59.99 due Feb 6. Yesterday's checks had seen Feb 1 in one place and Feb 3 in another. Three dates for the same fee, all from the same company's pages, none of them obviously wrong — the fee's due date depends on when you join, and nobody's page says which date applies to whom. That is a dated claim that will not sit still, and the honest thing to write about it is that it won't sit still, not to pick one of the three and print it as fact.

![Animation: the December 12 claim, checked. Frame 1: the claim — McKinney North, one-day Cyber Sale, December 12. Frame 2: the check finds no December 12 sale at North; the only one-day Cyber Sale is a July 10 press release. Frame 3: the release says one-day Cyber Sale on Saturday, July 11, for the Eldorado Parkway club. Frame 4: the correction — do not wait for December 12; the real offer was stated to end December 8.](img/crunch-case.gif){poster=img/crunch-case-poster.png}

*Still frame: the correction — do not wait for December 12; North is still in presale; the real offer, BELLS, was stated to end December 8.*

# What to try

Install the skill and run it on your next draft before you publish — or on your last seven posts, which is more instructive. The extractor will find more dated claims than you expect; the checker will find that most of them have no source; and reading the matched contexts will find you one or two dates that matched the wrong event, which is the part no automated check can do for you.

Three habits carry over from the audit, and none of them needs the skill:

1. **Put the source in the claim's own sentence.** A link two paragraphs away is not a citation; it is a bibliography entry, and nobody re-checks a bibliography entry against a date. If the sentence says "ends December 8", the link to the page that says so belongs in that sentence.
2. **First-hand dates get a filename, not a URL.** "Run on December 2" is verified by the measurement file that holds the run, named next to the claim. A reader who can re-run the file does not need your word for the date.
3. **Record the check date.** A dated claim verified last week is a dated claim verified last week. Write the date you checked it next to the link, so a reader in February knows the December check is not a February fact.

The December 12 sale was not a failure of research. Somebody looked, found a real phrase — "one-day Cyber Sale" — attached to a real brand, and wrote it down with a date. The failure was that the date was never traced to the page that states it, on the day it was written. That is a one-line habit, and it is the difference between a draft that is right and a draft that merely reads right.

# Sources

- PR Newswire, "Crunch McKinney Announces One-Day Cyber Sale", July 10, 2026 — the release announcing a one-day Cyber Sale on Saturday, July 11, for the Eldorado Parkway club: https://www.prnewswire.com/news-releases/crunch-mckinney-announces-one-day-cyber-sale-302822746.html
- Crunch Fitness join page for the McKinney club, with promo code `BELLS` — re-checked live December 8, 2026, 06:58 CST: https://crunch.com/join?club=669&promo=BELLS
- The claim-check skill, in d-sanoj/claude-skills (branch `skill/claim-check` until its pull request is merged): https://github.com/d-sanoj/claude-skills/tree/skill/claim-check/claim-check
- The audit: the extractor and checker scripts, and the full report over posts #30–36, are downloads with this post: [extract-claims.py](extract-claims.py), [check-claims.py](check-claims.py), [claim-audit-30-36.json](claim-audit-30-36.json)


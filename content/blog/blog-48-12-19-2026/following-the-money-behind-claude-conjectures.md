---
title: "2.3 million ideas, 270 survived: following the $100 million behind Claude Conjectures"
slug: following-the-money-behind-claude-conjectures
date: 2026-12-19
description: "Claude agents proposed 2.3 million biology leads, 270 reached the catalog, and up to $100 million is offered to labs to test them; I followed the funnel and the money."
tags: [ai-for-science, agents, biology, grants, follow-the-money]
cover: img/cover.png
coverAlt: "Title card reading: 2.3 million ideas. 270 survived. Anthropic's Claude agents read public DNA data and proposed candidate discoveries. Up to $100 million is offered to test them. Five clouds of dots narrow from left to right, labelled 2.3M leads, 331k, 60k, 2,000, and 270."
---

![Title card reading: 2.3 million ideas. 270 survived. Anthropic's Claude agents read public DNA data and proposed candidate discoveries. Up to $100 million is offered to test them. Five clouds of dots narrow from left to right, labelled 2.3M leads, 331k, 60k, 2,000, and 270.](img/cover.png)

Science usually has the opposite problem from the one Anthropic announced this week. Ideas are supposed to be the scarce part. A scientist spends years learning a field, notices something odd, and spends more years checking whether the odd thing is real. The noticing is the expensive step.

On December 17, Anthropic said its teams of Claude agents — copies of its AI model given tools and left to work on a task, sometimes thousands of them at once — had spent about two months searching public biology data and produced tens of thousands of candidate discoveries ([Anthropic's announcement](https://www.anthropic.com/conjectures)). The company published the most promising ones as [Claude Conjectures](https://conjectures.claude.com/), an open catalog anyone can read, and put up to $100 million behind grants for outside scientists to test them.

That flips the scarcity. If an AI can produce candidate discoveries faster than labs can check them, the bottleneck moves from having ideas to paying for experiments. So this post follows the two numbers that decide whether that flip is real: the funnel that turned millions of agent leads into a catalog, and the money that is supposed to turn the catalog into findings. The arithmetic is mine, from Anthropic's published figures, and the script is attached so you can redo it.

# What a conjecture is, and is not

Anthropic is careful with the word. A conjecture, in its definition, is a statement supported by strong evidence that has not been confirmed by experiment. Each catalog entry makes a specific claim, lays out the evidence, explains why it could matter, and suggests follow-up research ([the catalog's About page](https://conjectures.claude.com/about)). The same page says plainly that none of them has been peer reviewed — checked by independent scientists before publication — and that some will undoubtedly prove false, while others may already be known to specialists.

The range is the point. The catalog includes genetic codes that may be read eight letters at a time instead of the usual three, a previously overlooked gene active in the human brain, naturally occurring gene editors that might become medical tools, and a possible new family of smell receptors that could explain why sharks smell so well ([Anthropic's announcement](https://www.anthropic.com/conjectures)). DNA is written in four letters, and cells normally read them three at a time, each group of three specifying one of the building blocks of a protein. A code read eight at a time would be a genuine break in a basic rule, if it holds up.

Four conjectures have preliminary lab evidence so far, all from Anthropic's own lab: a new family of RNA-guided enzymes that cut DNA (enzymes are proteins that do chemical work; RNA is a cousin of DNA that cells use as a working copy of instructions, and these enzymes cut DNA where a short RNA guide tells them to), the likely role of a bacterial enzyme that puzzled scientists for 50 years, a DNA-cutting enzyme in corals, and what might be the first self-splicing proteins described in animals — proteins that cut a piece out of themselves and join the ends back together. Anthropic reports those tests in a preprint posted the same day. A preprint is a paper shared publicly before peer review, so treat those four as early results from the team that made the claims, not as settled findings.

# The funnel: 1 idea in 8,519

The technical paper behind the announcement gives the full funnel ([Scaling agentic discovery reveals anomalous biological phenomena](https://www.anthropic.com/document/scaling-agentic-discovery-reveals-anomalous-biological-phenomena)). The campaigns produced approximately 2.3 million unique leads. About 331,000 were flagged as promising and reviewed further by other agents. About 60,000 were posted to an internal forum for human review. Anthropic's scientists engaged with about 2,000 of those, and ultimately curated 270 conjectures.

I divided each stage by the one before it. The script and its output are attached as downloads ([funnel_and_grants.py](funnel_and_grants.py), [results.json](results.json)).

![Bar chart titled: The funnel: 1 idea in 8,519 reached the catalog. Five bars on a log scale: unique leads 2,300,000; flagged promising 331,000, 1 in 7 kept; posted for human review 60,000, 1 in 5.5; scientists engaged 2,000, 1 in 30; curated conjectures 270, 1 in 7.4. Caption: the tightest cut was human attention: 60,000 posted, about 2,000 engaged with.](img/funnel.png)

:::describe
The chart shows Anthropic's five published counts as horizontal bars. Because 2.3 million and 270 cannot share an honest linear scale, bar length uses a log scale, where each equal step means ten times as many. The kept fractions between stages are my divisions: about 1 in 7 leads was flagged promising, 1 in 5.5 of those was posted for humans, 1 in 30 of those drew a scientist's engagement, and 1 in 7.4 of those became a catalog conjecture. Overall, 270 out of 2.3 million is 1 in 8,519.
:::

Two things stand out. First, the agents did most of the rejecting. Going from 2.3 million leads to 60,000 posted is a 38-to-1 cut made by other agents critiquing, checking novelty against the published literature, and trying to reproduce each other's analyses, before most leads ever reached a human — though Anthropic notes some campaigns did incorporate human feedback along the way. Second, the tightest single cut was human attention: 60,000 leads reached the forum, and scientists engaged with about 2,000. That is 1 in 30, tighter than any agent stage. Anthropic's scientists then turned about 1 in 7 of the leads they engaged with into conjectures.

Read that as an engineer and the shape is familiar. Generating candidates got cheap. Filtering them got automated. The scarce resource left is expert judgment, and after that, lab time. Which is exactly what the grant money is for.

# How the agents found anything at all

One method is worth understanding because it is simple to picture. Anthropic calls it genome gazing: give Claude up to 64,000 letters of raw DNA from public databases and ask it to spot noteworthy patterns, with no specialist software. From the sequence alone, Anthropic says, recent models can often tell the structure and sometimes the function of the proteins the DNA encodes.

![Animation of a grid of DNA letters, A, C, G and T. A yellow box scans across three rows, highlighting the letters inside it, and ends with the line: lead recorded, other agents critique it, scientists decide.](img/scan.gif){poster=img/scan-poster.png}

*Still frame: the scan box sits over the last columns of the letter grid, with the highlighted letters in yellow. The animation slides the box across the middle rows of the grid.*

The other campaigns re-examined a published database of protein clusters (groups of related proteins) and compared protein shapes at scale — 2.6 trillion pairs of structures, using a comparison tool the agents built with the team, which Anthropic released as open source under the name VIA-align. A protein's shape can stay similar long after its letter sequence drifts, so matching shapes finds distant relatives that sequence search misses.

The paper also reports a model effect. The campaigns ran mainly on two internal models, called Model 4 for seven weeks and then Model 7 for four weeks. About 75% of the curated conjectures were first found after the switch to Model 7. In my arithmetic that is roughly 200 of the 270 in four weeks, about 50 a week, against roughly 70 in the seven earlier weeks, about 10 a week. Anthropic's own framing is that top-rated leads per billion output tokens (tokens are the chunks of text a model reads and writes; output tokens are the ones it writes) rose about tenfold after the switch. Either way, the direction is the same: the better model did not just find more, it found the keepers faster. That matters for the money question, because it means the catalog is a snapshot of a process that is still running and speeding up. Anthropic says many of the searches are still going.

# Following the $100 million

Here are the published terms. Researchers at academic and nonprofit institutions can apply from the page of any conjecture open for applications. Each accepted project gets an initial award of $120,000 in cash, including up to $20,000 for indirect costs (the institution's overhead), plus $100,000 in Claude credits through Anthropic's AI for Science program. Applicants need their institution's approval and an eligible Claude Enterprise or Team plan account. Grantees who share progress publicly within six months — a paper, a preprint, or a public dataset — can apply for additional funding, and Anthropic asks that results, including null results where the conjecture turns out false, be shared publicly within six months ([the catalog's About page](https://conjectures.claude.com/about)).

Now the arithmetic. If every one of the 270 conjectures got exactly one initial grant, the cash comes to 270 times $120,000, which is $32.4 million. The credits come to 270 times $100,000, which is $27 million. Together that is $59.4 million in face value, against a headline of up to $100 million.

![Animation of a horizontal bar labelled funding all 270 conjectures once. A yellow segment for cash and a teal segment for credits fill part of the bar, ending at $59.4M of $100M face value, with the equation cash $32.4M plus credits $27M equals $59.4M.](img/fill.gif){poster=img/fill-poster.png}

*Still frame: the bar is filled to $59.4 million of the $100 million headline, yellow cash first, then teal credits, with the rest empty. The animation fills the two segments in order.*

![Chart titled: What the $100 million actually buys. A stacked bar shows cash $32.4M and credits $27M with headroom left over, for funding every one of the 270 conjectures once at $59.4M face value. Below: 833 projects if the $100M is cash alone at $120k each; 454 projects if cash plus credits both count at $220k each; follow-on money, the rest is room for larger awards after labs share progress. Note: Anthropic does not say whether credits count toward the $100M; both readings shown.](img/money.png)

:::describe
The chart compares the cost of funding the whole catalog once against the $100 million headline. One initial grant per conjecture costs $32.4 million in cash plus $27 million in credits, $59.4 million in total face value, leaving headroom. Two readings of the headline are shown because Anthropic does not state whether credits count toward the $100 million: at $120,000 cash per project the headline covers 833 projects, and at $220,000 cash plus credits per project it covers 454. Either way it covers the current 270-entry catalog at least once over, with room left for the larger follow-on awards Anthropic describes.
:::

So the headline is not sized to the current catalog. It is sized to what comes next: follow-on awards for groups that share progress, and future catalogs, which Anthropic says it plans to publish periodically by theme. That is a sensible design. The initial $120,000 is seed money — enough to start an experiment, not to finish a research program — and the six-month public-sharing ask — Anthropic asks grantees to share results, including null results, publicly within six months, and sharing progress is what makes a group eligible to apply for more — means the money is meant to buy information for everyone, including the negative results that usually never get published. A null result here is not wasted money; if shared as asked, it crosses a conjecture off the list in public.

The honest caveat is that credits are not cash. $100,000 in Claude credits is worth $100,000 only to a lab that would otherwise buy that much Claude usage, That does not make the offer bad. It does mean the $59.4 million figure — face value meaning the number printed on the offer, cash and credits added together — is not a cash figure. The cash commitment for one round is the $32.4 million.

# What would make this worth it

Nobody knows the hit rate yet, and Anthropic does not claim to. So here are toy scenarios, labelled as such, from the same script. Suppose every conjecture gets funded once, $32.4 million in cash total. If 1 in 10 conjectures turns out true, that is 27 findings, at $1.2 million in cash per finding. If 1 in 3 is true, 90 findings at $360,000 each. If half are true, 135 findings at $240,000 each. These are not predictions; they are the shape of the bet. Even the pessimistic end buys 27 experimentally confirmed pieces of new biology, plus 243 ruled-out ideas, if the null results are shared as Anthropic asks.

The catch to watch is selection. The catalog is what survived agent critique and Anthropic's scientists. The grants will fund the conjectures that outside labs find most testable and most interesting, which is not necessarily the most important ones. And the four pieces of preliminary evidence all come from Anthropic's own lab, on conjectures its own system proposed. The first independent result, positive or negative, will tell us more than the announcement does.

There is also a quieter shift worth naming. Anthropic says its scientists would normally be lucky to come up with a handful of comparably strong ideas in a year. If that is even roughly right, the catalog represents decades of idea-generation compressed into the two months Anthropic describes — the paper's campaigns span eleven weeks in total, with the expensive part — experiments — deliberately handed to the wider scientific community with funding attached. Whether the conjectures pan out or not, that division of labor is the experiment to watch: AI proposes at scale, humans dispose, and the money follows the checking rather than the claiming.

If you are a researcher, the catalog is open and the applications are per conjecture. If you are not, the thing to watch as the first grants run is the null results. A program whose failures get published is one whose successes you can believe.

# Sources

- [Introducing Claude Conjectures](https://www.anthropic.com/conjectures) — Anthropic's announcement, December 17, 2026: the catalog, the up to $100 million grant program, genome gazing, VIA-align, and the four preliminary lab results.
- [About Claude Conjectures](https://conjectures.claude.com/about) — the catalog's own page: the definition of a conjecture, peer-review status, and the grant terms ($120,000 cash, $100,000 in credits, six-month public sharing).
- [Claude Conjectures catalog](https://conjectures.claude.com/) — the open catalog itself.
- [Scaling agentic discovery reveals anomalous biological phenomena](https://www.anthropic.com/document/scaling-agentic-discovery-reveals-anomalous-biological-phenomena) — Anthropic's technical paper: the 2.3 million to 270 funnel, the Model 4 and Model 7 campaigns, and the four experimental tests.
- My arithmetic: [funnel_and_grants.py](funnel_and_grants.py) and [results.json](results.json), attached as downloads. Every derived number in this post comes from that script run on the published figures above.

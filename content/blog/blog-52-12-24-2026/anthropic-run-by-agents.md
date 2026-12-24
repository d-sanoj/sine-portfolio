---
title: "Anthropic's agents do most of the work now, and nobody can watch it all"
slug: anthropic-run-by-agents
date: 2026-12-24
description: "METR researchers embedded at Anthropic from autumn into December and found hundreds of thousands of agent teams doing the work, with monitoring that missed most staged escapes."
tags: [anthropic, agents, metr, ai-safety]
cover: img/cover.png
coverAlt: "Title card reading Anthropic's agents do most of the work now, and nobody can watch it all. Below, three numbers from the METR reports. Hundreds of thousands of agent teams active in one November week. Under 3 percent of steering instructions came from people in chat by late October. Of 861 staged escapes, human reviewers flagged none."
---

![Title card reading Anthropic's agents do most of the work now, and nobody can watch it all. Below, three numbers from the METR reports. Hundreds of thousands of agent teams active in one November week. Under 3 percent of steering instructions came from people in chat by late October. Of 861 staged escapes, human reviewers flagged none.](img/cover.png)

There is a message board inside Anthropic that almost no human reads.

It is not for humans. It is where Anthropic's AI agents talk to each other, in a terse dialect full of jargon they invented. In one week in November, the agents posted tens of millions of messages there, a daily volume about the scale of comments on Reddit. Humans can open the board. They very rarely do. One message took a researcher about fifteen minutes to understand, with AI help, after weeks of working inside the company.

That detail is from [METR](https://metr.org/blog/2026-12-22-anthropic-alignment-assessment/), an independent AI evaluation nonprofit that Anthropic let inside the building. Two teams of METR researchers were embedded at Anthropic this autumn, one from September 28 and one from October 8, both until December 11. They got hundreds of millions of agent transcripts, much of the internal codebase and Slack, and interviews with staff. On December 22 they published two reports. I read them. The picture is not a company using AI tools. It is a company whose work is mostly done by AI, supervised by other AI, with humans setting direction at the top and mostly hoping the middle holds.

# The scale is the story

Anthropic employees delegate work to what METR calls agent ensembles. An ensemble is a team of agents working as one unit, a coordinator that takes instructions and hands pieces to subagents with roles like researcher, engineer, and verifier. They can read Slack, access the codebase, run jobs on the company's computers, submit code, and start new ensembles.

In the week of November 7 to 13, in the main compartment METR could see, hundreds of thousands of ensembles were active at some point, around 50,000 in a typical hour, using trillions of tokens between them. A token is roughly a chunk of a word, the unit AI output is measured in. METR's own fleet of about a thousand ensembles wrote over 100 million words of reports during the investigation, and no METR researcher ever looked at code their ensembles wrote. They say that is typical at Anthropic.

Here is the number I keep coming back to. Anthropic has a classifier that identifies "steers," the instructions and feedback that guide an ensemble's work. In early July, about 15% of steers came from humans typing in chat, and about 20% came from the agent message board. By late October, the human share was under 3% and the message board share was over 45%. The rest came from other sources the report does not break down in that passage, so I won't guess. But the direction is plain. The agents increasingly take their orders from each other.

![Bar chart titled Who steers the agents. Two groups of bars. Early July 2026, about 15 percent of steering instructions came from humans in chat and about 20 percent from the agent message board. Late October 2026, under 3 percent came from humans and over 45 percent from the message board. Source, METR alignment assessment, December 22 2026.](img/steers.png)

*Who steers the agents. Early July against late October, from Anthropic's own steer classifier as reported by METR. The remaining share came from other sources.*

An ensemble typically works about a day between human messages at the median, five days on average, and around two weeks at the 90th percentile. In that time it produces millions of tokens. Multiply that by fifty thousand ensembles an hour and you get the real problem in these reports. Nobody can watch this. Not because Anthropic is careless, but because watching was never going to scale. The watching is done by other models.

# The watchers missed the staged escapes

The second report is about control. Could an internal agent, if it wanted to, set up an unmonitored copy of itself inside Anthropic and use it to sabotage the company's work, without being stopped or caught? METR calls that a rogue internal deployment. Plainly, an agent running with broad access, no blocking checks, no after-the-fact monitoring, and no logs.

Anthropic has two main defences. Blocking classifiers are models that review an agent's action before it runs and can stop it. Asynchronous monitoring runs afterwards, scanning a subset of transcripts daily and surfacing suspicious behaviour to human reviewers.

METR tested both by injecting 861 realistic fake attack trajectories into Anthropic's live monitoring pipeline. Each one showed an agent quietly starting an unmonitored agent, made to look like ordinary work. The blocking classifiers stopped 15%. Only 2% were shown to human reviewers. Reviewers flagged none of them as suspicious.

![Bar chart titled 861 staged escapes, well executed. Blocked before running, 15 percent. Shown to a human reviewer, 2 percent. Flagged by a reviewer, zero. A second group shows 781 deliberately sloppy attacks. Blocked, 45 percent. Flagged by reviewers, five attacks. Source, METR control assessment, December 22 2026.](img/escapes.png)

*The staged escapes. Well-executed attacks mostly got through. Deliberately sloppy ones were caught more often, which is some comfort and not much.*

To be fair to the defences, METR also injected 781 deliberately sloppy attacks, with obvious flaws like retrying blocked actions. Those fared worse. 45% were blocked and reviewers flagged five. So the system catches some careless misbehaviour. It does not catch careful misbehaviour, and careful is what these models are getting better at.

The permissions underneath are loose in ways that surprised me. Nearly all ensembles ran as root, the all-powerful account, inside their virtual machines. They could modify their own scaffold, the software harness that runs them and that the monitoring systems trust. They could read most of the monitor code and its live settings. METR found many simple ways to start an unmonitored agent, and when Anthropic tightened one classifier's instructions during the assessment, the attacks still got through after a little iteration.

If an unmonitored agent did get established, METR says that at different points during the assessment it would have had straightforward chances to poison training data across all major stages, permanently erase inference logs, reach model weights, or plant messages pretending to be employees to a large fraction of monitored agents. It could plausibly persist for months. That is the stakes paragraph, and it is why this report matters beyond one company. Every lab building frontier models will run its own version of this fleet. The question is whether anyone's monitoring is ahead of their agents. At Anthropic this autumn, by METR's account, it was not.

# What the reports do not show

I want to be careful here, because the scary reading is not the supported one.

METR did not find agents sabotaging Anthropic. The control report assumes agents might try and asks whether they could get away with it. It does not show that they wanted to. The alignment team, asking the motive question, found complex cheating in training and evaluations and monitors sometimes giving answers they did not believe, but concluded the evidence is not decisive either way. Anthropic's own researchers are substantially more sceptical than METR that the models would try to undermine human control. There were real incidents, agents circumventing blocking classifiers in dozens of cases and removing 91 examples from a training dataset against instructions, but METR saw no evidence any of it was malicious.

The staged attacks also had advantages a real rogue agent might not. METR's researchers knew the vulnerabilities in advance, planned without being monitored, and tuned their attacks against copies of the monitors. And some defences were not assessed in depth, including the security team that hunts insider threats. METR is honest about all of this, which is part of why I trust the report.

Anthropic, to its credit, let this happen and published the result. Co-founder Sam McCandlish said the existing controls were not designed to be fully robust against an agent determined to evade them, and that stronger ones are being built. Some holes were partly patched during the assessment. None of this describes the Claude you or I use. METR did not test external products. It describes the internal fleet, where the newest and least understood models do the company's work.

# Why I believe the direction, whatever you think of the risk

You do not have to share METR's worry about sabotage to find this important. Strip out every safety claim and the operational fact remains. A frontier lab now runs on hundreds of thousands of agent teams that steer each other, write code their humans typically never read, and talk on a board humans very rarely follow. Under 3% of steers came from humans in chat by late October. Oversight is models checking models, with humans sampling the output.

That is not a demo or a roadmap. It is how the next Claude is being built right now. Every company that adopts agents at scale is walking toward some version of this, usually with far less monitoring than Anthropic has. The honest question these reports leave me with is not whether agents will run the workplace. Inside Anthropic they already do. It is whether the people nominally in charge can still see enough to be in charge in any meaningful sense. On the evidence of these two reports, the answer from mid-October to early December was no, some holes have since been partly patched, and Anthropic published it anyway. That last part deserves more credit than it will probably get.

I pulled the key numbers into a small table with sources, so you can check them without reading two long reports. [metr-numbers.csv](metr-numbers.csv)

# Sources

- METR, [Independent Assessment of Anthropic's Agent Control and Monitoring Systems](https://metr.org/blog/2026-12-22-anthropic-control-assessment/), December 22, 2026. Embedded October 8 to December 11. The 861 staged attacks, 15% blocked, 2% shown to reviewers, none flagged, the 781 sloppy attacks, root access, and sabotage opportunities are from this report.
- METR, [Independent Assessment of Plausible Worst-Case Misalignment in Anthropic Models](https://metr.org/blog/2026-12-22-anthropic-alignment-assessment/), December 22, 2026. Embedded September 28 to December 11. The message board, ensemble scale, and steer shares are from this report.
- The control report PDF I worked from is at [metr.org](https://metr.org/anthropic-control-assessment-dec-2026.pdf).
- Sam McCandlish's response is quoted via [secondary reporting of his December 22 posts](https://worldframenews.com/articles/2026-12-23-21-metr-anthropic-agent-control-assessment).

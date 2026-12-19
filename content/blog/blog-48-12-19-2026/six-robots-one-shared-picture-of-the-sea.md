---
title: "Six robots, one shared picture of the sea"
slug: six-robots-one-shared-picture-of-the-sea
date: 2026-12-19
description: "FleetClaw gave six very different ocean robots one shared picture of their campaign and an AI copilot that reads it. I explain how the two layers work, what the two-week trial in Norway actually showed, and simulated why a shared picture matters."
tags: [robots, ocean, agents, visual-explainer]
cover: img/cover.png
coverAlt: "Title card reading: Six robots, one shared picture of the sea. FleetClaw: how a mixed fleet of ocean robots learns to think together, with an AI copilot. Four surface boats and two underwater robots are linked by dotted lines to a box labelled one fleet picture, over a dark sea. Caption: Frohavet, Norway: two weeks, six vehicles, three kinds of robot."
---

![Title card reading: Six robots, one shared picture of the sea. FleetClaw: how a mixed fleet of ocean robots learns to think together, with an AI copilot. Four surface boats and two underwater robots are linked by dotted lines to a box labelled one fleet picture, over a dark sea. Caption: Frohavet, Norway: two weeks, six vehicles, three kinds of robot.](img/cover.png)

The ocean covers about 71% of the planet, and we have explored very little of it. The machines doing that exploring increasingly travel in fleets: a fast surface boat scanning wide, a slow wave-powered boat staying out for weeks, an underwater robot diving where the interesting biology is. Each kind sees a different ocean. The problem is that each kind also speaks a different language, reports to a different screen, and is watched by a different human. Nobody — human or machine — holds the whole picture.

That is the problem [FleetClaw](https://arxiv.org/abs/2612.16809) was built to solve. It is a system from researchers at the Norwegian University of Science and Technology (NTNU), described in a preprint posted on December 10, 2026, and submitted to IEEE Access for review — so treat it as promising field work, not settled science. The team ran it for real: a two-week campaign in Frohavet, Norway, in June 2026, with six robotic vehicles of three different types, studying zooplankton (tiny drifting animals that much of the ocean food chain depends on).

This is a visual explainer. How do you make six different robots think together? What did the trial actually show? And because the core idea is simple enough to feel, I built a small simulation of it below — clearly labelled, invented robots and all.

## Why a mixed fleet is hard

Start with the fleet itself, because the differences are the point.

![Diagram titled The fleet: six robots, three kinds. Frohavet, Norway, 1-12 June 2026. Apherusa, diesel surface boat, 25 knots top speed. Grethe, electric surface boat, 8 knots. Yellow and Red Autonaut, wave-powered boats, 2 knots, long endurance. Thor and Roald, light underwater robots, 4 knots, down to 100 metres. Caption: different speeds, batteries and sensors, no single plan fits all six.](img/fleet.png)

:::describe
The six vehicles from the paper's fleet table: Apherusa, a diesel surface boat with a 25-knot top speed; Grethe, an electric surface boat at 8 knots; Yellow and Red Autonaut, wave-powered boats at 2 knots with long endurance; and Thor and Roald, light underwater robots at 4 knots that dive to 100 metres. A knot is a speed of about 1.85 kilometres per hour.
:::

A diesel boat that can do 25 knots (a knot is about 1.85 km/h, so roughly 46 km/h), a wave-powered boat that does 2, and underwater robots that disappear below the surface and talk back through a satellite link and the support boat's WiFi. The surface vehicles used 4G and Starlink; the underwater ones relied on Iridium satellite messages. Their sensors differ too: echo sounders that ping sound into the water to find fish and zooplankton layers, cameras, and instruments measuring temperature, saltiness, and chlorophyll (the green pigment that marks plant plankton).

In a typical campaign, the paper says, each vehicle runs its own control software with its own interface and data formats, and each is followed by its own pilot — in this campaign, one pilot per vehicle, five screens per control station, plus coordinators trying to hold the overview. The knowledge of what the fleet is doing is fragmented across software stacks and across people. As fleets grow, that fragmentation, not the robots, becomes the limit.

There is a useful ladder here. Remote control means humans command and machines execute. Assisted autonomy means the system suggests and humans approve. Human-supervised autonomy means machines plan and execute while humans keep the authority to intervene. FleetClaw aims at the middle rung, done well: raise the level at which humans are involved, from steering individual vehicles to supervising a fleet.

## Layer one: the translator

FleetClaw has two layers, and the order matters. The AI is the second layer, not the first.

![Diagram titled How FleetClaw is put together. Two layers: one translates, one talks. Humans still decide. Surface boats, wave boats and underwater robots, each speaking its own language, feed into Layer 1, coordination, the translator: a bridge on each vehicle turns its private messages into one shared format on a common bus, and every message is stored. That feeds Layer 2, orchestration, the copilot: AI agents read the shared picture, answer questions in plain words, watch weather and faults, and propose missions. Caption: the copilot can read and propose, it cannot command a vehicle. Operators approve every mission. That limit is by design.](img/layers.png)

:::describe
The two-layer design. Layer 1, coordination, is a translator: a software bridge on each vehicle converts its private messages into one shared format published on a common message bus, and a database stores every message. Layer 2, orchestration, is the AI copilot: agents read the shared picture, answer questions in plain words, watch weather and faults, and propose missions. The copilot has read-and-propose authority only; operators approve every mission.
:::

Layer one is plumbing, and it is the foundation everything else stands on. Each vehicle gets a software bridge that translates between its native system and one shared message format: vehicle status, mission assignments, observations, errors, weather, ship traffic. Those messages travel on a common bus — think of it as a shared noticeboard every vehicle and every operator screen can publish to and read from — using MQTT, a lightweight messaging protocol designed for devices with limited resources. A database stores every message, so the campaign has a memory: not just where each robot is now, but where it has been, what it saw, and what went wrong on Tuesday.

Two details are worth pausing on. First, the native control consoles stay. FleetClaw does not replace how each vehicle is driven; it sits above them, and missions launched from a native console still show up in the fleet picture because the bridge reports them. Second, the shared picture is what makes everything downstream possible — the operator map, the planners, and the AI all read the same representation instead of six private ones.

## Layer two: the copilot

On top of that shared picture sit three AI agents. The main one, the copilot, answers operators' questions in plain language through a chat interface — in the trial, Slack, including transcribed voice memos. Two specialised agents work proactively: an error analyst that watches vehicle faults and battery levels, and a weather analyst that checks the next 24 hours of forecast against each vehicle's operating limits.

The copilot's job is to turn scattered operational data into one structured answer. It can pull live vehicle state, the stored campaign history, the operations log, weather forecasts, an ocean model predicting where the zooplankton biomass is, and the day's schedule — then answer questions like "what is Thor doing and can it take over this mission?" It also proposes missions: given a scientific goal, it generates candidate plans, and each candidate is checked against a written set of requirements — safety, weather, operator hours, energy — using a formal checking method (signal temporal logic, a mathematical language for rules about how things must behave over time). Candidates that fail a hard requirement are discarded outright; the rest are ranked and presented to the operator, who decides.

The authority limit is explicit and, I think, the most important design choice in the paper: the agent is constrained to read-and-propose. It cannot command a vehicle. The authors are blunt about why — large language models (the AI systems behind chatbots, here Anthropic's Claude Opus 4.8, run through the open-source OpenClaw harness) can hallucinate, producing plausible but false statements, and their performance varies. So the architecture grounds the model in retrieved operational data, gives it tools instead of letting it improvise code, verifies its mission proposals against hard rules, and keeps a human's hand on every actual decision.

## What the two weeks showed

The team evaluated three things: how operators felt, how correct the system was, and how good its mission proposals were. Twelve people took part — nine vehicle pilots and three coordinators — with surveys after each operational day, one baseline day without the agent, a catalogue of 44 test questions asked across vehicle types for 146 rated responses, and three mission-planning scenarios judged against human experts.

The correctness numbers are the cleanest part. Of the 146 answers, factual errors were 2 — about 1.4%. Errors in conclusions drawn were about 4%, misunderstanding the question about 7%, and incompleteness — leaving relevant things out — about 15%, the clear weak spot. The agent also did things that matter operationally: it refused questions about a vehicle that was offline instead of inventing an answer, noticed a vehicle present in the fleet state but missing from its context file, and the system flagged a real critical fault — an underwater robot not put on charge overnight — the evening before the field team discovered it the next morning.

Mission planning was more mixed, honestly reported. In a routine scenario its proposals matched the humans' conclusion, and its verifier correctly rejected a plan that broke the four-hour continuous-operation limit. But it missed the exploration-versus-exploitation trade-off the humans weighed (survey somewhere new versus squeeze the current hotspot), proposed suitable-but-uncreative options in a return-home scenario where a human found a better transit idea, and in an overnight scenario it stuck to the written rules while the humans deliberately relaxed them because it was the last day. The authors' summary: mission planning at the level of a human non-expert operator, reliable in basic scenarios, weaker in extended reasoning and dynamic prioritisation.

The human results carry the real lesson. Operators who trusted the system reported the biggest gains in situational awareness — knowing what is happening, what it means, and what happens next — and a coordinator reported lower workload when pilots logged through the agent instead of passing information to the coordinator themselves. But some operators distrusted a system that was, by the error numbers, fairly reliable, and trust dropped when bugs appeared or when the agent's capabilities were unclear (one operator asked it to set an alarm, a feature it did not have, and said that reduced their confidence). The sample is small — only five operators had usable baseline data — and the authors say so. The level of autonomy rose, in their phrase, conditionally on the operator's trust.

## The shared picture, simulated

Strip away the ocean and the core claim is simple: a fleet that shares one picture wastes less effort than a fleet where everyone only knows their own patch. I built a toy version to feel the size of that effect. To be clear about what this is: an invented 60-by-60 grid, six invented robots with different speeds, no real vehicles and no FleetClaw code. Each robot scans the cell it sits on and heads for the nearest cell it has not scanned. In one version robots only know their own scans; in the other they share the fleet picture and avoid claiming a cell another robot is already heading to. The script and results are attached ([fleet_survey_sim.py](fleet_survey_sim.py), [results.json](results.json)).

![Animation comparing two survey strategies on a grid. Left, no shared picture: pink coverage spreads with large re-scanned areas and reaches 95 percent at tick 852. Right, shared fleet picture: teal coverage fills evenly and finishes at tick 381, then waits. Caption in the animation: my toy simulation, not the real fleet.](img/coverage.gif){poster=img/coverage-poster.png}

*Still frame: the final tick. The shared-picture fleet finished at tick 381 and has been waiting; the uncoordinated fleet reaches 95% at tick 852.*

![Bar chart titled A shared picture halves the survey. My toy simulation: six robots, 60 by 60 grid, cover 95% of it. No shared picture: 852 ticks. Shared fleet picture: 381 ticks. Wasted re-scanning of cells already covered: 55.3% of scans without sharing, 0.2% with it. Caption: invented grid, invented robots; it shows the principle, not FleetClaw's measured performance.](img/results.png)

The shared-picture fleet covered 95% of the grid in 381 ticks against 852 — better than twice as fast — and almost none of its scanning was wasted, against 55% wasted re-scanning without sharing. Do not read those numbers as FleetClaw results; my toy robots are far dumber than real ones, and real coordination is harder than a grid. Read it as the shape of the prize: the waste in a fleet is mostly duplicated effort, and duplicated effort is exactly what a shared picture removes. That is also why FleetClaw's first layer is a translator and a database rather than a smarter model. The picture has to exist before anyone, human or AI, can reason over it.

## What it does not do yet

The honest limits, most of them stated by the authors themselves. This is a preprint from one campaign, one fleet, twelve operators, with a small baseline sample; the trust findings are suggestive, not proven. The agent's answers were incomplete about 15% of the time, which in operations is its own kind of risk. It did not handle shifting priorities or creative trade-offs the way experienced operators did. Communication quality, such as latency, was not measured, even though it shapes everything at sea. And the copilot's authority stops at proposing; whether operators will ever hand it more, and whether they should, is the open question the paper ends on.

None of that dims the shape of the idea. Ocean science needs fleets because no single robot sees the whole ocean, and fleets need a shared picture because no single human can hold six private ones. FleetClaw's bet is that the picture comes first, the AI reads it second, and humans keep the authority while trust is earned. Two weeks in Frohavet suggest that bet is at least worth placing again.

## Sources

- Rogge, Abdelgayed et al., [FleetClaw: An LLM-integrated coordination layer to increase operator situational awareness for heterogeneous robotic fleets with multimodal data sources](https://arxiv.org/abs/2612.16809), arXiv:2612.16809, posted December 10, 2026. Preprint, submitted to IEEE Access.
- My simulation: [fleet_survey_sim.py](fleet_survey_sim.py) and [results.json](results.json), attached to this post. Invented grid and robots; not FleetClaw data.

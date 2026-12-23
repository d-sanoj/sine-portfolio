---
title: "OpenAI says its AI designed a computer brain from a written spec: I built a toy simulator to see one piece of the job"
slug: ai-designed-a-computer-brain
date: 2026-12-23
description: "OpenAI says GPT-Ada designed a RISC-V CPU core that booted Linux in simulation at an estimated 5.0x a reference core; I built a toy CPU simulator in Python to see one piece of the job, instruction scheduling."
tags: [chips, risc-v, cpu-design, gpt-ada, build-story]
cover: img/cover.png
coverAlt: "Title card reading: OpenAI says its AI designed a computer brain. OpenAI says GPT-Ada designed a RISC-V CPU core from a written spec, and it booted Linux in simulation. I built a toy simulator to see one piece of the job. A card labelled the written spec lists run RV64GC instructions, share data by the rules, beat the reference core, stay inside the area limit, with an arrow to a chip labelled CPU core."
---

On December 21, OpenAI announced [Voyager](https://openai.com/index/voyager/), a program that gives a small group of companies and research organisations early access to its newest model, GPT-Ada. Buried in a long list of results — games, robots, forecasting — is the one I keep coming back to. OpenAI says it gave GPT-Ada a written specification and asked it to design a CPU core from scratch. A CPU is the brain of a computer: the part that reads instructions, one after another, and does what they say. A core is one such brain; most modern chips pack several.

According to OpenAI, the design it got back runs the standard 64-bit RISC-V instruction set, boots Linux in simulation, and beats a reference core on every held-out workload (test programs kept back until judging) it was tested on, inside a fixed limit on chip area. Its passing designs averaged an estimated 5.0 times the reference core's throughput — instructions finished per second.

Those are OpenAI's own task and OpenAI's own numbers, and GPT-Ada is invitation-only, so nobody outside can rerun this exact task from what OpenAI has published. That is exactly why I wanted to build something. Not a rival chip, and not a core at all — a toy CPU simulator in Python, small enough to watch one piece of the job: how instructions are scheduled. Designing a CPU turns out to be three jobs wearing one coat, and each job explains a piece of OpenAI's claim, including the piece that deserves a raised eyebrow.

![Diagram titled: The job GPT-Ada was given, in plain words. Three boxes: be correct, run every RV64GC instruction exactly as the rulebook says; share safely, follow the rules for how data is shared across the system; be faster, beat a reference core on every held-out workload, within the area limit. Below: at maximum reasoning effort, OpenAI says 90% of designs met all three, checked in simulation against Spike, a reference simulator, not yet silicon.](img/spec.png)

:::describe
The three criteria OpenAI lists for a passing design: correct execution of the RV64GC instruction set, following the rules for how data is shared across the system, and outperforming the reference core on every held-out workload within a fixed chip-area limit. OpenAI says 90% of GPT-Ada's designs met all three at maximum reasoning effort, verified in simulation against Spike.
:::

# First, the words

RISC-V is an open rulebook for what a CPU must understand. Instead of one company owning the list of instructions, anyone can read the specification and build a core that follows it, the way anyone can build a plug that fits a standard socket. An instruction is one tiny order: add these two numbers, load a value from memory, jump to another part of the program.

The name in OpenAI's announcement, RV64GC, reads left to right. RV64 means the core works with 64-bit numbers, the size modern laptops and phones use. G is shorthand for the general-purpose bundle, mainly: the basic integer instructions plus multiply and divide, atomic operations for safe sharing between cores, and floating-point maths — numbers with decimal points, like 3.14. C adds compressed instructions, shorter spellings of common orders so programs take up less room. Put together, RV64GC is the usual baseline a 64-bit Linux system expects. That last part matters: "boots Linux" is not a party trick, it is evidence the core speaks the full language an operating system needs, not just a toy subset.

Two more terms and we are done. The microarchitecture is the internal layout — how the core organises its work — and OpenAI says it left that choice to the model. RTL, register-transfer level, is the code that describes the circuits: not software that runs on the chip, but a description from which the chip itself is built. GPT-Ada chose the layout and wrote that code.

# Job one: be correct, every single time

My toy simulator models a core with eight registers — scratch pads where the core keeps numbers it is working on — a small memory, and nine kinds of instruction. That is laughably smaller than RV64GC, but the loop at its heart is the real one. Fetch the next instruction. Decode it: work out what it means. Execute it. Repeat. Here it is adding 1 to 10:

![Animation of a toy simulator program listing eight instructions, with the current instruction highlighted in turn, and three registers on the right showing total, counter and one changing as the loop runs, ending with the note that the same three steps, 35 times, give 55.](img/fetch.gif){poster=img/fetch-poster.png}

*Still frame: instruction 3, ADD R1 = R1 + R2, with total at 10, counter at 10, and one at 1. The animation steps through fetch, decode and execute as the loop counts down.*

Thirty-five instructions later the answer is 55, which is correct, and boring, and the whole point. A CPU does not get to be creative. If instruction 3 sometimes adds and sometimes does something else, every program above it — the operating system, your browser, the AI model itself — is built on sand. Correctness is not a score to maximise; it is a contract to never break.

This is why OpenAI's checking method matters more than its headline. It compared each design's behaviour in simulation against Spike, a reference simulator that is trusted to follow the RISC-V rulebook exactly. Feed both the same instructions; if the answers ever disagree, the design is wrong. My toy has the same idea in miniature: the scheduler in the download refuses to let a later instruction overwrite a register before the earlier writer has started, because that would change the answer. Speed tricks are only allowed when they provably keep the same result.

The download is [tiny_cpu.py](tiny_cpu.py), with the measured numbers in [results.json](results.json). Run it and you get the full trace, instruction by instruction. Change the counter from 10 to 100 and it will add 1 to 100. Break a rule — make ADD subtract — and watch every answer above it rot. That fragility is what a real core designer, human or AI, is up against across a huge number of interacting parts.

# Job two: be faster without breaking job one

Here is the part that surprised me when I built it. A simple core does one instruction at a time, in order. But many instructions do not need each other's answers. If one chain of maths is waiting on a slow multiply, a smarter core can skip ahead and do independent work meanwhile, then present the results as if everything happened in order. That is what out-of-order means, and the reference core GPT-Ada had to beat already did it.

![Animation comparing two toy schedulers cycle by cycle. The in-order scheduler starts one instruction at a time and sits waiting while a multiply finishes. The out-of-order scheduler starts two at a time and fills the wait with independent B-chain work. Caption: a cartoon of the rule, B work fills the wait while A multiplies.](img/order.gif){poster=img/order-poster.png}

*Still frame: cycle 3 of the toy schedule. The in-order scheduler is waiting; the out-of-order scheduler is doing B3. The animation highlights each cycle in turn.*

I measured this with two toy schedulers (the part that decides which instruction starts when) over programs of 24 instructions each. In my toy, an add takes one cycle — one tick of the chip's metronome — a load from memory takes two, and a multiply takes three. Those are made-up latencies, labelled as such; the shape of the result is the lesson, not the exact numbers.

![Bar chart of cycles to finish 24 instructions. Independent work: in-order 24 cycles, out-of-order 13, a 1.85 times speedup. Mixed work: 27 against 18, 1.50 times. One dependent chain: 32 against 31, 1.03 times. Caption: a core can only overlap work that does not need the previous answer.](img/results.png)

:::describe
Measured cycles from tiny_cpu.py for 24-instruction programs. Independent work: in-order 1-wide 24 cycles, out-of-order 2-wide 13 cycles, 1.85x. Mixed: 27 against 18, 1.50x. One dependent chain: 32 against 31, 1.03x.
:::

With plenty of independent work, my out-of-order scheduler finished in 13 cycles against 24 — 1.85 times faster, close to the theoretical limit of doing two things at once. With a realistic mix, 18 against 27, exactly 1.50 times. And with one dependent chain, where every instruction needs the previous answer, 31 against 32: almost nothing. No cleverness helps there. The work itself is a queue.

Hold that shape in mind and OpenAI's 5.0x gets more interesting, not less. The reference core was already out-of-order, so GPT-Ada's designs were not winning by discovering the trick in my animation. Throughput, as OpenAI defines it, is instructions completed per cycle multiplied by the estimated maximum clock speed — how fast the metronome can tick before the circuits cannot keep up. A 5.0x average could come from finishing more instructions per cycle, from a much faster estimated clock, or from both. The announcement does not publish the split, the reference core's identity, or the area limit, so from outside we cannot tell which lever did the work. Earlier models scored lower on the same task by OpenAI's account — GPT-6.3 Astra's passing designs averaged 2.1x and GPT-6.2 Astra's 1.6x — so whatever the lever is, it moved a lot in one generation. That is the claim to watch, and it is currently a claim, not a measurement anyone else can repeat.

# Job three: fit in the box, and share the room

The third job is the one with no analogue in my toy, and it is where chip design stops being a puzzle and becomes engineering. Area is physical space on the chip. Every trick that makes a core faster — starting more instructions per cycle, bigger waiting rooms for looking ahead, more units working in parallel — costs area, and area costs money on every chip manufactured. Beating a reference core with unlimited space would be a different, easier task. OpenAI fixed the area budget, which is what makes the comparison mean anything at all.

Sharing is the other half. A real system has several cores and devices reading and writing the same memory. The rules for who sees which update, and in what order, are subtle enough that getting them wrong produces bugs that appear only very rarely. OpenAI lists following those rules as one of its three passing criteria, alongside correctness and speed. My simulator models one core and no sharing at all, which is precisely the gap between a teaching model and a design that boots Linux.

There is a second result worth one paragraph. On the chip-design portion of GDPx, a benchmark from SemiAnalysis that tests spotting design flaws and optimising layout under power and area limits, OpenAI reports GPT-Ada scoring 37.1 in its persistent mode (a long-running agent setting) against 15.6 for Claude Fable 5.2 at maximum reasoning (its highest thinking setting). Different modes, OpenAI's reporting, one benchmark — noted, not settled.

# What this does and does not prove

What it does show, if OpenAI's account holds up, is a change in kind. OpenAI's previous evaluation asked models for relatively simple 32-bit cores. This time the task was a high-performance 64-bit core, the layout was the model's choice, the code was the model's writing, and at maximum reasoning effort 90% of designs passed all three criteria. Chip design is slow, expensive, specialist work; a tool that can draft a correct, fast core from a written spec changes who can attempt custom silicon and how many ideas a team can try. OpenAI also says GPT-Ada's software optimisations could cut a 100 million dollar hardware bill to as little as 28 million for the same traffic, depending on the target generation speed, validated by SemiAnalysis — a separate claim about code for GPUs, the graphics-style chips AI models run on, but the same direction: AI working on the machinery AI runs on.

What it does not prove is just as important. Simulation is not silicon — a manufactured chip you can hold. A design that boots Linux in a simulator has not been manufactured, has not met timing and power limits in a real chip factory, and has not survived the thousand physical checks between RTL code and a chip you can buy. The 5.0x is an estimate built from simulated instructions per cycle and an estimated clock speed, against an unnamed reference, on held-out workloads we cannot see. Access is invitation-only, so independent replication of the exact task is not currently possible from what has been published. None of that makes the result small. It makes it a well-defined claim with named gaps, which is the best kind to track.

My toy simulator will never boot anything. But building it changed how I read the announcement. Correctness is a contract, speed is finding independent work and ticking faster, and both have to fit in a box and share a room. GPT-Ada, by OpenAI's account, did all three at once, nine times out of ten. The day someone outside OpenAI can run the same task and check, this stops being an announcement and becomes a fact about the world. I will be watching for that day — and until then, the download below is the smallest honest look at one piece of the job, ready to break.

# Sources

- OpenAI, [Introducing OpenAI Voyager](https://openai.com/index/voyager/), December 21, 2026 — the RISC-V task, the three criteria, Spike checking, 90% pass rate, 5.0x / 2.1x / 1.6x estimated throughput, GDPx scores, and the hardware-bill claim.
- OpenAI Research index, [openai.com/research/index](https://openai.com/research/index/), listing Introducing OpenAI Voyager dated December 21, 2026.
- [RV32I vs RV64GC: RISC-V Extension Letters Explained](https://thescience360.com/rv32i-vs-rv64gc-risc-v-extensions-explained/) — what RV64, G and C mean, and RV64GC as the usual 64-bit Linux baseline.
- My own toy simulator and measurements: [tiny_cpu.py](tiny_cpu.py) and [results.json](results.json), in this post's folder. Latencies in the toy (add 1 cycle, load 2, multiply 3) are illustrative, not measurements of any real core.

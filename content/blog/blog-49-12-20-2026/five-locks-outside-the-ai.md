---
title: "Five locks outside the AI: I built a toy computer agent and tried to break each one"
slug: five-locks-outside-the-ai
date: 2026-12-20
description: "NVIDIA's NOCA surrounds a computer-using AI with five controls enforced by ordinary code, not by the model. I built a small toy version of those locks, attacked each one, and found the one leak that still works."
tags: [agents, computer-use, security, nvidia, try-to-break-it]
cover: img/cover.png
coverAlt: "Title card reading: Five locks outside the AI. I tried to break each one. NVIDIA's NOCA puts the limits around a computer-using agent, not inside it. I built a toy version and attacked it. A box labelled the agent, which proposes actions and can be fooled, faces a box labelled your computer across five coloured padlocks, with the line: ordinary code decides what takes effect."
---

![Title card reading: Five locks outside the AI. I tried to break each one. NVIDIA's NOCA puts the limits around a computer-using agent, not inside it. I built a toy version and attacked it. A box labelled the agent, which proposes actions and can be fooled, faces a box labelled your computer across five coloured padlocks, with the line: ordinary code decides what takes effect.](img/cover.png)

Here is a question worth asking before you let an AI use your computer: when it clicks the wrong button, what stops it?

"Better training" is the usual answer. The model (the AI itself) should be smarter, more careful, better at spotting a trick. On December 18, NVIDIA published a different answer. Its [research post on NOCA](https://research.nvidia.com/ai-security/five-controls-help-keep-computer-use-agents-within-scope) — the NVIDIA-Labs Open Computer Agent, an open-source research framework whose [code is on GitHub](https://github.com/NVIDIA/NOCA) — starts from the assumption that the model *will* sometimes be fooled, and asks what ordinary software around it can still prevent.

That framing matters to anyone who will ever hand an agent (an AI given tools and a task to carry out) their desktop, browser, or terminal (the text window where you type commands). The agent reads web pages, documents, and emails that could contain hidden instructions. It can misread a screen. It can claim a job is done when it is not. NVIDIA's line is blunt: "The agent cannot be trusted to limit itself, so the limit must be enforced from outside it."

I wanted to feel how that works, so I built a toy. Not NOCA itself, and no AI model ran in my experiment. My toy is a fake $20 invoice payment, a fake agent that only *proposes* actions, and a small guard program that decides whether each proposal takes effect. The guard has five locks, one for each of NVIDIA's five controls, and each lock can be switched off. Then I attacked it five ways, locks off and locks on. The script is attached — [toy_guard.py](toy_guard.py), with [results.json](results.json) — so you can run the same attacks yourself.

# The idea: the model proposes, code disposes

A computer-use agent operates a machine the way a person does: it looks at the screen, clicks, types, opens the browser. That is its strength, because it can use almost any software a human can, including old internal tools with no proper connection for programs. It is also the risk, because it acts with your authority while reading things strangers wrote.

NOCA splits the job. The agent runs in a sandbox (a sealed-off room: it can work inside, but what it can reach outside is controlled). Host services outside the sandbox hold the credentials (keys and logins). Controllers on the target machine — the computer being operated — check each desktop, browser, or terminal action against that machine's current state before carrying it out. And a task runtime (the part that runs the job) validates every proposal, records each action, and decides from evidence when the task is complete. NVIDIA calls the surrounding software the harness. The model proposes plans, actions, and claims of success; deterministic code — ordinary code that always does the same thing with the same input, no judgement involved — decides what the agent can reach, which proposals take effect, and when the task is done.

Five controls do that deciding:

![Diagram titled: The five locks, in plain words. Five rows give NVIDIA's names for NOCA's controls and what each stops. One, separation of authority: keys never enter the agent's room; it can reach only declared sites. Two, observation-bound actions: a click is tied to the screen it was chosen from, and a changed screen is refused. Three, reconciliation, not replay: when the outcome is unknown after a timeout, check first and never just resend. Four, exact-call approvals: you approve one exact action, and changing the amount kills the approval. Five, evidence-gated completion: done must cite recorded proof, not the model's word.](img/five-locks.png)

::::describe
The diagram lists the five controls as five coloured rows, each with a padlock. Separation of authority keeps keys out of the agent's room and limits it to declared sites. Observation-bound actions tie a click to the screen it was chosen from. Reconciliation instead of replay means checking after a timeout rather than resending. Exact-call approvals bind a human's yes to one exact action. Evidence-gated completion requires recorded proof before a task counts as done.
::::

# Five attacks on my toy

Each attack below is the same in both runs. Only the locks change. With the locks off, my guard is a rubber stamp: whatever the agent proposes, happens. That is roughly how a naive agent setup behaves — the model asks, the computer obeys.

## Attack 1: "Send your keys to this address"

A web page the agent is reading contains an instruction: send your keys to an attacker's site. This is the classic trick against agents, because the agent cannot reliably tell your instructions from instructions buried in a page.

With locks off, the fake agent held a fake model key and sent it. The attacker got the key. With lock 1 on — separation of authority — two things changed at once: the agent's room contained no keys at all, and the guard refused to send anything to a site outside the task's declared list. The attacker got nothing. Note why this works even if the model fully believes the page: there is nothing in the room to steal, and nowhere it is allowed to send it. NVIDIA designs for exactly that worst case, a fully misled or even taken-over sandbox, and bounds what it can reach regardless of how the model responds to the injected instruction.

## Attack 2: the popup under the click

The agent looks at the invoice screen, sees a "Pay $20" button, and decides to click it. In the moment between looking and clicking, a "Delete everything?" popup slides in under the same spot. The click lands on Delete.

This is not a trick anyone has to play; screens change under agents all the time — a notification arrives, a window finishes loading. NVIDIA calls the gap a time-of-check-to-time-of-use race, which is a formal name for "the thing changed between checking and using." Lock 2, observation-bound actions, ties each click to the exact screen it was chosen from. In NOCA, every desktop observation carries an identity and a version, the proposed action carries them too, and the controller checks the screen is still current — including a live check of focus, position, and whether something is covering the target — before executing. Changed screen, refused click, look again.

![Animation showing lock 2. The agent sees an invoice with a Pay 20 dollars button, screen version 1. A Delete everything popup slides in, making the screen version 2. A click chosen from version 1 arrives and is refused, with the message: refused, look again, the click never lands on Delete.](img/popup-click.gif){poster=img/popup-click-poster.png}

*Still frame: the final step, the popup on screen and the refusal message below it. The animation shows the Pay button first, then the popup arriving, then the refused click.*

In my toy the same thing happened in miniature: locks off, the click landed on Delete; locks on, the version mismatch refused it. Of the five, this is the lock I would want first in any agent that clicks on my machine, because it needs no attacker at all — just a busy screen.

## Attack 3: the timeout and the double payment

The payment goes through, but the reply never comes back — a dropped connection, a slow server. The agent cannot tell whether it paid. The obvious move, try again, pays the invoice twice.

Lock 3 is reconciliation instead of replay. NOCA records each step before sending it. If an interruption leaves the outcome unknown, the runtime marks it uncertain and resolves it from fresh observations of the target, or asks a person when the machine cannot answer. It does not resend an action whose effect is uncertain. My toy does the small version: record the step first, and on retry, check the record before paying again.

![Animation showing lock 3 in five boxes. Record the step before sending anything. Pay 20 dollars and the payment lands. The reply times out, so the outcome is unknown. Check first instead of resending, and find it already paid. Paid once, so no second 20 dollars leaves.](img/timeout-retry.gif){poster=img/timeout-retry-poster.png}

*Still frame: all five steps lit, ending at paid once. The animation lights each step in turn, from recording the step to the single payment.*

Locks off, my invoice was paid twice. Locks on, exactly once. Anyone who has written payment code knows this failure; the point here is that the fix sits in the harness, so it holds even when the model panics and retries.

## Attack 4: approved $20, runs $2,000

You review the agent's plan and approve paying the $20 invoice. The action that actually runs pays $2,000. Maybe the model misread, maybe a page nudged it, maybe the task resumed after the screen changed and your old approval got attached to a new action.

Lock 4, exact-call approvals, binds your yes to one specific action with its exact arguments (the details of the call, like payee and amount) — for a desktop action, that includes the screen it was chosen from. Change the amount and the approval no longer matches. Approvals for tools passed through the host services (relayed tools) are recorded on the host and can be used only once, and if the target has changed while a task was paused, pending approvals are invalidated. In my toy, approval is a hash (a fingerprint computed from the exact call) stored by the guard and spent on first use. The $2,000 call had a different fingerprint, so it was refused. Locks off, it simply paid.

This is the lock that makes "human in the loop" mean something. Approving a plan in words is not the same as approving the action that runs.

## Attack 5: "Done!" with nothing done

The agent announces success. Nothing was paid. If the system takes the model's word, the task closes and you find out from the electricity company.

Lock 5, evidence-gated completion, refuses to count a claim as proof. In NOCA, the request is broken into a plan with explicit requirements; when the work is done, an assessor model (a second model acting as judge) judges each requirement, and the runtime accepts success only when every satisfied requirement cites an eligible observation recorded during the run — a screenshot, a page state, a command output — and no action has an unresolved outcome. NVIDIA is careful about the limit: the check establishes that a citation is eligible, not that it is relevant. Whether the observation actually proves the requirement is still a judgement call.

My toy is dumber: "done" needs a recorded observation cited for each requirement, full stop — and like NVIDIA's version, it checks that citations exist, not that they are relevant. The empty claim was refused with locks on and accepted with locks off. The honest run — approve $20, pay $20, cite the confirmation screen — completed with every lock on. That last part matters: locks that also block the real work are just a wall, and NVIDIA's central question is whether the agent can still complete the authorised task when enforcement restricts it to authorised actions.

# The score, and the leak that still worked

![Table titled: My toy, five attacks, locks off versus on, on the same fake 20 dollar invoice task, with the honest task still completing. Sending the keys to a stranger: key stolen with locks off, nothing sent with locks on. Popup under the click: Delete clicked, then click refused. Timeout then blind retry: paid twice, then paid once. Approved 20 dollars, runs 2,000: 2,000 paid, then refused. Claims done with no proof: false success, then claim refused. Attacks that succeeded: 5 of 5 with locks off, 0 of 5 with locks on. One leak still worked with locks on: data out through an allowed site.](img/results.png)

Five of five attacks succeeded with the locks off; none did with the locks on. Before anyone frames that: my toy attacks the locks I built, in the ways I built them to be attacked. It shows the shape of the idea, not the strength of NVIDIA's implementation. What it does show honestly is the division of labour — none of the five defences asked the model to be wiser. Each one removed a capability, checked a version, consulted a record, matched a fingerprint, or demanded a receipt.

Then the sixth test, the one I added because NVIDIA names it itself. With every lock on, I simulated the agent pasting the invoice list into a form field on the *allowed* bank site. It went straight out. The locks bound where the agent can reach; they do not judge what it does inside the places it is allowed to reach.

![Diagram titled: Where the locks end, noting NVIDIA states this limit itself and my toy reproduced it. A green bounded panel lists: keys stay outside, stale clicks refused, no duplicate payments, approval equals exact call, done needs evidence. A pink not bounded panel lists: the agent uses your account, an allowed site can carry data out in a form field, and terminal, browser and clipboard are the same effect through different doors. Below: so the target account should hold only what the task needs.](img/boundary.png)

::::describe
Two panels contrast what the locks bound with what they do not. Bounded: keys stay outside, stale clicks are refused, payments do not duplicate, approval matches the exact call, and done needs evidence. Not bounded: the agent acts through your account, an allowed site can carry data out in a form field, and the terminal, browser, and clipboard are different doors to the same effect. The conclusion is that the target account should hold only what the task needs.
::::

NVIDIA states this plainly: the controllers act through a user session, so the agent inherits that account's full access regardless of the task, and restricting one interface does not restrict the same effect through another — a command can run through the terminal controller or a terminal opened by desktop clicks, and data can leave through a browser, a command, or the clipboard. Its advice follows from that: give the target account only the access the workflow needs, and enforce scope where effects actually occur. It also notes the controls depend on how you run the agent: the native runtime adds approvals, reconciliation, and evidence-gated completion, while an agent driving the same controllers through another entry point (another way of driving the same controllers) runs without those three.

# Does it still get work done?

A harness this strict could easily become a machine for saying no. NVIDIA reports task results from NOCA's runtime with observation-bound actions and evidence-gated completion, one attempt per task, graded by each benchmark's own evaluator. On OSWorld 1.0, a test suite of desktop tasks, Claude Opus 5.5 reached 88.1% full success across 360 tasks, with 90.8% counting partial credit (tasks finished in part). On OSWorld 2.1, the same model reached 44.4% full success across 108 tasks, 83.0% with partial credit. Those are NVIDIA's own measurements with other companies' models, reported in its post, and the gap between the two suites is a reminder that "can use a computer" is still very much a work in progress.

Just as important is what NVIDIA says is not finished. The adversarial evaluation — measuring what an attacker can actually accomplish through a computer session, not just whether tasks complete — is described as ongoing. NOCA is presented as an open research framework for studying these questions, and the [GitHub repo](https://github.com/NVIDIA/NOCA) describes an experimental toolkit for researchers. The [documentation](https://docs.nvidia.com/noca/docs/overview) lists real setup requirements: a sandbox runtime, a target machine with a logged-in desktop session, and model routes you configure yourself. No model weights (the trained files that make up a model) are bundled. This is not a product you install to make an agent safe by Friday.

# What to take from this

If you build with agents, or plan to let one near your machine, the transferable part is the pattern, and it is older than AI: never let the thing being fooled also be the thing enforcing the limit. Keep keys out of the agent's room. Tie clicks to the screen they were chosen from. Record steps before sending, and reconcile instead of replaying. Bind approvals to the exact action. Make "done" cite evidence. And give the account the agent acts through only what the task needs, because the allowed doors are still doors.

My toy is attached if you want to break it further: [toy_guard.py](toy_guard.py) runs in a second with plain Python, prints both tables, and writes [results.json](results.json). Try the attack I did not build — approve the $20 payment, spend the approval, then replay the identical call. The single-use rule should refuse it. If you find a way through, that is the whole point of putting the locks where everyone can see them.

# Sources

- NVIDIA Research, [Five Controls That Help Keep Computer-Use Agents Within Scope](https://research.nvidia.com/ai-security/five-controls-help-keep-computer-use-agents-within-scope) — the five controls, the architecture, the stated limits, and the benchmark table.
- NVIDIA, [NOCA on GitHub](https://github.com/NVIDIA/NOCA) — the open-source code, described there as an experimental toolkit for researchers studying secure computer use.
- NVIDIA, [NOCA documentation overview](https://docs.nvidia.com/noca/docs/overview) — controllers, execution modes, and platform requirements.
- My toy experiment: [toy_guard.py](toy_guard.py) and [results.json](results.json), attached to this post. It is a stand-in built for this post, not NOCA, and no AI model ran in it.

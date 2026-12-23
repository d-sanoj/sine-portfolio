#!/usr/bin/env python3
"""
A tiny computer brain you can watch think.

Written for the sanoj.dev post of 2026-12-23 about GPT-Ada designing a
RISC-V CPU core. This is a teaching toy, not a RISC-V core: 8 registers,
a small memory, and nine instruction kinds. It exists so you can see the
three jobs every CPU core designer has to get right:

  1. fetch-decode-execute: read an instruction, work out what it means,
     do it, repeat;
  2. correctness: the same program must always give the same answer;
  3. speed: how many instructions finish per clock cycle (one tick of
     the chip's metronome), which depends on how much independent work
     the core can find.

Run it:  python3 tiny_cpu.py
It prints a step-by-step trace of a program that adds 1..10, then
measures clock cycles for two toy cores -- one that issues instructions
strictly in order, one at a time, and one that can issue two per cycle
and skip ahead to independent work (a cartoon of "out-of-order").
"""
import json

# ---------------------------------------------------------------- part 1
# The tiny CPU itself: registers, memory, fetch-decode-execute.

class TinyCPU:
    def __init__(self, program, memory=None):
        self.program = program          # list of (op, a, b, c) tuples
        self.regs = [0] * 8             # R0..R7, the core's scratch pads
        self.mem = list(memory or [0] * 16)
        self.pc = 0                     # program counter: next instruction
        self.output = []
        self.trace = []

    def step(self):
        op, a, b, c = self.program[self.pc]
        before = list(self.regs)
        text = describe(op, a, b, c)
        nxt = self.pc + 1
        if op == "SET":                 # Ra = number c
            self.regs[a] = c
        elif op == "ADD":               # Ra = Rb + Rc
            self.regs[a] = self.regs[b] + self.regs[c]
        elif op == "SUB":               # Ra = Rb - Rc
            self.regs[a] = self.regs[b] - self.regs[c]
        elif op == "MUL":               # Ra = Rb * Rc
            self.regs[a] = self.regs[b] * self.regs[c]
        elif op == "LOAD":              # Ra = memory[Rb + c]
            self.regs[a] = self.mem[self.regs[b] + c]
        elif op == "STORE":             # memory[Rb + c] = Ra
            self.mem[self.regs[b] + c] = self.regs[a]
        elif op == "JNZ":               # if Ra != 0, jump to instruction c
            if self.regs[a] != 0:
                nxt = c
        elif op == "OUT":               # print Ra
            self.output.append(self.regs[a])
        elif op == "HALT":
            self.trace.append((self.pc, text, before, list(self.regs)))
            return False
        else:
            raise ValueError(f"unknown instruction {op}")
        self.trace.append((self.pc, text, before, list(self.regs)))
        self.pc = nxt
        return True

    def run(self, max_steps=10000):
        for _ in range(max_steps):
            if not self.step():
                return self.output
        raise RuntimeError("program did not halt")


def describe(op, a, b, c):
    if op == "SET":   return f"SET  R{a} = {c}"
    if op == "ADD":   return f"ADD  R{a} = R{b} + R{c}"
    if op == "SUB":   return f"SUB  R{a} = R{b} - R{c}"
    if op == "MUL":   return f"MUL  R{a} = R{b} * R{c}"
    if op == "LOAD":  return f"LOAD R{a} = memory[R{b} + {c}]"
    if op == "STORE": return f"STORE memory[R{b} + {c}] = R{a}"
    if op == "JNZ":   return f"JNZ  if R{a} != 0 jump to {c}"
    if op == "OUT":   return f"OUT  print R{a}"
    if op == "HALT":  return "HALT stop"
    return op


# Add 1 + 2 + ... + 10. R1 = running total, R2 = counter, R3 = the number 1.
SUM_PROGRAM = [
    ("SET", 1, 0, 0),    # 0: total = 0
    ("SET", 2, 0, 10),   # 1: counter = 10
    ("SET", 3, 0, 1),    # 2: one = 1
    ("ADD", 1, 1, 2),    # 3: total = total + counter
    ("SUB", 2, 2, 3),    # 4: counter = counter - 1
    ("JNZ", 2, 0, 3),    # 5: repeat while counter != 0
    ("OUT", 1, 0, 0),    # 6: print total
    ("HALT", 0, 0, 0),   # 7: stop
]

# ---------------------------------------------------------------- part 2
# How fast? Two toy schedulers over a straight-line instruction list.
# Each instruction: (name, destination register or None, [source registers],
# latency in cycles -- how long until its result is ready to use).

LATENCY = {"ADD": 1, "SUB": 1, "MUL": 3, "LOAD": 2, "SET": 1}


def schedule(instructions, width, out_of_order):
    """Return (cycles, issue_cycle_per_instruction).

    width: how many instructions may start in one cycle.
    out_of_order: if False, instructions must start in program order
    (a later one waits behind an earlier stalled one); if True, any
    instruction whose inputs are ready may start.
    An instruction may start in cycle t if every source register's
    producer started at or before t - its latency. Rewriting a register
    also waits for the previous writer of that register (so the final
    answer is the same either way -- that is the correctness rule).
    """
    n = len(instructions)
    start = [None] * n
    ready_at = {}       # register -> cycle its current value is usable
    last_writer = {}    # register -> index of last instruction writing it
    cycle = 0
    remaining = set(range(n))
    while remaining:
        started_this_cycle = 0
        # In-order core: only the earliest unstarted instruction is a
        # candidate, repeatedly. Out-of-order: scan all, oldest first.
        candidates = sorted(remaining)
        if not out_of_order:
            candidates = candidates[:1]
        progressed = True
        while progressed and started_this_cycle < width:
            progressed = False
            for i in list(candidates):
                if started_this_cycle >= width:
                    break
                name, dest, srcs = instructions[i]
                deps_ready = all(
                    ready_at.get(r, 0) <= cycle and all(
                        start[j] is not None
                        for j in range(i) if instructions[j][1] == r)
                    for r in srcs)
                # A rewrite must not overtake any earlier writer of the
                # same register, started or not.
                writer_ok = dest is None or all(
                    start[j] is not None
                    for j in range(i) if instructions[j][1] == dest)
                if deps_ready and writer_ok and i in remaining:
                    start[i] = cycle
                    remaining.discard(i)
                    started_this_cycle += 1
                    progressed = True
                    if dest is not None:
                        ready_at[dest] = cycle + LATENCY[name]
                        last_writer[dest] = i
                    if not out_of_order and remaining:
                        candidates = [min(remaining)]
        cycle += 1
        if cycle > 10000:
            raise RuntimeError("scheduler stuck")
    # Total cycles: last result ready.
    total = max(start[i] + LATENCY[instructions[i][0]] for i in range(n))
    return total, start


def independent_program():
    """24 instructions, four independent chains of adds and multiplies.
    Plenty of parallel work for a core that can look ahead."""
    ins = []
    for chain in range(4):
        base = chain * 2
        ins.append(("SET", base, []))
        ins.append(("SET", base + 1, []))
    for round_ in range(4):
        for chain in range(4):
            base = chain * 2
            op = "MUL" if round_ == 1 else "ADD"
            ins.append((op, base, [base, base + 1]))
    return ins


def dependent_program():
    """24 instructions in one chain: each needs the previous answer.
    No core can parallelise this; it is the floor."""
    ins = [("SET", 0, []), ("SET", 1, [])]
    for i in range(22):
        op = "MUL" if i % 5 == 4 else "ADD"
        ins.append((op, 0, [0, 1]))
    return ins


def mixed_program():
    """24 instructions: a dependent chain with independent work mixed in,
    the shape real programs usually have."""
    ins = [("SET", 0, []), ("SET", 1, []), ("SET", 2, []), ("SET", 3, [])]
    for i in range(10):
        ins.append(("ADD", 0, [0, 1]))          # chain A
        ins.append(("MUL" if i % 3 == 2 else "ADD", 2, [2, 3]))  # chain B
    return ins


if __name__ == "__main__":
    cpu = TinyCPU(SUM_PROGRAM)
    out = cpu.run()
    print("Adding 1..10, one instruction at a time:")
    for pc, text, _before, after in cpu.trace:
        print(f"  step at instruction {pc}: {text:<28} registers={after}")
    print(f"Output: {out}  ({len(cpu.trace)} instructions executed)")
    print()
    results = {}
    for label, program in [("independent", independent_program()),
                           ("mixed", mixed_program()),
                           ("dependent", dependent_program())]:
        in_order, _ = schedule(program, width=1, out_of_order=False)
        ooo, _ = schedule(program, width=2, out_of_order=True)
        results[label] = {
            "instructions": len(program),
            "in_order_1_wide_cycles": in_order,
            "out_of_order_2_wide_cycles": ooo,
            "speedup": round(in_order / ooo, 2),
        }
        print(f"{label:>12}: {len(program)} instructions, "
              f"in-order 1-wide = {in_order} cycles, "
              f"out-of-order 2-wide = {ooo} cycles "
              f"({in_order / ooo:.2f}x)")
    results["sum_output"] = out
    results["sum_instructions_executed"] = len(cpu.trace)
    with open("results.json", "w") as f:
        json.dump(results, f, indent=2)
    print("\nWrote results.json")

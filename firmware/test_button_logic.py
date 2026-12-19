#!/usr/bin/env python3
"""
Laptop-side sanity test for firmware/code.py - no hardware needed.

It pulls the real Button class and key tables out of code.py, stubs the
CircuitPython modules, and feeds fake pin readings to check debounce, hold to
repeat, the 1x long press and the reset recipes.  Run it after editing code.py:

    python3 firmware/test_button_logic.py
"""

import os
import sys
import types

HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "code.py")).read()

# --- fake CircuitPython hardware -------------------------------------------
class FakeIO:
    def __init__(self, pin): self.pin = pin; self.value = True   # pull-up = not pressed
    def switch_to_input(self, pull=None): pass

def Pin(name): return types.SimpleNamespace(name=name)

board = types.SimpleNamespace(D0=Pin("D0"), D1=Pin("D1"), D2=Pin("D2"), LED_BLUE=Pin("LED"))
digitalio = types.SimpleNamespace(DigitalInOut=FakeIO, Pull=types.SimpleNamespace(UP=1))

# --- pull the constants + Button class out of the real firmware ------------
class KC:
    def __init__(self, name): self.name = name
class Keycode: pass
for _n in ("SHIFT", "PERIOD", "COMMA", "D", "S", "R", "SPACEBAR"):
    setattr(Keycode, _n, KC(_n))

chunk = src[src.index("SHIFT_PERIOD ="):src.index("# ----------------------------- bluetooth")]
ns = {"digitalio": digitalio, "board": board, "Keycode": Keycode,
      "time": __import__("time"), "random": __import__("random")}
exec(chunk, ns)

DEBOUNCE, HOLD_DELAY, REPEAT, RESET_HOLD = ns["DEBOUNCE"], ns["HOLD_DELAY"], ns["REPEAT"], ns["RESET_HOLD"]
Button, buttons = ns["Button"], ns["buttons"]
b_slower, b_pause, b_faster = buttons
print("constants:", DEBOUNCE, HOLD_DELAY, REPEAT, RESET_HOLD)

def run(b, io, t0, t1, step=0.01):
    """feed pin state over [t0,t1); return list of events"""
    evs = []
    t = t0
    while t < t1:
        evs.append((round(t, 3), b.poll(t)))
        t += step
    return [(t, e) for t, e in evs if e]

# 1. speed button: press at 0.0, release at 1.4  -> 1 press + repeats
b_slower.io.value = False            # pressed
ev = run(b_slower, None, 0.0, 1.4)
print("speed hold events:", ev)
assert ev[0][1] == 1 and ev[1][1] == 2, "speed: press then repeat"
gaps = [round(b[0] - a[0], 2) for a, b in zip(ev[1:], ev[2:])]
print("  repeat gaps:", gaps)
b_slower.io.value = True             # released
ev = run(b_slower, None, 1.4, 1.6)
assert ev == [], ev
print("  released ->", ev)

# 2. pause button: short press -> only a fresh press, no long press
b_pause.io.value = False
ev = run(b_pause, None, 2.0, 2.6)
print("pause short:", ev)
assert [e for _, e in ev] == [1], ev
b_pause.io.value = True
run(b_pause, None, 2.6, 2.7)

# 3. pause button: long press -> 1 (pause) then 3 (reset) exactly once
b_pause.io.value = False
ev = run(b_pause, None, 3.0, 5.5)
print("pause long:", ev)
assert [e for _, e in ev] == [1, 3], ev
assert abs(ev[1][0] - ev[0][0] - RESET_HOLD) < 0.03, ev
b_pause.io.value = True
run(b_pause, None, 5.5, 5.6)

# 4. bounce: three quick toggles inside the debounce window -> one press only
b_faster.io.value = False; run(b_faster, None, 6.000, 6.010)
b_faster.io.value = True;  run(b_faster, None, 6.010, 6.015)
b_faster.io.value = False
ev = run(b_faster, None, 6.015, 6.10)
print("bounce:", ev)
assert [e for _, e in ev] == [1], ev
b_faster.io.value = True; run(b_faster, None, 6.1, 6.2)

# 5. reset recipes
RESET = ns["RESET"]
for i, r in enumerate(RESET):
    print(f"mode {i} reset: {len(r)} steps ->", [ "+".join(k.name for k in step) for step in r ][:5], "... +" + "+".join(k.name for k in r[-1]) if len(r) > 5 else "")
assert len(RESET[0]) == 12 and len(RESET[1]) == 11 and len(RESET[2]) == 1
assert RESET[2][0][0].name == "R"

# 6. the speed ladder: 1x is rung ONE_X, and the floor walk reaches rung 0
assert ns["N_RUNGS"] == 8 and ns["ONE_X"] == 3, (ns["N_RUNGS"], ns["ONE_X"])
assert ns["FLOOR_WALKS"] >= ns["N_RUNGS"] - 1, "not enough slower presses to reach the floor"
print("ladder: rung %d = 1x, %d rungs, floor walk %d" % (ns["ONE_X"], ns["N_RUNGS"], ns["FLOOR_WALKS"]))

# 7. random target: always a valid rung, never the same, always >= 0.5x away
pick_target = ns["pick_target"]
min_gap = ns["RANDOM_MIN_RUNGS"]           # 2 rungs = 0.5x
assert min_gap == 2
seen = set()
for cur in range(ns["N_RUNGS"]):
    for _ in range(400):
        k = pick_target(cur)
        assert 0 <= k < ns["N_RUNGS"], (cur, k)
        assert abs(k - cur) >= min_gap, (cur, k)
        seen.add((cur, k))
print("random target ok: %d distinct (from,to) pairs, min swing %.2fx" % (
    len(seen), min_gap * ns["RUNG_STEP"]))
print("ALL OK")

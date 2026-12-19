# When the box arrives — bring-up checklist

Tick these in order. Each one is small, and the first two decide whether the
print or the firmware needs a tweak before you spend an evening on it.

## 0. Unbox and measure (10 min)

- [ ] **Button barrel diameter** (the part that goes through the panel).
      Model hole is **Ø56 mm**. Smaller barrel (50–55) still works — bezel hides
      the gap; bigger → re-export with `-D button_hole=<measured>`.
- [ ] **Button depth below the panel** (bezel face to the bottom of the
      microswitch). Case gives **46 mm** of clear room. Deeper → raise `Hf`/`Hb`
      and re-export.
- [ ] **Battery size** — up to ~50 × 35 × 9 mm fits in the floor bay.
- [ ] Confirm the battery is marked **3.7 V, 500–1000 mAh, with protection**.
- [ ] XIAO: check it has a **USB-C socket** and the tiny **reset button** beside it.

## 1. Print (an afternoon)

- [ ] `enclosure/stl/body_60mm_buttons.stl` — PETG, 0.2 mm, 4 perimeters,
      25 % gyroid, **supports: touching build plate only**.
      Snap out the thin support that grows to the board shelf inside.
- [ ] `enclosure/stl/base_plate.stl` — flat, same settings.
- [ ] `enclosure/stl/bumper_tpu.stl` — TPU, no supports (optional but worth it).
- [ ] Test-fit: push one button through its hole. It should click in and not
      spin freely once the ring/nut is on.

## 2. Firmware (15 min, with a computer + USB-C **data** cable)

- [ ] Double-press reset → `XIAO-SENSE` drive appears → drag the CircuitPython
      `.uf2` (from circuitpython.org, board = Seeed XIAO nRF52840 Sense).
- [ ] `pip install circup && circup install adafruit_ble adafruit_hid`
      (or copy both folders + deps into `CIRCUITPY/lib/`).
- [ ] Copy `firmware/code.py` to the root of `CIRCUITPY`.
- [ ] Blue LED should blink slowly 1×/s → advertising as **BigButtons**.
- [ ] (On the laptop, optional) `python3 firmware/test_button_logic.py` → `ALL OK`.

## 3. Wire and test on the bench (20 min)

- [ ] Solder three wires to the XIAO: `D0`, `D1`, `D2` (left, middle, right),
      and one to `GND`.
- [ ] Each button: `COM` → GND, `NO` → its pin. Ignore the LED and the third tab.
- [ ] Battery: snip its plug, red → `BAT+`, black → `BAT−`; slide switch in
      series with the red lead. **Never solder to the cell's tabs.**
- [ ] Plug USB-C, pair **BigButtons** on the iPad, open YouTube **in Safari**
      (Accelerate on + allowed for youtube.com), press each button.
- [ ] Hold left + right 2 s → blue blinks 1/2/3 = mode (`both` is the default: 1 blink).
- [ ] Hold middle 1.2 s → speed should snap back to 1×.
- [ ] Hold middle + left 1.2 s → video jumps to a random speed at least 0.5× away
      from the current one; blue double-blinks; play/pause state unchanged.
- [ ] Hold middle + right 1.2 s → blue triple-blinks, then pulses once a second;
      a new random speed every 30 s. Press any button → cycle stops (LED steady).
- [ ] Unplug USB — the board should still run on battery (blue LED blinks).

## 4. Build it for real (30 min)

- [ ] Buttons in from the front, retaining ring/nut on, **thin bead of hot glue**
      around each ring so it can't unscrew.
- [ ] Switch in its slot on the left wall, drop of hot glue.
- [ ] XIAO on the rear shelf, USB-C end facing the back wall window, foam tape /
      dab of hot glue.
- [ ] Battery taped down **and** taped over; service loop in every wire; nothing
      taut or crossing the rim.
- [ ] Base plate in the rabbet, **8 × M3 × 12** screws, finger-tight + quarter turn.
- [ ] Bumper stretched on; check the USB-C plug still goes in and the switch
      actuator is reachable.
- [ ] Shake test: no rattle. Waist-height corner drop onto a rug: still works,
      no cracks, no loose button.

## When you pick this back up

Things worth telling me so I can tune the next step: the measured barrel
diameter and depth, which iPad + iPadOS version, whether Accelerate's shortcut
triggered on the first try, and whether the hold-to-1× landed on the right
speed (if not, the `WALK_TO_1X` counts in `code.py` may need adjusting for your
version of the player).

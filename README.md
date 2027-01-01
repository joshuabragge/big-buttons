# Big Buttons — a 3-button Bluetooth video remote

Three big arcade buttons that talk to an iPad or a computer as a plain
**Bluetooth keyboard** — for a kid who wants to steer video speed without
fighting a touchscreen.

![the case](enclosure/images/body_iso.png)

![wiring](wiring/wiring.png)

| Button | Colour | Sends (default mode) | What it does |
|---|---|---|---|
| left | orange | `Shift`+`,` **and** `S` | slow the video down |
| middle | green | media **Play/Pause** key | play / pause |
| right | blue | `Shift`+`.` **and** `D` | speed the video up |

One remote, two "languages", sent together on every press:

- **YouTube's own desktop shortcut** (`Shift`+`.` / `Shift`+`,`) - works on any
  computer, in any browser, with no setup.
- **The Accelerate for Safari shortcuts** (`D` / `S`) - the only thing that
  works on the iPad, since the iPad YouTube app and mobile web player ignore
  speed keystrokes.

Play/pause is the standard **media key**, which works in all three places
(computer YouTube, Safari + Accelerate, and the YouTube iPad app).

### Gestures

The same three buttons do more than one job when held:

| Gesture | What it does |
|---|---|
| press left / right | one speed step slower / faster |
| hold left / right | keeps stepping, slowly (speed ramps) |
| press middle | play / pause |
| **hold middle ~1.2 s** | back to **1×** |
| **hold middle + left ~1.2 s** | **random jump** — one new speed, at least **0.5×** away from the current one |
| **hold middle + right ~1.2 s** | **random cycle** — jumps to a random speed *now*, then a new random speed every **30 s** (each at least 0.5× from the one before). **Any button press stops it** — and still does its normal job. Blue LED pulses once a second while it runs |
| hold left + right ~2 s | cycle key mode (pre-existing) — blue LED blinks 1 / 2 / 3 |

The two random chords undo the pause that pressing *middle* caused, so
play/pause ends up exactly as it was before the chord. Both land on an exact
speed: the firmware walks the player down to the slowest rung (0.25×) and then
up to the chosen one, so it doesn't matter where the speed was before.

*One caveat:* the firmware keeps its own note of "which rung we're on" to enforce
the ≥0.5× swing. If someone changes the speed by hand on screen, that note is
stale and the swing is only approximate until the next reset or random jump.

The ladder (8 rungs, 0.25× → 2.0×, step 0.25×) and the 30 s period are constants
at the top of `code.py` (`RUNG_MIN`, `RUNG_STEP`, `N_RUNGS`, `RANDOM_PERIOD`,
`RANDOM_MIN_RUNGS`) — change them there if a player's speed list is different.

Everything is in this folder:

```
CHECKLIST.md                     step-by-step for when the parts arrive
README.md                        this guide
firmware/code.py                 CircuitPython firmware for the XIAO
firmware/test_button_logic.py    laptop-side test for the button logic (no hardware)
shopping-canada.md               where to buy the parts in Canada
wiring/wiring.png                wiring diagram  (drawing: wiring/make_wiring.py)
enclosure/xiao_button_box.scad   parametric OpenSCAD source for the case
enclosure/stl/                   ready-to-slice STLs (body, base plate, optional TPU bumper)
enclosure/images/                renders of the case
```

Licence: MIT (see `LICENSE`). Built for one kid; copy it, change it, print it.

---

## 1. Parts

| Qty | Part | Notes |
|---|---|---|
| 1 | **Seeed XIAO nRF52840** (Sense version also fine) | Tiny BLE board, USB-C, built-in LiPo charger, BAT pads. ~$14–16 in Canada. |
| 3 | **60 mm arcade buttons** with microswitch | The big chunky ones. Get a *normally open* microswitch (3 tabs: COM, NO, NC). Sanwa OBSF-60 style or the cheap clones both work. |
| 1 | **3.7 V LiPo, 500–1000 mAh**, with protection circuit | Up to about 50 × 35 × 9 mm sits comfortably in the bay. Must be a single cell (3.7 V nominal) with its own protection PCB. **No charger needed** — the XIAO charges it. The board has a 2-pin **1.25 mm** battery socket and BAT+/− solder pads; most hobby LiPos come with the bigger JST-PH 2.0 plug, so the easy path is to snip the plug off and solder the leads to BAT+/−. |
| 1 | **Slide switch** (e.g. SS-12D00G3) | Real on/off switch — the XIAO has no power button. |
| 8 | **M3 × 12 screws** | Self-tap into the printed bosses (4 corners + 4 between the buttons). |
| – | 24 AWG wire, double-sided tape, hot glue | |
| – | **TPU filament** (optional) for the stretch-on bumper | Any 95A TPU; a 10 m sample is plenty. PETG or PLA for the rest. |

You also need: soldering iron, small screwdriver, USB-C data cable, a computer
to flash the board, and a 3D printer.

**Buying in Canada?** `shopping-canada.md` has links, prices and stock for each
part (RobotShop.ca, Amazon.ca, DigiKey.ca), and `CHECKLIST.md` walks through
unboxing → printing → flashing → assembling.

> The buttons come with LEDs and a resistor. You can ignore the LED and wire the
> switch only — that's what the diagram does. (If you want them lit, wire the
> LED + resistor from 3V3 through a switch to GND, but it isn't needed.)

## 2. Print the case

Files in `enclosure/stl/`:

- `body_60mm_buttons.stl` — the shell, **already flipped** so the button panel
  sits on the print bed (printed upside down). 4 mm walls, 4 mm panel, two
  stiffening ribs under the panel, 8 screw bosses, a slot for the on/off switch
  in the left wall.
- `base_plate.stl` — flat lid, 4 mm, screws on with 8 screws. Sits in a rabbet,
  so the seam is hidden and the edge is supported all the way round.
- `bumper_tpu.stl` — optional stretch-on boot in TPU: wraps 14 mm up all four
  sides, has a lip that hooks under the plate (it doubles as feet), and is
  notched for the USB-C window and the switch.
- `body_45mm_buttons.stl` — same shell for smaller 45 mm buttons (no engraved icons).
- `button_adapter_ring.stl` — 3 needed if you use a body printed with the old
  Ø56 holes: each ring presses/glues into a big hole and reduces it to the
  Ø25 neck hole (regenerate with `part='adapter'` if you changed `button_hole`).
- `button_enclosure.stl` — optional protective cup around each button
  (print 3, PETG, flat). Drop it over the bolt hole before the button goes
  in: plate down on the panel, cowl up, then insert the button through the
  cowl and tighten the nut from underneath. The plastic nut (OD must exceed
  the cup's opening) bridges panel and cup plate, so one clamp holds the
  button AND the cup. `encl_cowl_h` sets how far the wall rises above the
  bezel; `encl_cowl_bore` clears the bezel taper.


Suggested settings: 0.2 mm layers, **4 perimeters, 25 % gyroid infill, PETG**
(PLA works but is more brittle; PLA+ is a good middle ground).
**Supports: none.** The body prints panel-down with everything standing on the
bed — bosses, ribs and icons included. (An earlier revision had a floating
1 mm shelf for the controller that printed as an unsupported overhang and
sagged; it is gone — the XIAO now foam-tapes to the bay floor and the USB-C
window still lines up.) Print the bumper separately, in TPU, with no supports.

Case size is **216 × 130 × 54 mm**. Button centres are 72 mm apart, 58 mm from
the front edge; holes are Ø 25 mm (for the threaded ~24 mm neck that the 60 mm
illuminated buttons mount through — see *Before printing* below). Expect
roughly 100–200 g of filament and most of an afternoon on a typical printer.

### Printing on a small printer (Prusa MINI and friends)

A 216 mm body doesn't fit the MINI's 180 mm bed. `enclosure/stl/prusa-mini/`
contains a **staggered-layout** variant that does: the play button sits
front-centre and the `<<` / `>>` buttons sit behind it left and right
(triangle layout), shrinking the case to **168 × 130 × 54 mm** while keeping
all three 60 mm buttons, the 4 mm walls, the ribs, the 8 plate screws and the
TPU bumper. The XIAO bay moves to the left rear and the on/off switch slot to
the front-left wall.

To regenerate them (needs OpenSCAD):

```
MINI='-D stagger=true -D W=168 -D stag_u=46 -D button_y_f=40 -D button_y_b=90 -D board_x0=75 -D board_x1=93 -D switch_y=30'
openscad -D part="'body_print'" $MINI -o body.stl   enclosure/xiao_button_box.scad
openscad -D part="'plate'"      $MINI -o plate.stl  enclosure/xiao_button_box.scad
openscad -D part="'bumper'"     $MINI -o bumper.stl enclosure/xiao_button_box.scad
```

The icons are engraved in the gaps that stay clear of the optional enclosure
cups: the play glyph sits in the centre gap behind the front button and the
`<<` / `>>` glyphs beside it, in line with their own buttons. Add
`-D icons=false` to drop them if you'd rather have a clean panel.

**Before printing:** measure your buttons with calipers. There are two common
60 mm button styles:

- **Neck-mount** (uxcell / generic LED illuminated buttons): a small threaded
  neck ~23.5 mm OD passes through the panel and a retaining nut clamps it.
  The default `button_hole = 25` suits these — set it to the measured neck
  OD + ~1 mm if yours differs, and check the nut sits flat on the 4 mm panel.
- **Full-barrel** (Sanwa OBSF-60 style): the whole ~55–57 mm barrel goes
  through the hole → render with `-D button_hole=56`.
- Deeper than ~48 mm below the panel → raise `Hf`/`Hb` (they are the box height).
- Different button size → re-render from the source, e.g. for 45 mm buttons:
  `openscad -D part='"body_print"' -D button_hole=43 -D button_pitch=52 -o body.stl enclosure/xiao_button_box.scad`

## 3. Wire it

Open `wiring/wiring.png`. The whole thing is:

```
button COM  ──►  XIAO GND        (all three buttons share this)
button NO   ──►  D0 / D1 / D2    (left = D0, middle = D1, right = D2)
battery −   ──►  BAT−
battery +   ──►  slide switch ──►  BAT+
```

No resistors. The XIAO's internal pull-ups hold the pins high; a press pulls
them low.

A few practical notes:

- **BAT+/BAT−** are the solder pads on the underside of the board near the
  USB-C end (or use the 2-pin battery socket if your board has one and your
  battery matches). If your battery has a JST plug, get a matching one: **do not
  solder directly to a LiPo's tabs** — use the leads it came with.
- **COM vs NO:** with the switch at rest, COM and NO are *not* connected. COM is
  the middle-ish tab on most microswitches; the third tab (NC) stays empty.
- **The switch slot** is the 11 × 4.5 mm window in the left wall near the rear
  (the bumper has a matching notch). Poke the actuator through from inside and
  fix the body with a drop of hot glue.
- **Orientation:** clip all three microswitches on the same side of their
  barrels (towards the back) so neighbouring switches can't collide.
- **Test before closing:** plug the board into USB-C, flash the firmware (step 4),
  pair with the iPad and press each button while the plate is still off. Fixing
  a swapped wire *after* the plate is screwed on is annoying.

## 4. Flash the firmware

Nothing but a **USB-C data cable and a computer** (Mac, Windows, Linux, ChromeOS)
— no programmer, no J-Link, no Arduino IDE, no extra hardware. The board ships
with a USB bootloader, so it shows up as a USB drive:

1. **CircuitPython**: go to <https://circuitpython.org/board/Seeed_XIAO_nRF52840_Sense/>
   and download the `.uf2` (same file for the Sense and non-Sense board). Plug
   the XIAO into the computer, then **press its tiny reset button twice
   quickly** — a drive called `XIAO-SENSE` appears (yes, even on the non-Sense
   board). Drag the `.uf2` onto it. The drive vanishes and a new one called
   `CIRCUITPY` appears: CircuitPython is running.

   If the drive never appears: use a different cable — many USB-C cables are
   charge-only and have no data wires. Then try the double-tap again.
2. **Libraries** — with the board plugged in (still just USB):
   ```
   pip install circup
   circup install adafruit_ble adafruit_hid
   ```
   (or download the CircuitPython library bundle and copy `adafruit_ble` and
   `adafruit_hid` plus their dependencies into `CIRCUITPY/lib/`).
3. Copy `firmware/code.py` to the root of the `CIRCUITPY` drive. It restarts
   straight away and starts blinking the blue LED slowly: it is advertising as
   **BigButtons**.

### The three modes

Because sending both languages is slightly wasteful on a machine where both
are live, the remote has three modes for the speed buttons:

| Mode | Blinks | Speed buttons send | Use it on |
|---|---|---|---|
| 0 `both` (default) | 1 | `Shift`+`.` then `D` | iPad (Accelerate) **or** any computer |
| 1 `youtube` | 2 | `Shift`+`.` only | computers only (e.g. a Mac that also has Accelerate installed) |
| 2 `accelerate` | 3 | `D` only | iPad only |

**To change mode:** hold the **left and right buttons together for about 2
seconds**. The blue LED blinks the new mode number (1, 2 or 3 blinks) and the
choice is remembered across power cycles. It also blinks the mode number each
time it connects, so you can tell what state it's in.

Notes:
- In `both` mode the iPad is fine (the `Shift`+`.` is simply ignored there) and a
  computer is fine (nobody listens for a bare `D`). The one case to avoid is a
  device where *both* are active at once (Safari on a Mac with Accelerate
  installed) - there each press would move the speed twice.
- Tapping left+right to change mode also fires one "slower" and one "faster"
  press, which cancel out, so the video speed doesn't move.
- **Back to 1×** (hold the middle button ~1.2 s) follows the same mode logic:
  * Accelerate → sends its reset key `R`;
  * YouTube (web) → there is no "set to 1×" shortcut, so it sends `Shift`+`,`
    8 times (which walks any speed down to the slowest, 0.25×) and then
    `Shift`+`.` 3 times (0.5 → 0.75 → 1). That always lands on exactly 1×.
  Because the middle button's short press is play/pause, doing the long press
  also toggles play/pause once — if the video was playing it will be paused
  when the speed resets. Press once more to resume.
- Prefer the space bar to the media key for play/pause? Set
  `PAUSE_USES_SPACE = True` at the top of `code.py`.
- Want to change the letters themselves? Edit `KEY_D` / `KEY_S` / `SHIFT_PERIOD`
  / `SHIFT_COMMA` at the top of `code.py` - and, for Accelerate, change the
  matching shortcuts in the extension's settings.
- The "back to 1×" recipes live in the `RESET` table at the top of `code.py`
  (`R_STEP`, `WALK_TO_1X`). If a player ever changes its speed ladder, adjust
  the number of steps there.

## 5. Pair with the iPad and set up Accelerate

1. iPad **Settings ▸ Bluetooth** → tap **BigButtons**. The blue LED stops
   blinking once connected, blinks the mode number 1–3 (a mode reminder), and
   then flashes on every press.
2. Install **Accelerate for Safari**. In its settings set **Speed up = `D`** and
   **Slow down = `S`** — those are the defaults, so it may need nothing.
3. iPad **Settings ▸ Safari ▸ Extensions** → turn Accelerate on and **allow** it
   for *youtube.com*.
4. Watch YouTube **in Safari** (not the app), tap the speed button — done.

If a different key layout suits you better, change the keys in *both* places
(code.py and Accelerate's settings) — any letter works, but avoid letters you
type a lot, in case the extension is off and you're in a search box.

On a computer there is nothing to set up: open YouTube in a browser and the
buttons work out of the box.

## 6. Assemble

1. Push the three buttons in from the **front**; the snap ring / screw collar
   goes on from behind the panel.
2. Mount the XIAO in the rear bay: it lies on a foam-tape pad on the bay floor
   (a shallow dimple shows where), USB-C end against the back wall, lined up
   with the USB-C window. The pad lifts the connector to window height. A dab
   of hot glue or more foam tape holds it. (If your printed body's old board
   shelf sagged, just sand/trim the sag away and mount the board on the floor
   as described — or use a short USB-C extension cable glued into the window
   so alignment stops mattering.)
3. Stick the LiPo to the floor of the bay with double-sided tape (near the
   left/rear, clear of the button barrels). Wire the switch.
4. Fit the base plate and the 8 M3 screws (in the corners and between the
   buttons). Put the bumper on, and rubber feet if you want them.
5. That's it — no charger to buy. See "Charging" below.

### Charging

The XIAO has the charger built in (a BQ25101): **just plug any USB-C cable into
the window in the back wall.** No external charger, no balance lead, no separate
battery management board.

- **The switch must be ON while charging.** The on/off switch is in series with
  the battery, so with it off the charger can't reach the cell. Charge with the
  switch on; then switch it off.
- **It is slow, on purpose.** The charger runs at 50 mA by default (the firmware
  asks for 100 mA via pin P0.13 when the CircuitPython build exposes it). So a
  500 mAh cell is roughly 5–10 h and a 1000 mAh cell 10–20 h — an overnight
  charge either way. This is also why a 500–1000 mAh cell is the sweet spot;
  a 1800 mAh+ pack would take more than a day to fill.
- The charge LED is the little red one on the board itself, so with the case
  closed you won't see it. The blue blink when it connects tells you it has
  power; if it's dark, charge it.
- Any 5 V USB source works (a phone charger, a laptop port, a power bank).
- Use a cell with a protection PCB, and don't leave it charging unattended for
  long periods / in a hot place — the usual LiPo common sense.

Battery life: connected over BLE the board draws roughly 1–3 mA, so 500 mAh is
good for about a week or two of being left on — use the slide switch when it's
not in use and it lasts a lot longer.

## 7. Making it survive drops

The default model is now the sturdy one, but a few minutes at assembly time
matter more than the print.

**In the design already**

- 4 mm walls, 4 mm panel and a 4 mm base plate, with 14 mm radius corners.
- Base plate sits in a **rabbet** (a rebated lip) and is held by **8 screws**,
  not 4 — the seam can't shear open and the panel is pinned down between the
  buttons where it would otherwise flex.
- Two **stiffening ribs** under the panel turn it into a box beam.
- The optional **TPU bumper** (`bumper_tpu.stl`) is the single biggest win: it
  absorbs the corner-first impacts that kill printed cases, and its lip stops
  the case resting on the screw heads.

**At assembly**

1. **Print the body in PETG** if you can. PLA cracks at the corners; PETG
   bends. 4 perimeters + 25 % infill is the sweet spot.
2. **Glue the buttons in.** The retaining ring/nut on each arcade button is
   what stops it being punched through the panel. Run a thin bead of hot glue
   or E6000 where the ring meets the barrel, from the inside. Drop a small
   ring of glue on the barrel threads before you screw them on.
3. **Glue the slide switch** into its slot the same way.
4. **Battery:** stick it down with foam tape *and* run a strip of tape or a
   velcro strap over it. It is the heaviest thing in the box; when it breaks
   loose it takes the wires with it.
5. **Tape the XIAO** down on its shelf, and leave a small service loop in every
   wire — GND, the three button wires, and the two battery leads. Nothing
   should be taut, and nothing should run across the rim where the plate clamps.
6. **Tighten the 8 screws evenly** (finger-tight plus a quarter turn). Don't
   overtighten into PLA; if you plan to open it more than a few times, fit
   brass heat-set inserts instead of self-tappers.
7. **Bumper on**, USB-C plug still fits through its notch. Feet are optional —
   the bumper lip already lifts the case off the table.
8. Fill the spare corner behind the battery with a folded tissue or a bit of
   EVA foam so there is nothing loose to rattle.

**Sanity check.** Drop it (over a rug) from waist height on a corner, then
shake it: no rattle, no intermittent button, no crack at a screw boss. If the
panel at the buttons feels springy under a firm press, the ribs/screws are
doing their job; if a button can spin freely, its ring needs glue.

## 8. If something doesn't work

| Symptom | Likely fix |
|---|---|
| iPad never lists **BigButtons** | Board not advertising — check the blue LED is blinking slowly. If it's dark, re-copy `code.py`; press reset. Make sure `adafruit_ble` and `adafruit_hid` are in `CIRCUITPY/lib/`. |
| Button does nothing, others work | Check that button's NO→pin wire and the shared GND. Test with the plate off: short the pin to GND with tweezers — it should send the key. |
| Button sends wrong key | Wires swapped: left→D0, middle→D1, right→D2, and keys in `code.py` must match Accelerate. |
| Plays/pauses fine, but speed doesn't change | You're in the YouTube app or the extension isn't active: watch in Safari, and check Settings ▸ Safari ▸ Extensions ▸ Accelerate is on + allowed for youtube.com. |
| Speed jumps two steps per press | The device is in `both` mode on a machine where YouTube's shortcut *and* an extension both react. Hold left+right for 2 s to pick `youtube` or `accelerate` (see the mode table). |
| Speed changes on the computer but not on the iPad | Mode is set to `youtube`. Hold left+right for 2 s to get `both` or `accelerate`. |
| Play/pause does nothing on the computer | Some players want the space bar instead of the media key: set `PAUSE_USES_SPACE = True` in `code.py`. |
| After "back to 1×" the video is paused | Expected: the long press starts with a normal press, which is play/pause. Tap once to resume. |
| After editing `code.py`, want to check it still behaves | `python3 firmware/test_button_logic.py` on any computer — no board needed. |
| Connects, then drops | Let the battery charge; or press the board's reset once and re-pair. |
| Disconnects and won't come back | Toggle Bluetooth off/on on the iPad, or forget the device and re-pair. |

## 9. FAQ

**I already have an Arduino (Uno / Nano / Mini 05 / Leonardo …) — can I use that instead?**
Not for this. Those are ATmega boards with **no Bluetooth radio**, so they cannot
be a Bluetooth keyboard, whatever is wired to their pins. (A *Leonardo/Micro* can
act as a USB keyboard when plugged in by cable, but there's no cable here.)
The boards that can do it are the Bluetooth-LE ones built on the Nordic
nRF52840 — the XIAO nRF52840 this project uses, or an **Arduino Nano 33 BLE**.
If your board says "Nano 33 BLE" rather than "Mini 05" or "Nano", it *will* work
in principle: use the ArduinoBLE library's HID keyboard example, but note it's
45 mm long (the shelf is 24 mm), has no LiPo charger, and runs on 3.3 V only —
the $14 XIAO is simpler in every way.

**Do I need a USB-serial adapter (FTDI Basic, CH340, etc.) to flash the XIAO?**
No. The FTDI Basic is what you'd use to program an **Arduino Mini 05** (it has
no USB socket). The XIAO has USB-C and its own USB bootloader, so it's just a
drag-and-drop drive — see §4. Nothing else to buy, and the FTDI stays in the
drawer (it isn't a keyboard gadget; it can't make the Mini into a Bluetooth
device either).

**What about the Apple TV's YouTube app?**
Nothing to hook into. tvOS has no browser and no extensions, and the YouTube
tvOS app has **no keyboard shortcuts for speed** — it does have 0.25×–2× speeds,
but only in the player's settings menu (a dozen Siri Remote presses deep), and
there is no hold-for-2× like the iOS app. A Bluetooth keyboard *does* pair with
Apple TV, and arrow keys / Return / Space work in most apps (our media
Play/Pause key works in YouTube), but the YouTube app has a long history of
ignoring keyboards, and even where it listens there is no speed key.

Routes that actually work, best first:

1. **AirPlay / screen mirroring from the iPad** — iPad Safari + YouTube +
   Accelerate, Control Centre ▸ Screen Mirroring ▸ Apple TV. The buttons keep
   doing exactly what they do on the iPad; the TV is just a display. No firmware
   change. (Try AirPlaying the video itself from Safari's player first — less
   iPad screen on the TV — and fall back to full mirroring if speed changes
   don't carry through.)
2. **A laptop on HDMI**, YouTube in a browser — the existing `youtube` / `both`
   modes work as-is.
3. **Staying in the Apple TV app** means the in-app menu by hand. It could only
   be automated if a quick test shows arrow keys + Return actually move the
   YouTube app's player UI (pair any Bluetooth keyboard, open a video, press
   Down / Return); if they do, a macro mode in the firmware could replay the
   focus path — fragile, and it would be a new key mode. Unlike iPadOS, tvOS
   Switch Control has no Recipes, so the recorded-gesture trick isn't available.

**Can I use a different board?** Only if it has a Bluetooth **LE** radio that
can act as an HID keyboard:

| Board | BLE? | Works? |
|---|---|---|
| Seeed XIAO nRF52840 | yes | **Yes** — what this project uses. LiPo charger on board, fits the shelf. |
| Arduino Nano 33 BLE | yes (same nRF52840) | Yes, in principle — but 45 mm long (bigger shelf), no charger, 3.3 V only. |
| Raspberry Pi Pico W / Pico 2 W | yes (CYW43) | Possible in CircuitPython, but no charger, 51 mm long, and BLE is newer / less proven on that radio. |
| Raspberry Pi Pico (plain) | **no radio** | No. It's a USB keyboard only while cabled. |
| ESP32 / ESP32-S3 | yes | Possible; iOS support for the BLE-HID examples is flakier, and no charger. |
| ESP8266 (SparkFun Thing / Thing Dev, NodeMCU…) | **Wi-Fi only, no Bluetooth** | No. BLE arrived with the ESP32, not the ESP8266. |
| Arduino Uno / Nano / Mini 05 / Leonardo | **no radio** | No. |
| Raspberry Pi Zero / Zero 2 (no W) | **no radio** | No. USB-gadget keyboard only while cabled. |
| Raspberry Pi Zero W / Zero 2 W | yes (BLE 4.1) + Wi-Fi | Technically can be a BLE keyboard through Linux/BlueZ, but wrong tool: ~30 s boot, needs a 5 V boost + charger for a LiPo, draws 100 mA+ idle (hours, not weeks, per charge), and cutting power with a switch risks the SD card. Fine on USB power at a desk, not as a battery toy. |

The firmware in `firmware/code.py` only touches `board.D0`, `board.D1`,
`board.D2` and an onboard LED, so porting it to another BLE board is those three
lines plus its own Arduino-example/BLE setup.

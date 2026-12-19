# code.py - "Big Buttons" 3-button Bluetooth video remote
#
# Board : Seeed Studio XIAO nRF52840 (also fine: XIAO nRF52840 Sense)
# Firmware: CircuitPython 9.x  (circuitpython.org -> Seeed_XIAO_nRF52840_Sense)
# Libraries: run once from a computer with the board plugged in:
#     pip install circup
#     circup install adafruit_ble adafruit_hid
#
# What it does
#   Acts as a plain Bluetooth keyboard (+ media keys). Three buttons.
#
#   SPEED BUTTONS - three "modes", so one remote suits iPad and computers:
#     mode 0 "both"        sends  Shift+.  then  D      (iPad + desktop in one)
#     mode 1 "youtube"     sends  Shift+.  only         (YouTube on any computer)
#     mode 2 "accelerate"  sends  D        only         (iPad Safari + Accelerate)
#   ("both" is safe on the iPad because YouTube ignores Shift+. there, and
#    safe on a computer because nothing listens for a bare D. On a device
#    where BOTH mechanisms are live - e.g. a Mac running Accelerate - use
#    mode 1 or mode 2, otherwise each press changes the speed twice.)
#
#   PAUSE BUTTON - sends the media Play/Pause key. That one works everywhere:
#   YouTube on a computer, Safari + Accelerate, and the YouTube iPad app.
#   Set PAUSE_USES_SPACE = True if you would rather send the space bar.
#
#   Hold a speed button down and it repeats slowly, so speed ramps.
#
# GESTURES (all on the same three buttons)
#
#   MIDDLE held ~1.2 s                back to 1x
#   LEFT + RIGHT held ~2 s            cycle the key mode (LED blinks 1/2/3)
#   MIDDLE + LEFT held ~1.2 s         RANDOM JUMP: one random speed at least
#                                     0.5x away from the current one
#   MIDDLE + RIGHT held ~1.2 s        RANDOM CYCLE: jump to a random speed now,
#                                     then again every 30 s (each at least 0.5x
#                                     from the one before). Press ANY button to
#                                     stop it - that press still does its
#                                     normal job. LED pulses once a second
#                                     while the cycle is running.
#
#   Both random chords undo the pause that pressing MIDDLE caused, so the
#   play/pause state is exactly as it was before the chord.
#
#   How a random jump works: the player only offers "one step faster / slower",
#   so the firmware walks the speed down to the slowest rung (0.25x) and then
#   up to the chosen rung - that lands on exactly the chosen speed whatever it
#   was at before. The firmware keeps its own note of the current rung; if
#   someone changes the speed on screen by hand, that note is out of date and
#   the "at least 0.5x" rule is only approximate until the next reset/jump.

import random
import time
import board
import digitalio

from adafruit_ble import BLERadio
from adafruit_ble.advertising.standard import ProvideServicesAdvertisement
from adafruit_ble.services.standard.hid import HIDService
from adafruit_hid.keyboard import Keyboard
from adafruit_hid.keycode import Keycode
from adafruit_hid.consumer_control import ConsumerControl
from adafruit_hid.consumer_control_code import ConsumerControlCode

try:                                    # flash-backed setting (nRF52 has NVM)
    import microcontroller

    _nvm = microcontroller.nvm
except Exception:
    _nvm = None

# ----------------------------- key languages --------------------------------
# A "step" is a tuple of keycodes pressed together; each press sends the steps
# of the current mode in order, with a short gap between them.
SHIFT_PERIOD = (Keycode.SHIFT, Keycode.PERIOD)   # ">"  YouTube desktop: faster
SHIFT_COMMA = (Keycode.SHIFT, Keycode.COMMA)     # "<"  YouTube desktop: slower
KEY_D = (Keycode.D,)                             # Accelerate for Safari: faster
KEY_S = (Keycode.S,)                             # Accelerate for Safari: slower

MODE_NAMES = ("both", "youtube", "accelerate")
MODES = (
    {"faster": (SHIFT_PERIOD, KEY_D), "slower": (SHIFT_COMMA, KEY_S)},  # 0 both
    {"faster": (SHIFT_PERIOD,), "slower": (SHIFT_COMMA,)},              # 1 youtube
    {"faster": (KEY_D,), "slower": (KEY_S,)},                           # 2 accelerate
)
MODE_DEFAULT = 0
STEP_GAP = 0.04          # seconds between the steps of one press

# ----------------------------- the speed ladder -----------------------------
# The player's speeds, slowest first. YouTube's web player steps through
# 0.25 0.5 0.75 1 1.25 1.5 1.75 2.0 (Accelerate is the same ladder), so a
# "rung" is one press. Everything below talks in rung numbers 0..N_RUNGS-1.
RUNG_MIN = 0.25                             # slowest speed  (rung 0)
RUNG_STEP = 0.25                            # how far one press moves
N_RUNGS = 8                                 # 0..7  ->  0.25x .. 2.0x
ONE_X = int(round((1.0 - RUNG_MIN) / RUNG_STEP))   # rung of 1x  (= 3)
FLOOR_WALKS = N_RUNGS                       # "slower" presses that always reach the floor

# "Back to 1x" recipes, one per mode. 8 x "<" hits the floor from anywhere and
# 3 x ">" climbs back to exactly 1.  Accelerate has a single reset key: R.
R_STEP = ((Keycode.R,),)                             # Accelerate: reset to 1x
WALK_TO_1X = (SHIFT_COMMA,) * FLOOR_WALKS + (SHIFT_PERIOD,) * ONE_X
RESET = (
    WALK_TO_1X + R_STEP,        # 0 both      : YouTube walk + Accelerate R
    WALK_TO_1X,                 # 1 youtube   : walk only
    R_STEP,                     # 2 accelerate: R only
)
RESET_GAP = 0.06         # slightly slower between the reset steps

PAUSE_USES_SPACE = False  # False = media Play/Pause key (works everywhere)

FAST_CHARGE = True        # ask the board for 100 mA charging instead of 50 mA

# ----------------------------- feel -----------------------------------------
DEBOUNCE = 0.04      # seconds a button must be stable before it counts
HOLD_DELAY = 0.45    # how long to hold a speed button before it starts repeating
REPEAT = 0.30        # seconds between repeats while held
MODE_HOLD = 2.0      # hold LEFT + RIGHT this long to change mode
RESET_HOLD = 1.2     # hold the MIDDLE button (alone) this long to jump back to 1x
RANDOM_HOLD = 1.2    # hold MIDDLE + LEFT, or MIDDLE + RIGHT, this long
RANDOM_PERIOD = 30.0  # seconds between the random jumps of the random cycle
RANDOM_MIN_RUNGS = 2  # smallest random swing, in rungs: 2 = 0.5x
NAME = "BigButtons"  # how the iPad / computer lists it in Bluetooth settings

# ----------------------------- hardware -------------------------------------
# Left = D0, middle = D1, right = D2.  Other side of every switch goes to GND.
PIN_LEFT, PIN_MIDDLE, PIN_RIGHT = board.D0, board.D1, board.D2

# onboard RGB LED (common-anode on the XIAO: LOW = on). Optional - any missing
# LED name is simply skipped.
_LED = None
for _name in ("LED_BLUE", "LED_GREEN", "LED_RED", "LED"):
    if hasattr(board, _name):
        try:
            _LED = digitalio.DigitalInOut(getattr(board, _name))
            _LED.switch_to_output(value=True)   # off
            break
        except Exception:
            _LED = None


def led(on):
    if _LED is not None:
        _LED.value = not on                     # active low


def blink(n, on_time=0.09, gap=0.17):
    """n quick blue blinks - used to show the mode number / gesture feedback."""
    for _ in range(n):
        led(True)
        time.sleep(on_time)
        led(False)
        time.sleep(gap)


# ----------------------------- random speed ---------------------------------
def pick_target(cur):
    """Pick a rung at least RANDOM_MIN_RUNGS away from rung `cur` (>= 0.5x swing)."""
    far = [k for k in range(N_RUNGS) if abs(k - cur) >= RANDOM_MIN_RUNGS]
    if not far:                                 # only if the ladder is tiny
        far = [k for k in range(N_RUNGS) if k != cur]
    return far[random.randrange(len(far))]


# ----------------------------- charging -------------------------------------
# Nothing to wire: the XIAO charges the LiPo itself whenever USB-C is plugged
# in (built-in charger, no external charger needed). It charges at 50 mA out of
# the box; pulling pin P0.13 LOW asks for 100 mA, which halves the time. If this
# CircuitPython build doesn't expose that pin, nothing happens and it stays at
# 50 mA. NOTE: the on/off switch sits in series with the battery, so charging
# only happens while the switch is ON.
if FAST_CHARGE:
    try:
        import microcontroller

        _chg = digitalio.DigitalInOut(microcontroller.pin.P0_13)
        _chg.switch_to_output(value=False)          # LOW = 100 mA
    except Exception:
        pass


# ----------------------------- saved mode -----------------------------------
def load_mode():
    if _nvm is not None:
        v = _nvm[0]
        if 0x40 <= v < 0x40 + len(MODE_NAMES):
            return v - 0x40
    return MODE_DEFAULT


def save_mode(m):
    if _nvm is not None:
        try:
            _nvm[0] = 0x40 + m
        except Exception:
            pass


# ----------------------------- buttons --------------------------------------
# poll() returns 0 = nothing, 1 = fresh press, 2 = auto-repeat, 3 = long press
class Button:
    def __init__(self, pin, repeats=False, long_after=None):
        self.io = digitalio.DigitalInOut(pin)
        self.io.switch_to_input(pull=digitalio.Pull.UP)
        self.repeats = repeats
        self.long_after = long_after
        self.long_fired = False
        self.raw = False        # last raw reading (True = pressed)
        self.raw_since = 0.0
        self.down = False       # debounced state
        self.down_at = 0.0
        self.next_at = 0.0

    def poll(self, now):
        raw = not self.io.value                 # switch to GND, pull-up -> low = pressed
        if raw != self.raw:
            self.raw = raw
            self.raw_since = now
            return 0
        if now - self.raw_since < DEBOUNCE:
            return 0
        if raw and not self.down:               # fresh press
            self.down = True
            self.down_at = now
            self.long_fired = False
            self.next_at = now + HOLD_DELAY
            return 1
        if not raw and self.down:               # released
            self.down = False
            return 0
        if (self.down and self.long_after is not None and not self.long_fired
                and now - self.down_at >= self.long_after):
            self.long_fired = True              # held long enough: one-shot event
            return 3
        if self.down and self.repeats and now >= self.next_at:
            self.next_at = now + REPEAT         # held: repeat
            return 2
        return 0


buttons = [
    Button(PIN_LEFT, repeats=True),               # slower
    Button(PIN_MIDDLE, long_after=RESET_HOLD),    # play / pause, hold = 1x
    Button(PIN_RIGHT, repeats=True),              # faster
]
b_slower, b_pause, b_faster = buttons

# ----------------------------- bluetooth ------------------------------------
ble = BLERadio()
try:
    ble.name = NAME
except Exception:
    pass
hid = HIDService()
keyboard = Keyboard(hid.devices)
media = ConsumerControl(hid.devices)
advertisement = ProvideServicesAdvertisement(hid)


def send_pause():
    if PAUSE_USES_SPACE:
        keyboard.send(Keycode.SPACEBAR)
    else:
        media.send(ConsumerControlCode.PLAY_PAUSE)


def send_speed(mode, which):
    """which = "faster" | "slower". Sends every step of the current mode."""
    steps = MODES[mode][which]
    for i, step in enumerate(steps):
        keyboard.send(*step)
        if i < len(steps) - 1:
            time.sleep(STEP_GAP)                # let the host see two separate keys


def send_reset(mode):
    """Jump playback speed back to 1x (see the RESET table at the top)."""
    for step in RESET[mode]:
        keyboard.send(*step)
        time.sleep(RESET_GAP)


def goto_speed(mode, target):
    """Land on rung `target` (0 = slowest) exactly: walk to the floor, then up."""
    for _ in range(FLOOR_WALKS):
        send_speed(mode, "slower")
    for _ in range(target):
        send_speed(mode, "faster")


# ----------------------------- main loop ------------------------------------
mode = load_mode()
speed_idx = ONE_X            # the firmware's note of the current rung (starts at 1x)
random_active = False        # the 30 s random cycle is running
next_random_at = 0.0
led_until = 0.0
chord = {"mode": [0.0, False], "once": [0.0, False], "cycle": [0.0, False]}

while True:
    # ---- not connected: advertise and blink the blue LED slowly ----
    if not ble.connected:
        try:
            ble.start_advertising(advertisement)
        except Exception:
            pass
        while not ble.connected:
            now = time.monotonic()
            led((now * 1.0) % 1.0 < 0.08)       # ~1 Hz blink = "looking for iPad"
            time.sleep(0.01)
        led(False)
        try:
            ble.stop_advertising()
        except Exception:
            pass
        blink(mode + 1)                         # show which mode is active
        random_active = False
        speed_idx = ONE_X
        for st in chord.values():
            st[0] = 0.0
            st[1] = False

    # ---- connected: watch the buttons ----
    while ble.connected:
        now = time.monotonic()
        both_speed = b_slower.down and b_faster.down
        mid_left = b_pause.down and b_slower.down
        mid_right = b_pause.down and b_faster.down
        any_chord = both_speed or mid_left or mid_right

        # ---- hold-combination gestures ----
        for key, active, hold in (("mode", both_speed, MODE_HOLD),
                                  ("once", mid_left, RANDOM_HOLD),
                                  ("cycle", mid_right, RANDOM_HOLD)):
            st = chord[key]
            if not active:
                st[0] = 0.0
                st[1] = False
                continue
            if st[0] == 0.0:
                st[0] = now
            if st[1] or now - st[0] < hold:
                continue
            st[1] = True                        # one-shot: fires once per hold
            if key == "mode":
                mode = (mode + 1) % len(MODE_NAMES)
                save_mode(mode)
                blink(mode + 1)                 # 1 = both, 2 = youtube, 3 = accelerate
            else:
                send_pause()                    # undo the pause from pressing MIDDLE
                target = pick_target(speed_idx)
                goto_speed(mode, target)
                speed_idx = target
                if key == "once":
                    blink(2)                    # random jump done
                else:
                    random_active = True        # start (or restart) the 30 s cycle
                    next_random_at = time.monotonic() + RANDOM_PERIOD
                    blink(3)
            now = time.monotonic()

        # ---- the random cycle: jump every RANDOM_PERIOD seconds ----
        if random_active and now >= next_random_at:
            target = pick_target(speed_idx)
            goto_speed(mode, target)
            speed_idx = target
            next_random_at = time.monotonic() + RANDOM_PERIOD
            now = time.monotonic()

        for b in buttons:
            ev = b.poll(now)
            if not ev:
                continue
            if ev == 2 and any_chord:
                continue                        # no runaway repeat while doing a chord
            if ev == 3 and any_chord:
                continue                        # MIDDLE's long press belongs to a chord
            if ev == 1:
                random_active = False           # any button press hands control back
            try:
                if ev == 3:                     # MIDDLE held alone: back to 1x
                    send_reset(mode)
                    speed_idx = ONE_X
                elif b is b_pause:
                    send_pause()
                elif b is b_slower:
                    send_speed(mode, "slower")
                    speed_idx = max(0, speed_idx - 1)
                else:
                    send_speed(mode, "faster")
                    speed_idx = min(N_RUNGS - 1, speed_idx + 1)
            except Exception:
                pass
            led_until = time.monotonic() + 0.06  # quick flash = "I sent it"

        now = time.monotonic()
        if led_until and now < led_until:
            led(True)                            # key-sent flash
        elif random_active and (now % 1.0) < 0.07:
            led(True)                            # heartbeat: random cycle is on
        else:
            led(False)
            led_until = 0.0
        time.sleep(0.01)

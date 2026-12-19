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
#   RESET TO 1x - hold the middle (pause) button for ~1.2 s. It jumps playback
#   back to normal speed:
#     Accelerate : sends its reset key  R
#     YouTube web: no such shortcut exists, so it walks down to the slowest
#                  speed (8 x Shift+,) and then up three steps (3 x Shift+.)
#                  which always lands on exactly 1x, whatever speed it was at.
#
# Changing mode: hold the LEFT and RIGHT buttons down together for ~2 s.
# The blue LED then blinks the new mode number (1 = both, 2 = youtube,
# 3 = accelerate) and the setting is remembered. It also blinks the mode
# number once each time it connects.
#
#   Hold a speed button down and it repeats slowly, so speed ramps.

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

# "Back to 1x" recipes, one per mode. YouTube's ladder is
# 0.25 0.5 0.75 1 1.25 1.5 1.75 2, so 8 x "<" hits the floor from anywhere and
# 3 x ">" climbs back to exactly 1.  Accelerate has a single reset key: R.
R_STEP = ((Keycode.R,),)                             # Accelerate: reset to 1x
WALK_TO_1X = (SHIFT_COMMA,) * 8 + (SHIFT_PERIOD,) * 3  # YouTube: floor, then 3 up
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
RESET_HOLD = 1.2     # hold the MIDDLE button this long to jump back to 1x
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
    """n quick blue blinks - used to show the mode number."""
    for _ in range(n):
        led(True)
        time.sleep(on_time)
        led(False)
        time.sleep(gap)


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


# ----------------------------- main loop ------------------------------------
mode = load_mode()
led_until = 0.0
chord_since = 0.0
chord_fired = False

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
        chord_since = 0.0
        chord_fired = False

    # ---- connected: watch the buttons ----
    while ble.connected:
        now = time.monotonic()
        both_speed = b_slower.down and b_faster.down

        # mode change: hold LEFT + RIGHT together for MODE_HOLD seconds
        if both_speed:
            if chord_since == 0.0:
                chord_since = now
            if not chord_fired and now - chord_since >= MODE_HOLD:
                chord_fired = True
                mode = (mode + 1) % len(MODE_NAMES)
                save_mode(mode)
                blink(mode + 1)                 # 1 = both, 2 = youtube, 3 = accelerate
                now = time.monotonic()
        else:
            chord_since = 0.0
            chord_fired = False

        for b in buttons:
            ev = b.poll(now)
            if not ev:
                continue
            if ev == 2 and both_speed:
                continue                        # no runaway repeat while doing the chord
            try:
                if ev == 3:                     # middle button held: back to 1x
                    send_reset(mode)
                elif b is b_pause:
                    send_pause()
                elif b is b_slower:
                    send_speed(mode, "slower")
                else:
                    send_speed(mode, "faster")
            except Exception:
                pass
            led_until = time.monotonic() + 0.06  # quick flash = "I sent it"

        now = time.monotonic()
        if led_until and now > led_until:
            led(False)
            led_until = 0.0
        elif led_until:
            led(True)
        time.sleep(0.01)

#!/usr/bin/env python3
"""Draws the wiring diagram for the Big Buttons remote -> wiring.png"""
from PIL import Image, ImageDraw, ImageFont

W, H = 1600, 1200
BG = "#FBFAF6"
INK = "#22303C"
GRAY = "#6B7785"
BOARD = "#22303C"
PAD = "#E0B34C"
GND = "#2E7D32"
SIG = "#1F6FD0"
BATT = "#C62828"
C_SLOW, C_PLAY, C_FAST = "#E39A2B", "#3F9A6B", "#4D7CE0"

FB = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
FR = "/System/Library/Fonts/Supplemental/Arial.ttf"


def bold(s):
    return ImageFont.truetype(FB, s)


def reg(s):
    return ImageFont.truetype(FR, s)


img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)


def text(xy, s, font, fill=INK, anchor="la"):
    d.text(xy, s, font=font, fill=fill, anchor=anchor)


def rrect(box, r, fill=None, outline=None, width=1):
    d.rounded_rectangle(box, r, fill=fill, outline=outline, width=width)


def wire(points, color, width=7):
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        d.line([(x1, y1), (x2, y2)], fill=color, width=width)
    for x, y in points:
        d.ellipse([x - width / 2, y - width / 2, x + width / 2, y + width / 2], fill=color)


def tri(cx, cy, w, h, direction):
    """pointing triangle centred at (cx, cy)"""
    if direction == "right":
        pts = [(cx - w / 2, cy - h / 2), (cx - w / 2, cy + h / 2), (cx + w / 2, cy)]
    else:
        pts = [(cx + w / 2, cy - h / 2), (cx + w / 2, cy + h / 2), (cx - w / 2, cy)]
    d.polygon(pts, fill="#FFFFFF")


# ------------------------------------------------------------------ title
text((60, 44), "Big Buttons  \u2014  wiring", bold(46))
text((60, 104), "XIAO nRF52840  \u2022  3 arcade buttons  \u2022  1 LiPo  \u2022  no resistors needed",
     reg(25), GRAY)

lx = 1090
for lbl, col in (("GND", GND), ("signal", SIG), ("battery +", BATT)):
    d.line([(lx, 60), (lx + 46, 60)], fill=col, width=7)
    text((lx + 56, 60), lbl, reg(24), GRAY, "lm")
    lx += 56 + d.textlength(lbl, font=reg(24)) + 34

# ------------------------------------------------------------------ XIAO board
BX0, BY0, BX1, BY1 = 150, 250, 590, 570
rrect((BX0, BY0, BX1, BY1), 26, fill=BOARD)
rrect((330, 232, 410, 264), 12, fill="#8A97A3")
text((370, 212), "USB-C", reg(21), GRAY, "mb")
text((BX0 + 30, BY0 + 22), "XIAO nRF52840", bold(31), "#FFFFFF")
text((BX0 + 30, BY0 + 62), "Bluetooth keyboard", reg(21), "#A9B7C4")
text((BX0 + 30, BY0 + 92), "21 \u00d7 18 mm", reg(19), "#7E8C99")

pads = [("D2", 380), ("D1", 440), ("D0", 500), ("GND", 560)]
for name, y in pads:
    d.ellipse([BX1 - 20, y - 16, BX1 + 12, y + 16], fill=PAD)
    text((BX1 - 32, y), name, bold(23), "#FFFFFF", "rm")

for name, x in (("BAT\u2212", 180), ("BAT+", 430)):
    d.ellipse([x - 16, BY1 - 10, x + 16, BY1 + 22], fill=PAD)
    text((x, BY1 - 24), name, bold(21), "#FFFFFF", "mb")

# ------------------------------------------------------------------ buttons
BH, RC = 780, 86
btn = [(760, C_SLOW, "left", "slower", "Shift+,  +  S"),
       (1080, C_PLAY, "middle", "play / pause", "Play/Pause  \u00b7  hold = 1\u00d7"),
       (1400, C_FAST, "right", "faster", "Shift+.  +  D")]

for cx, col, name, label, keys in btn:
    d.ellipse([cx - RC + 5, BH - RC + 10, cx + RC + 5, BH + RC + 10], fill="#E9E5DB")
    d.ellipse([cx - RC, BH - RC, cx + RC, BH + RC], fill=col)
    d.ellipse([cx - RC + 16, BH - RC + 16, cx + RC - 16, BH + RC - 16],
              outline="#FFFFFF", width=3)
    if label == "slower":
        tri(cx - 20, BH, 26, 44, "left")
        tri(cx + 16, BH, 26, 44, "left")
    elif label == "faster":
        tri(cx - 16, BH, 26, 44, "right")
        tri(cx + 20, BH, 26, 44, "right")
    else:
        tri(cx - 22, BH, 38, 48, "right")
        d.rectangle([cx + 6, BH - 24, cx + 18, BH + 24], fill="#FFFFFF")
        d.rectangle([cx + 26, BH - 24, cx + 38, BH + 24], fill="#FFFFFF")
    # labels above the button
    text((cx, BH - RC - 78), label, bold(27), INK, "ma")
    text((cx, BH - RC - 42), keys, reg(22), GRAY, "ma")
    # microswitch terminals under the button
    d.line([(cx - 30, BH + 70), (cx - 30, 892)], fill="#B9C2CB", width=6)
    d.line([(cx + 30, BH + 70), (cx + 30, 892)], fill="#B9C2CB", width=6)
    d.ellipse([cx - 40, 882, cx - 20, 902], fill="#8D9AA6")
    d.ellipse([cx + 20, 882, cx + 40, 902], fill="#8D9AA6")
    text((cx - 46, 892), "COM", bold(19), GRAY, "rm")
    text((cx + 46, 892), "NO", bold(19), GRAY, "lm")

# ------------------------------------------------------------------ wires
PX = BX1 + 8
LANES = [(760, 500, 880), (1080, 440, 1220), (1400, 380, 1520)]
GY = 1030

for (cx, pin_y, lane_x) in LANES:
    wire([(cx + 30, 886), (cx + 30, 940), (lane_x, 940), (lane_x, pin_y), (PX, pin_y)], SIG)

for (cx, pin_y, lane_x) in LANES:
    wire([(cx - 30, 886), (cx - 30, GY)], GND)
wire([(730, GY), (1370, GY)], GND)
wire([(PX, 560), (660, 560), (660, GY), (730, GY)], GND)

# ------------------------------------------------------------------ battery
rrect((150, 720, 470, 860), 18, fill="#37474F")
rrect((474, 766, 490, 814), 7, fill="#37474F")
text((312, 782), "3.7 V LiPo", bold(29), "#FFFFFF", "mm")
text((312, 822), "500\u20131000 mAh, protected", reg(20), "#B0BEC5", "mm")
for x, sgn in ((180, "+"), (430, "\u2212")):
    d.ellipse([x - 15, 706, x + 15, 736], fill=PAD)
    text((x, 716), sgn, bold(24), "#22303C", "mm")

wire([(180, 720), (180, 588)], "#263238")              # battery - to BAT-
wire([(430, 720), (430, 700)], BATT)
rrect((398, 630, 462, 702), 10, fill="#546E7A")         # slide switch
d.rectangle([438, 642, 454, 682], fill="#ECEFF1")
text((388, 666), "on / off", reg(21), GRAY, "rm")
wire([(430, 630), (430, 588)], BATT)

# ------------------------------------------------------------------ notes
notes = [
    "Each button:  one switch tab (COM) \u2192 GND,  the other (NO) \u2192 D0 / D1 / D2.  The XIAO's internal pull-up does the rest \u2013 no resistors.",
    "COM and NO are the two tabs that are NOT connected to each other at rest; the third tab (NC) is unused.  COM is common to all three buttons.",
    "Keys (top of firmware/code.py):  speed buttons = YouTube shortcut + Accelerate letter;  middle = media Play/Pause, hold 1.2 s = back to 1\u00d7.",
]
for i, line in enumerate(notes):
    text((60, 1086 + i * 34), line, reg(24), GRAY)

img.save("wiring.png")
print("saved wiring.png", img.size)
